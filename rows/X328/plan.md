# X328 plan: cap the covariates and the columns, squared over n, on the rows whose bias grows with them

Rev 7, 2026-12-25

Code is cited at cleverly-tmle `eccc61e2`. `interp` is `src/cleverly/validation/_interpretation.py`. "Licensed" means that the registry tells the user a study
measured the interval. X326 Part B is merged (cleverly-tmle `467d1647`) with both axes that this plan uses.

**In short.** Some intervals carry a bias that grows with p/sqrt(n), p the adjustment columns, and their registry rows bound only p/n, or nothing. Inside those rows the package licenses intervals that cover too
little at ordinary sizes. The worst are the limits of the value of the optimal rule (a licensed 95% upper limit covers .88 at n = 50,000 with 50 covariates) and the tilted intervals of a cross-fitted fit (a licensed 95% interval covers .90 at n = 4,000 with 20 covariates). Every such
row gets a cap on p^2/n at the largest value its own cells ran, and one on d^2/n, d the columns that its models build, where the package counts them. The change only withdraws licenses: no estimate, standard error or interval moves, and no study runs.

## 0. What was checked, and sources

All numbers are in [drift.csv](evidence/drift.csv) and [pit.csv](evidence/pit.csv), written by the scripts beside it. **Drift** is the error of a number less the sample mean of its exact influence curve, in standard errors: the bias that
first-order theory leaves out, with the sampling noise cancelled. A drift of -.1 SE lowers one-sided 95% coverage by about .011.

| # | finding | evidence |
| --- | --- | --- |
| 1 | **The optimal rule.** The upper limit of `ey_optimal_rule` targets the value of the *true* rule, and the estimate falls short of it by the regret of the learned one. The drift follows p/sqrt(n): -.10 at n = 2,000 with 2 covariates (the cell), -.25 at 20,000 with 20, -.41 at 50,000 with 50, -.74 at 2,000 with 20 and -.79 at 8,000 with 40. The 95% upper limit at the default strengths covers .933, .921, .884, .802 and .791 (1,684, 3,046, 1,272, 754 and 598 draws; the registered study measured .937 in the cell at the same strengths, 20,000 draws). The second and third fits are licensed; p/n bars the last two. The upper end, with its estimated scale, drifts as the estimate does (section 2a) | `optimal_drift.py`: cell S7 of `learned-rule-ovb-limits` with noise covariates, outcome model correct |
| 2 | **The tilt.** The 17 `missingness_tilt_interval` rows (`interp:3454`) bound neither p nor p/n, and their cells ran 2 covariates. With the study's own outcome learner (all pairwise products) and 10 folds, `ey1` at gamma 2: drift .45 at n = 1,000 with 10 covariates, .76 at 4,000 with 20 and .98 at 10,000 with 30. The licensed 95% intervals of the last two cover .902 (1,784 draws, error .007) and .896 (192 draws, error .022). At 1,000 with 10 the interval still covers .950 | `tilt_drift.py`, the study's law with noise covariates |
| 3 | With main terms only the same tilt drifts by .18 SE at p/sqrt(n) = 1 and still covers .94 to .97 | the same |
| 4 | An in-sample tilt at n = 4,000 with 20 covariates is not licensed: the width limit of the outcome model (`cap_tilt`, `interp:3954`) withdraws it | the same, column `licensed` |
| 5 | **The other cross-fitted ends** (`learned_rule` and its variants) drift toward the estimate by .14 to .27 of p/sqrt(n) at moderate overlap and up to .40 at weak overlap, with main terms, in the four fits past the p/n cap. Licensed fits at n = 50,000 with 50 covariates: .01 to .04 and .07 to .09. With pairwise products and 20,000 rows with 20 covariates the sign turns and both ends move outward by .20 | `ovb_drift.py`, fit `rule` |
| 6 | **The in-sample ends** (`_sg_rows`) move outward with main terms (.06 to .11 at p/sqrt(n) = 1, .17 to .20 at weak overlap) and inward with pairwise products (.04 to .05 at n = 8,000 with 8 covariates, licensed) | the same, fit `regime` |
| 7 | At zero strength the estimate itself has no drift that grows with p: at most .02 SE at p/sqrt(n) = 1 with main terms. One line of the file reads -.15 (`rule`, pairwise, 2,000 with 10) because of the probe and not the estimator: there the learned rule leaves 1.5% untreated, while the probe's target treats everyone. That fit's ends are not used in finding 5 | the same, `multiplier 0.0`; [plan-review.md](plan-review.md), finding 4 |
| 8 | The marginal bound drifts *outward*, by about .29 SD at n = 2,000 and .15 at 8,000 with 20 covariates | the registered study's own note, `tests/studies/marginal_bound_coverage.py:47` |
| 9 | **The global censored PIT test** rejects correct fits more often as p grows: .03 at n = 2,000 with 3 covariates (188 draws, both curves), .18 and .22 with 45 (116 draws, error .04). The study's ceiling is .075. Between them it does not: .02 and .03 with 10 covariates (162 draws), .01 and .04 with 20 (168). The p/n cap of today already bars the fits with 10 or more, so no failure was seen inside the old scope. The local test of the same fits goes the other way: .02 to .03, then 0 | `pit_size.py` |
| 10 | The study page of the learned-rule limits already says that "above n = 2,000 the covariate cap admits more covariates than the cells had" | `docs/technical-reference/method-evidence/learned-rule-ovb-limits.md`, Limitations |

