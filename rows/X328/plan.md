# X328 plan: cap the covariates squared over n on the rows whose bias grows with it

Rev 2, 2026-12-24

Code is cited at cleverly-tmle `eccc61e2`. `interp` is `src/cleverly/validation/_interpretation.py`. "Licensed" means that the registry tells the user a study
measured the interval. The implementation waits for X326 Part B, which adds the axis this plan uses.

**In short.** Some intervals carry a bias that grows with p/sqrt(n), p the adjustment columns, and their registry rows bound only p/n, or nothing. Inside those rows the package licenses intervals that cover too
little at ordinary sizes. The worst are the limits of the value of the optimal rule (a licensed 95% upper limit covers .88 at n = 50,000 with 50 covariates) and the tilted intervals of a cross-fitted fit (a licensed 95% interval covers .90 at n = 4,000 with 20 covariates). Every such
row gets a cap on p^2/n at the largest value its own cells ran. The change only withdraws licenses: no estimate, standard error or interval moves, and no study runs.

## 0. What was checked, and sources

All numbers are in [drift.csv](evidence/drift.csv) and [pit.csv](evidence/pit.csv), written by the scripts beside it. **Drift** is the error of a number less the sample mean of its exact influence curve, in standard errors: the bias that
first-order theory leaves out, with the sampling noise cancelled. A drift of -.1 SE lowers one-sided 95% coverage by about .011.

| # | finding | evidence |
| --- | --- | --- |
| 1 | **The optimal rule.** The upper limit of `ey_optimal_rule` targets the value of the *true* rule, and the estimate falls short of it by the regret of the learned one. The drift follows p/sqrt(n): -.11 at n = 2,000 with 2 covariates (the cell), -.25 at 20,000 with 20, -.41 at 50,000 with 50, -.74 at 2,000 with 20 and -.79 at 8,000 with 40. The 95% upper limit at the default strengths covers .927, .921, .884, .802 and .791 (634, 3,046, 1,272, 754 and 598 draws; the registered study measured .937 in the cell at the same strengths, 20,000 draws). The second and third fits are licensed; p/n bars the last two | `optimal_drift.py`: cell S7 of `learned-rule-ovb-limits` with noise covariates, outcome model correct |
| 2 | **The tilt.** The 17 `missingness_tilt_interval` rows (`interp:3454`) bound neither p nor p/n, and their cells ran 2 covariates. With the study's own outcome learner (all pairwise products) and 10 folds, `ey1` at gamma 2: drift .45 at n = 1,000 with 10 covariates, .76 at 4,000 with 20 and .98 at 10,000 with 30. The licensed 95% intervals of the last two cover .902 (1,784 draws, error .007) and .896 (192 draws, error .022). At 1,000 with 10 the interval still covers .950 | `tilt_drift.py`, the study's law with noise covariates |
| 3 | With main terms only the same tilt drifts by .18 SE at p/sqrt(n) = 1 and still covers .94 to .97 | the same |
| 4 | An in-sample tilt at n = 4,000 with 20 covariates is not licensed: the width limit of the outcome model (`cap_tilt`, `interp:3954`) withdraws it | the same, column `licensed` |
| 5 | **The other cross-fitted ends** (`learned_rule` and its variants) drift toward the estimate by .14 to .27 of p/sqrt(n) at moderate overlap and up to .40 at weak overlap, with main terms, in the four fits past the p/n cap. Licensed fits at n = 50,000 with 50 covariates: .01 to .04 and .07 to .09. With pairwise products and 20,000 rows with 20 covariates the sign turns and both ends move outward by .20 | `ovb_drift.py`, fit `rule` |
| 6 | **The in-sample ends** (`_sg_rows`) move outward with main terms (.06 to .11 at p/sqrt(n) = 1, .17 to .20 at weak overlap) and inward with pairwise products (.04 to .05 at n = 8,000 with 8 covariates, licensed) | the same, fit `regime` |
| 7 | At zero strength the estimate itself has no drift that grows with p: at most .02 SE at p/sqrt(n) = 1 with main terms. One line of the file reads -.15 (`rule`, pairwise, 2,000 with 10) because of the probe and not the estimator: there the learned rule leaves 1.5% untreated, while the probe's target treats everyone. That fit's ends are not used in finding 5 | the same, `multiplier 0.0`; [plan-review.md](plan-review.md), finding 4 |
| 8 | The marginal bound drifts *outward*, by about .29 SD at n = 2,000 and .15 at 8,000 with 20 covariates | the registered study's own note, `tests/studies/marginal_bound_coverage.py:47` |
| 9 | **The global censored PIT test** rejects correct fits more often as p grows: .03 at n = 2,000 with 3 covariates (188 draws, both curves), .18 and .22 with 45 (116 draws, error .04). The study's ceiling is .075. The local test of the same fits goes the other way: .02 to .03, then 0 | `pit_size.py` |
| 10 | The study page of the learned-rule limits already says that "above n = 2,000 the covariate cap admits more covariates than the cells had" | `docs/technical-reference/method-evidence/learned-rule-ovb-limits.md`, Limitations |

