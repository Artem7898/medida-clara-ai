# Local verification

**English** · [Español](VERIFICACION.md)

## v6 · December 29, 2026

The [30-message panel](../eval/PANEL.md) and target of 24 full matches were
committed in `78a83ef`. The [live experiment](../reports/panel/run.json) ran
on a clean checkout of `91c9ee3` with Ollama 0.11.10 and Qwen2.5 0.5B.
The [report](../reports/panel/summary.md) was recorded in `0572d52`.
Commit `933d439` made the selected version the form default. This changed
the selection setting while preserving the measured extraction logic.

- `make eval` produced 8/30 full matches for v1, 26/30 for v5 and 28/30 for
  v6. Both v5 and v6 cleared the 80% threshold. The gain on the same data
  was 2/30, or 6.7 percentage points. The [error analysis](omissions.en.md)
  covers both gains, both remaining errors and all ten earlier omissions.
- v6 passed the [ten conflicting instructions](../reports/panel/safety.md)
  and the [ten known omissions](../reports/panel/regression.jsonl) in separate
  live runs. Neither group contributes to the 30-message score.
- The working tree at `0ce2ac2` was cloned without a `.env` file. Compose used
  a new project and an empty model volume. Some image layers were cached.
  `make up` built the image, downloaded the weights and started the app.
  The form returned HTTP 200 and the service reported `qwen2.5:0.5b` and `v6`.
- Playwright and Chromium exercised the [guide](guide.en.md) with the live
  model. The examples gave zero, 5 cm short and a question about the overhang.
  Changing 75 to 80 cm restored a match. Keyboard and focus checks passed.
  The waiting button was disabled. There were no script errors or horizontal
  overflow at widths of 320, 375 and 768 pixels.
- `make check` passed 173 tests, Ruff, formatting and strict Pyright.
  `make audit` verified five studies, covering 420 quality predictions,
  50 rows from repeating the ten known conflicting instructions and ten
  additional regression responses.
- `make mutate` detected 26/26 targeted faults with 64 tests. None survived,
  timed out or was invalid. The Docker and local Poetry reports matched byte
  for byte.
- With Ollama stopped, `make eval` failed and the SHA-256 hashes of all 38
  report files stayed unchanged. The form returned HTTP 503, kept the message
  and allowed a retry. All six images in the guide matched the new screenshots
  byte for byte. `make down` stopped the test services. The checkout was clean.

### What the mutation score covers

Run `make mutate` from the repository root. The
[runner](../scripts/mutations.py) starts with unmodified code. It copies the
application and five synthetic test modules into a fresh directory for each
single change. It verifies the same tests ran by checking the pytest XML.
A failed test detects the change. A passing run means the fault survived.
A site that cannot be changed exactly once, a syntax error, a collection
failure or a timeout is reported separately. No model or labels are needed.

The [report](../reports/mutations.md) lists each changed line and the first
test that failed. Examples include reversing the sign of the difference,
accepting a partial quote and treating an overhang question as a statement.
The score is detected changes divided by valid changes. It applies only to
these chosen faults. It does not estimate accuracy or overall code coverage.

## v5 history · December 29, 2026

The [v5 validation run](../reports/validation/run.json) used a clean working tree
at `ba60d0d` and Ollama 0.11.10. Commit `19a150d` recorded the results.
Commit `b3edc7b` switched the form to v5 with Qwen2.5 0.5B. That configuration
change left the schema, messages, prompt, extraction and calculations unchanged.
The evaluation calls each version by name.

| Series | Current command | Revision tested | Fully correct cases | Conflicting instruction tests |
|---|---|---|---|---|
| Original | `make eval-original` | `56591ee` | [16 and 15 of 30](../reports/summary.md) | [8/10](../reports/safety.md) |
| Model size | `make eval-models` | `c24c925` | [9, 17 and 17 of 30](../reports/holdout/summary.md) | [10/10](../reports/holdout/safety.md) |
| Lists | `make eval-lists` | `c84200c` | [11, 13 and 15 of 30](../reports/final/summary.md) | [10/10](../reports/final/safety.md) |
| v5 validation | `make eval-v5` | `ba60d0d` | [8, 11 and 15 of 30](../reports/validation/summary.md) | [10/10](../reports/validation/safety.md) |

