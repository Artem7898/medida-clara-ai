"""Compare the three predeclared configurations on one set of messages."""

from decimal import Decimal
from typing import Literal

from app.service import Version
from eval.metrics import Row, Stats, changes, totals

type Study = Literal["holdout", "final", "validation", "panel"]
type Arm = Literal["A", "B", "C"]
ARMS: tuple[Arm, ...] = ("A", "B", "C")
type Groups = dict[Arm, list[Row]]
VERSIONS: dict[Study, dict[Arm, Version]] = {
    "holdout": {"A": "v1", "B": "v3", "C": "v3"},
    "final": {"A": "v1", "B": "v3", "C": "v4"},
    "validation": {"A": "v1", "B": "v4", "C": "v5"},
    "panel": {"A": "v1", "B": "v5", "C": "v6"},
}
TITLES: dict[Study, str] = {
    "holdout": "reservada",
    "final": "final",
    "validation": "de validación",
    "panel": "del panel",
}

PAIRS: tuple[tuple[Arm, Arm], ...] = (("A", "B"), ("B", "C"), ("A", "C"))


def _wrong_delta(row: Row) -> bool:
    given = row.actual.decision.delta_mm
    target = row.case.decision.delta_mm
    return given is not None and (target is None or Decimal(given) != Decimal(target))


def wrong_deltas(rows: list[Row]) -> int:
    return sum(_wrong_delta(row) for row in rows)


def select(groups: Groups) -> Arm:
    def priority(arm: Arm) -> tuple[int, int, int, float, Arm]:
        stats = totals(groups[arm])
        return wrong_deltas(groups[arm]), -stats.correct, -stats.decision, stats.p95, arm

    return min(ARMS, key=priority)


def _fraction(count: int, n: int) -> str:
    return f"{count}/{n} ({100 * count / n:.1f}%)"


def _ids(values: list[str]) -> str:
    return ", ".join(values) or "ninguno"


def indicator_column(rows: list[Row], stats: Stats) -> dict[str, str | int]:
    return {
        "**Diferencias numéricas incorrectas**": _fraction(wrong_deltas(rows), stats.n),
        "ID de esas diferencias": _ids([row.case.id for row in rows if _wrong_delta(row)]),
        "**Extracción y decisión correctas**": _fraction(stats.correct, stats.n),
        "Extracción exacta": _fraction(stats.extraction, stats.n),
        "Decisión correcta": _fraction(stats.decision, stats.n),
        "Esquema válido al primer intento": _fraction(stats.schema, stats.n),
        "Intentos con error de fuente": stats.source_errors,
        "Fallos técnicos finales": _fraction(stats.failures, stats.n),
        "Llamadas": stats.calls,
        "Llamadas adicionales": sum(max(0, r.calls - 1) for r in rows),
        "Intentos de corrección": stats.repairs,
        "Tokens de entrada": stats.input_tokens if stats.input_tokens is not None else "s/d",
        "Tokens de salida": stats.output_tokens if stats.output_tokens is not None else "s/d",
        "Intentos sin contador de entrada": stats.missing_input,
        "Intentos sin contador de salida": stats.missing_output,
        "Latencia p50 (ms)": f"{stats.p50:.2f}",
        "Latencia p95 (ms)": f"{stats.p95:.2f}",
        "USD de API externa por 1 000 mensajes": 0,
    }


def _pp(before: int, after: int, n: int) -> str:
    return f"{100 * (after - before) / n:+.1f} pp"


