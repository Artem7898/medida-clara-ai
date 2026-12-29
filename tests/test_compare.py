from pathlib import Path

import pytest

from app.domain import Decision, decide
from app.service import Analysis, Attempt
from eval.compare import Groups, Study, comparison, select, wrong_deltas
from eval.data import Case, load_cases
from eval.holdout import FIXED_MODELS, MODELS, SMALL, check_digests, hashes, paired, rotated
from eval.metrics import Row, score

DEV = load_cases("dev")
TIMEOUT = Analysis(
    facts=None,
    decision=Decision(status="unavailable", reason="provider_error"),
    attempts=[Attempt(outcome="timeout")],
)


def success(case: Case) -> Analysis:
    return Analysis(
        facts=case.expected,
        decision=decide(case.expected),
        attempts=[Attempt(outcome="ok", input_tokens=10, output_tokens=2)],
    )


def with_delta(case: Case, value: str) -> Row:
    actual = success(case)
    decision = actual.decision.model_copy(update={"delta_mm": value})
    return score(case, "v1", actual.model_copy(update={"decision": decision}), 7)


def test_only_emitted_wrong_numbers_count() -> None:
    zero, short, unclear = DEV[:3]
    assert wrong_deltas([with_delta(zero, "0.00"), with_delta(short, "50.0")]) == 0
    assert wrong_deltas([with_delta(short, "-50"), with_delta(unclear, "0")]) == 2
    missing = score(short, "v1", TIMEOUT, 9)
    assert not missing.decision and wrong_deltas([missing]) == 0


def test_selection_prioritizes_numerical_errors_then_quality_then_p95() -> None:
    a, b = DEV[:2]
    fast = score(a, "v1", success(a), 1)
    slow = score(a, "v1", success(a), 9)
    second = score(b, "v1", success(b), 1)
    lost = score(a, "v1", TIMEOUT, 1)
    failed = score(b, "v1", TIMEOUT, 1)
    bad_roles = score(a, "v1", success(a).model_copy(update={"facts": b.expected}), 10)
    assert bad_roles.decision and not bad_roles.extraction
    assert (
        select({"A": [fast, with_delta(b, "-50")], "B": [lost, failed], "C": [fast, failed]})
        == "C"
    )
    assert select({"A": [lost], "B": [bad_roles], "C": [lost]}) == "B"
    assert select({"A": [slow, second], "B": [fast, second], "C": [slow, second]}) == "B"
    assert select({"A": [fast], "B": [fast], "C": [fast]}) == "A"


def test_comparison_tracks_paired_ids_and_missing_tokens() -> None:
    a, b, c = DEV[:3]
    first = score(a, "v1", success(a), 1)
    second = score(b, "v1", success(b), 1)
    lost = score(a, "v1", TIMEOUT, 1)
    failed = score(b, "v1", TIMEOUT, 1)
    third = score(c, "v1", TIMEOUT, 1)
    groups: Groups = {
        "A": [lost, failed, third],
        "B": [lost, second, third],
        "C": [first, failed, third],
    }
    report = comparison(groups)
    assert "**Opción elegida · B**" in report
    assert "| A → B | +0.0 pp | +33.3 pp |" in report
    assert "| B → C | D01 | D02 | D03 |" in report
    assert "| A → C | D01 | ninguno | D02, D03 |" in report
    assert "| Tokens de entrada | s/d | 10 | 10 |" in report
    assert "| D01 | balanced | 0 | provider_error | — |" in report
    groups["A"] = [lost, failed]
    with pytest.raises(ValueError):
        comparison(groups)


def test_final_plan_rotates_by_id_not_input_order() -> None:
    cases = [DEV[1], DEV[2], DEV[0], DEV[3]]
    plan = rotated(cases)
    assert " ".join(v for _, v in plan) == "v3 v4 v1 v4 v1 v3 v1 v3 v4 v1 v3 v4"
    assert [c.id for c, _ in plan] == [c.id for c in cases for _ in range(3)]
    assert [v for _, v in paired(cases[:2])] == ["v3", "v1", "v1", "v3"]