No paper is cited: section 2 needs only expansions of quantities the package already documents (`docs/technical-reference/point-treatment-tmle.md:2765`, condition C8, for the regret; X326 plan section 2 for the ends).

**The scope file's reading changes.** It named the learned-rule limits as most likely, from a pilot whose noise was .04 to .05 SE. Measured without that noise, seven of those eight rows are mildly affected, the eighth is the worst of all, and the tilt rows, which it did not list, are second. It was right that most other rows are safe. The global PIT rows are capped as a precaution.

**Severity: S2.** A user reads that a study measured the interval, and it covers below its level at sizes people use. Nothing crashes and no number is wrong.

## 1. Scope

**Two axes, not one.** Theory puts the bias in d, the columns of a nuisance model, and p only stands in for it. X326 Part B added `FitConfiguration.fitted_columns` and the axis `columns_squared_per_row_max`, which reads d as a condition of
the theory and no learner's class or name in a verdict. A learner known to build no columns, such as a tree, answers to the covariate cap alone, and one whose columns cannot be counted is refused. Without this axis a cross-fitted tilt with 83 columns at 1,000 rows and 2 covariates stays licensed
(`test_missingness_tilt_interval_registry.py` asserted it on main), and the studied pairwise learner drifts by .11 SE at 100,000 rows with 20 covariates. With it, the drift of that learner stops growing (section 2a).

A row gets the axis `covariates_squared_per_row_max` when the number it licenses has a bias of second order in the nuisance errors.

| rows | p and n of the cells | cap on p^2/n | covariates allowed at n = 2,000; 8,000; 50,000 | d of the cells | cap on d^2/n |
| --- | --- | ---: | --- | --- | ---: |
| `ovb_limit`, `_lr_rows` (`interp:3280`), binary, 5 rows | 2 at 2,000 | .002 | 2; 4; 10 | 5 | .0125 |
| the same, `intermediate+learned_rule` | 2 at 2,000 | .002 | 2; 4; 10 | 9 | .0405 |
| the same, strata law, 2 rows | 3 at 2,000 | .0045 | 3; 6; 15 | 9 | .0405 |
| `ovb_limit`, `_sg_rows` (`interp:2949`), `response`, `regime`, `msm` | 2 at 2,000 | .002 | 2; 4; 10 | 5 | .0125 |
| the same, `intermediate` | 2 at 2,000 | .002 | 2; 4; 10 | 9 | .0405 |
| the same, `shift` | 2 at 2,000 | .002 | 2; 4; 10 | not counted for a dose | none |
| `missingness_tilt_interval`, `_tilt_rows` (`interp:3454`), 17 rows | 2 at 1,000 (and at 4,000) | .004 | 2; 5; 14 | 5 | .025 |
| `censored_pit`, `_censored_pit_rows` (`interp:2386`), 2 rows | 3 at 2,000 | .0045 | 3; 6; 15 | not counted | none |
| `path_pit`, `_path_calibration_rows` (`interp:2696`), 4 rows | 7 at 2,000 (panel, 2 rows); 3 at 4,000 and at 8,000 (continuous time) | .0245; .00225 and .001125 | as its cells | not counted | none |

