import json
from pathlib import Path


def test_development_examples_match_scope() -> None:
    examples = Path("eval/dev.jsonl").read_text().splitlines()
    assert len(examples) >= 6
    scope = Path("SCOPE.md").read_text()
    for row in examples[:6]:
        assert json.loads(row)["text"] in scope
