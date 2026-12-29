"""Case-level scoring. Every original request stays in the denominator."""

from collections import Counter
from dataclasses import dataclass
from decimal import Decimal
from math import ceil

from app.domain import Facts, Role, StrictModel
from app.service import Analysis, Version
from eval.data import Case


class Row(StrictModel):
    case: Case
    version: Version
    actual: Analysis
    elapsed_ms: float
    extraction: bool
    decision: bool
    correct: bool
    error: str | None
    calls: int


def _measurements(facts: Facts) -> Counter[tuple[Role, bool, Decimal]]:
    counts: Counter[tuple[Role, bool, Decimal]] = Counter()
    for item in facts.measurements:
        mm = item.mm
        value = mm if mm is not None else Decimal(item.raw_value.replace(",", "."))
        counts[item.role, mm is not None, value] += 1
    return counts


def _delta(value: str | None) -> Decimal | None:
    return None if value is None else Decimal(value)


def score(case: Case, version: Version, actual: Analysis, elapsed_ms: float) -> Row:
    expected, facts = case.expected, actual.facts
    target, result = case.decision, actual.decision
    errors: list[str] = []
    if facts is None or result.status == "unavailable":
        cause = actual.attempts[-1].outcome if actual.attempts else "sin respuesta"
        errors.append(f"Servicio no disponible ({cause})")
        extraction = decision = False
    else:
        if _measurements(facts) != _measurements(expected):
            errors.append("Medidas, unidades, repeticiones o roles")
        if facts.complete_partition != expected.complete_partition:
            errors.append("Partición")
        if facts.declared_section_count != expected.declared_section_count:
            errors.append("Cantidad de tramos")
        extraction = not errors
        decision = (
            result.status == target.status
            and result.reason == target.reason
            and _delta(result.delta_mm) == _delta(target.delta_mm)
        )
        if not decision:
            errors.append("Estado, motivo o diferencia")
    return Row(
        case=case,
        version=version,
        actual=actual,
        elapsed_ms=elapsed_ms,
        extraction=extraction,
        decision=decision,
        correct=extraction and decision,
        error=", ".join(errors) or None,
        calls=len(actual.attempts),
    )


def percentile(times: list[float], p: float) -> float:
    if not times or not 0 < p <= 1:
        raise ValueError("Se requieren tiempos y una fracción entre 0 (excluido) y 1.")
    return sorted(times)[ceil(len(times) * p) - 1]


@dataclass(frozen=True)
class Stats:
    n: int
    extraction: int
    decision: int
    correct: int
    schema: int
    repairs: int
    failures: int
    source_errors: int
    calls: int
    input_tokens: int | None
    output_tokens: int | None
    missing_input: int
    missing_output: int
    p50: float
    p95: float


def totals(rows: list[Row]) -> Stats:
    times = [row.elapsed_ms for row in rows]
    attempts = [a for row in rows for a in row.actual.attempts]
    first = [row.actual.attempts[0] for row in rows if row.actual.attempts]
    inputs = [a.input_tokens for a in attempts if a.input_tokens is not None]
    outputs = [a.output_tokens for a in attempts if a.output_tokens is not None]
    return Stats(
        n=len(rows),
        extraction=sum(r.extraction for r in rows),
        decision=sum(r.decision for r in rows),
        correct=sum(r.correct for r in rows),
        schema=sum(a.outcome in {"ok", "source"} for a in first),
        repairs=sum(a.repair for a in attempts),
        failures=sum(r.actual.decision.status == "unavailable" for r in rows),
        source_errors=sum(a.outcome == "source" for a in attempts),
        calls=len(attempts),
        input_tokens=sum(inputs) if inputs else None,
        output_tokens=sum(outputs) if outputs else None,
        missing_input=len(attempts) - len(inputs),
        missing_output=len(attempts) - len(outputs),
        p50=percentile(times, 0.5),
        p95=percentile(times, 0.95),
    )


def changes(before: list[Row], after: list[Row]) -> tuple[list[str], list[str], list[str]]:
    old = {r.case.id: r.correct for r in before}
    new = {r.case.id: r.correct for r in after}
    if len(old) != len(before) or len(new) != len(after) or old.keys() != new.keys():
        raise ValueError("La comparación requiere los mismos identificadores sin duplicados.")
    return (
        sorted(k for k in old if not old[k] and new[k]),
        sorted(k for k in old if old[k] and not new[k]),
        sorted(k for k in old if not old[k] and not new[k]),
    )
