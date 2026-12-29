"""Exercise scope with invented labels, no live model or evaluation messages."""

import json

import pytest

from app.domain import Facts, decide
from app.extraction import extract
from app.partition import stated_partition
from app.service import prompt_path
from app.source import SourceError, partition_quote, spans, verify_source


def analyze_list(text: str) -> Facts:
    phrase = partition_quote(text)
    output = {
        "measurements": [{s.quote: "other"} for s in spans(text)],
        "complete_partition": {phrase: True} if phrase else None,
    }
    return extract(text, json.dumps(output), version="v4")


def test_common_prompt_and_partition_scope() -> None:
    assert prompt_path("v3") == prompt_path("v4")
    text = "Para la cubierta van dos partes en total, 135 cm y 1 m. Ancho 229 cm."
    facts = analyze_list(text)
    assert [m.role for m in facts.measurements] == ["section", "section", "total"]
    assert decide(facts).delta_mm == "-60"


@pytest.mark.parametrize("phrase", ["ambos paneles", "dos módulos", "2 módulos", "ambas piezas"])
def test_quantity_is_not_itself_a_length(phrase: str) -> None:
    facts = analyze_list(f"Ancho 2 m. Los tamaños de {phrase} son 1 m y 100 cm.")
    assert facts.partition_evidence == phrase and facts.declared_section_count == 2
    assert len(facts.measurements) == 3
    assert decide(facts).delta_mm == "0"


def test_partial_beats_count_and_arithmetic() -> None:
    text = "Ancho 3 m. Dos tramos de 1 m y 2 m. Aún hay una parte sin medir."
    facts = analyze_list(text)
    assert facts.complete_partition is False
    assert decide(facts).reason == "incomplete_partition"
    with pytest.raises(SourceError):
        verify_source(text, facts.model_copy(update={"complete_partition": True}), expanded=True)


def test_total_by_itself_never_confirms_the_list() -> None:
    assert stated_partition("Todo el ancho de la cubierta mide 200 cm.").complete is None
    facts = analyze_list("Ancho 4 m. Tramo de 1 m y tramo de 3 m.")
    assert facts.complete_partition is None
    assert decide(facts).delta_mm is None


def test_an_extra_dimension_cannot_complete_a_declared_list() -> None:
    facts = analyze_list("Ancho 3 m. Dos tramos en total. Primer tramo 170 cm. Altura 130 cm.")
    assert [m.role for m in facts.measurements] == ["total", "section", "other"]
    assert decide(facts).reason == "count_mismatch"


def test_position_and_other_dimensions_keep_their_own_roles() -> None:
    facts = analyze_list("Pilar a 1 m. Altura 260 cm. Ancho 5 m. Dos tramos de 150 cm y 350 cm.")
    assert [m.role for m in facts.measurements] == [
        "reference",
        "other",
        "total",
        "section",
        "section",
    ]
    assert decide(facts).delta_mm == "0"
