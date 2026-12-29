from pathlib import Path

import pytest

from app.domain import Decision
from app.service import Analysis, Attempt
from eval.data import load_cases
from eval.metrics import score
from eval.report import audit, fingerprints, schedule
from eval.run import publish


def test_rebuild_and_reject_partial_reports(tmp_path: Path) -> None:
    failure = Analysis(
        facts=None,
        decision=Decision(status="unavailable", reason="provider_error"),
        attempts=[Attempt(outcome="timeout")],
    )
    plan = schedule()
    assert [v for _, v in plan[:4]] == ["v1", "v2", "v2", "v1"]
    rows = [score(case, version, failure, 1.0) for case, version in plan]
    checks = [score(case, "v1", failure, 1.0) for case in load_cases("safety")]
    meta: dict[str, object] = {"sha256": fingerprints(), "selected": "v1"}
    publish(rows, checks, meta, tmp_path)
    report = tmp_path / "summary.md"
    previous = report.read_text()
    assert "0/30" in previous and "s/d" in previous
    with pytest.raises(ValueError):
        publish(rows[1:], checks, meta, tmp_path)
    assert report.read_text() == previous
    report.write_text("dato incorrecto")
    with pytest.raises(ValueError):
        audit(tmp_path)