d leaves out the intercept and the treatment's own column, and counts its products: two covariates and the treatment with all pairwise products give 5, and 9 with an intermediate or a third covariate. A main-terms fit has d = p, so the covariate cap always binds first for it. With all pairwise products the column cap allows 2 covariates
at 2,000 rows, 3 at 8,000 and 5 at 50,000 on a cap of .0125. `fitted_columns` also counts the response and the intermediate model, which X326's rows never meet and these rows do. The count is defined for a point treatment with arms. The dose row and the PIT rows therefore keep the covariate caps alone, and the docs say so.

For the two continuous-time `path_pit` rows the cap is that of the power cells, because containment takes the smaller of the two kinds; their size cell ran 3 covariates at n = 2,000. The four `path_pit` rows were not probed: they run the same test as `censored_pit` on the same kind of curve, so the theory of section 2 covers them and the measurement does not.

**The PIT rows still hold a failing fit.** Size law C at n = 2,000 has 3 covariates and sits on the cap. With 42 bounded functions of them added to its Cox models, so 45 columns and a correct model, the global test rejects .15 (survival) and .18 (censoring) of 387 fits, against a ceiling of .075 ([pit-basis.csv](evidence/pit-basis.csv), `pit_size.py` with `BASIS=1`). Such a fit is licensed and prints `passed=False`. The library counts no columns of a hazard model, so the row sentence and the docs state this, and [X344](../X344/scope.md) asks for the count.
The covariate cap alone is a precaution for the main-terms learner: its failing fit has p^2/n = 1. Inside the old p/n cap that needs about 440,000 rows with 670 covariates, and the fit with p^2/n = .2, which stands for 89,000 rows with 133, passes. The rows take the cap because the other rows follow the same rule and the size cells ran no larger value. It costs plausible fits: 9 covariates instead of 30 at 20,000 rows, 6 instead of 12 at 8,000. For main terms the docs must not say that the PIT rows were wrong before.

The existing p/n caps stay. For n >= n_min they are implied by the new one, since p/n = sqrt((p^2/n)/n), and they still name the more familiar cause. The tilt rows get the p/n cap .002 too, so that every L2 row that licenses by measurement has both or a stated reason.

**Rows that do not change, each with its reason**

| rows | reason | basis |
| --- | --- | --- |
| `placebo`, `negative_control_outcome`, `subset`, `evalue_limit`, point treatment | each reads an estimate over its standard error, or a fixed function of that interval. The remainder of the estimate is a product of two nuisance errors. For correct parametric fits the outcome error is a sum of outcome residuals, with mean zero given treatment and covariates, and the mechanism error depends only on those, so the product has mean zero to first order. A bias in p/sqrt(n) needs a squared error | derived, and measured (finding 7) |
| the survival and longitudinal rows of the same instruments | the same argument | by analogy |
| `msm_bound_limit` | its drift is outward, so the limits cover more. A wrong quantile gives a larger upper bound by construction (`validation-methods.md`, "Marginal sensitivity model bounds"), and for a binary outcome the closed form is concave (upper) or convex (lower) in the fitted risk | derived, and measured (finding 8) |
| `censored_pit_local` | a one-sided test on held-out rows of whether a regression predicts the residuals. More nuisance error makes it reject less, and a rejection is its only verdict | measured (finding 9) |
| `path_step` | the same kind of test. Its study rejects 0 to .024 at 8,000 rows with few covariates | by analogy |
| `reassignment` | bounded by `n_max` | derived |
| `generated_outcome`, `plasmode` | exact at every size | derived |
| X326's plain rows | capped by their own row | that row |

