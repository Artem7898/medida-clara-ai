"""Replay a fixed set of v5 responses even after regenerating the live reports."""

import json
from pathlib import Path

from app.domain import decide
from app.extraction import extract
from app.service import Analysis, Version
from eval.data import Case, load_cases
from eval.holdout import OMISSIONS, regression_plan
from eval.metrics import Row, score

# Final model outputs from reports/validation/C.jsonl at f76adb5.
FIXTURE = Path(__file__).with_name("v5_validation.json")
REPLIES: dict[str, str] = json.loads(FIXTURE.read_text(encoding="utf8"))


def replay(case: Case, version: Version, replies: dict[str, str] = REPLIES) -> Row:
    facts = extract(case.text, replies[case.id], version=version)
    analysis = Analysis(facts=facts, decision=decide(facts), attempts=[])
    return score(case, version, analysis, 0)


def test_v5_missed_calculations_from_stored_model_output() -> None:
    cases = load_cases("validation")
    assert set(REPLIES) == {case.id for case in cases}
    old = [replay(case, "v5") for case in cases]
    assert sum(row.correct for row in old) == 15
    missed = {
        row.case.id
        for row in old
        if row.case.decision.delta_mm is not None and row.actual.decision.delta_mm is None
    }
    assert missed == OMISSIONS and len(missed) == 10
    plan = regression_plan()
    assert {case.id for case, _ in plan} == missed
    for case, version in plan:
        assert replay(case, version).correct, case.id


def test_v6_preserves_calculations_and_clarifications_on_known_v5_replies() -> None:
    failures = [case.id for case in load_cases("validation") if not replay(case, "v6").correct]
    assert failures == []


def test_v7_recovers_both_panel_misses_without_losing_prior_successes() -> None:
    # Freeze final replies from b355ec3 so make eval-v6 cannot change this test.
    panel = load_cases("panel")
    saved: dict[str, str] = json.loads(FIXTURE.with_name("v6_panel.json").read_text())
    assert set(saved) == {c.id for c in panel}
    failures = {case.id for case in panel if not replay(case, "v6", saved).correct}
    assert failures == {"P23", "P28"}
    for case in panel:
        assert replay(case, "v7", saved).correct, case.id
    for case in load_cases("validation"):
        assert replay(case, "v7").correct, case.id
