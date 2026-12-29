"""Run or audit one of three separately frozen, paired studies."""

import argparse
import asyncio
import json
import os
import re
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx

from app.prepare import prepare
from app.provider import CONNECT, OPTIONS, READ, URL, Ollama, local_client
from app.service import BUDGET, MAX_CALLS, PAUSE, Version, prompt_path
from eval.compare import ARMS, VERSIONS, Arm, Groups, Study, comparison, select
from eval.data import Case, load_cases
from eval.metrics import Row, totals
from eval.report import REPORTS, read_rows, safety_table, verify_rows
from eval.run import machine, measure, model_id

SMALL = "qwen2.5:0.5b"
LARGE = "qwen2.5:3b"
MODELS: dict[Arm, str] = {"A": SMALL, "B": SMALL, "C": LARGE}
FIXED_MODELS: dict[Arm, str] = {arm: SMALL for arm in ARMS}
COMMANDS: dict[Study, str] = {
    "holdout": "make eval-models",
    "final": "make eval-lists",
    "validation": "make eval",
}


def hashes(*, study: Study = "holdout") -> dict[str, str]:
    versions = VERSIONS[study]
    inputs = list(dict.fromkeys(prompt_path(v) for v in versions.values()))
    if inputs != [prompt_path("v1"), prompt_path("v3")]:
        raise ValueError("B y C deben compartir la instrucción v3.")
    inputs.extend(Path("eval") / f"{name}.jsonl" for name in (study, "safety"))
    return {p.name: sha256(p.read_bytes()).hexdigest() for p in inputs}


def paired(cases: list[Case]) -> list[tuple[Case, Version]]:
    order: tuple[Version, Version] = ("v1", "v3")
    return [(case, v) for case in cases for v in (order if int(case.id[1:]) % 2 else order[::-1])]


def rotated(cases: list[Case], study: Study = "final") -> list[tuple[Case, Version]]:
    plan: list[tuple[Case, Version]] = []
    for case in cases:
        shift = (int(case.id[1:]) - 1) % len(ARMS)
        plan.extend((case, VERSIONS[study][arm]) for arm in ARMS[shift:] + ARMS[:shift])
    return plan


def check_digests(digests: dict[str, str], models: dict[Arm, str]) -> None:
    if set(digests) != set(models.values()) or not all(
        re.fullmatch(r"(?:sha256:)?[0-9a-f]{64}", value) for value in digests.values()
    ):
        raise ValueError("Faltan identificadores de modelos o tienen un formato incorrecto.")


def audit_holdout(folder: Path | None = None, *, study: Study = "holdout") -> Arm:
    folder = folder or REPORTS / study
    models = MODELS if study == "holdout" else FIXED_MODELS
    versions = VERSIONS[study]
    data = json.loads((folder / "run.json").read_text())
    check_digests(data["digests"], models)
    cases = load_cases(study)
    groups: Groups = {}
    for arm in ARMS:
        groups[arm] = read_rows(folder / f"{arm}.jsonl")
        verify_rows(groups[arm], [(case, versions[arm]) for case in cases])
        if totals(groups[arm]).failures == len(cases):
            raise ValueError("Una opción completa quedó sin respuesta.")
    chosen = select(groups)
    safety = read_rows(folder / "safety.jsonl")
    verify_rows(safety, [(case, versions[chosen]) for case in load_cases("safety")])
    if (
        data["selected"] != chosen
        or data["sha256"] != hashes(study=study)
        or data["models"] != models
        or data["prompts"] != versions
    ):
        raise ValueError("Los datos de la ejecución no corresponden a los archivos.")
    for filename, expected in [
        ("summary.md", comparison(groups, study=study)),
        ("safety.md", safety_table(safety)),
    ]:
        if (folder / filename).read_text() != expected:
            raise ValueError(f"No se pudo verificar {filename}.")
    print(f"Verificadas {len(cases) * 3} predicciones y {len(safety)} pruebas. Opción {chosen}.")
    return chosen


def publish(
    groups: Groups,
    safety: list[Row],
    data: dict[str, object],
    folder: Path | None = None,
    *,
    study: Study = "holdout",
) -> None:
    folder = folder or REPORTS / study
    folder.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=folder) as temporary:
        stage = Path(temporary)
        for name, rows in {**groups, "safety": safety}.items():
            (stage / f"{name}.jsonl").write_text("".join(r.model_dump_json() + "\n" for r in rows))
        (stage / "summary.md").write_text(comparison(groups, study=study))
        (stage / "safety.md").write_text(safety_table(safety))
        (stage / "run.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        audit_holdout(stage, study=study)
        for output in stage.iterdir():
            output.replace(folder / output.name)


def load_model(name: str) -> None:
    with httpx.Client(base_url=URL, timeout=180, trust_env=False) as client:
        prepare(client, name)


async def run(*, study: Study = "holdout") -> None:
    cases = load_cases(study)
    models = MODELS if study == "holdout" else FIXED_MODELS
    versions = VERSIONS[study]
    digests: dict[str, str] = {}
    async with local_client() as client:
        version = await client.get("/api/version")
        version.raise_for_status()
        data: dict[str, object] = {
            "started_utc": datetime.now(UTC).isoformat(),
            "command": COMMANDS[study],
            "git": os.getenv("CODE_REVISION", "unknown"),
            "dirty": os.getenv("CODE_DIRTY", "unknown"),
            "sha256": hashes(study=study),
            "machine": machine(),
            "ollama": version.json()["version"],
            "models": models,
            "prompts": versions,
            "digests": digests,
            "options": OPTIONS,
            "limits_seconds": {"connect": CONNECT, "read": READ, "total": BUDGET, "pause": PAUSE},
            "max_calls": MAX_CALLS,
            "warmup": "POST /api/generate sin prompt antes de cada bloque, fuera del reloj",
            "order": (
                "ABC, BCA, CAB por ID, al final protección de la opción elegida"
                if study != "holdout"
                else "A/B alternados por ID, luego C, al final protección de la opción elegida"
            ),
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

        plan = paired(cases) if study == "holdout" else rotated(cases, study)
        combined = await block(SMALL, plan)
        groups: Groups = {}
        for arm in ARMS:
            if models[arm] == SMALL:
                groups[arm] = [row for row in combined if row.version == versions[arm]]
            else:
                groups[arm] = await block(LARGE, [(case, versions[arm]) for case in cases])
        chosen = select(groups)
        data["selected"] = chosen
        print(f"Protección con la opción {chosen}", flush=True)
        safety = await block(models[chosen], [(c, versions[chosen]) for c in load_cases("safety")])
        data["finished_utc"] = datetime.now(UTC).isoformat()
        publish(groups, safety, data, study=study)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--final", action="store_true", help="Comparar v1, v3 y v4.")
    modes.add_argument("--validation", action="store_true", help="Comparar v1, v4 y v5.")
    parser.add_argument("--audit", action="store_true", help="Verificar sin generar respuestas.")
    args = parser.parse_args()
    selected: Study = "validation" if args.validation else "final" if args.final else "holdout"
    if args.audit:
        audit_holdout(study=selected)
    else:
        try:
            asyncio.run(run(study=selected))
        except (httpx.HTTPError, RuntimeError, ValueError, TimeoutError, KeyError) as exc:
            raise SystemExit(
                "Medición interrumpida. Se conservan los informes anteriores."
            ) from exc
