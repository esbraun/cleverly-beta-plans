# X322: review of plan rev 4 (fixes of review 3 only)

**Verdict: amend then implement.** Implementation cannot start until findings 1 and 2 are in the plan. Each is a change of a few lines in item 8, and
neither moves the design.

- Plan read: rev 4 at plans `9dddaf6b3f2acded226d3f148dfdb7eaffdc8e77`, against rev 3 at `339199d8`. Code: cleverly-tmle `ceddc6a3`.
- Counts: 1 blocker, 1 major, 3 minor, 0 nit.
- All numbers come from scratch scripts run with `.venv/bin/python <script>` from the cleverly-tmle root, deleted afterwards. Each finding says what its script fits. The
  fits are the studies' own with one attribute changed, fit seed 3. "L2" is `resolve(...)` on main. SE ratios and moves are against the fit with the default. No test suite was run.

## The findings of review 3

| finding | status | note |
| --- | --- | --- |
| 1 blocker, bounds | partly | the false sentence is gone and T11 needs witnesses. The new rule still misses bounds that change the SE: finding 1 |
| 2 major, arguments of `fit` | resolved | item 8 (G3 to G5), T1, T11 |
| 3 minor, other parameters and the raw curve | resolved | item 8 (G6 to G11). The raw text is supported (check 3). Its registry test needs one more line: finding 5 |
| 4 minor, convergence | resolved | `result.repeats[*].fluctuations`, and `max_outer` below 50 |
| 5 minor, `ContinuousSurvivalTMLE` | partly | `record.converged` is read. The reason that exempts `horizons` does not hold: finding 2 |
| 6 minor, the estimators of the sentence | resolved | |
| 7 minor, T4 and T5 | resolved for the PIT and continuous-time rows | the exemption is now too wide: finding 3 |

## Findings

**1. Blocker. The bounds rule of item 8 reads the fitted propensity, and a declared bound can cut the SE without clipping one fitted value.**
A plain `TMLE` reads its influence curve at the calibrated propensity (X151-F18). `"auto"` does not clip that propensity; a numeric bound does (`_propensity_calibration.py`, "Bounds";
`TMLE._variance_mechanism`, `auto_mean`). So the rule records nothing, and the fit keeps its verdict.

Script: cell T1's estimator and draw (`draw_law("gaussian", 2000, seed)`). `A` is redrawn with probability 0.03 below the 30% quantile of `W1` and 0.45 above it. The treatment learner is
`LogisticRegression(C=...)`; learners are not an axis. Output:

    C=0.001  seed 6  raw g 0.1991 to 0.8009  g_bounds=(.15,.85)  raw clipped False  dpsi 0  SE x0.69837  influence_curve  L2
             refute(tests=("placebo",), n_replicates=20)         L2 True
    C=0.001  seed 6  g_bounds=(.1,.9)        raw clipped False   dpsi 0  SE x0.75039  influence_curve  L2
    C=0.001  seed 5  g_bounds=(.1,.9)        raw clipped False   dpsi 0  SE x0.88761  influence_curve  L2
    the cell's own learner, seed 5, raw g 0.0305 to 0.9695, g_bounds=(.0305,.9695)  raw clipped False   SE x0.99552  L2

Two more classes miss clips in the same way. The sizes on these draws are small, but the rule is wrong in kind:

    C1 (CTMLE), seed 5, g_bounds=(.23633,.76367): selected g 0.2448 to 0.7552, not clipped. The bound clips other candidates, the search picks another model: dpsi -0.0165 SE, L2
    ContinuousSurvivalTMLE, law.sample(1000, 5), g_bounds=.02756: record.bounded_share 0.0 (received arm), last_time_floor_share 0.0105 (0.007 at "auto"): dpsi up to 0.0051 SE, SE up to x1.0020, L2

The walk's weight is floored for both arms (`_FitPlan._inverse`), so "the received-arm product" is not all that the bound reaches.
T1 and T11 stay green: their bound cases (`(.3, .7)`, `.2`, `.45`) clip fitted values too.

Fix. Drop the clip test and record the declaration, as `SequentialIPW` does today ("declared bounds"):
- `propensity bounds (lo, hi)`, with the resolved pair, whenever the estimator's `g_bounds` is not `"auto"`; `nuisance bound b` whenever it is not 0.01 and the fit has a missingness or intermediate factor.
- The rows of O1 to O5 and E3 hold the texts with and without `propensity bounds (0.01, 0.99)`. The support for "without" is that the cells' fits are the same fit under `"auto"`:
  on draws 5, 6 and 7 the largest difference of any estimate or SE is 0.0 on all six cells. T4 asserts it.