**Refused or left out.** The dose row and the PIT rows can still hold a model with many columns per covariate. Their sentences and the docs say so (section 7), and [X344](../X344/scope.md) asks for the count. That the ends of the dose bound drift then rests on the theory of section 2 and was not run.
A correction of the bias is a new method. Wider caps need a study with more covariates: section 9.

**The estimate behind finding 1.** The support label of `ey_optimal_rule` (row `T46`, `_support_rows.py:1820`) has the same bias: its two-sided 95% interval covers .853 at n = 2,000 with 20 covariates and reads `supported`. That registry keys neither n nor p by design and
says so in its limits, X330 is about to split it, and any change there needs its own decision, so it is a row of its own, [X331](../X331/scope.md). It does not wait here, and nothing here waits for it.

## 2. Theory

Let d be the columns of a correct parametric nuisance fit. Its squared error is of order d/n, and a bias of that order is d/sqrt(n) standard errors.

- **Ends of the omitted-variable bound, cross-fitted.** sigma^2 is high by ||Q_hat - Q||^2 and nu^2 is low by ||alpha_hat - alpha||^2, so the end is off by s [ (nu/sigma) ||Q_hat - Q||^2 - (sigma/nu) ||alpha_hat - alpha||^2 ] / 2 toward or away from the estimate.
  The two parts have opposite signs. That is why main terms (equal d in both) leave a small inward drift and pairwise products in the outcome model alone turn it outward (finding 5).
- **Value of the optimal rule.** psi(d_hat) - psi(d_0) = -E[|b| 1{d_hat != d_0}] <= 0, b the blip. For a correct parametric fit with overlap and a bounded density f of b at 0, it is about f(0) times the mean squared error of b_hat at the boundary b = 0, over 2, so of order d/n. A small L2 error alone does not give this rate. The regret has one sign and nothing offsets it.
- **Global PIT.** The test is a Wald test on the masses of merged bins of F_hat(T | W), censoring-weighted, against those of a uniform. Each mass is a difference of shares, the mean of F_hat(T | W) <= t. An error e in the curve moves a share by a term in E[e], which has mean zero over the training sample for a correct cross-fitted model (not given that sample), and by one in E[e^2], of order d/n. Over sqrt(n) that is a noncentrality that grows with d/sqrt(n).
- **Tilt.** psi_gamma = E[pi Q + (1 - pi) expit(logit Q + gamma)] is not linear in Q. Its error holds -(1 - pi) h''(Q) (Q_hat - Q)^2 / 2, with h the tilted risk, beside the usual products: the influence curve corrects h(Q_hat) to first order, and this is what is left. h is concave in Q for gamma > 0 and convex for gamma < 0, so a cross-fitted tilt drifts up for a positive gamma and down for a negative one, and not at 0.
  On the study's law with pairwise columns at n = 4,000 with 20 covariates the formula gives -.25, .49 and .86 SE at gamma -1, 1 and 2, and the measured drifts are -.24, .37 and .76. In sample the optimism of the fit turns the sign round.

**Why p^2/n.** At a fixed cap c on p^2/n and d proportional to p, the drift is at most a constant times sqrt(c) at every n. At a fixed cap on p/n it grows like sqrt(n).
**Why the cap of the cells.** With columns proportional to p, the drift at the cap does not grow with n. It is at most about that of the cells, whose coverage was measured, when the learner has no more columns per covariate than theirs. For a learner with more columns, such as splines, the cap stops the growth with n and does not fix the level. The other axes of a row follow the same rule. `check_scope_containment` enforces it on the 6 PIT rows only, because it needs size and power cells. The 30 coverage rows have neither, so the test "the cap equals the cells" of section 4 is their only guard.
**Why the columns too.** With all pairwise products d grows like p^2/2, so at a fixed p^2/n the drift of the tilt grows like sqrt(n): .11 to .12 SE at 100,000 rows with 20 covariates. A cap on d^2/n stops the growth of the drift with n. The level still depends on which model holds the columns: d is the largest count of any model, and the cells built 5 columns in the outcome model but 2 in the treatment model, so a wide treatment model beside a main-terms outcome model loses the offset of the two parts. With all degree-2 terms in the treatment model at 3,000 rows and 2 covariates the learned rule's ends at .274 drift by .15 (.02) at weak overlap, against .05 and .06 in the cell, and by .05 at moderate overlap. The 95% limits still cover .946 to .967 ([plan-review.md](plan-review.md), repeat review of rev 6), and at 20,000 rows the drift is .02 to .03.
**What the caps do not hold.** A learner with no counted columns, such as a forest, whose error does not follow d. That is the rate condition of every row, and X341 asks it for the bounds with no feature, and its owner was asked to take the learned-rule and tilt rows too.

