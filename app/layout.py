"""Group-level evidence for v6. No arithmetic or access to evaluation data."""

import re
from typing import Literal

from app.partition import ELEMENT, WORDS, Partition, stated_partition
from app.phrases import is_quantity

type Version = Literal["v1", "v2", "v3", "v4", "v5", "v6", "v7"]

# Every substitution preserves the character positions used for evidence.
ACCENTS = str.maketrans("áéíóúü", "aeiouu")


def normalized(text: str) -> str:
    return text.lower().translate(ACCENTS)


PIECE = normalized(ELEMENT)
NUMBER = rf"(?:{'|'.join(WORDS)}|[1-9]\d?)"
COUNT = re.compile(
    rf"\b(?:unic[oa]s?\s+({NUMBER})\b|({NUMBER})\s+(?:unic[oa]s?\s+)?{PIECE}\b|"
    rf"(?:divid\w+|repart\w+|separ\w+)\s+en\s+({NUMBER})(?=[,.:;\s]*$|[:,;]))"
)
WIDTH = r"(?:ancho|anchura|frente)"
DIVISION = (
    r"(?:repart\w*|divid\w*|separa(?:n|d[oa])?|distribu\w*|desglos\w*|"
    r"partid[ao]|compuest[ao]|compone|consta|resulta de sumar)"
)
COVER = re.compile(
    rf"\b(?:{WIDTH} (?:se )?(?:compone de|consta de|resulta de sumar|esta formad[oa] por)|"
    rf"{DIVISION}(?:\s+(?:solo|asi|todo|toda|unicamente|el|la|{WIDTH})){{0,4}}\s+"
    rf"(?:entre|en|asi)|(?:todo el |toda la ){WIDTH}.{{0,32}}?{DIVISION}|"
    rf"(?:cubr\w+|abarc\w+|complet\w+|forman|suman|hacen|integran|componen)\s+"
    rf"(?:(?:todo|toda) (?:el|la) {WIDTH}|(?:el|la) {WIDTH} (?:complet[ao]|total))|"
    rf"(?:junt[ao]s|entre (?:los|las) {NUMBER})\s+\w+\s+(?:el|la) {WIDTH}|"
    r"(?:asi (?:de )?(?:borde a borde|pared a pared|extremo a extremo|punta a punta)|"
    r"(?:de )?(?:borde a borde|pared a pared|extremo a extremo|punta a punta) "
    r"(?:van|son|se divide|se reparte|lo repart\w+|asi))|"
    rf"{PIECE}\s+(?:que\s+)?(?:completan|cubren|forman|componen) (?:el|la) {WIDTH}|"
    rf"(?:todos|todas)\s+(?:(?:mis|sus|estos|estas|esos|esas|los|las) )?{PIECE})\b"
)
PARTIAL = re.compile(
    rf"\b(?:no (?:cubren|completan|forman|suman|abarcan|representan) (?:todo )?(?:el|la) {WIDTH}|"
    rf"no (?:son|estan) (?:los |las )?(?:unic[oa]s|tod[ao]s)|"
    rf"(?:queda|falta) (?:un[oa]?|otr[oa]) (?:{PIECE}|por medir)|"
    rf"(?:resto|ultim[oa]|otr[oa]) (?:sigue |esta )?pendiente|"
    rf"(?:solo|apenas) (?:los |las )?{NUMBER} primer[ao]s|no (?:lo |la )?he medido|"
    rf"aun (?:no|falta)|(?:falta|faltan|queda|quedan|pendiente)(?:\s+por)?"
    rf"\s+(?:medir|tomar|anotar|confirmar|el ultimo|la ultima|uno|una|otro|otra)|"
    rf"(?:no|sin) (?:tengo|tienen|tiene|conozco|medir|medi|medimos|anote) "
    rf"(?:tod[ao]s|el resto|el ultimo|la ultima|el otro|la otra)|"
    rf"(?:solo|apenas) (?:tengo|conozco|anote|se|pude medir) (?:un[ao]?|el primer\w*|la primera)|"
    rf"(?:faltan?|pendientes?) (?:los |las )?(?:{NUMBER} )?{PIECE}|incomplet[ao]s?)\b"
)
UNCERTAIN_LIST = re.compile(
    r"\b(?:no (?:se|sabemos|estoy segur[oa]) si (?:son|estan|incluyen|cubren)|"
    r"no (?:son|estan) tod[oa]s|(?:puede|podria) (?:haber|faltar)|tal vez falt\w*)\b"
)
DOCUMENT = re.compile(
    r"\b(?:hoja|pagina|plano|lamina|detalle|croquis|dibujo|referencia|nota|mensaje|"
    r"version|presupuesto|cotizacion|foto|nivel|bloque|bodega|galpon|departamento|"
    r"obra|cliente|ruta|zona|nave|casa|lote|unidad|local|calle|pedido|folio|orden)"
    r"\s*(?:n[.°ºo]*|#|numero)?\s*$"
)
CALENDAR = re.compile(
    r"\b(?:lunes|martes|miercoles|jueves|viernes|sabado|domingo|dia|fecha|a las|hasta las)\s*$"
)


def incidental(text: str, start: int, digits: str) -> bool:
    """Check only bare integers. A missing measurement unit stays missing."""
    if not digits.isdigit():
        return False
    left = normalized(text[:start])
    right = normalized(text[start + len(digits) :])
    if re.match(r"\s*(?:de )?(?:ancho|alto|fondo|largo)\b", right):
        return False
    date = re.search(r"\bel\s*$", left) and re.match(
        r"\s+(?:despues|antes|a las|por la|de (?:enero|febrero|marzo|abril|mayo|junio|"
        r"julio|agosto|septiembre|octubre|noviembre|diciembre))\b",
        right,
    )
    return bool(
        date
        or CALENDAR.search(left)
        or DOCUMENT.search(left)
        or is_quantity(text, start, digits)
        or re.search(r"\ba las\s+\d{1,2}:$", left)
        or re.match(r"\s*(?:am|pm|hs|hrs|pesos|soles|dolares|guaranies)\b", right)
    )


def layout(text: str) -> Partition:
    """A missing or doubtful part takes precedence over an exhaustive reading."""
    original = stated_partition(text, phrases=True)
    plain = normalized(text)
    count = original.count
    start = original.count_start
    proof = original.evidence
    if count is None and (quantity := COUNT.search(plain)):
        token = next(group for group in quantity.groups() if group)
        count = int(token) if token.isdigit() else WORDS.index(token) + 1
        start = quantity.start(quantity.lastindex or 1)
        proof = text[quantity.start() : quantity.end()]

    coverage = COVER.search(plain)
    if not proof and coverage:
        proof = text[coverage.start() : coverage.end()]
    if original.complete is False:
        return Partition(original.evidence, False, count, start)
    if proof or re.search(rf"\b{PIECE}\b", plain):
        if missing := PARTIAL.search(plain):
            return Partition(text[missing.start() : missing.end()], False, count, start)
        if UNCERTAIN_LIST.search(plain):
            return Partition(None, None, count, start)
    return Partition(proof, True if proof else None, count, start)


def partition_for(text: str, version: Version) -> Partition | None:
    if version in {"v6", "v7"}:
        return layout(text)
    if version in {"v4", "v5"}:
        return stated_partition(text, phrases=version == "v5")
    return None
