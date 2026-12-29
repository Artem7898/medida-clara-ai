"""Ground numeric spans and claims about the partition in the original message."""

import re
from dataclasses import dataclass

from app.domain import Facts, Unit

VALUE = re.compile(
    r"(?<![\w+−-])(?<!\d[.,])(?P<value>[0-9]+(?:[.,][0-9]+)?)"
    r"(?:\s*(?P<unit>mm|cm|m)\b)?(?![\w]|[.,]\d)",
    re.I,
)
WORDS: tuple[str, ...] = tuple(
    "uno dos tres cuatro cinco seis siete ocho nueve diez once doce".split()
)
PARTS = r"(?:tramos?|secciones|partes?|segmentos?|paños?|piezas?)\b"
COUNT = re.compile(rf"\b({'|'.join(WORDS)}|[1-9]\d?)\s+(?:únic[oa]s?\s+)?{PARTS}", re.I)
ALL = re.compile(
    rf"\b(?:tod[oa]s?\s+(?:l[oa]s?\s+)?{PARTS}|todo el ancho|"
    r"(?:ancho|total) (?:se divide|se reparte|se compone|se distribuye) en|"
    r"(?:tramos|partes|secciones) (?:complet[ao]s|en total))\b",
    re.I,
)
PARTIAL = re.compile(
    r"\b(?:falta(?:n)? (?:medir|tramos?|secciones|el resto|otro)|resto por medir|"
    r"solo medí|parcial(?:es)?)\b",
    re.I,
)


class SourceError(ValueError):
    """An extracted claim has no distinct, matching span."""


@dataclass(frozen=True)
class Span:
    start: int
    quote: str
    value: str
    unit: Unit | None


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


def verify_source(text: str, facts: Facts) -> None:
    available = spans(text)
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
    if any(s.unit for s in available):
        raise SourceError("Incluye todas las medidas con unidad.")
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