**Linear remainder.** The form does not arise. No reduced regression is fitted on an estimated index, and no interval changes status.

## 2a. Early challenge

**1. Can it work at all?** The cap must bring the drift back to that of the cells, at a size that no cell ran. It does up to 100,000 rows, the largest size run: the optimal rule with 4 covariates at n = 8,000 and 6 at 20,000 (p^2/n = .002 and .0018) drifts by -.08 and -.07 SE, against -.10 in the cell, and its 95% upper limit covers .936 and .932, against .933. With the study's own pairwise learner the learned-rule ends at n = 20,000 with 6 covariates drift by .01 to .02, and the tilt at gamma 2 by .04 at 4,000 rows with 4 covariates and .10 at 50,000 with 14, against .03 in the cell and .76 at 4,000 with 20. Its interval covers .955 and .928 there (828 and 428 draws, errors .007 and .013); a drift of .10 explains about .001 of a two-sided loss, so the second reading is within two errors of what the drift predicts. A version that knew the truth (oracle nuisances) has no drift, so the caps need to do no more than hold d/sqrt(n) at the cells' value. The covariate cap does that for columns proportional to p, and the column cap for any counted learner ([drift-columns.csv](evidence/drift-columns.csv), read in question 4).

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

**3. Which input would break the rule?** Tried: weak overlap (finding 5 and question 4), pairwise products (findings 2, 5, 6 and question 4), n from 1,000 to 100,000, p from 2 to 90. The input that strained the covariate cap was the studied pairwise learner in a very large sample, which the column cap now refuses. The
second is rounding: (3/2,000)^2 x 2,000 is .0045000000000000005 in floating point, so without slack the strata and PIT cells leave their own rows, and `ovb_limit_default_level.scope_fault` would call a registered study out of scope. The slack is therefore required, and X326 shipped it: `exceeds_studied`, relative 1e-9, in `mismatches` and the plain-word mismatches. Section 4 tests every (p, n) on a cap up to 100,000 rows.

**4. What ends the row?** The cap is the wrong instrument, and the row stops, when one of these comparisons fails at the cap, at any size up to 100,000 rows.

- **(a) Columns proportional to p.** The drift exceeds that of the same learner at the cell's n and p by more than 2 Monte Carlo errors of the difference and by more than .1 SE. A two-sided interval is read by the size of its drift, and a one-sided limit in the direction that loses coverage (a lower end too high, an upper end too low).
- **(b) The studied pairwise learner past the column cap** (kept as the evidence for that cap). The drift exceeds .3 SE on a two-sided interval (about .01 of coverage), or exceeds that of its cell by .1 SE in the direction that loses coverage on a one-sided limit.
- **(c) The global PIT, with the study's main-terms learner.** It rejects a correct fit at more than .075, the study's ceiling. A wider learner fails this at the cap (section 1), and its columns are not counted yet.

A comparison is inconclusive, and needs more draws, while 2 Monte Carlo errors reach past its limit: .1 SE of excess for (a), the stated limits for (b) and (c). An inconclusive one is not a pass. The .1 SE for (a), the 2 errors and criterion (c) were written after the fits of rev 4 were run; the limits of (b) stood before them. That (a) needs both the 2 errors and the .1 SE was written after the fits at the column cap. Read by 2 errors alone, the in-sample regime at weak overlap fails at four ends at .274, by .014 to .020 SE (2.8 to 4.5 errors). An excess of .02 SE costs about .002 of one-sided coverage, so it moves no cap.

