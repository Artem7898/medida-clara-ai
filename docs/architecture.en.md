# From a Spanish message to a width check

**English** · [Español](architecture.es.md) · [User guide](guide.en.md) · [Project](../README.md)

## Input and scope

The [form](../app/web.py) checks one width on one roof. `POST /analyze` accepts
a Spanish message of up to 1,000 characters and 24 numeric mentions. Blank or
oversized input returns HTTP 422 before inference. The response escapes the
original text and sets `Cache-Control: no-store`. The app keeps no conversation
history and does not log the text of form submissions.

Use `m`, `cm` or `mm`, with or without a space. Both `2,5m` and `2.5 m` work.
Leave out thousands separators and spell out repetitions as “2 m y 2 m”.
The parser does not expand multipliers. A missing unit stays `null`.

The [scope](../SCOPE.md) excludes images, OCR, audio, WhatsApp integration,
pricing, plans, user accounts and automatic replies. A person must check each
role against the message before quoting. The check cannot certify structural safety.

## How v7 interprets a message

1. The form and evaluation both use [`analyze`](../app/service.py). The
   [Ollama adapter](../app/provider.py) sends a system prompt and a separate
   user message. The model receives no case IDs, labels, expected answers,
   tools or retrieved documents. Compose keeps Ollama on its internal network.
2. The [JSON schema](../app/extraction.py) requires an ordered list with one
   object per candidate. Each key is a literal excerpt and its value is a proposed
   role. Two identical excerpts can occupy distinct positions. Pydantic rejects
   extra fields. [Source checks](../app/source.py) match each measurement to
   a distinct occurrence and recover its value and unit from the message.
3. [Local rules](../app/context.py) use nearby words such as “altura” (height)
   and “tramo” (section). When the wording gives no clear cue, the model’s
   proposal can stand. From v4, [list rules](../app/partition.py) determine
   completeness and the declared count. In v5, [phrase rules](../app/phrases.py)
   treat “tramos del ancho” as sections of the width and filter incidental counts.
4. In v6, [`layout`](../app/layout.py) looks for a count or a statement that
   the sections cover the width. Explicit gaps or doubts take precedence.
   [`grouped_roles`](../app/grouping.py) checks linked measurements together.
   It calls `incidental` to identify bare integers in dates or page numbers.
   For example, both lengths in “dos tramos de 2 m y 3 m” can be sections.
   A column’s offset from an edge is a reference. To count an overhang as a
   section, the message must explicitly include it in a stated split.
5. In v7 the [split rules](../app/splits.py) separate declared design from
   missing lengths and link the values in a list introduced by a statement
   about coverage. See [P23 and P28](splits.en.md) for both examples.
6. [`decide`](../app/domain.py) requires units, one distinct total, clear roles
   and a complete list of at least two sections. Any stated count must match.
   Otherwise the app asks for clarification and leaves `delta_mm` as `null`.
   It never chooses the width based on which numbers add up.

The calculation uses `Decimal` millimeters with no tolerance.
`delta_mm = total_mm - sections_sum_mm`. A positive value means the sections
fall short, a negative value means they exceed the width and zero means they match.
A verified excerpt shows where a number came from. Its role can still be wrong.

## Timeouts and recovery

The [client](../app/provider.py) allows 3 seconds to connect and 45 seconds
to read. The [service](../app/service.py) shares a 75-second budget across
at most three calls. A connection failure, transport timeout, HTTP 429 or
HTTP 503 allows one retry after 0.3 seconds if time remains. A schema or
source error allows one correction. A valid extraction with missing information
goes straight to clarification. If analysis fails, the form returns HTTP 503
and keeps the text for another attempt. Check `docker compose logs ollama`.

## Reproducing and extending an experiment

- Use a separate clean checkout to keep published reports intact. Leave the
  form idle during timing. Each evaluation replaces its own reports after
  verification and leaves the form’s version unchanged.
- `make eval` compares v6 and v7 on [100 frozen messages](../eval/HUNDRED.md).
  The twelve regression messages and ten conflicting instructions are separate.
- `make eval-v6` compares v1, v5 and v6 on the [frozen panel](../eval/PANEL.md).
  It runs the ten conflicting instructions with the selected version, then
  rechecks ten earlier omissions with v6. These cases are scored separately.
- `make eval-v5` repeats the [v5 comparison](../eval/VALIDATION.md) of v1,
  v4 and v5 with Qwen2.5 0.5B in [reports/validation/](../reports/validation/).
  `make eval-models` repeats the [0.5B and 3B comparison](../eval/HOLDOUT.md).
  The [verification history](VERIFICATION.md) lists the earlier commands.
- `make audit` reconstructs metrics from saved responses without new inference.
  Compare `case` with `actual.facts` and `actual.decision`. Inspect
  `actual.attempts` for raw output, retries and token counts. A fresh run
  can produce different text. Service latency includes retries and excludes
  initial loading, browser time and report writing.
- For a new model comparison, hold the extraction version, prompt, schema and
  messages fixed. Rotate model order. Record model digests, hardware, revision
  and [generation settings](../app/provider.py), including temperature 0 and
  seed 17. Versions v3 through v7 share [one prompt](../app/prompts/v3.txt).
  To isolate a rule change, keep the model fixed. Set the selection rule before
  testing on fresh labeled messages and keep previously inspected examples for
  regression checks.
