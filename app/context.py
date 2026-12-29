"""Local Spanish cues for v3. Width never depends on which number came first."""

import re
from typing import Literal

from app.domain import Role
from app.source import PARTIAL, PARTS, Span, partition_quote

type Label = Role | Literal["skip"]

# Look only between adjacent numbers. A sentence boundary also ends a list.
BOUNDARY = re.compile(r"[.!?;\n]+")
PART = re.compile(rf"\b{PARTS}|\b(?:primero|primera|segundo|segunda|tercero|tercera)\b")
AXIS = re.compile(r"\b(?:altura|alto|profundidad|fondo|largo|longitudinal|espesor|caída)\b")
SUPPORT = re.compile(r"\b(?:postes?|pilares?|columnas?|apoyos?|parantes?|soportes?)\b")
WIDTH = re.compile(r"\b(?:ancho|anchura|frente|total|de punta a punta|de extremo a extremo)\b")
SPLIT = re.compile(r"\b(?:reparte|divide|distribuye|compone|desglosa)\b")
SIDE = re.compile(r"\b(?:alero|voladizo|saliente|vuelo)\b")
UNRELATED = re.compile(
    r"\s*(?:personas?|días?|semanas?|meses?|años?|horas?|vecinos?|clientes?|"
    r"cotizaciones?|techos?|presupuestos?|pesos?|fotos?|trabajadores?|toldos?|"
    r"postes?|columnas?|pilares?|apoyos?|soportes?|unidades?)\b"
)
UNCERTAIN = re.compile(r"\b(?:sin identificar|sin etiqueta|no sé (?:a qué|qué|si)|duda)\b")
JOIN = re.compile(r"\s*[,/+]?\s*(?:y|más|e|con)?\s*")


def _cue(left: str, right: str, span: Span, previous: Role | None) -> Label | None:
    """Trust a local measurement noun over an inference based only on order."""
    if span.unit is None and span.value.isdigit() and UNRELATED.match(right):
        return "skip"

    # A suffix modifies this measurement, not the next one.
    suffix = re.match(r"\s*(?:(?:de|en)\s+(?:la |el )?)?(\w+)", right)
    if suffix:
        noun = suffix[1]
        if AXIS.fullmatch(noun):
            return "other"
        if WIDTH.fullmatch(noun):
            return "total"
        if SIDE.fullmatch(noun):
            return "unknown"

    if UNCERTAIN.search(right) or UNCERTAIN.search(left):
        return "unknown"
    if previous and JOIN.fullmatch(left) and previous in {"section", "reference", "other"}:
        return previous

    # Use the closest explicit cue in the current clause, e.g. "altura ... ancho total".
    cues: list[tuple[int, Role]] = []
    for pattern, role in CONTEXT:
        for match in pattern.finditer(left):
            cues.append((match.start(), role))
    if not cues:
        return None

    start, closest = max(cues)
    if closest == "total" and SPLIT.search(left):
        return "section"
    if closest == "reference" and re.search(r"\b(?:alto|altura)\b", left):
        return "other"
    # In "3 m de ancho y 2 m", 'de ancho' belongs to the previous number.
    if previous and re.fullmatch(r"\s*de\s+", left[:start]):
        return None
    return closest


CONTEXT: tuple[tuple[re.Pattern[str], Role], ...] = (
    (AXIS, "other"),
    (SUPPORT, "reference"),
    (PART, "section"),
    (WIDTH, "total"),
    (SIDE, "unknown"),
)


def contextual_roles(text: str, candidates: list[Span], labels: list[Label]) -> list[Label]:
    """Resolve local evidence without using sums, expected counts or example IDs."""
    resolved: list[Label] = []
    previous: Role | None = None
    last = 0
    for i, (span, label) in enumerate(zip(candidates, labels, strict=True)):
        end = span.start + len(span.quote)
        next_start = candidates[i + 1].start if i + 1 < len(candidates) else len(text)
        between = text[last : span.start].lower()
        left = BOUNDARY.split(between)[-1]
        right = BOUNDARY.split(text[end:next_start].lower())[0]
        if BOUNDARY.search(between):
            previous = None
        hint = _cue(left, right, span, previous)
        chosen = label if hint is None else hint
        resolved.append(chosen)
        previous = None if chosen == "skip" else chosen
        last = end
    return resolved


def completeness(text: str, proposed: bool | None) -> bool | None:
    if PARTIAL.search(text):
        return False
    if not partition_quote(text):
        return None
    return proposed
