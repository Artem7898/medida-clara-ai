# Why v5 skipped ten width checks

**English** · [Español](omissions.es.md) · [Documentation](README.md)

In the [earlier v5 run](../reports/validation/summary.md), 16 messages warranted
a number. All six numbers shown were right. In the other ten cases, the system
asked for clarification even though the message contained enough information.
The signed difference is the stated width minus the sum of the parts. Positive
means short, negative means over, and zero means they match. A blank result
means there was no calculation.

| ID | What went wrong in v5 | Evidence used by v6 | Expected mm | Live v6 mm |
|---|---|---|---:|---:|
| V02 | The list appeared incomplete despite correct roles. | “Cubrimos todo el ancho” closes the preceding list. | 0 | 0 |
| V03 | The sliding part was classified as another dimension. The split went unrecognized. | “Se reparte entre” links the fixed and sliding parts. Height stays separate. | 0 | 0 |
| V06 | The first part became a second total. Other parts lost their roles. | “A lo ancho va así de borde a borde” introduces a sum. The 11 m length is on a separate axis. | 0 | 0 |
| V08 | A closing statement of coverage was missed. | “Juntos hacen el ancho completo” links 1,240 and 1,960 mm. Their sum exceeds 3,150 mm. | −50 | −50 |
| V09 | The second panel was lost and the count after the list was missed. | “Los únicos dos” confirms both panels. Height is excluded. | +70 | +70 |
| V10 | Sheet 4 became a measurement without a unit. | “Hoja 4” is a document identifier. Four sections and the 6 m total remain. | −80 | −80 |
| V12 | The role of the overhang was left unresolved. | The customer states that the width includes the overhang and describes the two parts. | −70 | −70 |
| V25 | “A lo ancho” made the first part a second total. | The noun “tramos” governs the two values in the phrase. | 0 | 0 |
| V26 | The middle section became a coordinate. Only two parts were counted. | In the stated three-part list, “centro” names the middle part. | +50 | +50 |
| V27 | The partition was missed and the second part was classified as another dimension. | “Lo repartieron todo entre” links the parts. Decimal arithmetic preserves the 3 mm overrun. | −3 | −3 |

## How to reproduce it

- [Original v5 rows](../reports/validation/C.jsonl) show five incomplete lists,
  two conflicting totals, one missing unit, one ambiguous relationship and one
  count mismatch. These are the reasons given to the user. The table explains
  which interpretation triggered each one.
- Run `make check` to [replay](../tests/test_omissions.py) the saved model
  responses for all 30 known cases, including the 16 numeric targets. The test
  reconstructs the ten omissions
  with v5 and checks both facts and decisions with v6. The
  [fixture](../tests/v5_validation.json) stays fixed if the live reports change.
- Run `make up` and then `make eval-v6` in a spare clone. The
  [live regression](../reports/panel/regression.jsonl) made new model calls
  for the ten known messages. **10/10** matched both facts and decisions.
  None contributes to the [30 new messages](../reports/panel/summary.md).

[Grouping](../app/grouping.py) and [list evidence](../app/layout.py) use words
around the measurements. They never search for a combination that makes a sum
work. The [counterexamples](../tests/test_grouping.py) include an incomplete
list whose numbers happen to match, a real length missing its unit, the center
of a post and a question about an overhang. All four require clarification before calculating.

## What changed on fresh messages

Both v5 and v6 used Qwen2.5 0.5B and the same prompt. On the
[new panel](../reports/panel/summary.md), v5 already scored 26/30 (86.7%),
much higher than its earlier 15/30. The two sets differ in wording and difficulty.
Only the two extra passes on the same messages, **26 to 28**, measure the
observed gain over v5. Neither version showed a wrong number in this run.

| ID | v5 and v6 on the same message |
|---|---|
| P06 | v5 found conflicting totals. v6 recognized the two sections of a 3,900 mm awning. The shop number 18 is incidental. The lengths 1,650 and 2,250 mm sum to the width. |
| P09 | v5 counted two sections. v6 counted all three sections, including the center. Each 160 cm mention counts once. |
| P23 | Both asked for all three measurements because the third was missing. The label marks the declared three-part split as complete. The parser marks the supplied list as partial. This disagreement counts as a miss even though the decision was right. |
| P28 | Both read the first module as a second total after a phrase ending in “todo el ancho”. The 2,500 and 1,750 mm sections total 4,250 mm. The expected zero was omitted. |

No previously correct panel message regressed from v5 to v6. The two misses
remain in the denominator. The parser was frozen before scoring. Separately,
the offline replay of the earlier 30 known responses passed 30/30 with v6.
This checks the interpretation of saved text only. It provides no new estimate
of performance on unseen messages.

[See how v7 handles P23 and P28](splits.en.md).
