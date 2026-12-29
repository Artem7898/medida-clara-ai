"""Resolve linked spans after local role inference, keeping the input untouched."""

import re

from app.context import BOUNDARY, QUALIFIED, Label, contextual_roles
from app.layout import DIVISION, PIECE, WIDTH, incidental, normalized
from app.partition import Partition
from app.phrases import main_phrase
from app.source import Span
from app.splits import list_context

AXIS = re.compile(
    r"\b(?:alto|altura|fondo|profundidad|largo|espesor|caida|longitudinal|pendiente|grosor|separacion)\b"
)
SUPPORT = re.compile(
    r"\b(?:postes?|columnas?|pilar(?:es)?|ejes?|soportes?|apoyos?|parantes?|distancia al borde)\b"
)
ORIGIN = re.compile(
    r"^\s*(?:del?|desde|respecto a|al)\s+(?:(?:ese|esa|el|la|mismo|misma|un)\s+)*"
    r"(?:borde|extremo|esquina|pared|muro|origen|lateral|costado|inicio)\b"
)
UNCERTAIN = re.compile(
    r"\b(?:sin (?:aclarar|saber|identificar|indicar|etiqueta|referencia)|"
    r"no (?:se|sabemos|aclara|indica|dice) (?:a que|que|si|para que)|"
    r"ignoro (?:si|que)|no estoy segur[oa])\b"
)
PART_NAME = re.compile(
    rf"\b(?:{PIECE}|primer[oa]?|segund[oa]|tercer[oa]?|cuart[oa]|ultim[oa]|"
    r"restante|otr[ao]|central|medio|izquierda|derecha|centro|fij[oa]|corrediz[oa]|movil)\b"
)
WIDTH_NAME = re.compile(
    rf"\b(?:{WIDTH}|total|de (?:lado a lado|punta a punta|extremo a extremo))\b"
)
WIDTH_SUFFIX = re.compile(rf"^\s*(?:de |en )?(?:{WIDTH}|total)\b")
MODIFIER = re.compile(
    rf"\b({PIECE})\s+(?:a lo ancho|(?:en|del) (?:el )?{WIDTH}|del ancho total|"
    rf"que \w+ (?:todo )?(?:el|ese|este) {WIDTH}|en total)\b"
)
DIVIDED = re.compile(rf"\b{DIVISION}\b")
SIDE = re.compile(r"\b(?:aleros?|voladizos?|salientes?|vuelos?)\b")
INCLUDED = re.compile(r"\b(?:inclu[yi]\w+|contando)\b")
EXCLUDED = re.compile(r"\b(?:no|sin|excluid[ao]|fuera|aparte|quizas|duda)\b")
LINK = re.compile(r"^\s*(?:[,/+]?\s*(?:y|mas|e|con)?\s*(?:a|de)?\s*)$")
STRIP_SUFFIX = re.compile(
    rf"^\s*(?:de |en )?(?:{WIDTH}(?: total)?|altura|alto|fondo|largo|total)\b"
)


def included_side(plain: str, partition: Partition) -> bool:
    """Only an explicitly included overhang in a stated split can be a part."""
    if not partition.complete or not DIVIDED.search(plain):
        return False
    # A question and a negation must not authorize summing an overhang.
    clauses = re.split(r"(?<!\d)[.!;]|\.(?!\d)|\n", plain)
    statements = [clause for clause in clauses if SIDE.search(clause)]
    return any(INCLUDED.search(c) for c in statements) and not any(
        EXCLUDED.search(c) or "?" in c or "¿" in c for c in statements
    )