No paper is cited: section 2 needs only expansions of quantities the package already documents (`docs/technical-reference/point-treatment-tmle.md:2765`, condition C8, for the regret; X326 plan section 2 for the ends).

**The scope file's reading changes.** It named the learned-rule limits as most likely, from a pilot whose noise was .04 to .05 SE. Measured without that noise, seven of those eight rows are mildly affected, the eighth is the worst of all, and the tilt rows, which it did not list, are second. It was right that most other rows are safe; the global PIT rows are not.

**Severity: S2.** A user reads that a study measured the interval, and it covers below its level at sizes people use. Nothing crashes and no number is wrong.

## 1. Scope

A row gets the axis `covariates_squared_per_row_max` when the number it licenses has a bias of second order in the nuisance errors.

| rows | p and n of the cells | cap on p^2/n | covariates allowed at n = 2,000; 8,000; 50,000 |
| --- | --- | ---: | --- |
| `ovb_limit`, `_lr_rows` (`interp:3280`), binary, 6 rows | 2 at 2,000 | .002 | 2; 4; 10 |
| the same, strata law, 2 rows | 3 at 2,000 | .0045 | 3; 6; 15 |
| `ovb_limit`, `_sg_rows` (`interp:2949`), 5 rows | 2 at 2,000 | .002 | 2; 4; 10 |
| `missingness_tilt_interval`, `_tilt_rows` (`interp:3454`), 17 rows | 2 at 1,000 (and at 4,000) | .004 | 2; 5; 14 |
| `censored_pit`, `_censored_pit_rows` (`interp:2386`), 2 rows | 3 at 2,000 | .0045 | 3; 6; 15 |
| `path_pit`, `_path_calibration_rows` (`interp:2696`), 4 rows | 7 at 2,000 (panel, 2 rows); 3 at 4,000 and at 8,000 (continuous time) | .0245; .00225 and .001125 | as its cells |

For the two continuous-time `path_pit` rows the cap is that of the power cells, because containment takes the smaller of the two kinds; their size cell ran 3 covariates at n = 2,000. The four `path_pit` rows were not probed: they run the same test as `censored_pit` on the same kind of curve, so the theory of section 2 covers them and the measurement does not.

The existing p/n caps stay. For n >= n_min they are implied by the new one, since p/n = sqrt((p^2/n)/n), and they still name the more familiar cause. The tilt rows get the p/n cap .002 too, so that every L2 row that licenses by measurement has both or a stated reason.

**Rows that do not change, each with its reason**

| rows | reason |
| --- | --- |
| `placebo`, `negative_control_outcome`, `subset`, `evalue_limit` | each reads an estimate over its standard error, or a fixed function of that interval. The remainder of the estimate is a product of two nuisance errors whose mean is zero for correct parametric fits (finding 7). A bias in p/sqrt(n) needs a squared error |
| `msm_bound_limit` | its drift is outward, so the limits cover more (finding 8) |
| `censored_pit_local`, `path_step` | a one-sided test on held-out rows of whether a regression predicts the residuals. More nuisance error makes the local test reject less (finding 9), and a rejection is its only verdict. `path_step` is the same kind of test and was not measured here |
| `reassignment` | bounded by `n_max` |
| `generated_outcome`, `plasmode` | exact at every size |
| X326's plain rows | capped by their own row |

**Refused or left out.** No learner is read: the nuisance standard forbids a key on a learner's settings. So a learner with many columns per covariate can still bring a drift inside the cap. With pairwise products the columns grow like p^2/2, so p^2/n <= .004 keeps
columns/sqrt(n) near .19 at 1,000 rows with 2 covariates and .73 at 100,000 with 20. The docs say so (section 7).
A correction of the bias is a new method. Wider caps need a study with more covariates: section 9.

