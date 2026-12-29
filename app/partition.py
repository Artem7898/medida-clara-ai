"""Evidence for a declared partition, independent of the numeric sum."""

import re
from dataclasses import dataclass

WORDS: tuple[str, ...] = tuple(
    "uno dos tres cuatro cinco seis siete ocho nueve diez once doce".split()
)
PARTS = r"(?:tramos?|secciones|partes?|segmentos?|paños?|piezas?)\b"
COUNT = re.compile(rf"\b({'|'.join(WORDS)}|[1-9]\d?)\s+(?:únic[oa]s?\s+)?{PARTS}", re.I)
ALL = re.compile(
    rf"\b(?:tod[oa]s?\s+(?:l[oa]s?\s+)?{PARTS}|"
    r"(?:todo el )?(?:ancho|total) (?:se divide|se reparte|se compone|se distribuye) en|"
    r"se (?:divide|reparte|distribuye) todo el ancho|"
    r"(?:tramos|partes|secciones) (?:complet[ao]s|en total))\b",
    re.I,
)
PARTIAL = re.compile(
    r"\b(?:falta(?:n)? (?:medir|tramos?|secciones|el resto|otro)|resto por medir|"
    r"solo medí|parcial(?:es)?)\b",
    re.I,
)


# A count can describe the whole partition even when a length is missing.
# This is distinct from a customer explicitly describing a partial survey.
ELEMENT = r"(?:tramos?|sección|secciones|partes?|segmentos?|paños?|piezas?|módulos?|panel(?:es)?)"
LIST_COUNT = re.compile(
    rf"\b({'|'.join(WORDS)}|amb[oa]s|[1-9]\d?)\s+(?:únic[oa]s?\s+)?{ELEMENT}\b", re.I
)
INCOMPLETE = re.compile(
    rf"\b(?:{PARTIAL.pattern}|sin medir|faltan? (?:por medir|(?:un[ao]?|dos) {ELEMENT})|"
    r"pendiente de medir|solo medimos|no (?:están|son) tod[oa]s|"
    r"(?:lista|medición) incompleta)\b",
    re.I,
)
COMPLETE = re.compile(
    rf"\b(?:{ALL.pattern}|no (?:hay|quedan) más {ELEMENT}|"
    rf"tod[oa]s\s+(?:l[oa]s\s+)?{ELEMENT}|"
    r"(?:cubren?|abarcan?|completan?|suman?) todo el ancho|"
    r"(?:todo el )?ancho (?:se )?(?:divide|reparte|distribuye|desglosa|compone) (?:así|en)|"
    r"(?:reparte|divide|distribuye) (?:todo )?el ancho)\b",
    re.I,
)


@dataclass(frozen=True)
class Partition:
    evidence: str | None
    complete: bool | None
    count: int | None
    count_start: int | None


# Additional statements of coverage and missing information. A total alone
# cannot certify a partition, nor can a matching sum.
COVERAGE = re.compile(
    rf"\b(?:para (?:cubrir|completar|abarcar) todo el ancho\b[^.!?;]{{0,32}}\b{ELEMENT}|"
    rf"{ELEMENT}\s+que (?:forman|completan|cubren|abarcan|componen) (?:todo )?el ancho|"
    r"(?:la totalidad|el total) (?:se )?(?:divide|reparte|compone) en|"
    r"(?:de lado a lado|de punta a punta) (?:son|van) todos los tramos)\b",
    re.I,
)
MISSING = re.compile(
    r"\b(?:me falta (?:el|la|un|una)|faltan? (?:datos|medidas)|"
    r"(?:faltan?|quedan?) (?:por )?(?:anotar|confirmar|medir)|"
    r"(?:extravié|perdí|olvidé|no tengo|no sé|desconozco|no recuerdo) "
    r"(?:el dato|la medida|cuánto mide|el largo|la longitud|el tamaño)|"
    r"solo (?:pude|pudimos) medir|sin completar)\b",
    re.I,
)


def stated_partition(text: str, *, phrases: bool = False) -> Partition:
    quantity = LIST_COUNT.search(text)
    count = None
    if quantity:
        token = quantity[1].lower()
        if token.isdigit():
            count = int(token)
        elif token in {"ambos", "ambas"}:
            count = 2
        else:
            count = WORDS.index(token) + 1
    partial = INCOMPLETE.search(text)
    if phrases and re.search(rf"\b{ELEMENT}\b", text, re.I):
        partial = partial or MISSING.search(text)
    proof = partial or quantity or COMPLETE.search(text)
    if phrases and not proof:
        proof = COVERAGE.search(text)
    return Partition(
        evidence=proof[0] if proof else None,
        complete=not partial if proof else None,
        count=count,
        count_start=quantity.start() if quantity else None,
    )
