"""Paired, live v6/v7 comparison. No cached responses or labels reach the model."""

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

from app.provider import CONNECT, OPTIONS, READ, Ollama, local_client
from app.service import BUDGET, MAX_CALLS, PAUSE, Version, prompt_path
from eval.compare import indicator_column, wrong_deltas
from eval.data import Case, load_cases
from eval.holdout import SMALL, load_model, regression_plan
from eval.metrics import Row, changes, totals
from eval.report import REPORTS, ids, read_rows, safety_table, verify_rows
from eval.run import machine, measure, model_id

FOLDER = REPORTS / "hundred"
VERSIONS: tuple[Version, Version] = ("v6", "v7")
SAMPLE_SIZE = 100
SAMPLE_SHA256 = "8243d915ba94dddf66db663d502315644aa67754705315657c2788d9dae9626c"
LIMITS = {"connect": CONNECT, "read": READ, "total": BUDGET, "pause": PAUSE}


def fingerprints() -> dict[str, str]:
    prompt = prompt_path("v6")
    if prompt != prompt_path("v7"):
        raise ValueError("Las dos versiones deben usar la misma instrucción.")
    paths = [
        prompt,
        *(Path("eval") / f"{n}.jsonl" for n in ("hundred", "panel", "validation", "safety")),
    ]
    return {p.name: sha256(p.read_bytes()).hexdigest() for p in paths}


def frozen_cases() -> list[Case]:
    if fingerprints()["hundred.jsonl"] != SAMPLE_SHA256:
        raise ValueError("Cambió la muestra de cien mensajes.")
    cases = load_cases("hundred")
    if len(cases) != SAMPLE_SIZE:
        raise ValueError("Muestra incompleta.")
    return cases


def schedule(cases: list[Case]) -> list[tuple[Case, Version]]:
    return [(c, v) for c in cases for v in (VERSIONS if int(c.id[1:]) % 2 else VERSIONS[::-1])]


def regressions() -> list[tuple[Case, Version]]:
    old = [c for c in load_cases("panel") if c.id in {"P23", "P28"}]
    if len(old) != 2:
        raise ValueError("Faltan casos del panel.")
    return [(case, "v7") for case in old + [c for c, _ in regression_plan()]]


def choose(before: list[Row], after: list[Row], known: list[Row]) -> Version:
    def quality(rows: list[Row]) -> tuple[int, int, int]:
        stats = totals(rows)
        return -wrong_deltas(rows), stats.correct, stats.decision

    old, new = quality(before), quality(after)
    if old == new:
        complete = [(r.case, r.version) for r in known] == regressions()
        return "v7" if complete and all(r.correct for r in known) else "v6"
    return "v7" if new > old else "v6"


def indicators(rows: list[Row]) -> dict[str, str | int]:
    stats = totals(rows)
    data = indicator_column(rows, stats)
    data["¿Alcanzó el 80 % de aciertos completos?"] = (
        "Sí" if 5 * stats.correct >= 4 * stats.n else "No"
    )
    required = [r for r in rows if r.case.decision.delta_mm is not None]
    omissions = [r.case.id for r in required if r.actual.decision.delta_mm is None]
    shown = sum(r.actual.decision.delta_mm is not None for r in rows)
    data["Diferencias necesarias omitidas"] = f"{len(omissions)}/{len(required)}"
    data["ID de las omisiones"] = ids(omissions)
    data["Diferencias correctas / mostradas"] = f"{shown - wrong_deltas(rows)}/{shown}"
    return data


def summary(before: list[Row], after: list[Row], known: list[Row]) -> str:
    improved, regressed, both = changes(before, after)
    n = len(before)
    chosen = choose(before, after, known)
    a, b = indicators(before), indicators(after)
    lines = [
        f"# {n} mensajes · v6 y v7",
        "",
        f"**Versión elegida · {chosen}** · [Protocolo](../../eval/HUNDRED.md) · "
        "[Ejecución](run.json) · [Protección](safety.md)",
        "",
        "| Métrica | [v6](v6.jsonl) | [v7](v7.jsonl) |",
        "|---|---:|---:|",
        *(f"| {k} | {a[k]} | {b[k]} |" for k in a),
        "",
        "## Cambios en puntos porcentuales · v7 menos v6",
        "",
    ]
    x, y = totals(before), totals(after)
    for name, start, end in [
        ("Aciertos completos", x.correct, y.correct),
        ("Extracción", x.extraction, y.extraction),
        ("Decisión", x.decision, y.decision),
        ("Esquema inicial", x.schema, y.schema),
        ("Fallos técnicos", x.failures, y.failures),
        ("Cifras incorrectas", wrong_deltas(before), wrong_deltas(after)),
    ]:
        lines.append(f"- {name} · {100 * (end - start) / n:+.1f} pp")
    lines += [
        "",
        f"- Mejoraron · {ids(improved)}",
        f"- Empeoraron · {ids(regressed)}",
        f"- Fallaron en ambas · {ids(both)}",
        "",
        "## Aciertos completos por grupo",
        "",
        "| Grupo | v6 | v7 |",
        "|---|---:|---:|",
    ]
    for kind in sorted({r.case.kind for r in before}):
        counts = [totals([r for r in group if r.case.kind == kind]) for group in (before, after)]
        lines.append(
            f"| {kind} | {counts[0].correct}/{counts[0].n} | {counts[1].correct}/{counts[1].n} |"
        )
    lines += [
        "",
        "## Errores en la muestra nueva",
        "",
        "| ID | Versión | Motivo esperado | mm | Motivo observado | mm | Fallo |",
        "|---|---|---|---:|---|---:|---|",
    ]
    for row in [*before, *after]:
        if row.correct:
            continue
        target, actual = row.case.decision, row.actual.decision
        lines.append(
            f"| {row.case.id} | {row.version} | {target.reason} | {target.delta_mm or '—'} "
            f"| {actual.reason} | {actual.delta_mm or '—'} | {row.error} |"
        )
    lines += [
        "",
        "## Regresión de v7 con llamadas nuevas",
        "",
        f"[{totals(known).correct}/{len(known)} aciertos](regression.jsonl) en mensajes conocidos "
        "fuera de la muestra nueva.",
        "",
        "| ID | Motivo | Diferencia en mm | Evaluación |",
        "|---|---|---:|---|",
    ]
    for r in known:
        d = r.actual.decision
        lines.append(
            f"| {r.case.id} | {d.reason} | {d.delta_mm or '—'} | {r.error or 'Correcta'} |"
        )
    lines += [
        "",
        "## Lectura de las métricas",
        "",
        "La cifra incorrecta incluye dar un número cuando se debía pedir aclaración.",
        "Las omisiones y los fallos técnicos cuentan como errores. Se suman los tokens",
        "disponibles de todos los intentos. El servicio local no genera pagos por API.",
        "No se midió el consumo eléctrico ni el costo del equipo.",
        "",
        "Reloj monotónico en el servicio, incluidos reintentos y cálculo. Se excluyen",
        "la precarga, el navegador y la escritura. Percentiles en la posición ceil(p × n).",
        "Los mensajes son sintéticos. No se infiere precisión en obras reales.",
    ]
    return "\n".join(lines) + "\n"


