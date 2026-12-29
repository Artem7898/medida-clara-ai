"""Check the blind corpus without invoking any extraction code."""

import re
from collections import Counter
from hashlib import sha256
from pathlib import Path

from app.domain import decide
from eval.data import load_cases

FINGERPRINT = "8243d915ba94dddf66db663d502315644aa67754705315657c2788d9dae9626c"


def shape(text: str) -> str:
    masked = re.sub(r"\d+(?:[.,]\d+)?", "0", text.lower())
    return " ".join(masked.split())


def test_hundred_is_frozen_and_has_no_recycled_numeric_templates() -> None:
    assert sha256(Path("eval/hundred.jsonl").read_bytes()).hexdigest() == FINGERPRINT
    cases = load_cases("hundred")
    old = [
        c
        for name in ("dev", "cases", "safety", "holdout", "final", "validation", "panel")
        for c in load_cases(name)
    ]
    assert [c.id for c in cases] == [f"N{i:03}" for i in range(1, 101)]
    assert not {c.id for c in cases}.intersection(c.id for c in old)
    shapes = {shape(c.text) for c in cases}
    assert len(shapes) == 100 and not shapes.intersection(shape(c.text) for c in old)
    assert Counter(c.kind for c in cases) == dict.fromkeys(
        ("coincidencia", "diferencia", "incompleto", "ejes", "formato"), 20
    )


def test_hundred_evidence_and_gold_arithmetic() -> None:
    for c in load_cases("hundred"):
        facts = c.expected
        pos = 0
        for m in facts.measurements:
            start = c.text.find(m.evidence, pos)
            assert start >= 0 and m.raw_value in m.evidence, c.id
            if m.unit:
                assert m.unit in m.evidence.lower(), c.id
            pos = start + len(m.evidence)
        if facts.partition_evidence:
            assert facts.partition_evidence in c.text, c.id
        d = decide(facts)
        target = c.decision
        assert (d.status, d.reason, d.delta_mm) == (
            target.status,
            target.reason,
            target.delta_mm,
        ), c.id
