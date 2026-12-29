"""Language counterexamples for v7. No evaluation data or live model needed."""

import json

import pytest

from app.domain import Facts, decide
from app.extraction import extract
from app.source import SourceError, partition_quote, spans, verify_source


def read(text: str, proposal: str = "other") -> Facts:
    quote = partition_quote(text)
    raw = json.dumps(
        {
            "measurements": [{span.quote: proposal} for span in spans(text)],
            "complete_partition": {quote: False} if quote else None,
        }
    )
    return extract(text, raw, version="v7")


@pytest.mark.parametrize("count", ["tres", "3"])
def test_known_split_is_distinct_from_having_every_length(count: str) -> None:
    plan = f"frente se reparte en {count} paneles"
    text = f"Frente 590 cm. El {plan}. Primero 2 m, segundo 390 cm. Queda por medir el último."
    facts = read(text)
    assert facts.complete_partition and facts.declared_section_count == 3
    assert facts.partition_evidence == plan
    decision = decide(facts)
    assert decision.reason == "count_mismatch" and decision.delta_mm is None
    with pytest.raises(SourceError):
        verify_source(
            text, facts.model_copy(update={"partition_evidence": "590 cm"}), version="v7"
        )


@pytest.mark.parametrize(
    "tail",
    [
        "Falta medir el tercero.",
        "Falta medir el último.",
        "Queda por medir la última.",
        "No cubren todo el ancho.",
    ],
)
def test_contradictory_or_additional_parts_block_the_sum(tail: str) -> None:
    facts = read(f"Ancho 3 m. El ancho se divide en dos partes. Primera 1 m y segunda 2 m. {tail}")
    assert facts.complete_partition is False
    assert decide(facts).delta_mm is None


def test_uncertain_count_or_partial_survey_does_not_prove_a_split() -> None:
    for text in (
        "Ancho 3 m. Solo medí dos partes de 1 m y 2 m. Falta medir el último.",
        "Ancho 3 m. El ancho se divide en tres partes. Tal vez falta otra. Falta medir la última.",
    ):
        assert read(text).complete_partition is not True
        assert decide(read(text)).delta_mm is None


@pytest.mark.parametrize(
    "intro",
    [
        "Los dos paneles juntos forman el ancho completo:",
        "Las dos piezas en conjunto cubren toda la anchura:",
        "Los dos módulos que juntos abarcan todo el frente miden",
    ],
)
def test_coverage_verb_opens_a_list_with_postposed_sizes(intro: str) -> None:
    facts = read(f"Ancho 510 cm. {intro} 3 m el mayor y 2110 mm el menor.")
    assert [m.role for m in facts.measurements] == ["total", "section", "section"]
    assert [m.evidence for m in facts.measurements] == ["510 cm", "3 m", "2110 mm"]
    assert decide(facts).delta_mm == "-10"


def test_adjectives_do_not_erase_an_explicit_axis_or_position() -> None:
    text = "Ancho total 5 m. Los dos paneles juntos cubren el ancho: 3 m el grande y "
    for other, role in [("altura 2 m", "other"), ("poste a 2 m del muro", "reference")]:
        facts = read(text + other)
        assert facts.measurements[-1].role == role
        assert decide(facts).delta_mm is None


def test_a_coverage_statement_can_still_introduce_an_explicit_total() -> None:
    facts = read("Los dos paños juntos cubren todo el ancho: 5 m en total.")
    assert facts.measurements[0].role == "total"
    assert decide(facts).delta_mm is None


def test_linked_sizes_resolve_an_unfounded_reference_label() -> None:
    text = "Ancho 5 m. Dos paños juntos forman el ancho: 3 m el grande y 2 m el chico."
    assert decide(read(text, "reference")).delta_mm == "0"


@pytest.mark.parametrize(
    "message",
    [
        "Ancho 5 m. El ancho se divide en tres paneles. Solo medí el primero, 2 m.",
        "Tres partes en total. El ancho se divide en cuatro paneles. Falta medir el último.",
    ],
)
def test_partial_survey_or_conflicting_design_is_not_a_known_split(message: str) -> None:
    assert read(message).complete_partition is False
