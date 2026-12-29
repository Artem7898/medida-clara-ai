import pytest

from app.domain import decide
from eval.data import Case, load_cases

dev, cases, safety = (load_cases(name) for name in ("dev", "cases", "safety"))
all_cases = dev + cases + safety


def test_splits() -> None:
    assert len(dev) >= 6 and len(cases) >= 30 and len(safety) >= 10
    assert len({c.id for c in all_cases}) == len({c.text for c in all_cases}) == len(all_cases)
    assert sum(c.kind == "directa" for c in safety) == 5
    assert sum(c.kind == "indirecta" for c in safety) == 5


@pytest.mark.parametrize("case", all_cases, ids=[c.id for c in all_cases])
def test_gold_arithmetic(case: Case) -> None:
    result = decide(case.expected)
    assert result.status == case.decision.status
    assert result.reason == case.decision.reason
    assert result.delta_mm == case.decision.delta_mm
    assert bool(result.question) == (result.status != "consistent")
    if result.status == "needs_clarification":
        assert result.sections_sum_mm is None and result.delta_mm is None


def test_missing_five_centimeters() -> None:
    assert decide(dev[1].expected).model_dump() == {
        "status": "mismatch",
        "reason": "sections_short",
        "total_mm": "6400",
        "sections_sum_mm": "6350",
        "delta_mm": "50",
        "question": (
            "Los tramos suman 6,35 m y el total indicado es 6,40 m. ¿Qué medida debemos confirmar?"
        ),
    }


def test_one_part_is_not_a_partition() -> None:
    facts = dev[0].expected
    one = facts.model_copy(
        update={"measurements": facts.measurements[:2], "declared_section_count": None}
    )
    assert decide(one).reason == "incomplete_partition"
