# X426: reading of plan rev 2

2027-01-01, plan at 899587f5, library at `ab7b9df6`, cautions at X413's `d78172a3`.

**Verdict: clear for the build, once the three edits below are in the plan. 0 blockers, 1 major with a settled repair, 2 minors. The row goes to S1.** M1 of rev 1 is done as I tried it: the plan's reaches agree with [mar.py](independent-plan-review/mar.py). M3 and the minors are in.

## The gate goes: widen wherever the formula applies

I had proposed to widen only where X413's `poor_overlap` count fires. That was wrong. The count reads the fitted response model, and a wrong one hides the thin group. Codex found this, and I confirm it on my own draws. The model for missing outcomes leaves out its interaction, and the outcome model is right:

| law | fits | count fires (80 fits) | `ate`: main | `ate`: everywhere | `rr`: main | `rr`: everywhere |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `few` | 110 | 0% | 11 | 93 | 26 | 94 |
| `ref_p2` | 110 | 4% | 17 | 88 | 16 | 88 |
| `extrap` | 110 | 93% | 69 | 110 | 64 | 110 |

An interval that covers 10% with no caution is S1 (`guide/cautions.md` section 4). Before X413 merges these fits read `experimental`.

**A gate on the size of the move** ([gates.py](independent-plan-review/gates.py)) does catch this case. It widens only where the exact move passes z standard errors, and in the three laws above it covers exactly what "everywhere" covers. I still prefer "everywhere":

- It saves little. Median width against main, everywhere and with this gate:

  | law | `ey1` | `ate` | `rr` |
  | --- | --- | --- | --- |
  | 2,000 people, 2% events, good overlap | 1.15, 1.15 | 1.10, 1.00 | 1.03, 1.00 |
  | 500, 10%, good | 1.00, 1.00 | 1.00, 1.00 | 1.00, 1.00 |
  | 1,000, 10%, poor | 1.26, 1.26 | 1.21, 1.00 | 1.14, 1.00 |

- It loses fits near its edge. In a law with one small group (`small20`, wrong response model, 110 fits) `rr` covers 107 everywhere and 100 with the gate. Main covers 96.
- An interval would jump when one person more or less moves it over the edge.
- The sibling rules for the PAR and the PAF have no gate.

So the price is about 10% in median width for `ate` with good overlap and 2% events, and nothing at 10% events. The coordinator left this choice to this reading. It can change until the build merges.

## Edits to the plan before the build

1. **Rule.** `_mar_mode` becomes "all" and "off". Delete the count, `_mar_fired`, its propagation through folds and ratios, and the silent-parity tests. `poor_overlap` still has to use the standard error before the addition, for X413's own sake.
2. **Study.** Delete the exact-parity assertion on silent fits of the good law and report its width instead. Cell 11 becomes "everywhere, with the slope floor for `rr`". Add one reported cell: `few` with main effects only in the response model, with coverage by what the responders show. Expect about .85 for `ate` there. Do not gate it: no cell judges a learner.
3. **User impact and docs.** Give the widths above. Say that with a wrong model for missing outcomes coverage can stay below .90 with no caution (`few` 93 and `ref_p2` 88 of 110). Nothing in the fit shows it.

With these edits the study design is clear: the laws, the truths, the line at .92 and the controls are right. I check the edits when I review the build and its declaration, and no further plan reading is needed.

## Minors

1. `poor_overlap` cannot see a thin group that the response model smooths away. That is a limit of X413's count and belongs in its text.
2. Keep "off" only as the study's control, never as an option for users.