def test_final_report_and_model_identifiers() -> None:
    row = score(DEV[0], "v1", success(DEV[0]), 6)
    groups: Groups = {"A": [row], "B": [row], "C": [row]}
    final = comparison(groups, study="final")
    assert "| Diferencias necesarias omitidas | 0/1 | 0/1 | 0/1 |" in final
    assert "| Diferencias mostradas | 1 | 1 | 1 |" in final
    assert "C · v4, 0.5B" in final and "ABC, BCA, CAB" in final
    assert "FINAL.md" in final and "HOLDOUT.md" not in final
    assert "C · v3, 3B" in comparison(groups)
    check_digests({SMALL: "a" * 64}, FIXED_MODELS)
    with pytest.raises(ValueError):
        check_digests({SMALL: "a" * 64}, MODELS)
    with pytest.raises(ValueError):
        check_digests({SMALL: "incompleto"}, FIXED_MODELS)


@pytest.mark.parametrize("study", ["final", "validation", "panel"])
def test_fixed_model_reuses_prompt_and_hashes_only_its_sample(
    study: Study, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    sample = tmp_path / "eval"
    sample.mkdir()
    (sample / "safety.jsonl").write_text("s")
    dataset = sample / f"{study}.jsonl"
    dataset.write_text("f")
    if study == "panel":
        (sample / "validation.jsonl").write_text("regression")
    saved = hashes(study=study)
    expected = {"v1.txt", "v3.txt", dataset.name, "safety.jsonl"}
    if study == "panel":
        expected.add("validation.jsonl")
    assert set(saved) == expected
    dataset.write_text("changed")
    assert saved[dataset.name] != hashes(study=study)[dataset.name]


def test_validation_plan_counts_omitted_and_incorrect_differences_separately() -> None:
    plan = rotated(DEV[:3], "validation")
    assert " ".join(v for _, v in plan) == "v1 v4 v5 v4 v5 v1 v5 v1 v4"
    zero, short, unclear = DEV[:3]
    rows = [
        score(zero, "v1", TIMEOUT, 1),
        with_delta(short, "-50"),
        with_delta(unclear, "0"),
    ]
    report = comparison({"A": rows, "B": rows, "C": rows}, study="validation")
    assert "B · v4, 0.5B" in report and "C · v5, 0.5B" in report
    assert "VALIDATION.md" in report
    assert "| ID de esas diferencias | D02, D03 |" in report
    assert "| Diferencias necesarias omitidas | 1/2 |" in report
    assert "| ID de las omisiones | D01 |" in report
    assert "| Diferencias mostradas | 2 |" in report


def test_panel_reports_threshold_separately_from_numeric_accuracy() -> None:
    plan = rotated(DEV[:3], "panel")
    assert " ".join(v for _, v in plan) == "v1 v5 v6 v5 v6 v1 v6 v1 v5"

    # Only synthetic copies of development examples, never the panel itself.
    cases = [DEV[0].model_copy(update={"id": f"T{i:02}"}) for i in range(1, 31)]
    correct = [score(case, "v1", success(case), 1) for case in cases]
    missing = [score(case, "v1", TIMEOUT, 1) for case in cases]
    groups: Groups = {
        "A": correct[:23] + missing[23:],
        "B": correct[:24] + [with_delta(cases[24], "5")] + missing[25:],
        "C": correct,
    }
    report = comparison(groups, study="panel")
    assert "PANEL.md" in report and "B · v5, 0.5B" in report and "C · v6, 0.5B" in report
    assert "| ¿Alcanzó 24/30 aciertos completos? | No | Sí | Sí |" in report
    assert "| Diferencias necesarias omitidas | 7/30 | 5/30 | 0/30 |" in report
    assert "| ID de las omisiones | T24, T25," in report
    assert "| Diferencias mostradas | 23 | 25 | 30 |" in report
    assert "| Diferencias numéricas correctas | 23 | 24 | 30 |" in report
    assert "24/30 aciertos completos" not in comparison(groups, study="validation")
    with pytest.raises(ValueError, match="30 mensajes"):
        comparison({"A": correct[:-1], "B": correct, "C": correct}, study="panel")