**The estimate behind finding 1.** The support label of `ey_optimal_rule` (row `T46`, `_support_rows.py:1820`) has the same bias: its two-sided 95% interval covers .853 at n = 2,000 with 20 covariates and reads `supported`. That registry keys neither n nor p by design and
says so in its limits, X330 is about to split it, and any change there needs its own decision, so it is a row of its own, [X331](../X331/scope.md). It does not wait here, and nothing here waits for it.

## 2. Theory

Let d be the columns of a correct parametric nuisance fit. Its squared error is of order d/n, and a bias of that order is d/sqrt(n) standard errors.

- **Ends of the omitted-variable bound, cross-fitted.** sigma^2 is high by ||Q_hat - Q||^2 and nu^2 is low by ||alpha_hat - alpha||^2, so the end is off by s [ (nu/sigma) ||Q_hat - Q||^2 - (sigma/nu) ||alpha_hat - alpha||^2 ] / 2 toward or away from the estimate.
  The two parts have opposite signs. That is why main terms (equal d in both) leave a small inward drift and pairwise products in the outcome model alone turn it outward (finding 5).
- **Value of the optimal rule.** psi(d_hat) - psi(d_0) = -E[|b| 1{d_hat != d_0}] <= 0, b the blip. With a bounded density of b at 0 (margin exponent 1) this is of order ||b_hat - b||^2, so d/n. It has one sign and nothing offsets it.
- **Global PIT.** The test compares the mean of F_hat(T | W) <= t with t. An error e in the curve moves that share by a term in E[e], which vanishes for a correct cross-fitted model, and one in E[e^2], of order d/n. Over sqrt(n) that is a noncentrality that grows with d/sqrt(n).
- **Tilt.** psi_gamma = E[pi Q + (1 - pi) expit(logit Q + gamma)] is not linear in Q. Its error holds -(1 - pi) h''(Q) (Q_hat - Q)^2 / 2, with h the tilted risk, beside the usual products: the influence curve corrects h(Q_hat) to first order, and this is what is left. h is concave in Q for gamma > 0 and convex for gamma < 0, so a cross-fitted tilt drifts up for a positive gamma and down for a negative one, and not at 0.
  On the study's law with pairwise columns at n = 4,000 with 20 covariates the formula gives -.25, .49 and .86 SE at gamma -1, 1 and 2, and the measured drifts are -.24, .37 and .76. In sample the optimism of the fit turns the sign round.

**Why p^2/n.** At a fixed cap c on p^2/n and d proportional to p, the drift is at most a constant times sqrt(c) at every n. At a fixed cap on p/n it grows like sqrt(n).
**Why the cap of the cells.** With columns proportional to p, the drift at the cap does not grow with n. It is at most about that of the cells, whose coverage was measured, when the learner has no more columns per covariate than theirs. For a learner with more columns, such as splines, the cap stops the growth with n and does not fix the level. The other axes of a row follow the same rule. `check_scope_containment` enforces it on the 6 PIT rows only, because it needs size and power cells. The 30 coverage rows have neither, so the test "the cap equals the cells" of section 4 is their only guard.
**What the cap does not hold.** The studies' own outcome learner has all pairwise products, (p + 1)(p + 2)/2 columns for a tilt. At a fixed p^2/n its columns over sqrt(n) grow like sqrt(n), and so does the drift, slowly: section 2a gives its size.

**Linear remainder.** The form does not arise. No reduced regression is fitted on an estimated index, and no interval changes status.

## 2a. Early challenge

**1. Can it work at all?** The cap must bring the drift back to that of the cells, at a size that no cell ran. It does: the optimal rule with 4 covariates at n = 8,000 and 6 at 20,000 (p^2/n = .002 and .0018) drifts by -.08 and -.07 SE, against -.11 in the cell, and its 95% upper limit covers .936 and .932, against .927. With the study's own pairwise learner the learned-rule ends at n = 20,000 with 6 covariates drift by .01 to .02, and the tilt at gamma 2 by .04 at 4,000 rows with 4 covariates and .10 at 50,000 with 14, against .03 in the cell and .76 at 4,000 with 20. Its interval covers .955 and .928 there (828 and 428 draws, errors .007 and .013); a drift of .10 explains about .001 of a two-sided loss, so the second reading is within two errors of what the drift predicts. A version that knew the truth (oracle nuisances) has no drift, so the cap needs to do no more than hold d/sqrt(n) at the cells' value.

