# P23 and P28 · What the width describes

**English** · [Español](splits.es.md) · [Documentation](README.md)

These are known errors from the [previous panel](../reports/panel/summary.md).
The original labels and raw responses are unchanged. Neither message was
counted in the [new study](../reports/hundred/summary.md).

## P23 · Knowing the design is different from knowing every length

> El techo del quincho tiene 6 m de ancho en total. Ese ancho se divide en tres tramos. El primero mide 210 cm y el segundo 1,80 m. Me falta medir el último.

In v6 the phrase “falta medir” marked the split as partial. The customer
actually specified the whole design, three sections across the width. Two
lengths were supplied. The earlier decision to ask was correct, but the
completeness flag disagreed with the reference.

In v7 [declared_design](../app/splits.py) checks for a stated division of the
width, the count in that same phrase, a pending measurement for a named part
and fewer known sections than declared. The extractor preserves the original
phrase as evidence. [Source validation](../app/source.py) checks this again.

| Field | v6 | v7 |
|---|---|---|
| Declared split is complete | false | true |
| Declared sections / measured lengths | 3 / 2 | 3 / 2 |
| Reason | `count_mismatch` | `count_mismatch` |
| Difference | `null` | `null` |

The remaining space must not be reported as a discrepancy or silently used
as a measurement. The app asks for the lengths of all three sections.
A partial survey alone cannot establish the full design. A doubtful count
or a pending part when all slots already appear filled blocks this rule.

![P23 form with three declared sections, two measurements and a clarification](p23.png)

## P28 · The width is the span covered by two modules

> hola! ancho total de la cubierta 4250mm. los dos módulos juntos cubren todo el ancho: 2.5m el grande y 175cm el chico. pasame precio porfa

In v6 the word “ancho” before the list made 2.5 m a second total. The
phrase “el grande y” broke the link to the next section. The result was
`conflicting_totals` with no number.

In v7 [list_context](../app/splits.py) recognizes a group of parts followed
by a coverage verb and an introduction to a list. A size description after
the value can belong to the preceding part. The original message and numeric
quotes remain unchanged. A label for height, a position or a new total still
has its own meaning.

The [calculator](../app/domain.py) receives one total and two sections. It
computes 4,250 − (2,500 + 1,750) = **0 mm**. It never tests combinations to
find one that balances. A regression test deliberately uses a 10 mm overrun.

![P28 form showing two sections that add up to the declared width](p28.png)

## How to verify both cases

- `make check` runs [language counterexamples](../tests/test_splits.py)
  and [replays](../tests/test_omissions.py) the fixed v6 model responses
  from the original panel. This isolates the Python changes.
- `make up` followed by `make eval` makes new calls for both cases and ten
  earlier omissions. Read the first two rows in the
  [separate regression file](../reports/hundred/regression.jsonl).
- The [100 new messages](../eval/HUNDRED.md) measure generalization. Passing
  these two known cases cannot establish a gain on unseen messages.
