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


def test_column_position_and_overhang_need_confirmation() -> None:
    from app.domain import decide

    case = load_cases("dev")[2]
    facts = extract(
        case.text,
        '{"measurements":[{"6,40 m":"total"},{"5,60 m":"section"},'
        '{"75 cm":"section"}],"complete_partition":null}',
    )
    assert [m.role for m in facts.measurements] == ["total", "reference", "unknown"]
    decision = decide(facts)
    assert decision.delta_mm is None and decision.reason == "ambiguous_relation"
    assert decision.question and "incluye el alero de 75 cm" in decision.question


def test_cannot_drop_unitless_length_or_infer_partition_from_width() -> None:
    from app.source import partition_quote

    assert partition_quote("Todo el ancho mide 5 m. Medí 2 m y 3 m.") is None
    with pytest.raises(SourceError):
        extract(
            "Total 4 m. Todos los tramos son 1,5 y 2 m y 2 m",
            '{"measurements":[{"4 m":"total"},{"1,5":"skip"},{"2 m":"section"},'
            '{"2 m":"section"}],"complete_partition":{"Todos los tramos":true}}',
        )
