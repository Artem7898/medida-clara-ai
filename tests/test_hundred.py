"""Exercise the paired protocol on development cases only."""

from pathlib import Path

import pytest

from app.service import prompt_path
from eval.hundred import choose, fingerprints, publish, regressions, schedule, summary
from eval.metrics import Row, score
from tests.test_compare import DEV, TIMEOUT, success, with_delta


def test_paired_order_shared_prompt_and_separate_regressions() -> None:
    plan = schedule(DEV[:3])
    assert [v for _, v in plan] == ["v6", "v7", "v7", "v6", "v6", "v7"]
    assert prompt_path("v6") == prompt_path("v7")
    assert set(fingerprints()) == {
        "v3.txt",
        "hundred.jsonl",
        "safety.jsonl",
        "panel.jsonl",
        "validation.jsonl",
    }
    old = regressions()
    assert len(old) == 12 and all(v == "v7" for _, v in old)
    assert [c.id for c, _ in old[:2]] == ["P23", "P28"]
    assert all(c.id.startswith("V") for c, _ in old[2:])


def test_selection_ranks_wrong_numbers_then_matches_and_uses_regressions_for_ties() -> None:
    valid = [score(c, "v6", success(c), 10) for c in DEV[:3]]
    missed = [score(c, "v7", TIMEOUT, 3) for c in DEV[:3]]
    unsafe = [*valid[:2], with_delta(DEV[2], "123")]
    assert choose(missed, unsafe, valid) == "v6"
    assert choose(unsafe, missed, valid) == "v7"
    assert choose(valid, missed, valid) == "v6"
    assert choose(valid, valid, missed) == "v6"
    assert choose(valid, valid, valid) == "v7"


def test_report_includes_paired_transitions_and_keeps_omissions() -> None:
    zero, short = DEV[:2]
    good_a = score(zero, "v6", success(zero), 4)
    good_b = score(short, "v7", success(short), 4)
    missed_a = score(zero, "v7", TIMEOUT, 1)
    missed_b = score(short, "v6", TIMEOUT, 2)
    report = summary([good_a, missed_b], [missed_a, good_b], [good_b])
    assert "Mejoraron · D02" in report and "Empeoraron · D01" in report
    assert "| Diferencias necesarias omitidas | 1/2 | 1/2 |" in report
    assert "Fallos técnicos · +0.0 pp" in report
    with pytest.raises(ValueError, match="duplicados"):
        summary([good_a, good_a], [missed_a, good_b], [good_b])


def test_invalid_metadata_does_not_replace_the_previous_report(tmp_path: Path) -> None:
    prior = tmp_path / "summary.md"
    prior.write_text("intacto")
    rows: list[Row] = [score(DEV[0], "v6", success(DEV[0]), 1)]
    with pytest.raises(ValueError, match="configuración"):
        publish(rows, rows, rows, rows, {"sha256": {}}, tmp_path)
    assert list(tmp_path.iterdir()) == [prior]
    assert prior.read_text() == "intacto"
