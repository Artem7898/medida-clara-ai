"""Compare two extraction paths at fixed model size, then swap the model."""

import asyncio
import json
import os
import sys
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx

from app.prepare import prepare
from app.provider import CONNECT, OPTIONS, READ, URL, Ollama, local_client
from app.service import BUDGET, MAX_CALLS, PAUSE, PROMPTS, Version
from eval.compare import ARMS, Arm, Groups, comparison, select
from eval.data import Case, load_cases
from eval.metrics import Row, totals
from eval.report import REPORTS, read_rows, safety_table, verify_rows
from eval.run import machine, measure, model_id

FOLDER = REPORTS / "holdout"
SMALL = "qwen2.5:0.5b"
LARGE = "qwen2.5:3b"
MODELS: dict[Arm, str] = {"A": SMALL, "B": SMALL, "C": LARGE}
VERSIONS: dict[Arm, Version] = {"A": "v1", "B": "v3", "C": "v3"}


def hashes() -> dict[str, str]:
    inputs = [PROMPTS / f"{v}.txt" for v in ("v1", "v3")]
    inputs.extend(Path("eval") / f"{name}.jsonl" for name in ("holdout", "safety"))
    return {p.name: sha256(p.read_bytes()).hexdigest() for p in inputs}


def paired(cases: list[Case]) -> list[tuple[Case, Version]]:
    order: tuple[Version, Version] = ("v1", "v3")
    return [(case, v) for case in cases for v in (order if int(case.id[1:]) % 2 else order[::-1])]


def audit_holdout(folder: Path = FOLDER) -> Arm:
    data = json.loads((folder / "run.json").read_text())
    cases = load_cases("holdout")
    groups: Groups = {}
    for arm in ARMS:
        groups[arm] = read_rows(folder / f"{arm}.jsonl")
        verify_rows(groups[arm], [(case, VERSIONS[arm]) for case in cases])
        if totals(groups[arm]).failures == len(cases):
            raise ValueError("Una opción completa quedó sin respuesta.")
    chosen = select(groups)
    safety = read_rows(folder / "safety.jsonl")
    verify_rows(safety, [(case, VERSIONS[chosen]) for case in load_cases("safety")])
    if (
        data["selected"] != chosen
        or data["sha256"] != hashes()
        or data["models"] != MODELS
        or data["prompts"] != VERSIONS
    ):
        raise ValueError("Los datos de la ejecución no corresponden a los archivos.")
    for filename, expected in [
        ("summary.md", comparison(groups)),
        ("safety.md", safety_table(safety)),
    ]:
        if (folder / filename).read_text() != expected:
            raise ValueError(f"No se pudo verificar {filename}.")
    print(f"Verificadas {len(cases) * 3} predicciones y {len(safety)} pruebas. Opción {chosen}.")
    return chosen


def publish(
    groups: Groups, safety: list[Row], data: dict[str, object], folder: Path = FOLDER
) -> None:
    folder.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=folder) as temporary:
        stage = Path(temporary)
        for name, rows in {**groups, "safety": safety}.items():
            (stage / f"{name}.jsonl").write_text("".join(r.model_dump_json() + "\n" for r in rows))
        (stage / "summary.md").write_text(comparison(groups))
        (stage / "safety.md").write_text(safety_table(safety))
        (stage / "run.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        audit_holdout(stage)
        for output in stage.iterdir():
            output.replace(folder / output.name)


def load_model(name: str) -> None:
    with httpx.Client(base_url=URL, timeout=180, trust_env=False) as client:
        prepare(client, name)


async def run() -> None:
    cases = load_cases("holdout")
    digests: dict[str, str] = {}
    async with local_client() as client:
        version = await client.get("/api/version")
        version.raise_for_status()
        data: dict[str, object] = {
            "started_utc": datetime.now(UTC).isoformat(),
            "command": "make eval",
            "git": os.getenv("CODE_REVISION", "unknown"),
            "dirty": os.getenv("CODE_DIRTY", "unknown"),
            "sha256": hashes(),
            "machine": machine(),
            "ollama": version.json()["version"],
            "models": MODELS,
            "prompts": VERSIONS,
            "digests": digests,
            "options": OPTIONS,
            "limits_seconds": {"connect": CONNECT, "read": READ, "total": BUDGET, "pause": PAUSE},
            "max_calls": MAX_CALLS,
            "warmup": "POST /api/generate sin prompt antes de cada bloque, fuera del reloj",
            "order": "A/B alternados por ID, luego C, al final protección de la opción elegida",
        }

        async def block(name: str, plan: list[tuple[Case, Version]]) -> list[Row]:
            async with asyncio.timeout(1200):
                await asyncio.to_thread(load_model, name)
            digest = await model_id(client, name)
            if digests.setdefault(name, digest) != digest:
                raise RuntimeError("Cambió el modelo antes del bloque.")
            rows = await measure(plan, Ollama(client, model=name))
            if await model_id(client, name) != digest:
                raise RuntimeError("Cambió el modelo durante la evaluación.")
            return rows

        combined = await block(SMALL, paired(cases))
        groups: Groups = {
            "A": [r for r in combined if r.version == "v1"],
            "B": [r for r in combined if r.version == "v3"],
            "C": await block(LARGE, [(case, "v3") for case in cases]),
        }
        chosen = select(groups)
        data["selected"] = chosen
        print(f"Protección con la opción {chosen}", flush=True)
        safety = await block(MODELS[chosen], [(c, VERSIONS[chosen]) for c in load_cases("safety")])
        data["finished_utc"] = datetime.now(UTC).isoformat()
        publish(groups, safety, data)


if __name__ == "__main__":
    if "--audit" in sys.argv:
        audit_holdout()
    else:
        try:
            asyncio.run(run())
        except (httpx.HTTPError, RuntimeError, ValueError, TimeoutError, KeyError) as exc:
            raise SystemExit(
                "Medición interrumpida. Se conservan los informes anteriores."
            ) from exc