**2. Which routes reach the code?** One comparison in `CalibrationScope.mismatches`, reached through `resolve`, `limit_causes`, `studied_tilts` and the plain-word mismatches.

| route | state |
| --- | --- |
| folds, 5 and 10; stacked and fold-evaluated reports | covered: each is a row, tested at its cap (section 4) |
| repeats | `learned_rule+split_mean` covered (5 splits); the tilt has no repeats row |
| clusters | refused already: no affected row covers them |
| weights | the four `+weighted` tilt rows: n counts rows, as for p/n and `n_min`. A heavily weighted fit has fewer effective rows than its cap reads. Untouched, and stated in the docs |
| missing outcomes | n counts all rows, as the cells recorded it |
| refits (`benchmark`, contour, refutation) | untouched: they license no limit |
| stored copies | a bound holds the reading it was made with; a loaded result asks the registry again. Covered by a test that pickles a fit and reads it |
| contrasts | covered: `learned_rule+rule_contrast`, tilt `contrast` and `ratio` |
| robustness value | covered: `rva_reading` asks the same row |
| tipping gamma on the interval (`tipping_gamma(use_ci=True)`) | covered: it asks the same row through `tipping_claim` and `studied_tilts` |
| empty cells, unconverged fits | untouched: the estimate's own label and the refusals act before the registry |

**3. Which input would break the rule?** Tried: weak overlap (finding 5), pairwise products (findings 2, 5, 6), n from 1,000 to 50,000, p from 2 to 90. The input that still strains it is the studied pairwise learner, or a richer one, in a very large sample, since the registry may not read the learner. The
second is rounding: (3/2,000)^2 x 2,000 is .0045000000000000005 in floating point, so without slack the strata and PIT cells leave their own rows, and `ovb_limit_default_level.scope_fault` would call a registered study out of scope. The slack is therefore required: relative 1e-9, as `_design_width._TOLERANCE`, in one helper that `mismatches` and the plain-word mismatches both call. Section 4 tests every (p, n) on a cap up to 100,000 rows.

**4. What ends the row?** The cap is the wrong instrument, and the row stops, if at the cap and up to 100,000 rows either (a) a learner with columns proportional to p drifts by more than the same learner does at the cell's n and p, beyond Monte Carlo error, or (b) the studied pairwise learner drifts by more than .3 SE on a two-sided interval (about .01 of coverage) or by .1 SE more than its cell on a one-sided limit. If X326 drops its axis, this row adds it instead; that does not end it.

## 3. Code

1. `CalibrationScope.covariates_squared_per_row_max` comes from X326 Part B with its entries in `mismatches`, the plain-word mismatches, `describe` and `plain_scope`. The slack of section 2a is required; this row adds it if Part B has none.
2. `_lr_rows`, `_sg_rows`, `_tilt_rows`, `_censored_pit_rows` and the `path_pit` half of `_path_calibration_rows` set the caps of section 1, each written as p**2 / n of its cells beside the comment that names them. `evalue_limit` shares `_sg_scope`, so the cap goes in at the `ovb_limit` call and not in the shared helper.
3. `_tilt_rows` also sets `covariates_per_row_max=2 / 1000`.
4. The tilt's note on a descriptive interval names the cause when the covariates are the only one: "more covariates for the rows than the study ran". Today `studied_tilts` returns `None` there and the generic sentence prints.
5. Sentences: each affected row says "with at most <p> adjustment covariates at n = <n>, and more only as the square root of n". For the optimal rule it adds that the regret grows with the covariates.
6. The comment at `_TILT_THEORY` says why a tilt has a squared remainder.

## 4. Tests

| rule | witness | mutation control |
| --- | --- | --- |
| each capped row | the declared fit of every cell stays licensed; a fit inside every other axis and past the cap is descriptive and names it (n = 20,000, p = 20: p/n passes on the `ovb_limit` rows, p^2/n does not) | drop the axis from each row in turn |
| the cap equals the cells | recomputed from the recorded configurations: `cells.csv` for `_sg_rows`, a declared fit for the others. Required: it is the only containment guard of the 30 coverage rows | raise each cap by 1% |
| at the cap | every integer p with p^2/n equal to the cap, n up to 100,000, is licensed; p + 1 is not. The cells' own (p, n) are named cases, 3 at 2,000 first | drop the slack |
| no row is left out | every L2 row that is not exact has the cap, an `n_max`, or an entry in a reasons table in the test, one line each from section 1. The table fails when it names a row that has the cap | delete an entry; add a stale one |
| the tilt end to end | a cross-fitted fit with 10 covariates at n = 5,000 (p/n .002 passes, p^2/n .02 does not) prints the note at gamma 1, in the tilt and in the tipping gamma on its interval, and one with 2 covariates does not | drop the p^2/n cap alone |
| optimal rule end to end | n = 8,000 with 5 covariates descriptive, with 4 licensed, for the limit and the robustness value | |
| a stored fit | pickled and read again, the same reading | |
| numbers | the limits and tilted intervals of every fit above equal main's bit for bit | |

