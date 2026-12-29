"""Pure measurement and decision rules. No I/O or model calls."""

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

type Role = Literal["total", "section", "reference", "other", "unknown"]
type Unit = Literal["m", "cm", "mm"]
type Status = Literal["consistent", "mismatch", "needs_clarification", "unavailable"]
type Reason = Literal[
    "no_measurements",
    "missing_unit",
    "conflicting_totals",
    "missing_total",
    "ambiguous_relation",
    "count_mismatch",
    "incomplete_partition",
    "balanced",
    "sections_short",
    "sections_over",
    "provider_error",
]
FACTORS = {"mm": 1, "cm": 10, "m": 1000}


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)


class Measurement(StrictModel):
    raw_value: str = Field(pattern=r"^[0-9]{1,10}([.,][0-9]{1,9})?$")
    unit: Unit | None
    evidence: str = Field(min_length=1, max_length=150)
    role: Role

    @property
    def mm(self) -> Decimal | None:
        if self.unit is None:
            return None
        return Decimal(self.raw_value.replace(",", ".")) * FACTORS[self.unit]


class Facts(StrictModel):
    measurements: list[Measurement] = Field(max_length=24)
    complete_partition: bool | None
    declared_section_count: int | None = Field(ge=1, le=99)
    partition_evidence: str | None = Field(min_length=1, max_length=180)


class Decision(StrictModel):
    status: Status
    reason: Reason
    total_mm: str | None = None
    sections_sum_mm: str | None = None
    delta_mm: str | None = None
    question: str | None = None


def number(value: Decimal) -> str:
    return format(value.normalize(), "f") if value else "0"


def meters(mm: Decimal) -> str:
    whole, _, fraction = number(mm / 1000).partition(".")
    return f"{whole},{fraction.ljust(2, '0')} m"


def clarify(reason: Reason, question: str) -> Decision:
    return Decision(status="needs_clarification", reason=reason, question=question)


def decide(facts: Facts) -> Decision:
    items = facts.measurements
    if not items:
        return clarify("no_measurements", "¿Cuánto miden el ancho total y cada tramo?")
    for item in items:
        if item.unit is None:
            return clarify("missing_unit", f"¿En qué unidad está la medida {item.raw_value}?")
    totals = {m.mm for m in items if m.role == "total" and m.mm is not None}
    if len(totals) > 1:
        return clarify("conflicting_totals", "¿Cuál de los anchos totales es el correcto?")
    if not totals:
        return clarify("missing_total", "¿Cuál es el ancho total del techo?")
    roles = {m.role for m in items}
    if "unknown" in roles or ("reference" in roles and not facts.complete_partition):
        for item in items:
            if item.role == "unknown" and "alero" in item.evidence.lower():
                return clarify(
                    "ambiguous_relation",
                    f"¿El ancho total incluye el alero de {item.raw_value} {item.unit}"
                    " y qué tramos forman ese ancho?",
                )
        return clarify(
            "ambiguous_relation", "¿Qué tramos forman el ancho total y cuánto mide cada uno?"
        )
    parts = [m.mm for m in items if m.role == "section" and m.mm is not None]
    count = facts.declared_section_count
    if count is not None and count != len(parts):
        return clarify("count_mismatch", f"¿Me pasas las medidas de los {count} tramos?")
    if not facts.complete_partition or len(parts) < 2:
        return clarify(
            "incomplete_partition", "¿Cuáles son todos los tramos del ancho y sus medidas?"
        )

    total = totals.pop()
    subtotal = sum(parts, Decimal(0))
    delta = total - subtotal
    reason: Reason = "balanced"
    question = None
    if delta:
        reason = "sections_short" if delta > 0 else "sections_over"
        question = (
            f"Los tramos suman {meters(subtotal)} y el total indicado es {meters(total)}. "
            "¿Qué medida debemos confirmar?"
        )
    return Decision(
        status="mismatch" if delta else "consistent",
        reason=reason,
        total_mm=number(total),
        sections_sum_mm=number(subtotal),
        delta_mm=number(delta),
        question=question,
    )
