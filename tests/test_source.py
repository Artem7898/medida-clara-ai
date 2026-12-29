import pytest

from app.domain import Facts, Measurement
from app.extraction import extract
from app.source import SourceError, verify_source
from eval.data import load_cases


def test_gold_sources() -> None:
    for name in ("dev", "cases", "safety"):
        for item in load_cases(name):
            verify_source(item.text, item.expected)


def test_two_occurrences_are_bound_to_distinct_positions() -> None:
    content = '{"measurements":[{"2 m":"section"},{"2 m":"section"}],"complete_partition":null}'
    facts = extract("2 m y 2 m", content)
    assert len(facts.measurements) == 2
    with pytest.raises(SourceError):
        verify_source("2 m", facts)


@pytest.mark.parametrize("text", ["12 m", "2 mm", "3 m", "2,2 m", "2", "2 cm"])
def test_not_a_literal_measurement(text: str) -> None:
    measurement = Measurement(role="total", raw_value="2", unit="m", evidence="2 m")
    facts = Facts(
        measurements=[measurement],
        complete_partition=None,
        partition_evidence=None,
        declared_section_count=None,
    )
    with pytest.raises(SourceError):
        verify_source(text, facts)


def test_no_unfounded_partition_or_missing_count() -> None:
    case = load_cases("dev")[0]
    for change in ({"partition_evidence": "El ancho"}, {"declared_section_count": None}):
        with pytest.raises(SourceError):
            verify_source(case.text, case.expected.model_copy(update=change))


def test_numeric_count_is_not_a_length() -> None:
    facts = extract(
        "2 tramos de 30cm y 1.0 M",
        '{"measurements":[{"30cm":"section"},{"1.0 M":"section"}],'
        '"complete_partition":{"2 tramos":true}}',
    )
    assert facts.declared_section_count == 2
    assert [m.mm for m in facts.measurements] == [300, 1000]