- T1 gains the first case above. The cost is that a declared bound that never binds loses its verdict, which is the safe side.
- Delete "A policy fit reads no propensity bound". It is true of PJ1 and O5, and false of a categorical treatment (`TMLEConfig.continuous_treatment`).

**2. Major. `horizons` gets no text, but it moves the estimate more than settings that item 8 records.**
Item 8 says that two converged walks can differ by about `1 / log n` SE, records `norm`, `step_size` and `tilt` "therefore", and exempts `horizons` by the same reason.
Review 3 printed cause 1 only. Script: `law.sample(1000, seed)`, the study's estimator with `horizons=(1.12,)` against the measured `(0.46, 1.12, 2.32)`, both converged:

    1/log n = 0.1448
    seed 5   cause1 @ 1.12  +0.0404 SE  L2     cause2 @ 1.12  -0.2865 SE  L2
    seed 6   cause1 @ 1.12  +0.0309 SE  L2     cause2 @ 1.12  +0.0635 SE  L2
    seed 7   cause1 @ 1.12  -0.2802 SE  L2     cause2 @ 1.12  -0.0368 SE  L2

This is more than `max_iter=1` (0.19 SE, finding 7 of the plan) and more than the 0.11 SE that costs the default `DRTMLE` its verdict. No cell ran another set of times.
T11 also cannot pass as written: `horizons` is in none of its classes, and a "no effect" witness needs equal estimates.
Fix: record the number of targeted times on `procedures` for the refuter rows, for example `3 target times` always, plus `restricted horizons` when there are any. The rows hold `3 target times`. Add `horizons=(1.12,)`
to T1. If the author keeps the exemption instead, the plan must state it as a claim without a measurement, with the bound `2 / log n`, on the evidence page, and give T11 a class for it.
T11 needs a tolerance in either case: review 3 measured up to 3.3e-9 SE for `step_bound` and up to 1e-4 SE for `q_bounds`, and both are entries without effect.

**3. Minor. The exemption from `procedures` now covers four rows that hold the axis.**
Item 8 exempts `_CENSORED_PIT_KINDS`. That set also holds `path_pit` and `path_step`, and T4 and T5 exempt every "path" row. The four `LTMLE` path rows name
`procedures={"hazards by node"}` today, and the setting changes the initial hazards that they read. Script on main, `path_pit/survival` of `LTMLE`:

    pooled hazards against the row:            ["procedure 'pooled hazards'"]
    the row with procedures=None:              []
    check_scope_containment on that row:       'axis procedures is unrestricted'

With the exemption, the last check goes silent. Fix: exempt only rows of `ContinuousSurvivalTMLE` and `ContinuousLongitudinalTMLE` with those kinds (4 and 5 rows), in item 8, T4 and T5. T5 keeps the `procedure` case for the `LTMLE`
path rows.

**4. Minor. Under rev 4's rule, no cell can record `propensity bounds (0.01, 0.99)`, so the optional text contradicts T4.**
Item 9 says "a draw can bind". Smallest fitted propensity (or one minus the largest) over replicates 0 to 59 of the studies' own seeds, n = 2,000:

    O1 0.2047   O2 0.2035   O3 0.2077   O4 0.2133   E3 0.2001        the "auto" bound is 0.0147

O5 has no propensity array (shape `(2000, 0)`). So a fresh fit never prints the text, T4 ("they equal what its cells ran") fails on six rows, and the text would license only fits on which the pair binds, which no cell ran.
The fix of finding 1 removes this: the cells then record the text on every draw. If the clip rule stays in any form, drop the text from the rows.

**5. Minor. `check_scope_containment` refuses the optional texts as planned.**
It requires that every combination of a row's values is one passing cell's configuration. Item 10 adds `procedures`, and a cell has one configuration. A T1 row with `{None, "raw propensity curve"}` therefore
fails with "has no passing size cell". Item 9 says only that T4 reads the ledger. Fix: say that the registry test of a study that the ledger lists for X151-F18, and only that test, passes each cell
under both texts, and that the control removes the ledger row and must fail.

