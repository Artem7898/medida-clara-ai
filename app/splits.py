"""v7 separates a declared layout from the lengths supplied for it."""

import re

from app.layout import DIVISION, NUMBER, PIECE, UNCERTAIN_LIST, WIDTH, normalized
from app.partition import Partition

# Missing a length for an identified member does not change the declared
# design. Never use this to authorize a sum when all slots already appear filled.
DESIGN = re.compile(
    rf"\b{WIDTH}(?: total| completo)?\s+(?:se |esta )?{DIVISION}\s+"
    rf"(?:en|de|entre)\s+(?P<count>{NUMBER})\s+{PIECE}\b"
)
PENDING = re.compile(
    r"\b(?:falta|queda|pendiente)(?: por)? (?:medir|tomar|confirmar|anotar) "
    r"(?:(?:la medida|el ancho) de )?(?:el |la |del )?"
    r"(?:primer[oa]?|segund[oa]|tercer[oa]?|cuart[oa]|ultim[oa]|del medio|central)\b"
)


def declared_design(text: str, observed: Partition, sections: int) -> Partition:
    count = observed.count
    if observed.complete is not False or count is None or sections >= count:
        return observed
    plain = normalized(text)
    design = DESIGN.search(plain)
    if (
        not design
        or design.start("count") != observed.count_start
        or not PENDING.search(plain)
        or UNCERTAIN_LIST.search(plain)
    ):
        return observed
    return Partition(text[design.start() : design.end()], True, count, observed.count_start)


# The target of a coverage verb describes the set, not the next number.
# Require an introduction to a list, not just a sentence about the total.
INTRO = re.compile(
    rf"\b({PIECE})\s+(?:que\s+)?(?:junt[oa]s\s+|en conjunto\s+)?"
    rf"(?:cubren|abarcan|completan|forman|suman|componen|integran|hacen)\s+"
    rf"(?:(?:todo|toda)\s+)?(?:el|la|ese|esa|este|esta)\s+{WIDTH}"
    rf"(?:\s+(?:total|complet[oa]))?\s*(?=:|(?:miden|son|van)\b)"
)
SIZE = r"(?:grande|chic[oa]|pequen[oa]|mayor|menor|anch[oa]|angost[oa]|cort[oa]|larg[oa])"
AFTER_VALUE = re.compile(rf"^\s*(?:el|la)\s+{SIZE}\s*(?=,|y\b|e\b|\+)")


def list_context(left: str, previous_section: bool) -> str:
    """Strip modifiers only in the local context, never in source quotes."""
    left = INTRO.sub(r"\1", left)
    if previous_section:
        left = AFTER_VALUE.sub("", left)
    return left
