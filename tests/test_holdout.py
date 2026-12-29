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
