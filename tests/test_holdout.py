from hashlib import sha256
from pathlib import Path

from app.domain import decide
from eval.data import load_cases


def test_frozen_independent_messages() -> None:
    data = Path("eval/holdout.jsonl").read_bytes()
    assert sha256(data).hexdigest() == (
        "0e2976f3404ebbcbcfb2db03e293daeaa1c636e552d6ce4c23b661ea5cab6388"
    )
    old = [c for name in ("dev", "cases", "safety") for c in load_cases(name)]
    new = load_cases("holdout")
    assert len(new) == 30
    assert len({c.id for c in old + new}) == len(old + new)
    assert len({" ".join(c.text.lower().split()) for c in old + new}) == len(old + new)
    for case in new:
        result = decide(case.expected)
        target = case.decision
        assert (result.status, result.reason, result.delta_mm) == (
            target.status,
            target.reason,
            target.delta_mm,
        )


def test_fresh_sample_is_frozen_before_the_next_comparison() -> None:
    data = Path("eval/final.jsonl").read_bytes()
    assert sha256(data).hexdigest() == (
        "8cca1e2522ad453edbfbea785ceb4afb201c0179255ee3b4f80d7568f5ff5da1"
    )
    cases = load_cases("final")
    assert len(cases) == 30
    original = [c for name in ("dev", "cases", "safety", "holdout") for c in load_cases(name)]
    assert len({c.id for c in original + cases}) == len(original) + len(cases)
    assert len({" ".join(c.text.lower().split()) for c in original + cases}) == len(original) + 30
    for case in cases:
        result = decide(case.expected)
        target = case.decision
        assert (result.status, result.reason, result.delta_mm) == (
            target.status,
            target.reason,
            target.delta_mm,
        )
