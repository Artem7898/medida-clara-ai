"""Small counterexamples for grouped evidence, independent of any test corpus."""

import json

import pytest

from app.domain import Facts, decide
from app.extraction import extract
from app.layout import layout
from app.source import partition_quote, spans


def read(text: str) -> Facts:
    # An intentionally unreliable model tests whether explicit language wins.
    quote = partition_quote(text)
    raw = json.dumps(
        {
            "measurements": [{s.quote: "section"} for s in spans(text)],
            "complete_partition": {quote: True} if quote else None,
        }
    )
    return extract(text, raw, version="v6")


@pytest.mark.parametrize(
    "parts",
    [
        "Los dos tramos a lo ancho miden 2 m y 35 cm.",
        "El ancho se reparte entre una parte fija de 2 m y otra de 35 cm.",
        "Son 2 m y 35 cm. Con eso cubrimos todo el ancho.",
        "Son 2 m y 35 cm. Juntos forman el ancho completo.",
        "Los dos únicos paños miden 2 m y 35 cm.",
        "Van 2 m y 35 cm. Son los únicos dos que van de lado a lado.",
    ],
)
@pytest.mark.parametrize("first", [True, False])
def test_partition_before_or_after_total(parts: str, first: bool) -> None:
    width = "Ancho de la cubierta 2370 mm."
    text = f"{width} {parts}" if first else f"{parts} {width}"
    facts = read(text)
    assert facts.partition_evidence and facts.partition_evidence in text
    assert facts.complete_partition is True
    assert decide(facts).delta_mm == "20"


@pytest.mark.parametrize(
    "message",
    [
        "Ancho total 4 m. Medidas 2 m y 2 m.",
        "Ancho de borde a borde: 4 m. Medí 2 m y 2 m.",
        "Ancho 4 m. Dos tramos de 2 m y 2 m. Aún falta otro.",
        "Ancho 4 m. Dos tramos de 2 m y 2 m. No sé si son todos.",
        "Ancho 4 m. Dos tramos de 2 m y 2 m. Podría faltar otro tramo.",
    ],
)
def test_a_matching_sum_does_not_prove_completeness(message: str) -> None:
    assert decide(read(message)).delta_mm is None


def test_lateral_center_is_a_part_but_post_center_is_a_location() -> None:
    facts = read("Tres tramos:\nizquierda 1 m\ncentro 90 cm\nderecha 1 m\nancho 3 m.")
    assert decide(facts).delta_mm == "100"
    support = read("Ancho 4 m. Centro del poste a 2 m del muro. Alero de 2 m.")
    assert [m.role for m in support.measurements] == ["total", "reference", "unknown"]
    assert decide(support).delta_mm is None


def test_ranged_positions_and_a_doubt_shared_by_two_measurements() -> None:
    facts = read("Los postes van a 126 cm y a 385 cm desde el muro. Ancho 5 m.")
    assert [m.role for m in facts.measurements] == ["reference", "reference", "total"]
    unclear = read("Ancho 5 m. Anoté 3 m y 2 m, no sé si son alturas.")
    assert [m.role for m in unclear.measurements] == ["total", "unknown", "unknown"]


def test_inclusion_is_required_before_adding_an_overhang() -> None:
    text = "Ancho 360 cm. Incluye el alero. Se divide en cuerpo de 3 m y alero de 55 cm."
    assert decide(read(text)).delta_mm == "50"
    for alternative in ("No incluye", "Quizás incluye", "Sin contar"):
        assert decide(read(text.replace("Incluye", alternative))).delta_mm is None


def test_document_numbers_do_not_drop_bare_measurements() -> None:
    message = "Hoja 11. Ancho 3 m. Dos tramos de 115 y 185 cm. ¿Vienen el 23 a las 9?"
    facts = read(message)
    assert [m.raw_value for m in facts.measurements] == ["3", "115", "185"]
    assert decide(facts).reason == "missing_unit"


def test_preserve_a_real_length_even_after_a_document_name() -> None:
    assert read("En la hoja 3 m de ancho.").measurements[0].role == "total"


def test_explicit_partial_beats_full_language() -> None:
    result = layout("Son todos los tramos. Queda por medir el último.")
    assert result.complete is False
    assert result.evidence == "Queda por medir"


@pytest.mark.parametrize(
    "ending",
    ["No cubren todo el ancho.", "No son los únicos.", "Todavía queda un tramo."],
)
def test_negative_claims_block_the_positive_substring(ending: str) -> None:
    facts = read(f"Ancho 4 m. Dos tramos de 2 m y 1,9 m. {ending}")
    assert facts.complete_partition is False and decide(facts).delta_mm is None


def test_a_question_cannot_authorize_an_overhang() -> None:
    facts = read("Ancho 4 m. Se divide en 2 m y 1,9 m. ¿El ancho incluye el alero de 40 cm?")
    assert facts.measurements[-1].role == "unknown"
    assert decide(facts).delta_mm is None


@pytest.mark.parametrize(
    "tail",
    [
        "La altura total es de 3 m.",
        "La separación entre tornillos es de 30 cm.",
        "El poste de la derecha está a 40 cm.",
        "La distancia al borde es de 40 cm.",
    ],
)
def test_other_dimensions_after_sections_do_not_change_the_sum(tail: str) -> None:
    facts = read(f"Ancho 4 m. El ancho se divide en 2 m y 1,9 m. {tail}")
    assert decide(facts).delta_mm == "100"


def test_individual_width_qualifies_a_section() -> None:
    assert (
        decide(read("Ancho 4 m. Dos tramos de 2 m de ancho y 1,9 m de ancho.")).delta_mm == "100"
    )
