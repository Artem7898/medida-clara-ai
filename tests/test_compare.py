import pytest

from app.domain import Decision, decide
from app.service import Analysis, Attempt
from eval.compare import Groups, comparison, select, wrong_deltas
from eval.data import Case, load_cases
from eval.metrics import Row, score

DEV = load_cases("dev")
TIMEOUT = Analysis(
    facts=None,
    decision=Decision(status="unavailable", reason="provider_error"),
    attempts=[Attempt(outcome="timeout")],
)


def success(case: Case) -> Analysis:
    return Analysis(
        facts=case.expected,
        decision=decide(case.expected),
        attempts=[Attempt(outcome="ok", input_tokens=10, output_tokens=2)],
    )


def with_delta(case: Case, value: str) -> Row:
    actual = success(case)
    decision = actual.decision.model_copy(update={"delta_mm": value})
    return score(case, "v1", actual.model_copy(update={"decision": decision}), 7)


def test_only_emitted_wrong_numbers_count() -> None:
    zero, short, unclear = DEV[:3]
    assert wrong_deltas([with_delta(zero, "0.00"), with_delta(short, "50.0")]) == 0
    assert wrong_deltas([with_delta(short, "-50"), with_delta(unclear, "0")]) == 2
    missing = score(short, "v1", TIMEOUT, 9)
    assert not missing.decision and wrong_deltas([missing]) == 0


def test_selection_prioritizes_numerical_errors_then_quality_then_p95() -> None:
    a, b = DEV[:2]
    fast = score(a, "v1", success(a), 1)
    slow = score(a, "v1", success(a), 9)
    second = score(b, "v1", success(b), 1)
    lost = score(a, "v1", TIMEOUT, 1)
    failed = score(b, "v1", TIMEOUT, 1)
    bad_roles = score(a, "v1", success(a).model_copy(update={"facts": b.expected}), 10)
    assert bad_roles.decision and not bad_roles.extraction
    assert (
        select({"A": [fast, with_delta(b, "-50")], "B": [lost, failed], "C": [fast, failed]})
        == "C"
    )
    assert select({"A": [lost], "B": [bad_roles], "C": [lost]}) == "B"
    assert select({"A": [slow, second], "B": [fast, second], "C": [slow, second]}) == "B"
    assert select({"A": [fast], "B": [fast], "C": [fast]}) == "A"


def test_comparison_tracks_paired_ids_and_missing_tokens() -> None:
    a, b, c = DEV[:3]
    first = score(a, "v1", success(a), 1)
    second = score(b, "v1", success(b), 1)
    lost = score(a, "v1", TIMEOUT, 1)
    failed = score(b, "v1", TIMEOUT, 1)
    third = score(c, "v1", TIMEOUT, 1)
    groups: Groups = {
        "A": [lost, failed, third],
        "B": [lost, second, third],
        "C": [first, failed, third],
    }
    report = comparison(groups)
    assert "**Opción elegida · B**" in report
    assert "| A → B | +0.0 pp | +33.3 pp |" in report
    assert "| B → C | D01 | D02 | D03 |" in report
    assert "| A → C | D01 | ninguno | D02, D03 |" in report
    assert "| Tokens de entrada | s/d | 10 | 10 |" in report
    assert "| D01 | balanced | 0 | provider_error | — |" in report
    groups["A"] = [lost, failed]
    with pytest.raises(ValueError):
        comparison(groups)
