# X340: check of the repeat of the independent review

Checked: the [repeat](independent-review-repeat.md) on cleverly-tmle `f1fe16cf` (PR 1329), after the fixes that the [first check](independent-review-check.md) asked for.
Environment: Python 3.13, one BLAS thread. Scripts are the `finished_repeat_*` files in [evidence-review/](evidence-review/).

**0 blockers, 0 majors, 5 minors. All five findings are real, and all are repaired in one tested patch, [finished_repeat_fixes.patch](evidence-review/finished_repeat_fixes.patch), which applies to `f1fe16cf`.** Nothing is wrong in the reach. If the patch is taken unchanged, no further repeat is due.

| finding | their rating | verdict | checked severity | new or older | must close before |
| --- | --- | --- | --- | --- | --- |
| 1 D1 passes when a derived contrast ignores the reach | major | confirmed; a unit test already fails on that code | minor | new, from the patch of the first check | the pilot |
| 2 a missing or negative reach counts as a small one | major | confirmed; no real fit gives one | minor | new, the same | the pilot |
| 3 the raised floors rest on 1,000 draws | major | confirmed for the text; read at 3,000 draws, all three cells fail, so the entries are right | minor | new | the merge |
| 4 no test fails when the pilot drops the gate `decision` | minor | confirmed | minor | new, the same | the pilot |
| 5 the warning can print the wrong side of the cut | minor | confirmed, for a number within 1e-11 of it | minor | new, the same | the merge |

Findings 1, 2, 4 and 5 are gaps in the patch that the first check had tried.

## 1. A derived contrast without the reach

The contrived D1 records pass. The code they describe does not get through, though: with `ratio < 0.95` in place of `bound_hides` in `_derived_omission`, `test_a_contrast_adds_errors_and_not_reaches` fails. In 200 real draws of D1 every draw is past both cuts, with a reach of 2.68 or more.

**Repair.** `decision` now also asks a fixed-bound contrast to be past both cuts when it is withheld and both level ratios are .95 or more. The gate `derived` counts the draws past both cuts, and no longer those under the ratio's cut alone. `c4`, which a level can withhold, stays exempt on the draws where a level has a low ratio.

## 2. A missing or impossible reach

**Repair.** In every gated cell both numbers must be finite and not negative. The report would let an infinite reach pass. No plan of this study lacks a reach, so an infinite one is a fault too: a route that lost its reach would otherwise look like a rule that withholds rightly. The added draws are now chosen by both cuts, in the study and in the pilot, by one function.

In real fits of all 21 gated cells (1,044 draws, `finished_repeat_cells.py`) every number is finite, `decision` passes everywhere, and no draw of a gate changes sides. So the power computed in the design test stands.

The report is right that a wrong but consistent reach passes any gate that reads the fit's own numbers. The tests that rebuild the reach by hand cover that.

## 3. The three floors

The report is right about the procedure: a cell can fail from 3,000 draws on, and the page rested on 1,000. So the three entries were read at the first 3,000 draws of the run's own stream, at 39 clusters of equal size, with the study's own bound (`finished_repeat_floors.py`, `finished_repeat_floors_read.py`). The first 1,000 draws give the readings of the page exactly.

| `stochastic_mean` | newly withheld | coverage, withheld as a miss | upper end at z = 3.29 | verdict at 3,000 |
| --- | --- | --- | --- | --- |
| `k3_l3_censored_end`, in sample | .231 | .710 | .737 | fail |
| `k3_l3_none_end`, in sample | .063 | .879 | .898 | fail |
| `k3_l3_none_end`, cross-fitted | .104 | .851 | .871 | fail |

A floor needs every later count to pass, so 40 is the right entry for all three, and "measured failures" is now true. This is also the reading by the study's own rule that section 2a of the plan promised.

**The screen.** The plan reads a configuration again when it newly loses more than 1% of 100 draws, and the page says more than 5%. `evidence/final/rpread.py` writes its list of configurations to read again at 1%. So the page is wrong and not the replay. The list itself is not in the repository, so the row's session should confirm it.

**Repair.** The page gives the readings at 3,000 draws, says that the entries were chosen after the replay, and names the 1% screen. The comment in `_longitudinal_floors.py` says the same. No entry changes.

## 4 and 5

**4.** The pilot test now holds four records on which it must answer `design review` because of `decision`. It fails when the gate leaves `SHARE_GATES`.

**5.** The numbers are rounded down from the shortest decimal of the float, so .57 prints as .57 and the float just under .95 as .94. Tests hold the neighbours of both cuts.

The docstring in `results.py` that the report names is corrected too: an input that the bound withholds now holds its centring mass.

## The patch

- The ten new or changed cases fail on `f1fe16cf` without the patch. The three test files that it touches or reads pass with it (192 tests).
- Outside the text of the warning it changes no library behaviour: the other edits in `src/` are a comment and a docstring.
- The `static` tier gives the same failures with and without it, all from study data that a lean checkout does not hold.
- The tests of the few-cluster record and page pass (39). The five others in those two files need the data of another study, which was not on disk.

## Recommendation

1. Apply the patch unchanged, let CI pass, and confirm the 1% list. This check's session then compares the commit with the patch and deletes the hold. A change to a gate beyond the patch needs a repeat.
2. Pin the new commit in [brief-pilot.md](brief-pilot.md) and run the pilot.
