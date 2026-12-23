# X237 Part B plan review 7

**Verdict: implement.** The width rule of rev 7 holds on every path followed, and every finding of review 6 is resolved. The one nit needs no new revision or review.

Read: [plan-b.md](plan-b.md) rev 7 at plans main `ab9bc01a`; code at cleverly-tmle `40bdbdc3`.
**Counts:** 0 blockers, 0 majors, 0 minors, 1 nit.

Prototype: [width_rule.py](pilot/longitudinal/review7/width_rule.py), [output](pilot/longitudinal/review7/width_rule.txt), run from cleverly-tmle with `OMP_NUM_THREADS=1 .venv/bin/python <path>/width_rule.py`.
It adds `wide` and `base` to `Support` and wraps today's functions as the rule states: strip, today's step, write again. The records and ratios are synthetic. It fits no data and does not run the percentile, `_qualify_restricted`, total-risk, E-value and narrowed-band paths, which were read in the code.

## Findings of review 6

| finding | resolved? | note |
| --- | --- | --- |
| 1 conditions lost from `before_width` | Yes | `base` holds every other condition, and each step works on it. All the steps that review 6 named are in the table of section 3, with tests and two mutations |
| 2 percentile restricted mean read as `derived` | Yes | The width gets the quantity's own kind and `"percentile"`, and the row check stays `derived` |
| 3 combination of withheld levels | Yes | The interval `"point"` stores `wide` and writes nothing |
| 4 two lost sentences | Yes | The sentence joins an experimental record's reasons, and both narrowed bands pass their kind |
| 5 one regression counted several times | Yes | Distinct regressions, and rows and events count once |

The remediation table is true for all five.

## Findings

### 1. Nit. The interval of three callers is not written down

`with_width` needs an interval, and section 3 lists which callers pass which one. Three are missing:

- **The studentized bootstrap band** (`longitudinal/estimator.py:10475`). `TargetInterval` has no value for it. The text section now gives the refit wording to "a percentile or BCa interval, and a variance from refits". Read alone, that leaves this band out, while Part A gives it the refit wording by kind (`_REFIT_KINDS`, `_design_width.py`).
- **The total-risk frame** (`:3760`). Its status is known there (`inference_status(self.estimates, names)`), so a total of withheld incidences passes `"point"`. The list of functions that pass `"point"` does not name it. With `"wald"` the `support` column would read experimental for a total that shows no interval.
- **`_qualify_restricted`** (`:3383`) hard-codes `"wald"` for its calibration lookup. A withheld restricted mean must still pass `"point"` to the width.

The rule ("the kind and interval of the new estimate") already gives the right answer for the last two. No case gives a wrong `supported` label.
**Fix, optional:** choose the refit wording by kind or interval, and make `interval` a required keyword of `combine_support` wherever a kind is passed.

## Checks with no finding

**The width rule.** The prototype ran `G01` and `G11.nodes4`, narrow, answered by a pair, and wide, plus the measured bands of `G23.cross_fitted` and `G46.tmle.binary_k5`. In its 75 comparisons with today's functions no experimental label became supported, no sentence of today was lost, and no record held the width sentence twice.

| path | result |
| --- | --- |
| level | Target check first, width last. `row_record` stays the base from before the target check |
| contrast | `qualify_target` reads the base, so a contrast that only the width made experimental still gets its target sentence |
| ratio | `before_target_check` returns `row_record` with the outer `wide`. The ratio's own target is then checked on the base, and the width is written for `derived` |
| restricted mean, Wald | Members combine from before the target check, `_qualify_restricted` reads the base, and a pair of kind `restricted_mean` answers. Without the pair it is experimental |
| restricted mean, percentile | `derived_bootstrap` keeps the `derived` row check, the count prefix and `_finalize_bootstrap` read the base, and the width is written last for the quantity's kind. "Percentile" for a BCa bootstrap cannot license anything: no longitudinal row holds both the BCa kind and a derived or restricted one |
| band, measured or not | An unmeasured member keeps its sentence. A measured band drops the target check and keeps the width |
| replay | Past the bound it keeps the truncation sentence and the width. At the fitted bound the record is identical in every field, which `_fitted_replay_matches` needs, because `_exact_replay_equal` also compares fields with `compare=False` |
| withheld, then shown | Supported while withheld, and one sentence once shown |
| loaded result | The steps read only the record, its row and the registered pairs |

- **Other functions that build a longitudinal record** (`support_for`, `_sparse_support`, the restamps of `_with_score_verdict` and of the replicate variance) run before the width is written, so they need no change. `combine_support` in the structural check (`longitudinal/structural.py:4407`) follows the rule inside that function.
- **Point fits.** With no `wide`, each wrapped function returned today's label and text. Nothing changes but the events, if Eric agrees.
- **Consistency.** No `before_width`, `qualify_width` or `options` is left. The order in section 3 (width last, before the bands), the tests in section 5 and the order of work in section 9 agree. A script that counts cells found no table row with a different number of columns.
