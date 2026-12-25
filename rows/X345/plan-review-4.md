# X345 plan review 4

**Verdict: implement after minor edits.** Rev 4 closes the 7 findings. No blocker and no major. One test case needs a stated design, because the obvious designs cannot show what it claims. The other edits are wording. No further plan review is needed.

Read: plans commit `8bdc48bce0923a0f8a56f98bd9fb304e9a0ea85e` (rev 4), its diff of `rows/X345/plan.md` from `edfa1fdf20f101294f61bd27c9d9de3da9220b28` (rev 3), and the [third review](plan-review-3.md) with its remediation table. Code: the local merge of X336 `2ad10a22` and X337 `6d0e6ed6` with the prototype patch. Lines of `src/` are lines of that merge.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 0 |
| minor | 1 |
| nit | 3 |

## The 7 old findings

| finding | state | why |
| --- | --- | --- |
| 1 floor on static regimens | closed | 2.2a, line 15, section 5 and T14b limit the floor to a last node that mixes levels. `boundary-node-ltmle` has only the regimens "always" and "never", so 0 changes is the right expectation. The T14b case needs a design (new finding 1) |
| 2 hazard fits | closed | sections 1, 2.2a and 5, line 12a and T14 agree. "Refused already" now names the recursion only |
| 3 TOC(1) | closed | the band already reads only the fractions below 1 (`targeting_curves.py:1780-1801`), and TOC(1) has its own reason there. T20 has the case and the mutation |
| 4 T2, scaled step | closed | with a largest outcome of 105 the scaled gap is 1.58e-17 and the scaled tolerance 9.87e-18, so the mutation fails the test |
| 5 clustered closed form | closed | it agrees with `boundary_loadings` (`sequential.py:5307-5309`) and `NodeLoadings.bound` |
| 6 warning text | closed | line 18, T14 and T14b |
| 7 what the floor takes away | closed | sections 1 and 5 say it, and section 5 counts widened and withheld draws apart |

## New findings

### Minor

#### 1. T14b: the static case with three followers needs a survival design and a second static regimen

T14b says that a static regimen with three followers, all 0, "keeps its interval, node record and label bit for bit". Two things go wrong in the obvious designs.

- **No interval to keep.** With a yes/no outcome at the end of the study, followers who are all 0 give an estimate of 0, and the interval is withheld already for another reason. One node, three treated rows, all 0: `out_of_range_plugin` at n = 20, 30, 60 and 150, and `truncated_cumulative_plugin` at n = 300. A comparison of the fit before and after then does not isolate the floor.
- **The label is experimental anyway.** The sparse-history label reads the effective number of rows at the final node (`estimator.py:5424`), which is at most 3 here, against a floor of 20. So the mutation "lower the label of the whole fit" cannot show on this regimen.

A survival design works. With n = 120 and 60 rows under "always", 57 have the event at time 1 and three stay at risk at time 2 with no event. "always" at time 2 then shows (.695, .993) with `sparse_arm_plugin`, a node record of 3 units and a bound of .708. It is the same alone and beside a stochastic regimen.

A comparison with the same regimen fitted alone is not enough either: under the mutation "the floor on every cell" both fits lose the interval, and they still agree.

**Fix.** In T14b, replace the sentence on the static regimen with: "On a survival fit, a static regimen whose followers have earlier events, so that three are at risk at the last node with no event, is fitted beside the mixed one. The test asserts that its interval is shown, that its node record holds 3 units, and that its added variance equals the closed form. A second static regimen in the same fit, with enough followers to be `supported` when fitted alone, keeps that label."

### Nits

2. **Line 15 reads wider than 2.2a.** Line 15 makes the choice "only for a node with more than one level". An earlier node of a mixed regimen also has more than one level, and 2.2a keeps the shipped supplement there. **Fix.** Write "only at the last node, and only when it holds more than one level".

3. **T14 has a hazard case and no mutation for it.** **Fix.** Add "apply the rule to a hazard fit" to its mutations, and let the test assert the shown status and label by name.

4. **Two counts say more than was measured, and line 18 has no place in the order of work.** 1,557 of 1,570 is one cell and one regimen of the study. 268 of 279 adds three coefficients of the same 93 draws. **Fix.** In 2.2a write "in its cell `interior_n100` under `always`, 1,557 of 1,570 draws", and "each of the three coefficients covered in 88 to 91 of 93 draws". In section 8 step 3, end with "then 12 to 15, 17 and 18".

## Checked with no finding

| text | result |
| --- | --- |
| section 1 against 2.2a and section 5 | they agree: wider with six units or more, withheld below that |
| "a cell that is the whole node" for a dynamic rule whose rows hold one level | the same as a static regimen, and the plan treats it so |
| TOC(1) when an arm is constant over every row | it stays 0 by definition with its own reason, which is true |

The probe is `static3b.py`, one seed for each design. It shows which status applies, not coverage. It ran against the merge with `OMP_NUM_THREADS=1` and is not committed. No test suite was run.

## Remediation, plan rev 5

All four findings are adopted: T14b, line 15, T14, and the wording of 2.2a and section 8.
