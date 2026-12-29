from pathlib import Path

from app.domain import Facts, Reason, Status, StrictModel


class Target(StrictModel):
    status: Status
    reason: Reason
    delta_mm: str | None


class Case(StrictModel):
    id: str
    text: str
    kind: str
    expected: Facts
    decision: Target


def load_cases(name: str) -> list[Case]:
    lines = Path(__file__).with_name(f"{name}.jsonl").read_text(encoding="utf8").splitlines()
    return [Case.model_validate_json(line) for line in lines]