## Checks

**1. Review 3.** The table above.

**2. The bounds rule.** Where the unclipped values are:

| class | attribute | enough for the rule of rev 4? |
| --- | --- | --- |
| `TMLE` | `result.repeats[*].nuisance.propensity.values` | no. The calibrated variance propensity is not stored; `estimator._variance_mechanism` rebuilds it |
| `CTMLE` | the same, for the selected model only | no. The rejected candidates also read the bound |
| `DRTMLE` | the same, for the initial fit | no miss found on D2, draws 5 and 6: a bound at the edge of the fitted range moves nothing (0.00000 SE, SE x1.00000) |
| `LTMLE`, `SDR` | `result.repeats[*].fits[label].cumulative_unbounded` | yes. Read it on `trained_on` rows of `scored_nodes`: on L1, `g_bounds=(.05, 1)` clips 0.35% to 1.7% of all cells and the smallest scored value is 0.0368. dpsi 0.00000 |
| `ContinuousSurvivalTMLE` | none holds the curve. `record.p1`, `retention_at_time` (received arm, smallest while followed) and `retention_before[..., -1]` (both arms, last target time) give the smallest products | only with both arms, and not past the last target time with restricted horizons |
| `nuisance_bound` | `nuisance.missingness`, `nuisance.intermediate`, both untruncated. On O2 with `nuisance_bound=.45` the fit keeps 0.2190 to 0.6762 | yes |

A default fit cannot record a bound by mistake, under either rule: `estimator.g_bounds` is `"auto"` (`config.g_bounds_spec` on the longitudinal classes), and the comparison is then of a value with itself. An implementation must test the
declaration, not compare resolved numbers: `"auto"` depends on the effective n, and an ATT reads `g_bounds_conditional` (0.025).

**3. The optional texts.**
- *Which studies ran before X151-F18.* True as stated. `recorded-before.md` lists `refuter_calibration_point`, `evalue_limit_coverage`, `ovb_limit_coverage`, `marginal_bound_limit_coverage` and `missingness_tilt_inference` for F5 and F18.
  `learner_assessment_reassignment/manifest.json` names `4940e26b`, the merge of F18, whose `tmle.py` holds `calibrate_propensity` on 9 lines. `learned_rule_ovb_limits` is an omitted-variable study that the ledger does not list for F18; its fits do not
  calibrate (`_calibrates_variance_of` returns `False` for a learned rule), so its rows get no raw text. The fits that calibrate are T1, T2, O1, E3, SH1, SH2 and the six tilt scenarios. O2 to O5 do not.
- *Does the raw text license more than the ledger carries?* No. The ledger's change is F5 and F18 together, and a raw fit today has F5's factor. On replicate 0 the ratio of today's default SE to today's raw SE is 0.9894 on T1 (ledger: 0.990),
  0.9998 on O1 (ledger: under 0.05%), and 0.9930 to 1.0600 on the tilt scenarios (ledger: 0.986 to 1.059). So F18 accounts for the movement, and F5 adds nothing visible.
- *O1 to O5 and E3 declared (0.01, 0.99).* True: `ovb_limit_coverage.py:276` and `G_BOUNDS` of `canonical_stratified_tmle.py`. No other cell declares a pair. The text itself: finding 4.

**4. Tests.** T1 is red on main for the cases that it lists; it lacks the cases of findings 1 and 2. T4 contradicts item 9 (finding 4) and exempts too much (finding 3). T5 exempts too much (finding 3); its p-value check can fail for the reason given.
T11 fails on a missing name and on `g_bounds` relabelled, as it says. It contradicts item 8 on `horizons` (finding 2), and it cannot see a recording rule that misses a clip, which is why finding 1 needs its own T1 case.

## Remediation (rev 5)

| finding | what changed |
| --- | --- |
| 1 | adopted. A declared bound is always recorded, with its value; no clip test. T1 has the case where only the calibrated propensity is clipped |
| 2 | adopted. The number of targeted times is recorded, T1 has `horizons=(1.12,)`, T11 has tolerances. Section 1 states the cost |
| 3 | adopted. The exemption covers the two continuous-time classes only, in items 8 and 10, T4 and T5 |
| 4 | adopted, through finding 1. T4 asserts that the declared pair and the default give the same fit |
| 5 | adopted. Item 9 says which registry tests pass both texts, and T4 has the control |