None of the probed fits stops the row. Every number is in [drift.csv](evidence/drift.csv), [drift-columns.csv](evidence/drift-columns.csv) [pit.csv](evidence/pit.csv) and [pit-basis.csv](evidence/pit-basis.csv); an error is in brackets. The tilt's cell has 1,000 rows and the others' 2,000, all with 2 covariates. The bound ends are read at the stronger strength, .274, on a law with 2 signal covariates (`signal` 2 in the file).

| rule | fit | reading | in the cell | at the cap | draws at the cap | result |
| --- | --- | --- | ---: | ---: | ---: | --- |
| a | tilt, 10 folds, main terms | gamma 2 | .021 (.003) | .014 (.002) at 100,000 with 20 | 96 | holds |
| a | tilt, in sample, main terms | gamma 2 | -.035 (.002) | -.010 (.002) at 100,000 with 20 | 87 | holds |
| a | optimal rule | upper end at .0305; at .274 | -.088 (.011); -.072 (.011) | -.086 (.017); -.070 (.018) at 100,000 with 14 | 177 | holds |
| a | learned rule, main terms | lower; upper | .011 (.003); -.017 (.003) | .008 (.004); -.003 (.004) at 100,000 with 14 | 33 | holds |
| a | the same, weak overlap | lower; upper | .043 (.006); -.046 (.007) | .015 (.005); -.017 (.005) at 100,000 with 14 | 48 | holds |
| a | in-sample regime, main terms | contrast, lower; upper | -.000 (.002); .003 (.002) | -.001 (.001); .003 (.002) at 100,000 with 14 | 102 | holds |
| b | tilt, 10 folds, pairwise | gamma 2 | .032 (.004) | .109 (.007) at 100,000 with 20 | 48 | under .3 |
| b | tilt, in sample, pairwise | gamma 2 | -.044 (.003) | -.123 (.006) at 100,000 with 20 | 66 | under .3 |
| b | learned rule, pairwise | lower; upper | .007 (.003); -.016 (.004) | -.047 (.006); .034 (.006) at 100,000 with 14 | 39 | both ends move outward |
| b | the same, weak overlap | lower; upper | .052 (.008); -.063 (.009) | -.023 (.006); .027 (.005) at 100,000 with 14 | 60 | both ends move outward |
| b | in-sample regime, pairwise | contrast, lower; upper | .008 (.002); -.006 (.002) | .049 (.004); -.034 (.004) at 100,000 with 14 | 84 | inward by .04 at most, under .1 |
| b | the same, weak overlap | contrast, lower; upper | -.011 (.004); .009 (.004) | .025 (.005); -.040 (.004) at 100,000 with 14 | 120 | inward by .05 at most, under .1 |
| c | censored PIT, 3 covariates at 2,000 | survival; censoring | the cap is the cell | .032 (.013); .032 (.013) | 188 | under .075 |
| c | 20 covariates at 2,000, p^2/n = .2, far past the cap | the same | | .006 (.006); .042 (.015) | 168 | under .075 |

**The pairwise learner at both caps**, 100,000 rows, read by rule (a). The covariate and column counts are 7 and 35 for the bounds (d^2/n .01225 of .0125) and 8 and 44 for the tilt (.0194 of .025).

| fit | reading | in the cell | at the column cap | draws | result |
| --- | --- | ---: | ---: | ---: | --- |
| tilt, 10 folds | gamma 2 | .032 (.004) | .028 (.002) | 152 | holds |
| tilt, in sample | gamma 2 | -.044 (.003) | -.022 (.002) | 184 | holds |
| optimal rule | upper end at .0305; at .274 | -.099 (.006); -.077 (.006) | -.038 (.017); -.014 (.020) | 80 | holds |
| learned rule | lower; upper | .007 (.003); -.016 (.004) | -.006 (.002); .012 (.002) | 140 | outward, holds |
| in-sample regime | contrast, lower; upper | .008 (.002); -.006 (.002) | .011 (.001); -.011 (.001) | 264 | holds: .003 and .005 (errors .002) more, under .1 |
| the learned rule, weak overlap | lower; upper | .052 (.008); -.063 (.009) | .005 (.004); -.002 (.004) | 100 | holds |
| in-sample regime, weak overlap | contrast, lower; upper | -.011 (.004); .009 (.004) | .006 (.002); -.010 (.002) | 352 | the change is .02 at most (4.5 errors), under .1 |

