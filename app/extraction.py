"""A list of single-key objects preserves duplicate phrases and their source order."""

from pydantic import Field

from app.context import Label, completeness, contextual_roles
from app.domain import Facts, Measurement, StrictModel
from app.grouping import grouped_roles
from app.layout import Version as Version
from app.layout import partition_for
from app.source import (
    SourceError,
    can_skip,
    declared,
    explicit_context,
    partition_quote,
    spans,
    verify_source,
)
from app.splits import declared_design

type Schema = dict[str, object]


class Selection(StrictModel):
    measurements: list[dict[str, Label]] = Field(max_length=24)
    complete_partition: dict[str, bool | None] | None


def _object(properties: dict[str, Schema]) -> Schema:
    return {
        "type": "object",
        "properties": properties,
        "required": list(properties),
        "additionalProperties": False,
    }


def schema_for(text: str) -> Schema:
    """Constrain keys to the literal numeric spans, never preselect a role."""
    entries: list[Schema] = []
    for span in spans(text):
        roles = ["total", "section", "reference", "other", "unknown"]
        if can_skip(text, span):
            roles.append("skip")
        entries.append(_object({span.quote: {"enum": roles}}))
    size = len(entries)
    proof = partition_quote(text)
    partition: Schema = (
        _object({proof: {"enum": [True, False, None]}}) if proof else {"enum": [None]}
    )
    return _object(
        {
            "measurements": {
                "type": "array",
                "prefixItems": entries,
                "minItems": size,
                "maxItems": size,
            }
            if size
            else {"const": []},
            "complete_partition": partition,
        }
    )


def extract(text: str, content: str, *, version: Version = "v1") -> Facts:
    selected = Selection.model_validate_json(content)
    candidates = spans(text)
    if len(selected.measurements) != len(candidates):
        raise SourceError("Incluye cada mención en orden, también las repetidas.")
    labels: list[Label] = []
    for span, entry in zip(candidates, selected.measurements, strict=True):
        if list(entry) != [span.quote]:
            raise SourceError("Usa la cita literal de cada medida en orden.")
        labels.append(entry[span.quote])
    partition = partition_for(text, version)
    if version in {"v6", "v7"} and partition:
        labels = grouped_roles(text, candidates, labels, partition, linked=version == "v7")
    elif version == "v3" or partition:
        labels = contextual_roles(text, candidates, labels, partition, phrases=version == "v5")
    items: list[Measurement] = []
    for span, role in zip(candidates, labels, strict=True):
        evidence = span.quote
        if context := explicit_context(text, span):
            # Keep the literal overhang quote even if a later clause explicitly
            # includes it in the named list. Edge positions always take priority.
            if version not in {"v6", "v7"} or role != "section" or context[0] != "unknown":
                role = context[0]
            evidence = context[1]
        if role != "skip":
            items.append(
                Measurement(role=role, raw_value=span.value, unit=span.unit, evidence=evidence)
            )
    proof = partition_quote(text)
    assertion = selected.complete_partition
    if list(assertion or {}) != ([proof] if proof else []):
        raise SourceError("Cita solo la frase que describe el conjunto de tramos.")
    complete = assertion[proof] if proof and assertion else None
    if version == "v3":
        complete = completeness(text, complete)
    if version == "v7" and partition:
        partition = declared_design(text, partition, sum(m.role == "section" for m in items))
    facts = Facts(
        measurements=items,
        complete_partition=partition.complete if partition else complete,
        declared_section_count=partition.count if partition else declared(text),
        partition_evidence=partition.evidence if partition else proof,
    )
    verify_source(text, facts, version=version)
    return facts
