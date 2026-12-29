"""Ground numeric spans and claims about the partition in the original message."""

import re
from dataclasses import dataclass

from app.domain import Facts, Role, Unit
from app.layout import Version, incidental, partition_for
from app.partition import ALL, COUNT, PARTIAL, WORDS
from app.phrases import is_quantity
from app.splits import declared_design

VALUE = re.compile(
    r"(?<![\w+−-])(?<!\d[.,])(?P<value>[0-9]+(?:[.,][0-9]+)?)"
    r"(?:\s*(?P<unit>mm|cm|m)\b)?(?![\w]|[.,]\d)",
    re.I,
)
LOCATION = re.compile(
    r"\b(?:columnas?|postes?|apoyos?|pilares?)\s+(?:(?:está[n]?|queda[n]?|va[n]?)\s+)?a\s*$", re.I
)
OVERHANG = re.compile(r"\balero\s+(?:de\s+|mide\s+)?$", re.I)


class SourceError(ValueError):
    """An extracted claim has no distinct, matching span."""


@dataclass(frozen=True)
class Span:
    start: int
    quote: str
    value: str
    unit: Unit | None


def explicit_context(text: str, span: Span) -> tuple[Role, str] | None:
    """A position explicitly measured from an edge cannot be a section."""
    before = text[: span.start]
    end = span.start + len(span.quote)
    position = LOCATION.search(before)
    edge = re.match(
        r"\s+(?:del?|desde el|desde la)\s+(?:la\s+)?(?:borde|pared|muro|extremo)\b",
        text[end:],
        re.I,
    )
    if position and edge:
        return "reference", text[position.start() : end + edge.end()]
    overhang = OVERHANG.search(before)
    if overhang and not partition_quote(text):
        return "unknown", text[overhang.start() : end]
    return None


def can_skip(text: str, span: Span) -> bool:
    if span.unit is not None or not span.value.isdigit():
        return False
    before = text[: span.start].rstrip()
    return not re.search(r"(?:ancho|total|mide[n]?|tramo|de|y|más|[:+,])$", before, re.I)


def spans(text: str) -> list[Span]:
    counts = {match.start() for match in COUNT.finditer(text)}
    result: list[Span] = []
    for match in VALUE.finditer(text):
        if match.start() in counts:
            continue
        unit = (match["unit"] or "").lower()
        assert unit in ("m", "cm", "mm", "")
        result.append(Span(match.start(), match[0], match["value"], unit or None))
    return result


def declared(text: str) -> int | None:
    match = COUNT.search(text)
    if not match:
        return None
    token = match[1].lower()
    return int(token) if token.isdigit() else WORDS.index(token) + 1


def partition_quote(text: str) -> str | None:
    match = PARTIAL.search(text) or COUNT.search(text) or ALL.search(text)
    return match[0] if match else None


def verify_source(text: str, facts: Facts, *, version: Version = "v1") -> None:
    available = spans(text)
    partition = partition_for(text, version)
    if partition:
        if version == "v7":
            sections = sum(m.role == "section" for m in facts.measurements)
            partition = declared_design(text, partition, sections)
        if (facts.partition_evidence, facts.complete_partition, facts.declared_section_count) != (
            partition.evidence,
            partition.complete,
            partition.count,
        ):
            raise SourceError("La lista no corresponde al texto.")
        available = [s for s in available if s.start != partition.count_start]
    # Bind more specific quotes first so a short identical quote can use the other span.
    for item in sorted(facts.measurements, key=lambda m: -len(m.evidence)):
        matches = list(re.finditer(re.escape(item.evidence), text))
        for span in available:
            if span.value != item.raw_value or span.unit != item.unit:
                continue
            if any(
                m.start() <= span.start and span.start + len(span.quote) <= m.end()
                for m in matches
            ):
                available.remove(span)
                break
        else:
            raise SourceError("Copia cada número con su unidad literal una sola vez por mención.")
    if version in {"v5", "v6", "v7"}:
        quantity = incidental if version != "v5" else is_quantity
        available = [
            s for s in available if s.unit is not None or not quantity(text, s.start, s.value)
        ]
    if any(not can_skip(text, s) for s in available):
        raise SourceError("Incluye cada medida aunque le falte la unidad.")
    if partition:
        return  # The extended proof and count were checked together above.
    proof = facts.partition_evidence
    if proof is not None and proof not in text:
        raise SourceError("Copia la frase exacta sobre los tramos.")
    if facts.declared_section_count != declared(text):
        raise SourceError("Usa únicamente la cantidad declarada de tramos.")
    if facts.complete_partition is not None:
        if not proof or not partition_quote(proof):
            raise SourceError("Cita la frase que indica si están todos los tramos.")
        if facts.complete_partition and PARTIAL.search(text):
            raise SourceError("No confirmes una lista parcial.")