Every size is that of the cell or smaller, apart from the in-sample regime at moderate overlap, which is larger by .005 at most. At weak overlap that fit changes direction: its ends drift outward in the cell and inward at the cap.

- **Licensing.** These fits measure drift and not coverage: the draws at the cap are too few for coverage. The bound fits in the cell, mostly, and the main-terms in-sample tilts are descriptive on main for another axis (fewer events than the study's cells, or an outcome model whose width the package cannot read).
- **In-sample regime, main terms, weak overlap.** Not in the files: the last repeat review in [plan-review.md](plan-review.md) read contrast ends of -.011 and .015 in the cell and -.008 and .007 at the cap, which holds.
- **Sizes between.** The optimal rule and the tilt were also read at 4,000 to 50,000 rows (question 1), and the learned rule at 20,000.
- **Not probed, by analogy.** Of `_lr_rows`: the strata, intermediate, split-mean, rule-contrast and stacked-report rows. Of `_sg_rows`: the policy, MSM and `response` rows. Of `_tilt_rows`: the contrast, ratio, conditional, natural-course, `par`, weighted and `cv_evaluation` rows. Each shares the theory of its group. Also `path_pit`; the PIT at the cap above 2,000 rows, where one fit takes minutes; the optimal rule at 100,000 rows with 14 covariates and all pairwise columns, which the column cap refuses ([plan-review.md](plan-review.md) has -.087 (.030) at 50,000 with 10).


## 3. Code

1. Both axes, their slack and their entries in `mismatches`, the plain-word mismatches and `describe` come from X326 Part B. `fitted_columns` gains the response and intermediate models.
2. `_lr_rows`, `_sg_rows`, `_tilt_rows`, `_censored_pit_rows` and the `path_pit` half of `_path_calibration_rows` set the caps of section 1, each written as p**2 / n and d**2 / n of its cells beside the comment that names them. `evalue_limit` shares `_sg_scope`, so the cap goes in at the `ovb_limit` call and not in the shared helper.
3. `_tilt_rows` also sets `covariates_per_row_max=2 / 1000`.
4. The tilt's note on a descriptive interval names the cause: more covariates for the rows than the study ran, more columns, or columns that cannot be counted. `StudiedTilts` gains `crowding`, set by `studied_tilts` when the row covers the fit apart from its gamma, its level and these caps, and `TiltCauses` carries it. So the
   tilt's summary, the figure of one estimand and the tipping row of the combined report, which already read these two, all get it with no field of their own. The gamma and the level still print beside it.
   An in-sample outcome model past its width limit is past the column cap too, or cannot be counted. There the width sentence, which says why that matters in sample, stands alone (`without_columns`), on the tilts and the bounds. The reading is descriptive either way.
5. Sentences: each affected row says "with at most <p> adjustment covariates at n = <n>, and more only as the square root of n". For the optimal rule it adds that the regret grows with the covariates.
6. The comment at `_TILT_THEORY` says why a tilt has a squared remainder.

## 4. Tests

| rule | witness | mutation control |
| --- | --- | --- |
| each capped row, both axes | every configuration that main licenses among the cells stays licensed, and no cell gains a p^2/n mismatch, except CF1 on the two continuous-time `path_pit` rows, named in the test: it has 2,000 rows, p^2/n = .0045, and main already refuses it on `n_min` and p/n. The configurations are declared, because a fresh in-sample draw of the tilt's cell is unlicensed in about a quarter of draws. A fit inside every other axis and past the cap is descriptive and names it (n = 20,000, p = 20: p/n passes on the `ovb_limit` rows, p^2/n does not) | drop the axis from each row in turn |
| the cap equals the cells | recomputed from the recorded configurations: `cells.csv` for `_sg_rows`, a declared fit for the others. Required: it is the only containment guard of the 30 coverage rows | raise each cap by 1% |
| at the cap | every integer p with p^2/n equal to the cap, n up to 100,000, is licensed; p + 1 is not. The cells' own (p, n) are named cases, 3 at 2,000 first | drop the slack |
| no row is left out | every L2 row that is not exact has the cap, an `n_max`, or an entry in a reasons table in the test, one line each from section 1. The table fails when it names a row that has the cap | delete an entry; add a stale one |
| the columns | a cross-fitted tilt at n = 5,000 with 2 covariates at degree 4, and an optimal-rule limit at n = 8,000 with 4 covariates and all pairwise products, are descriptive and name it; the response and the intermediate model count | drop the d^2/n cap alone; count neither model |
| the tilt end to end | a cross-fitted fit with 10 covariates at n = 5,000 (p/n .002 passes, p^2/n .02 does not) prints the covariate note at gamma 1 in the summary and in the figure of one estimand, and one with 2 covariates does not. With 10 covariates and 5 folds, the note is the generic one | drop the p^2/n cap alone; set the field for any mismatch |
| the tipping gamma | the same two fits, `ate`, search (-1, 2) and a null about .03 below the estimate, so that both cross at a nonzero gamma, which the test asserts. The law and seed are declared. Then assert that both spans are licensed with the p^2/n axis removed from the row. With it, the combined report's tipping row carries the covariate note at 10 covariates and none at 2 | drop the p^2/n cap alone |
| optimal rule end to end | n = 8,000: with 4 covariates licensed, with 5 not, for the limit and for the robustness value at `null_hypothesis` .5 and .65 (the upper side, where the regret acts). At the default null of 0 its multiplier is past the studied strengths, so both fits are unlicensed for another reason. First assert that all are licensed with the axis removed | drop the cap |
| censored PIT in the nuisance report | `nuisance_report().calibration` holds the same reading as the direct call past the cap | |
| a stored fit | pickled and read again, the same reading | |
| numbers | the limits and tilted intervals of every fit above equal main's bit for bit | |

`tests/unit/test_missingness_tilt_interval_registry.py`, `test_learned_rule_ovb_limits_registry.py`, `test_sensitivity_limit_coverage_registry.py`, `test_survival_calibration_continuous_registry.py` and `test_longitudinal_calibration_registry.py` gain the axis in their widening lists. No threshold or allow-list is loosened. `check_scope_containment` stays the guard of the PIT rows.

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
- `docs/user-guide/sensitivity.md`: the covariates join the two lists of what makes an interval descriptive (`:485-490` for bounds, `:566-580` for tilts), with one sentence. With many covariates for the rows, or a model with many columns for them, these intervals are not covered by a study. `validation-methods.md` adds that the caps were checked to 100,000 rows, and that the dose row and the calibration tests count no columns.
- Tutorials: `plots.ipynb` and `population-impact.ipynb` tilt with `arm_gamma`, which is descriptive already; `survey-nonresponse.ipynb`, `treatment-rules.ipynb` and `conditional-effects.ipynb` are run again where the note changes.
- The roadmap has no X328 section.

## 8. Order and dependencies

1. The repeat review of rev 6: the column cap. The [independent challenge](independent-plan-review.md) is done and [checked](independent-plan-review-check.md); its first finding asked for a bound on the pairwise learner, which rev 5 could not give.
2. One cleverly-tmle PR: code, tests, docs.

X329 edits the label of learned-rule estimates and the page of the same study. It is not a dependency. Whichever lands second merges main.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| The tilt rows then cover few real analyses: 2 covariates at 1,000 rows, 6 at 10,000. Accept that? | Yes. It is what the study ran, and the other rows are as narrow. The interval still prints, with a note |
| Widen the rows with a study of 10 to 20 covariates? | Yes, as a row of its own after this one, tilt first. It declares the columns of its outcome learner, because they drive the drift |
| Use one looser cap, such as X326's .05, on all rows? | No. At .05 the optimal rule drifts by .41 SE (n = 50,000 with 50 covariates). At .1 the tilt with the study's own learner drifts by .45 to .76 |
| Is `T46`'s label in this row? | No: [X331](../X331/scope.md) |
