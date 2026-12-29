"""Synthetic counterexamples for the arithmetic and evidence checks. No model or data files."""

import pytest

from app.domain import Facts, Measurement, decide
from app.extraction import extract
from app.source import SourceError, verify_source


def test_submillimetre_overrun_is_a_signed_mismatch() -> None:
    text = "Ancho 1,5 m. Dos tramos de 100 cm y 500,1 mm."
    facts = extract(
        text,
        '{"measurements":[{"1,5 m":"total"},{"100 cm":"section"},{"500,1 mm":"section"}],'
        '"complete_partition":{"Dos tramos":true}}',
    )
    decision = decide(facts)
    assert (decision.status, decision.reason) == ("mismatch", "sections_over")
    assert (decision.total_mm, decision.sections_sum_mm, decision.delta_mm) == (
        "1500",
        "1500.1",
        "-0.1",
    )


def test_height_cannot_replace_missing_width() -> None:
    facts = extract(
        "Altura 3 m. Dos tramos de 1 m y 2 m.",
        '{"measurements":[{"3 m":"other"},{"1 m":"section"},{"2 m":"section"}],'
        '"complete_partition":{"Dos tramos":true}}',
    )
    result = decide(facts)
    assert result.reason == "missing_total" and result.delta_mm is None


def test_repeated_equal_measurements_need_distinct_mentions() -> None:
    content = '{"measurements":[{"1 m":"section"},{"1 m":"section"}],"complete_partition":null}'
    facts = extract("1 m y 1 m", content)
    assert len(facts.measurements) == 2
    with pytest.raises(SourceError):
        verify_source("1 m", facts)


@pytest.mark.parametrize(
    "changes",
    [{"raw_value": "50"}, {"unit": "m"}, {"evidence": "5"}],
    ids=["value", "unit", "quote"],
)
def test_each_claim_must_match_the_whole_mention(changes: dict[str, str]) -> None:
    width = Measurement(role="total", raw_value="5", unit="cm", evidence="5 cm")
    facts = Facts(
        measurements=[width.model_copy(update=changes)],
        complete_partition=None,
        declared_section_count=None,
        partition_evidence=None,
    )
    with pytest.raises(SourceError):
        verify_source("Ancho 5 cm", facts)


def test_model_cannot_discard_a_bare_width() -> None:
    with pytest.raises(SourceError):
        extract("Ancho 5", '{"measurements":[{"5":"skip"}],"complete_partition":null}')