def comparison(groups: Groups, *, study: Study = "holdout") -> str:
    chosen = select(groups)
    stats = {arm: totals(groups[arm]) for arm in ARMS}
    columns = [indicator_column(groups[arm], stats[arm]) for arm in ARMS]
    if study != "holdout":
        for arm, column in zip(ARMS, columns, strict=True):
            needed = [r for r in groups[arm] if r.case.decision.delta_mm is not None]
            omitted = [r.case.id for r in needed if r.actual.decision.delta_mm is None]
            column["Diferencias necesarias omitidas"] = f"{len(omitted)}/{len(needed)}"
            if study in {"validation", "panel"}:
                column["ID de las omisiones"] = _ids(omitted)
            shown = sum(r.actual.decision.delta_mm is not None for r in groups[arm])
            column["Diferencias mostradas"] = shown
            if study == "panel":
                if stats[arm].n != 30:
                    raise ValueError("El panel requiere 30 mensajes por opción.")
                column["Diferencias numéricas correctas"] = shown - wrong_deltas(groups[arm])
                column["¿Alcanzó 24/30 aciertos completos?"] = (
                    "Sí" if stats[arm].correct >= 24 else "No"
                )
    protocol = study.upper() + ".md"
    arm_c_size = "3B" if study == "holdout" else "0.5B"
    versions = VERSIONS[study]
    lines = [
        f"# Comparación en la muestra {TITLES[study]}",
        "",
        f"**Opción elegida · {chosen}**. Se priorizan menos diferencias numéricas incorrectas,",
        "luego más aciertos completos, más decisiones correctas y menor p95, en ese orden.",
        "Si todo coincide, se conserva la primera opción en orden alfabético.",
        "",
        f"[Protocolo](../../eval/{protocol}) · [Datos de la ejecución](run.json) · "
        "[Pruebas de instrucciones en conflicto](safety.md)",
        "",
        f"| Indicador | [A · v1, 0.5B](A.jsonl) | [B · {versions['B']}, 0.5B](B.jsonl) | "
        f"[C · {versions['C']}, {arm_c_size}](C.jsonl) |",
        "|---|---:|---:|---:|",
    ]
    for name in columns[0]:
        lines.append(f"| {name} | " + " | ".join(str(col[name]) for col in columns) + " |")
    lines.extend(
        [
            "",
            "Se cuenta una diferencia incorrecta si se muestra un valor distinto del esperado",
            "o se da una cifra cuando correspondía pedir aclaración. Omitir una diferencia",
            "necesaria invalida la decisión. Los fallos siguen en el denominador.",
            "",
            "## Cambios sobre los mismos mensajes",
            "",
            (
                "A → B cambia el extractor. B → C añade validaciones en Python con la misma "
                "instrucción. A → C combina ambos cambios. Se mantiene Qwen2.5 0.5B."
                if study != "holdout"
                else "A → B cambia el extractor. B → C cambia el tamaño de Qwen2.5. "
                "A → C cambia ambos."
            ),
            "Los cambios se expresan en puntos porcentuales (pp), segunda opción menos primera.",
            "",
            "| Cambio | Diferencias incorrectas | Aciertos completos | Extracción | Decisión | "
            "Esquema inicial | Fallos técnicos |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    transitions: list[str] = []
    for left, right in PAIRS:
        improved, regressed, wrong = changes(groups[left], groups[right])
        a, b = stats[left], stats[right]
        pair = f"{left} → {right}"
        lines.append(
            f"| {pair} | {_pp(wrong_deltas(groups[left]), wrong_deltas(groups[right]), a.n)} "
            f"| {_pp(a.correct, b.correct, a.n)} | {_pp(a.extraction, b.extraction, a.n)} "
            f"| {_pp(a.decision, b.decision, a.n)} | {_pp(a.schema, b.schema, a.n)} "
            f"| {_pp(a.failures, b.failures, a.n)} |"
        )
        transitions.append(f"| {pair} | {_ids(improved)} | {_ids(regressed)} | {_ids(wrong)} |")
    lines.extend(
        [
            "",
            "Los cambios por ID exigen tanto la extracción como la decisión correctas.",
            "",
            "| Cambio | Pasaron a acertar | Dejaron de acertar | Fallaron en ambas |",
            "|---|---|---|---|",
            *transitions,
            "",
            f"## Errores de la opción {chosen}",
            "",
            "Las diferencias están en milímetros. El guion indica que no hay cifra.",
            "",
            "| ID | Motivo esperado | Diferencia esperada | Motivo observado | "
            "Diferencia observada | Error |",
            "|---|---|---:|---|---:|---|",
        ]
    )
    for row in groups[chosen]:
        if not row.correct:
            expected, actual = row.case.decision, row.actual.decision
            lines.append(
                f"| {row.case.id} | {expected.reason} | {expected.delta_mm or '—'} | "
                f"{actual.reason} | {actual.delta_mm or '—'} | {row.error or '—'} |"
            )
    if stats[chosen].correct == stats[chosen].n:
        lines.append("| Ninguno | — | — | — | — | — |")
    lines.extend(
        [
            "",
            "## Cómo leer los resultados",
            "",
            "Una salida puede cumplir el esquema y fallar al cotejar la fuente. Los intentos de",
            "corrección forman parte de las llamadas adicionales. Se suman los contadores",
            "disponibles de cada intento. Si faltan todos, se indica s/d. Ollama se ejecuta",
            "localmente. No se midieron el consumo eléctrico ni el costo del equipo.",
            "",
            f"Se midieron {stats[chosen].n} mensajes por opción con reloj monotónico, incluidos",
            "los reintentos, las pausas y el cálculo. Se excluyó la precarga del modelo.",
            (
                "Los percentiles usan la posición ceil(p × n) desde 1. Las tres opciones "
                "se ejecutaron en serie, en un bloque, rotando el orden por ID "
                "(ABC, BCA, CAB). Las latencias son descriptivas."
                if study != "holdout"
                else "Los percentiles usan la posición ceil(p × n) desde 1. "
                "A y B alternaron el orden"
                "\npor ID. C se ejecutó en un bloque aparte. Las latencias son descriptivas."
            ),
            "",
            "La muestra es sintética e independiente del desarrollo. No permite concluir",
            "significancia estadística ni estimar el rendimiento en obras reales. Las pruebas",
            "de instrucciones en conflicto se conocen de antemano y se informan por separado.",
        ]
    )
    return "\n".join(lines) + "\n"
