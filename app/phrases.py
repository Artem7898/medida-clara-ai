"""Distinguish the head of a measurement phrase from its modifiers."""

import re

from app.partition import ELEMENT

# "dos partes del ancho" names parts. A new clause "el ancho mide ..."
# must remain available as a separate cue for the next measurement.
MODIFIER = re.compile(
    rf"\b({ELEMENT})\s+"
    r"(?:del?|para (?:cubrir|completar)|que (?:junt[ao]s )?"
    r"(?:forman|completan|cubren|abarcan|suman|componen|constituyen|integran))\s+"
    r"(?:(?:todo|el|este|ese|dicho|nuestro|la|esta|esa)\s+)*"
    r"(?:ancho|frente|anchura)(?: (?:total|complet[oa]|de (?:punta a punta|lado a lado)))?\b"
)
COUNTS = re.compile(
    r"\s*(?:personas?|días?|semanas?|meses?|años?|horas?|vecinos?|clientes?|"
    r"cotizaciones?|techos?|presupuestos?|pesos?|fotos?|trabajadores?|toldos?|"
    r"postes?|columnas?|pilar(?:es)?|apoyos?|soportes?|unidades?|vehículos?|"
    r"carros?|autos?|coches?|camionetas?|motos?|bicicletas?|plazas?|espacios?|"
    r"puertas?|ventanas?|pisos?|técnicos?|obreros?|familias?)\b",
    re.I,
)
IDENTIFIER = re.compile(
    r"\b(?:casa|lote|local|departamento|piso|pedido|folio|calle|manzana|ticket|"
    r"presupuesto|modelo|orden|proyecto|cliente)\s*(?:n[.°ºo]*|#|número)?\s*$",
    re.I,
)
TIME = re.compile(r"\b(?:a|de|hasta|desde|entre)\s+las\s*$", re.I)
EDGE = re.compile(
    r"^\s*(?:del?|desde|respecto a|al)\s+(?:(?:ese|esa|el|la|mismo|misma)\s+)*"
    r"(?:borde|extremo|esquina|pared|muro|origen)\b"
)


def is_quantity(text: str, start: int, digits: str) -> bool:
    """Only for bare integers. Never discard a value with an explicit unit."""
    if not digits.isdigit():
        return False
    left, right = text[:start], text[start + len(digits) :]
    return bool(COUNTS.match(right) or IDENTIFIER.search(left) or TIME.search(left))


def main_phrase(left: str) -> str:
    left = MODIFIER.sub(r"\1", left)
    # A location after a value can describe that part of a list.
    return re.sub(r"^\s*(?:al|en el) centro\s+(?:y|e)\s+", " y ", left)