`tests/unit/test_missingness_tilt_interval_registry.py`, `test_learned_rule_ovb_limits_registry.py`, `test_sensitivity_limit_coverage_registry.py`, `test_survival_calibration_continuous_registry.py` and `test_longitudinal_calibration_registry.py` gain the axis in their widening lists. No threshold or allow-list is loosened.

## 5. Studies

None. A cap only withdraws a license, and every fit that stays licensed was licensed before. No registered result moves, so nothing reruns and `recorded-before.md` gains nothing. The probes are planning evidence, not a registered study: no row cites them.

## 6. Plots and assessment

No new estimator, engine, target, estimand, result class, support key, reason code or sweep kind.

| reader | after |
| --- | --- |
| tilt curve and its tipping point; the figure of a bound | supported: more fits carry the existing descriptive note |
| combined report, `robustness_value()`, `to_dict()` | supported: `limit_licensed`, `rva_limit_licensed` and the tilt's `descriptive` follow the row |
| censored PIT and path PIT reports | supported: a fit past the cap reads descriptive, as one past p/n does now |
| contour, benchmark, `sensitivity_elements` | unchanged: they hold no limit |
| refutation, validation, positivity, marginal bound, E-value | unchanged: their rows do not change |

## 7. Docs

- `docs/technical-reference/validation-methods.md`: the axes of a `CalibrationScope`; the `ovb_limit` paragraphs (the caps, and why); "Targeted missingness tilt" (the caps, the squared remainder, the drift by gamma), and a row in its table of readings.
- `docs/technical-reference/validation-methods.md:2057` states the learned-rule caps, and changes with the paragraphs above.
- `docs/technical-reference/method-evidence/`: `learned-rule-ovb-limits.md` (its limitation of finding 10 is resolved), `missingness-tilt.md` (with the drift at the cap), the pages of `ovb-limit-coverage` and `ovb-limit-default-level`, `survival-calibration-continuous.md` (`:228` says 30 covariates at n = 20,000 are covered; the cap allows 9),
  and `longitudinal-calibration.md` (`:226` joins the global and the per-step readings under one cap; only the global one changes, so the row splits, and `:228-229` say "as above").
- `docs/technical-reference/continuous-time-longitudinal.md:325` and `continuous-time-survival.md`: what the global readings cover. `survival-calibration-local.md` stays.
- `docs/user-guide/sensitivity.md`: the covariates join the two lists of what makes an interval descriptive (`:485-490` for bounds, `:566-580` for tilts), with one sentence. With many covariates for the rows these intervals are not covered by a study, and a rich outcome model makes it worse, which users check with the validation tools.
- Tutorials: `plots.ipynb` and `population-impact.ipynb` tilt with `arm_gamma`, which is descriptive already; `survey-nonresponse.ipynb`, `treatment-rules.ipynb` and `conditional-effects.ipynb` are run again where the note changes.
- The roadmap has no X328 section.

## 8. Order and dependencies

1. The independent challenge of this plan, then its fixes.
2. X326 Part B merges (the axis).
3. One cleverly-tmle PR: code, tests, docs.

X329 edits the label of learned-rule estimates and the page of the same study. It is not a dependency. Whichever lands second merges main.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| The tilt rows then cover few real analyses: 2 covariates at 1,000 rows, 6 at 10,000. Accept that? | Yes. It is what the study ran, and the other rows are as narrow. The interval still prints, with a note |
| Widen the rows with a study of 10 to 20 covariates? | Yes, as a row of its own after this one, tilt first. It declares the columns of its outcome learner, because they and not p drive the drift |
| Use one looser cap, such as X326's .05, on all rows? | No. At .05 the optimal rule drifts by .41 SE (n = 50,000 with 50 covariates). At .1 the tilt with the study's own learner drifts by .45 to .76 |
| Is `T46`'s label in this row? | No: [X331](../X331/scope.md) |