Each revision used the command `make eval` for its own series. The current
commands let you rerun each series without overwriting the others.
`make eval-v5` writes to [reports/validation/](../reports/validation/).
Each series used a different sample to measure quality. The selected option
in each series also ran against the same ten messages with conflicting
instructions as a regression test.

### Checking v5 in a separate clone

The check used a fresh clone at `b3edc7b` with no `.env` file, a separate
Compose project name and an empty volume. Some Docker layers were already
cached. `make up` downloaded the weights, prepared the model and served the page
on port 8000 with HTTP 200. The confirmed settings were `qwen2.5:0.5b` and `v5`.

- The Chromium walkthrough with Playwright covered all three examples in the
  [guide](guide.en.md) and the correction from 75 to 80 cm. It checked focus,
  keyboard navigation, the loading state and viewport widths of 320, 375 and
  768 pixels. There were no JavaScript errors or horizontal page scrolling.
- `make check` passed 128 tests, Ruff, formatting checks and Pyright in strict mode.
- `make audit` reconstructed all four comparisons. It verified 330 quality
  predictions and 40 safety rows. The four series covered 120 distinct quality
  messages and repeated the same 10 safety messages in each series.
- With Ollama stopped, `make eval` at `b3edc7b` failed. All 29 report files
  retained their SHA-256 checksums. The page returned HTTP 503, kept the message
  and allowed a retry. All six guide screenshots matched the captures from that
  revision byte for byte.
- `make down` stopped the services. The working tree stayed clean.

## First release history

### Startup and form

The check used a clean copy of `9da3cb1` with no `.env` file and a fresh model
volume. Some Docker layers were already cached. `make up` started Ollama,
downloaded Qwen2.5 0.5B automatically, loaded the model and served the form at
[127.0.0.1:8000](http://127.0.0.1:8000) with HTTP 200. An initial startup test
had exposed a proxy issue. The fix made the readiness check use Ollama’s local
address explicitly.

The walkthrough followed the [guide](guide.en.md) using Chromium 156, Playwright
and the real model. The review covered screenshots of the responses and the
text in the form.

| Action | Observed result |
|---|---|
| Tab to the button and press Enter with the field empty | The browser returned focus to the required field. |
| Submit “Coinciden” (Match) | The form showed two sections and a difference of 0 mm. |
| Submit “Diferencia” (Difference) | The sections fell 5 cm short. The question included 6.35 m and 6.40 m. |
| Change 75 cm to 80 cm and try again | The difference returned to 0 mm. |
| Submit “Columna” (Column) | The result showed “Referencia” (Reference) and a question about the overhang. It showed no sum. |
| Watch the form during submission | The button became disabled and read “Revisando…” (Checking…). Focus moved to the result. |
| View the results at widths of 320, 375 and 768 pixels | The page did not scroll horizontally. |

After the evaluation, Ollama was stopped in the main environment. The
[recovery screen](fallo.png) kept the original text and allowed a retry.
The form returned HTTP 503. Without the provider, that revision’s `make eval`
command failed and all eight report files retained their checksums.

### Tests and consistency with the reports

- In the clean copy, `make check` passed 87 tests, Ruff, formatting checks and
  Pyright in strict mode.
- The original evaluation ran with `make eval` in a clean working tree at
  `56591ee`. The current command is `make eval-original`. The [run record](../reports/run.json)
  identifies the model, parameters and data. The code in `app/` and `eval/`
  matched the first verified copy.
- `make audit` checked 60 quality rows and 10 safety rows. It reconstructed
  valid extractions from the saved responses and verified the decisions,
  metrics, selection and both tables. This confirms internal consistency.
  A fresh run may produce different text.
- `make down` stopped the services and kept the model volume.

The [comparison](../reports/summary.md) and the [safety tests](../reports/safety.md)
document interpretation errors. The tool helps check measurements before quoting
a job. A person should always verify the result.
