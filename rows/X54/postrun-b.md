# X54 part (i): reading of the declared run

Declaration: `91cb39ae` (claude/x54-part-b). Artifacts: `cbbd634c`. The run log records a clean tree
at `91cb39ae` (upstream equal), exit 0, 502 s of wall time on 4 cores. Every verdict below is read
from the committed `performance-tests.csv`, `properties.csv`, `property-failure-accounting.csv`
and `property-failures.csv`, against the rules as declared in `regenerate.py`,
`boundary_node_ltmle.PRIMARY_RED_READINGS` / `unowned_primary_failures`, and
`boundary_node_properties.boundary_node_verdicts` / `PROPERTY_RULES`. Nothing was changed or rerun.
The only fits were three single property keys, refit to identify the zero standard error (section 4).

## 1. Primary rows (`interior_n200`, R = 1,000)

| estimand | bias leg | coverage leg | SE-ratio leg | reading |
| --- | --- | --- | --- | --- |
| `ate_regimen[always vs never @ t=4]` | pass (0.0042, interval -0.0054 to 0.0138, margin 0.0293) | pass (0.940, 0.918 to 0.958) | pass (1.038, 0.936 to 1.158) | **pass** |
| `risk_regimen[always @ t=4]` | pass (0.0053, -0.0023 to 0.0129, margin 0.0233) | pass (0.935, 0.912 to 0.953) | **red** (1.102, 0.959 to 1.268; the upper end is above 1.20) | **red with declared owner** `X54-supplement-width`, which holds exactly this leg (`RedReading.legs == ("se_calibrated",)`) |
| `risk_regimen[never @ t=4]` | pass (0.0011) | pass (0.929, 0.905 to 0.948) | pass (0.944, 0.890 to 1.004) | **pass**; `X54-rare-event-coverage` is not invoked |

`unowned_primary_failures(performance-tests.csv)` returns `[]`. The contrast's SE-ratio leg was
predicted red with probability 0.95 and passed. That leg is declared under `X54-supplement-width`
but was not used, so it is a pass and not a contradiction. `equivalence.csv` has no rows, because
the study declares no comparator.

## 2. Property rows (R = 4,000 per cell)

| clause | rows | result |
| --- | --- | --- |
| `bias` (G2) | 24 `supplemented` rows | all **pass**. In the six rows with lost keys (`interior_n100`, cross-fitted), the leg also passes at the worst-case fill in `property-failure-accounting.csv` |
| `firing floor` | 19 `FIRING_CELLS` rows | all **pass**. The lowest exact 99% lower end is 0.938 (`held_n200` contrast); the accounting passes at every `j` for the 5 rows with losses |
| `zero-cell coverage` | `zero_n200` and `held_zero_n200`, `risk[always]` | both **pass** (coverage 0.9998 and 0.963; both lower ends far above 0.92) |
| failure bound | every cell | **pass**. `interior_n100` lost 20 of 4,000 keys and the cross-fitted cell lost 5, against an allowed 200 |
| informative-failure witness | 75 legs | all **pass** |
| `paired gain` (clause (i)) | `interior_n200__always__plugin` | **pass**. On 1,958 firing draws the supplement gained 304 and lost 0; the exact McNemar lower end is +0.150 |
| `plug-in loses coverage` (clause (ii)) | same row | **red without owner**. The plug-in covers 0.845 on firing draws and 0.861 on non-firing draws; Newcombe's 99% interval is -0.0456 to **+0.0122**, and the clause needs an upper end below 0 |

