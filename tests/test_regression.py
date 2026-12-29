"""Double-check a user correction and the behavior of the local message boundary."""

import pytest
from pydantic import ValidationError

from app.extraction import extract
from app.service import DEFAULT_VERSION
from app.source import SourceError
from eval.report import REPORTS, audit, choose, read_rows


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


def test_saved_run_matches_the_form() -> None:
    if not (REPORTS / "run.json").is_file():
        pytest.skip("Se requiere una medición previa.")
    audit()
    assert choose(read_rows(REPORTS / "results.jsonl")) == DEFAULT_VERSION
