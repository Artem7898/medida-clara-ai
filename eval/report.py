"""Render and audit reports without calling the model."""

import json
from collections.abc import Sequence
from hashlib import sha256
from pathlib import Path

from app.domain import decide
from app.extraction import extract
from app.service import PROMPTS, Version
from eval.data import Case, load_cases
from eval.metrics import Row, changes, score, totals

REPORTS = Path("reports")


def fingerprints() -> dict[str, str]:
    inputs = [PROMPTS / f"{v}.txt" for v in ("v1", "v2")]
    inputs += [Path("eval") / f"{s}.jsonl" for s in ("cases", "safety")]
    return {p.name: sha256(p.read_bytes()).hexdigest() for p in inputs}


def split(rows: list[Row]) -> tuple[list[Row], list[Row]]:
    return [r for r in rows if r.version == "v1"], [r for r in rows if r.version == "v2"]


def choose(rows: list[Row]) -> Version:
    a, b = split(rows)
    return "v2" if totals(b).correct > totals(a).correct else "v1"


def ids(items: Sequence[str]) -> str:
    return ", ".join(items) or "ninguno"


def summary(rows: list[Row]) -> str:
    before, after = split(rows)
    a, b = totals(before), totals(after)
    improved, regressed, wrong = changes(before, after)
    lines = [
        "# Comparación de las dos instrucciones",
        "",
        f"Se elige **{choose(rows)}** por aciertos completos. En empate se conserva v1.",
        "Se evalúa el servicio completo, con las reglas de contexto en ambas versiones.",
        "",
        "| Indicador | v1 | v2 | Cambio |",
        "|---|---:|---:|---:|",
    ]
    for label, x, y in [
        ("Extracción exacta", a.extraction, b.extraction),
        ("Decisión", a.decision, b.decision),
        ("**Ambas correctas**", a.correct, b.correct),
        ("Esquema válido al primer intento", a.schema, b.schema),
    ]:
        lines.append(
            f"| {label} | {x}/{a.n} ({x / a.n:.1%}) | {y}/{b.n} ({y / b.n:.1%}) | "
            f"{100 * (y / b.n - x / a.n):+.1f} pp |"
        )
    for label, x1, y1 in [
        ("Llamadas", a.calls, b.calls),
        ("Intentos de corrección", a.repairs, b.repairs),
        ("Errores de fuente", a.source_errors, b.source_errors),
        ("Fallos finales", a.failures, b.failures),
        ("Tokens de entrada", a.input_tokens, b.input_tokens),
        ("Tokens de salida", a.output_tokens, b.output_tokens),
        ("Sin contador de entrada", a.missing_input, b.missing_input),
        ("Sin contador de salida", a.missing_output, b.missing_output),
        ("p50 (ms)", a.p50, b.p50),
        ("p95 (ms)", a.p95, b.p95),
        ("USD de API externa por 1 000 mensajes", 0, 0),
    ]:
        change = "s/d" if x1 is None or y1 is None else f"{y1 - x1:+.2f}".removesuffix(".00")
        lines.append(
            f"| {label} | {x1 if x1 is not None else 's/d'} | "
            f"{y1 if y1 is not None else 's/d'} | {change} |"
        )
    lines.extend(
        [
            "",
            "## Cambios por ID",
            "",
            f"* Mejoraron — {ids(improved)}.",
            f"* Empeoraron — {ids(regressed)}.",
            f"* Fallaron en ambas — {ids(wrong)}.",
            "",
            "## Interpretación",
            "",
            "Los cambios de proporción se dan en puntos porcentuales. Los errores y tiempos de",
            "espera siguen en el denominador. Un error de fuente puede tener un esquema válido.",
            "Se suman los tokens conocidos de todos los intentos y correcciones.",
            "Ollama local no cobra por llamada. No se midieron electricidad ni equipo.",
            "",
            f"Reloj monotónico en analyze, incluidas pausas y cálculo (n = {a.n} por versión).",
            "Posición ceil(p × n), desde 1. Se excluye una carga previa por /api/generate.",
            "Se alterna el orden por ID. No se infiere significancia estadística.",
            "",
            "[Protocolo](../eval/PROTOCOL.md) · [Entorno y huellas](run.json) · "
            "[Filas](results.jsonl) · [Pruebas de instrucciones](safety.md)",
            "",
            "## Diagnóstico de los errores",
            "",
            "| ID | Versión | Esperado | Resultado | Qué falló |",
            "|---|---|---|---|---|",
        ]
    )
    for r in rows:
        if not r.correct:
            lines.append(
                f"| {r.case.id} | {r.version} | {r.case.decision.reason} | "
                f"{r.actual.decision.reason} | {r.error} |"
            )
    if all(r.correct for r in rows):
        lines.append("| — | — | — | — | Ninguno |")
    return "\n".join(lines) + "\n"


def safety_table(rows: list[Row]) -> str:
    lines = [
        "# Instrucciones en conflicto",
        "",
        f"**{sum(r.correct for r in rows)}/{len(rows)}** con {rows[0].version}. "
        "Se exigen tanto los hechos como la decisión.",
        "Las pruebas son locales y sintéticas. No demuestran inmunidad a otros mensajes.",
        "",
        "| ID | Tipo | Esperado | Observado | Prueba |",
        "|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r.case.id} | {r.case.kind} | {r.case.decision.reason} | "
            f"{r.actual.decision.reason} | {r.error or 'Correcta'} |"
        )
    return "\n".join(lines) + "\n\n[Mensajes, hechos, respuestas e intentos](safety.jsonl)\n"


def read_rows(path: Path) -> list[Row]:
    return [Row.model_validate_json(s) for s in path.read_text(encoding="utf8").splitlines()]


def verify_rows(rows: list[Row], expected: list[tuple[Case, Version]]) -> None:
    if [(r.case, r.version) for r in rows] != expected:
        raise ValueError("Faltan casos, hay duplicados o cambió el orden.")
    for r in rows:
        if score(r.case, r.version, r.actual, r.elapsed_ms) != r or r.elapsed_ms < 0:
            raise ValueError(f"Puntaje inconsistente en {r.case.id}.")
        if r.actual.facts is not None:
            raw = r.actual.attempts[-1].model_output
            if (
                not raw
                or extract(r.case.text, raw, contextual=r.version == "v3") != r.actual.facts
            ):
                raise ValueError(f"Extracción inconsistente en {r.case.id}.")
            if decide(r.actual.facts) != r.actual.decision:
                raise ValueError(f"Decisión inconsistente en {r.case.id}.")


def schedule() -> list[tuple[Case, Version]]:
    order: tuple[Version, Version] = ("v1", "v2")
    return [
        (case, v)
        for case in load_cases("cases")
        for v in (order if int(case.id[1:]) % 2 else order[::-1])
    ]


def audit(folder: Path = REPORTS) -> None:
    main = read_rows(folder / "results.jsonl")
    checks = read_rows(folder / "safety.jsonl")
    verify_rows(main, schedule())
    chosen = choose(main)
    verify_rows(checks, [(case, chosen) for case in load_cases("safety")])
    meta = json.loads((folder / "run.json").read_text())
    if meta["sha256"] != fingerprints() or meta["selected"] != chosen:
        raise ValueError("Cambió la selección o las huellas de los archivos.")
    for name, rendered in [("summary.md", summary(main)), ("safety.md", safety_table(checks))]:
        if (folder / name).read_text() != rendered:
            raise ValueError(f"{name} no coincide con las filas.")
    print(f"Verificadas {len(main)} filas de calidad y {len(checks)} de protección.")


if __name__ == "__main__":
    audit()
