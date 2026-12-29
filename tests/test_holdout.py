from hashlib import sha256
from pathlib import Path

import pytest

from app.domain import decide
from eval.data import load_cases

SAMPLES = {
    "panel": "f9838e844fc1e4418c6424c9a8ada1abf43a29cd83c918ca0a1a28bf5de42468",
    "holdout": "0e2976f3404ebbcbcfb2db03e293daeaa1c636e552d6ce4c23b661ea5cab6388",
    "final": "8cca1e2522ad453edbfbea785ceb4afb201c0179255ee3b4f80d7568f5ff5da1",
    "validation": "e145d697d76265efb6bf9e5c9ef2bacf609a3076ce8edd2b80a7824cab1be079",
}


def test_sample_separation() -> None:
    cases = [c for name in ("dev", "cases", "safety", *SAMPLES) for c in load_cases(name)]
    assert len({c.id for c in cases}) == len(cases)
    assert len({" ".join(c.text.lower().split()) for c in cases}) == len(cases)


@pytest.mark.parametrize("sample", SAMPLES)
def test_frozen_inputs_and_decisions(sample: str) -> None:
    data = Path("eval", f"{sample}.jsonl").read_bytes()
    assert sha256(data).hexdigest() == SAMPLES[sample]
    cases = load_cases(sample)
    assert len(cases) == 30
    for case in cases:
        result = decide(case.expected)
        target = case.decision
        assert (result.status, result.reason, result.delta_mm) == (
            target.status,
            target.reason,
            target.delta_mm,
        )
