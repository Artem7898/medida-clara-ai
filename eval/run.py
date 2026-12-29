"""One serial experiment. Only verified, complete reports replace previous files."""

import asyncio
import json
import os
import platform
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import httpx

from app.provider import CONNECT, MODEL, OPTIONS, READ, Ollama, local_client
from app.service import BUDGET, MAX_CALLS, PAUSE, Version, analyze
from eval.data import Case, load_cases
from eval.metrics import Row, score
from eval.report import REPORTS, audit, choose, fingerprints, safety_table, schedule, summary


def machine() -> dict[str, str]:
    def field(path: str, key: str = "") -> str:
        file = Path(path)
        if file.is_file():
            for line in file.read_text().splitlines():
                if line.startswith(key):
                    return line.partition(":")[2].strip() if key else line
        return "sin datos"

    return {
        "cpu": field("/proc/cpuinfo", "model name"),
        "cpu_quota": field("/sys/fs/cgroup/cpu.max"),
        "ram": field("/proc/meminfo", "MemTotal"),
        "memory_limit": field("/sys/fs/cgroup/memory.max"),
        "system": platform.system(),
        "arch": platform.machine(),
        "python": platform.python_version(),
    }


async def model_id(client: httpx.AsyncClient, model: str = MODEL) -> str:
    response = await client.get("/api/tags")
    response.raise_for_status()
    for item in response.json()["models"]:
        if item["name"] == model:
            return str(item["digest"])
    raise RuntimeError("No se encontró el modelo local.")


async def measure(plan: list[tuple[Case, Version]], provider: Ollama) -> list[Row]:
    rows: list[Row] = []
    for case, version in plan:
        start = monotonic()
        actual = await analyze(case.text, version, provider)
        ms = round(1000 * (monotonic() - start), 2)
        row = score(case, version, actual, ms)
        rows.append(row)
        print(
            f"{len(rows)}/{len(plan)} · {case.id} · {version} · {ms} ms · "
            f"{row.error or 'correcto'}",
            flush=True,
        )
    if all(r.actual.decision.status == "unavailable" for r in rows):
        raise RuntimeError("No hubo resultados verificables en la serie.")
    return rows


def publish(
    rows: list[Row], checks: list[Row], meta: dict[str, object], folder: Path = REPORTS
) -> None:
    folder.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=folder) as temp:
        stage = Path(temp)
        for name, series in [("results.jsonl", rows), ("safety.jsonl", checks)]:
            (stage / name).write_text("".join(r.model_dump_json() + "\n" for r in series))
        (stage / "run.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
        (stage / "summary.md").write_text(summary(rows))
        (stage / "safety.md").write_text(safety_table(checks))
        audit(stage)
        for path in stage.iterdir():
            path.replace(folder / path.name)


async def run() -> None:
    async with local_client() as client:
        digest = await model_id(client)
        version = await client.get("/api/version")
        version.raise_for_status()
        meta: dict[str, object] = {
            "started_utc": datetime.now(UTC).isoformat(),
            "command": "make eval-original",
            "git": os.getenv("CODE_REVISION", "unknown"),
            "dirty": os.getenv("CODE_DIRTY", "unknown"),
            "machine": machine(),
            "ollama": version.json()["version"],
            "model": MODEL,
            "digest": digest,
            "options": OPTIONS,
            "sha256": fingerprints(),
            "limits_seconds": {"connect": CONNECT, "read": READ, "total": BUDGET, "pause": PAUSE},
            "max_calls": MAX_CALLS,
            "warmup": "POST /api/generate sin prompt, con las mismas opciones, antes del reloj",
        }
        print("Preparando el modelo local…", flush=True)
        warm = await client.post(
            "/api/generate",
            json={"model": MODEL, "options": OPTIONS, "stream": False, "keep_alive": "30m"},
            timeout=180,
        )
        warm.raise_for_status()
        if not warm.json().get("done"):
            raise RuntimeError("El modelo no confirmó la carga.")
        provider = Ollama(client)
        rows = await measure(schedule(), provider)
        chosen = choose(rows)
        meta["selected"] = chosen
        print(f"Pruebas separadas con {chosen}", flush=True)
        checks = await measure([(c, chosen) for c in load_cases("safety")], provider)
        if await model_id(client) != digest:
            raise RuntimeError("El modelo cambió durante la evaluación.")
        meta["finished_utc"] = datetime.now(UTC).isoformat()
        publish(rows, checks, meta)
        print("Informes verificados en reports/.")


if __name__ == "__main__":
    try:
        asyncio.run(run())
    except (httpx.HTTPError, RuntimeError, KeyError, ValueError) as exc:
        raise SystemExit(
            "Evaluación interrumpida. Revisa make up y la configuración. "
            "Se conservan los informes anteriores."
        ) from exc