The control row's `passed = False` is **not** the expected outcome. In this design the control is
the `paired_attributable` row of plan B1, and `boundary_node_verdicts` passes it only when **both**
clauses hold (`mcnemar_lower > 0` and `newcombe_upper < 0`). The declaration expected a pass
("Every gated statistic passes and the paired control passes: the supplement ships on both
paths"), with design power 1.00 for clause (i) and 0.993 for clause (ii). The code reads the
clause correctly: `newcombe_upper` is +0.0122, so clause (ii) fails, and the row is red because of
clause (ii) alone. No `RedReading` or roadmap owner covers a paired clause. The declared route is
explicit:

> A paired clause fails, or has no power at the declared law: the study cannot license the
> construction and nothing ships. That is a design-test failure, redesigned under a fresh
> declaration, not a red cell.

**Verdict under the declaration: clause (ii) is red without owner. The supplement does not ship
from this run, and the study is redesigned under a fresh declaration.** Every other gated row
and clause passes or is red under its declared owner.

The quiet coverage of `interior_n200` `always` has an exact lower end of 0.841, below 0.90
(`rare_event_limit = 1`). This was declared before the run as F31's measured rare-event limit and
is not a part (i) red cell. The same flag is set in `interior_n100` (0.744 for always, 0.809 for
the contrast), as predicted.

## 3. Why clause (ii) is weak compared with the pilot

Recomputed from `pilot.csv.gz`, the pilot reads plug-in coverage of 0.828 on 1,002 firing draws
and 0.900 on 998 non-firing draws, so the Newcombe interval is -0.111 to -0.032. These are the
figures the declaration quotes. The run reads 0.845 (1,654 of 1,958) and 0.861 (1,759 of 2,042).

- **Most of the change is on the non-firing side.** Non-firing coverage fell by 0.039 (z = 3.0
  against the pilot), while firing coverage rose by 0.017 (z = 1.1). Both halves of the run agree
  (replicates 0 to 1,999: 0.838 against 0.873; replicates 2,000 to 3,999: 0.851 against 0.850). The
  low quiet value is therefore not a drift within the run.
- **The quiet draws are not a well-covered reference group.** On a non-firing draw all three arms
  show the same ordinary interval, and in this run it covers 0.861 in every arm. That is the rare-event
  shortfall the declaration itself predicted for this cell. Node 4 is unflagged, but it still has
  only one or two events. Clause (ii) contrasts two groups that both undercover for the same
  reason, so the gap it needs is small and fragile.
- **The design power rested on one optimistic pilot rate.** The predictive power drew the quiet
  rate from Beta(898.5, 100.5), which has mean 0.900 and SD about 0.0095. The run's 0.861 lies about
  four posterior SDs below it. Either the pilot's quiet rate was a high draw (two-sided p about
  0.003), or the rate is not the same in the two seed streams. No code that a fit reads changed
  between the pilot (`ef75e87b`) and `91cb39ae`. The diff touches only the declaration in
  `boundary_node_ltmle.py` and the GLM's continuation, and the continuation acts only where a
  fit used to raise, which did not happen in the pilot's control cell. So the change is a
  sampling outcome, not a code change.
- **The clause is weak, but the coverage defect is real.** The gain itself is unambiguous: 304
  gains against 0 losses on firing draws, and supplemented firing coverage of 1.000. Clause (ii)
  measures whether the plug-in is worse on firing draws than on non-firing draws. Because the
  non-firing interval undercovers too, that difference is the wrong instrument for "the plug-in
  loses coverage where the supplement fires". A redesign should compare against the nominal
  level, or against the oracle-node arm on the same draws, rather than against the quiet group.
  Choosing a new comparison is a design matter for the fresh declaration, not a reading of this run.

## 4. The 8 `non-positive std_error (row 2)` failures

The affected keys are `interior_n100` replicates 270, 406, 2260, 2392, 2573, 2720, 3234 and 3961
(`invalid_result`, stage `row check`). `invalid_rows` numbers rows from 1. `key_rows` writes the
targets in the order always, never, contrast, and within each target the arms in the order
supplemented, plugin, oracle_node. Row 2 is therefore **`risk_regimen[always @ t=4]`, `plugin` arm**.

I refit keys 270, 406 and 2260. The `always` point estimate is exactly 0.0 or 1.0, and the package
withholds the interval (`estimate.inference == "out_of_range_plugin"`, so `withheld` is set). Node 4
fires, along with other nodes (`multi_flag`). The curve variance is 0 because every follower's
fitted risk sits at the same boundary value, so the influence curve is identically zero. The
supplemented SE is positive (0.155, 0.094 and 0.303), and so is the oracle-node SE (0.089, 0.065
and 0.109). In the same keys the `never` and contrast rows are valid.

**This is not a defect in the supplement or in the plug-in.** A zero curve variance is the
correct plug-in value at a boundary point, and the package already refuses to show an interval
there. The gap is in the study harness. `draw_arms` writes the withheld plug-in row with
`std_error = 0`, and the harness's `invalid_rows` rejects that, so the key is lost in all nine cells.
The declaration says a withheld draw "reads a miss" in every arm. The pilot recorded 7 such draws
at `n = 100` as `withheld` misses. In the run that path never fires: `withheld_draws` is 0 in every row.

The effect is conservative and does not move any verdict. The 8 keys count as lost keys of
`interior_n100` (20 of 4,000, with 200 allowed), each declared rule reads them at the worst case,
and every `interior_n100` leg passes. The `never` readings of those 8 draws are lost even though
they were valid. A fresh declaration should write a withheld arm's row so that it passes the row
check and reads as a miss, or should declare these keys as a known loss source.

## 5. Recorded failures

The run recorded 25 failures:

- 12 keys in `interior_n100` and 5 in the cross-fitted cell: `LongitudinalError` "no unit followed
  regimen 'always' through time 4". These are structural losses of support. The cross-fitted ones
  occur in an outer training fold.
- The 8 boundary-point keys of section 4.

No learner failure occurred, and no `QuasiBinomialConvergenceError` was raised. The primary lost
no draws.
