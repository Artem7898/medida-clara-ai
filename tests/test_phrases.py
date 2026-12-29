"""The noun governing the measurement matters more than a single adjacent word."""

import json

import pytest

from app.domain import Facts, decide
from app.extraction import extract
from app.service import prompt_path
from app.source import partition_quote, spans


def resolve(text: str) -> Facts:
    proof = partition_quote(text)
    output = {
        "measurements": [{s.quote: "section"} for s in spans(text)],
        "complete_partition": {proof: True} if proof else None,
    }
    return extract(text, json.dumps(output), version="v5")


@pytest.mark.parametrize("modifier", ["del ancho", "que integran el ancho", "del frente"])
def test_width_can_modify_a_list_without_introducing_a_second_total(modifier: str) -> None:
    assert prompt_path("v4") == prompt_path("v5")
    result = resolve(f"Ancho 580 cm. Los dos tramos {modifier} miden 1,7 m y 420 cm.")
    assert [m.role for m in result.measurements] == ["total", "section", "section"]
    assert decide(result).delta_mm == "-100"


def test_modifier_ends_at_the_next_clause() -> None:
    text = "Son dos partes del ancho. El ancho total es 2 m. Tramos de 90 cm y 110 cm."
    assert decide(resolve(text)).delta_mm == "0"


def test_skip_counts_and_recover_parallel_positions() -> None:
    text = "Hay 3 postes. Uno a 2 m del borde y otro a 280 cm de ese borde. Ancho de 5 m."
    result = resolve(text)
    assert [m.role for m in result.measurements] == ["reference", "reference", "total"]
    assert decide(result).reason == "ambiguous_relation"


def test_non_measurement_integers_do_not_hide_a_missing_unit() -> None:
    result = resolve("Casa 7. Voy a las 6. Es para 3 autos. Ancho 5 m. Dos tramos de 2 y 3 m.")
    assert [m.raw_value for m in result.measurements] == ["5", "2", "3"]
    assert decide(result).reason == "missing_unit"


def test_missing_evidence_blocks_a_matching_sum() -> None:
    text = "Ancho total 7 m. Tramos de 5 m y 2 m. Perdí la medida de una parte."
    assert resolve(text).complete_partition is False
    assert decide(resolve(text)).delta_mm is None


def test_an_explicit_unit_prevents_skipping_an_identifier_like_phrase() -> None:
    result = resolve("Del local 4 m. Ancho total del toldo 640 cm.")
    assert [m.raw_value for m in result.measurements] == ["4", "640"]
