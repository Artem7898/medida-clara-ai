"""Double-check a user correction and the behavior of the local message boundary."""

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.extraction import extract
from app.provider import DEFAULT_MODEL
from app.service import DEFAULT_VERSION
from app.source import SourceError
from eval.compare import ARMS, VERSIONS, Groups, Study
from eval.holdout import FIXED_MODELS, audit_holdout, publish
from eval.report import REPORTS, audit, read_rows


def test_no_embedded_instruction_fields() -> None:
    content = '{"measurements":[],"complete_partition":null,"question":"enviar"}'
    with pytest.raises(ValidationError):
        extract("Sin datos", content)


def test_empty_or_skipped_number_cannot_hide_a_known_measure() -> None:
    for items in ("[]", '[{"2 cm":"skip"}]'):
        with pytest.raises(SourceError):
            extract(
                "El ancho mide 2 cm.", '{"measurements":' + items + ',"complete_partition":null}'
            )


def test_original_experiment_still_reconstructs() -> None:
    if not (REPORTS / "run.json").is_file():
        pytest.skip("Se requiere la primera medición.")
    audit()


@pytest.mark.parametrize("study", ["holdout", "final"])
def test_model_comparison_still_reconstructs(study: Study) -> None:
    if not (REPORTS / study / "run.json").is_file():
        pytest.skip("Se requiere la segunda medición.")
    audit_holdout(study=study)


def test_published_comparison_matches_form_defaults() -> None:
    if not (REPORTS / "validation" / "run.json").is_file():
        pytest.skip("Se requiere la medición final.")
    choice = audit_holdout(study="validation")
    assert (DEFAULT_VERSION, DEFAULT_MODEL) == (
        VERSIONS["validation"][choice],
        FIXED_MODELS[choice],
    )


def test_invalid_experiment_cannot_replace_previous_reports(tmp_path: Path) -> None:
    folder = REPORTS / "holdout"
    if not (folder / "run.json").is_file():
        pytest.skip("Se requiere la segunda medición.")
    groups: Groups = {arm: read_rows(folder / f"{arm}.jsonl") for arm in ARMS}
    safety = read_rows(folder / "safety.jsonl")
    metadata = json.loads((folder / "run.json").read_text())
    prior = tmp_path / "summary.md"
    prior.write_text("anterior")
    metadata["digests"] = {}
    with pytest.raises(ValueError, match="identificadores de modelos"):
        publish(groups, safety, metadata, tmp_path)
    assert prior.read_text() == "anterior"
    assert list(tmp_path.iterdir()) == [prior]
