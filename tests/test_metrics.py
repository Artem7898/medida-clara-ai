import pytest

from app.domain import Decision, decide
from app.service import Analysis, Attempt
from eval.data import Case, load_cases
from eval.metrics import Stats, changes, percentile, score, totals

DEV = load_cases("dev")
OK = Attempt(outcome="ok", input_tokens=10, output_tokens=2)
TIMEOUT = Analysis(
    facts=None,
    decision=Decision(status="unavailable", reason="provider_error"),
    attempts=[Attempt(outcome="timeout")],
)


def success(case: Case) -> Analysis:
    return Analysis(facts=case.expected, decision=decide(case.expected), attempts=[OK])


def test_stats_include_failures_source_repair_and_missing_counts() -> None:
    recovered = success(DEV[1]).model_copy(
        update={
            "attempts": [
                Attempt(outcome="source", input_tokens=7),
                Attempt(outcome="ok", repair=True, input_tokens=15, output_tokens=3),
            ]
        }
    )
    rows = [
        score(DEV[0], "v1", success(DEV[0]), 20),
        score(DEV[1], "v1", recovered, 10),
        score(DEV[2], "v1", TIMEOUT, 80),
    ]
    assert rows[1].calls == 2 and rows[2].error
    assert totals(rows) == Stats(
        n=3,
        extraction=2,
        decision=2,
        correct=2,
        schema=2,
        repairs=1,
        failures=1,
        source_errors=1,
        calls=4,
        input_tokens=32,
        output_tokens=5,
        missing_input=1,
        missing_output=2,
        p50=20,
        p95=80,
    )
    unknown = totals(rows[2:])
    assert unknown.input_tokens is unknown.output_tokens is None


def test_repeated_values_and_signed_decision_are_scored_separately() -> None:
    case = DEV[3]
    actual = success(case)
    facts = case.expected
    total, left, right = facts.measurements
    for items in ([total, left], [total, left, right, right]):
        changed = facts.model_copy(update={"measurements": items})
        row = score(case, "v1", actual.model_copy(update={"facts": changed}), 5)
        assert row.decision and not row.extraction and not row.correct
    reordered = facts.model_copy(update={"measurements": [right, total, left]})
    assert score(case, "v1", actual.model_copy(update={"facts": reordered}), 10).correct
    mismatch = success(DEV[1])
    flipped = mismatch.decision.model_copy(update={"delta_mm": "-50"})
    row = score(DEV[1], "v1", mismatch.model_copy(update={"decision": flipped}), 8)
    assert row.extraction and not row.decision and not row.correct


def test_transitions_by_id_and_nearest_rank() -> None:
    a, b, c = DEV[:3]
    before = [
        score(a, "v1", TIMEOUT, 1),
        score(b, "v1", success(b), 2),
        score(c, "v1", TIMEOUT, 3),
    ]
    after = [score(c, "v2", TIMEOUT, 3), score(a, "v2", success(a), 1), score(b, "v2", TIMEOUT, 2)]
    assert changes(before, after) == ([a.id], [b.id], [c.id])
    with pytest.raises(ValueError):
        changes(before, after + [after[0]])
    assert percentile([float(i) for i in range(20, 0, -1)], 0.95) == 19
    assert percentile([9, 1, 3, 4], 0.5) == 3
