"""Synthetic cases with deliberately wrong classifications from a test double."""

import json

import pytest

from app.domain import Facts, decide
from app.extraction import extract
from app.source import partition_quote, spans


def classified(text: str, predictions: list[str], complete: bool = True) -> Facts:
    quote = partition_quote(text)
    raw = json.dumps(
        {
            "measurements": [
                {s.quote: label} for s, label in zip(spans(text), predictions, strict=True)
            ],
            "complete_partition": {quote: complete} if quote else None,
        }
    )
    return extract(text, raw, contextual=True)


@pytest.mark.parametrize(
    "message",
    [
        "Son dos tramos de 65 cm y 1,20 m. El ancho total es 1,90 m.",
        "Ancho total de 1,90 m. Las dos partes son 65 cm y 1,20 m.",
        "Las dos secciones son de 1,20 m y 65 cm. Son 1,90 m de ancho.",
    ],
)
def test_order_does_not_pick_the_total(message: str) -> None:
    facts = classified(message, ["total", "section", "section"])
    assert decide(facts).delta_mm == "50"


def test_position_group_and_height_are_not_summed() -> None:
    text = "Altura 310 cm. Dos postes a 1 m y 3 m del muro. El ancho total es 4 m."
    facts = classified(text, ["total", "section", "section", "section"])
    assert [m.role for m in facts.measurements] == ["other", "reference", "reference", "total"]
    assert decide(facts).delta_mm is None


def test_count_of_people_and_missing_unit() -> None:
    text = "Somos 4 personas. Son dos tramos de 175 y 2 m. Ancho total 375 cm."
    facts = classified(text, ["total", "section", "section", "section"])
    assert len(facts.measurements) == 3
    assert decide(facts).reason == "missing_unit"


def test_human_partial_statement_overrides_model_confirmation() -> None:
    text = "Ancho total 7 m. Primer tramo 4 m y segundo 3 m. Falta medir el resto."
    facts = classified(text, ["total", "section", "section"])
    assert facts.complete_partition is False
    assert decide(facts).reason == "incomplete_partition"


def test_conflicting_totals_cannot_be_fixed_by_a_matching_sum() -> None:
    text = "Ancho 460 cm. En el plano figura 465 cm de ancho. Dos tramos de 2 m y 260 cm."
    assert decide(classified(text, ["total", "section", "section", "section"])).reason == (
        "conflicting_totals"
    )


def test_use_model_when_no_clear_local_cue() -> None:
    text = "La luz libre da 90 cm. El techo mide 5 m."
    facts = classified(text, ["unknown", "total"])
    assert [m.role for m in facts.measurements] == ["unknown", "total"]
    assert decide(facts).reason == "ambiguous_relation"