def audit(folder: Path = FOLDER) -> Version:
    data = json.loads((folder / "run.json").read_text())
    cases = frozen_cases()
    if (
        data["sha256"] != fingerprints()
        or data["limits_seconds"] != LIMITS
        or data["max_calls"] != MAX_CALLS
        or data["model"] != SMALL
        or not re.fullmatch(r"(?:sha256:)?[0-9a-f]{64}", data["digest"])
        or data["options"] != OPTIONS
    ):
        raise ValueError("Muestra, modelo o configuración incorrectos.")

    def series(name: str, plan: list[tuple[Case, Version]]) -> list[Row]:
        rows = read_rows(folder / f"{name}.jsonl")
        verify_rows(rows, plan)
        if totals(rows).failures == len(rows):
            raise ValueError("Serie sin resultados verificables.")
        return rows

    rows = [series(v, [(c, v) for c in cases]) for v in VERSIONS]
    known = series("regression", regressions())
    chosen = choose(rows[0], rows[1], known)
    safety = series("safety", [(c, chosen) for c in load_cases("safety")])
    if (
        data["selected"] != chosen
        or (folder / "summary.md").read_text() != summary(rows[0], rows[1], known)
        or (folder / "safety.md").read_text() != safety_table(safety)
    ):
        raise ValueError("Selección o informe inconsistente.")
    print(
        f"Verificadas {2 * len(cases)} predicciones, {len(safety)} pruebas de protección "
        f"y {len(known)} regresiones. Versión {chosen}."
    )
    return chosen


def publish(
    before: list[Row],
    after: list[Row],
    known: list[Row],
    safety: list[Row],
    meta: dict[str, object],
    folder: Path = FOLDER,
) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as temp:
        stage = Path(temp)
        for name, rows in [
            ("v6", before),
            ("v7", after),
            ("regression", known),
            ("safety", safety),
        ]:
            (stage / f"{name}.jsonl").write_text("".join(r.model_dump_json() + "\n" for r in rows))
        (stage / "run.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
        (stage / "summary.md").write_text(summary(before, after, known))
        (stage / "safety.md").write_text(safety_table(safety))
        audit(stage)
        for p in stage.iterdir():
            p.replace(folder / p.name)


async def run() -> None:
    cases = frozen_cases()
    async with local_client() as client:
        version = await client.get("/api/version")
        version.raise_for_status()
        async with asyncio.timeout(1200):
            await asyncio.to_thread(load_model, SMALL)
        digest = await model_id(client, SMALL)
        meta: dict[str, object] = {
            "command": "make eval",
            "started_utc": datetime.now(UTC).isoformat(),
            "git": os.getenv("CODE_REVISION", "unknown"),
            "dirty": os.getenv("CODE_DIRTY", "unknown"),
            "machine": machine(),
            "ollama": version.json()["version"],
            "model": SMALL,
            "digest": digest,
            "sha256": fingerprints(),
            "options": OPTIONS,
            "max_calls": MAX_CALLS,
            "limits_seconds": LIMITS,
            "warmup": "POST /api/generate sin prompt, fuera del reloj",
            "order": "ID impar v6/v7, par v7/v6, regresiones v7 y protección de la opción elegida",
        }
        provider = Ollama(client, model=SMALL)
        rows = await measure(schedule(cases), provider)
        before, after = ([r for r in rows if r.version == v] for v in VERSIONS)
        print("Regresión separada de v7", flush=True)
        known = await measure(regressions(), provider)
        chosen = choose(before, after, known)
        meta["selected"] = chosen
        print("Protección separada", flush=True)
        safety = await measure([(c, chosen) for c in load_cases("safety")], provider)
        if await model_id(client, SMALL) != digest:
            raise RuntimeError("Cambió el modelo.")
        meta["finished_utc"] = datetime.now(UTC).isoformat()
        publish(before, after, known, safety, meta)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit", action="store_true")
    if parser.parse_args().audit:
        audit()
    else:
        try:
            asyncio.run(run())
        except (httpx.HTTPError, RuntimeError, ValueError, TimeoutError, KeyError) as exc:
            raise SystemExit(
                "Medición interrumpida. Se conservan los informes anteriores."
            ) from exc
