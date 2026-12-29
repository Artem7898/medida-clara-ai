"""Replay v5 responses as a regression check, never as new model measurements."""

from pathlib import Path

from app.domain import decide
from app.extraction import extract
from eval.holdout import OMISSIONS, regression_plan
from eval.metrics import score
from eval.report import read_rows

OLD = Path("reports/validation/C.jsonl")


def test_v5_missed_calculations_from_stored_model_output() -> None:
    previous = read_rows(OLD)
    ids = {case.id for case, _ in regression_plan()}
    assert ids == OMISSIONS and len(ids) == 10
    found = set[str]()
    for row in previous:
        if row.case.id not in ids:
            continue
        found.add(row.case.id)
        raw = row.actual.attempts[-1].model_output
        assert raw and row.case.decision.delta_mm is not None
        facts = extract(row.case.text, raw, version="v6")
        analysis = row.actual.model_copy(update={"facts": facts, "decision": decide(facts)})
        assert score(row.case, "v6", analysis, row.elapsed_ms).correct, row.case.id
    assert found == ids