def _role(
    left: str, right: str, previous: Label | None, fallback: Label, listed: bool, included: bool
) -> Label:
    if UNCERTAIN.search(right) or UNCERTAIN.search(left):
        return "unknown"
    if previous:
        left = STRIP_SUFFIX.sub("", left)
    left = MODIFIER.sub(r"\1", QUALIFIED.sub(r"\1", main_phrase(left)))
    # The width is the object of "divide", not a new total.
    if listed:
        left = re.sub(rf"\b({DIVISION})\s+(?:todo )?(?:el |la )?{WIDTH}\b", r"\1", left)
    left = re.sub(rf"\b({AXIS.pattern}) total\b", r"\1", left)
    left = re.sub(rf"\b({SUPPORT.pattern}) de la (?:derecha|izquierda)\b", r"\1", left)
    left = re.sub(rf"\b({PIECE}) (?:tienen|tiene) (?:un )?ancho\b", r"\1", left)
    suffix = re.match(r"^\s*(?:de |en )?(\w+)", right)
    if suffix and SIDE.fullmatch(suffix[1]):
        return "section" if included else "unknown"
    if suffix and AXIS.fullmatch(suffix[1]):
        return "other"
    if (
        listed
        and re.match(r"^\s*de ancho\b(?! total)", right)
        and (PART_NAME.search(left) or (previous == "section" and LINK.fullmatch(left)))
    ):
        return "section"
    if WIDTH_SUFFIX.match(right) or re.match(
        r"^\s*de (?:lado a lado|punta a punta|extremo a extremo)\b", right
    ):
        return "total"
    if ORIGIN.match(right) and re.search(r"\b(?:a|desde|hasta|queda|va|esta)\s*$", left):
        return "reference"
    if previous in {"section", "reference", "other"} and LINK.fullmatch(left) and left.strip():
        return previous

    # Prefer the last named dimension, ignoring qualifiers such as "tramos del ancho".
    anchors: list[tuple[int, Label]] = []
    patterns: tuple[tuple[re.Pattern[str], Label], ...] = (
        (AXIS, "other"),
        (SUPPORT, "reference"),
        (WIDTH_NAME, "total"),
        (SIDE, "section" if included else "unknown"),
    )
    for pattern, role in patterns:
        anchors.extend((m.start(), role) for m in pattern.finditer(left))
    if listed:
        anchors.extend((m.start(), "section") for m in PART_NAME.finditer(left))
        anchors.extend((m.start(), "section") for m in DIVIDED.finditer(left))
    if anchors:
        _, closest = max(anchors)
        if closest == "reference" and re.search(r"\b(?:altura|alto)\b", left):
            return "other"
        if (
            closest == "total"
            and listed
            and re.search(r"\ba lo ancho\b.*\b(?:asi|van|son|borde a borde)\b", left)
        ):
            return "section"
        return closest
    if listed and previous == "section" and re.search(r"[,;+]|\by\b", left):
        if fallback in {"unknown", "reference"}:
            return fallback
        return "section"
    return fallback


def grouped_roles(
    text: str,
    candidates: list[Span],
    labels: list[Label],
    partition: Partition,
    *,
    linked: bool = False,
) -> list[Label]:
    plain = normalized(text)
    local = contextual_roles(text, candidates, labels, partition, phrases=True)
    included = included_side(plain, partition)
    previous: Label | None = None
    last = 0
    for i, span in enumerate(candidates):
        end = span.start + len(span.quote)
        stop = candidates[i + 1].start if i + 1 < len(candidates) else len(plain)
        if span.start == partition.count_start or (
            span.unit is None and incidental(text, span.start, span.value)
        ):
            local[i] = "skip"
            continue
        before = plain[last : span.start]
        left = BOUNDARY.split(before)[-1]
        right = BOUNDARY.split(plain[end:stop])[0]
        if BOUNDARY.search(before):
            previous = None
        if linked and partition.evidence:
            left = list_context(left, previous == "section")
        assigned = _role(left, right, previous, local[i], bool(partition.evidence), included)
        local[i] = previous = assigned
        last = end
    # A doubt about a coordinated list applies to all its unqualified values.
    for i in range(len(candidates) - 1, 0, -1):
        previous_span = candidates[i - 1]
        end = previous_span.start + len(previous_span.quote)
        gap = plain[end : candidates[i].start]
        if local[i] == "unknown" and local[i - 1] == "section" and LINK.fullmatch(gap):
            local[i - 1] = "unknown"
    return local
