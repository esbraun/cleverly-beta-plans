# X340 plan review 2

**Verdict: amend then implement.**

Plan read: rev 2 at cleverly-beta-plans `bac58e62d97c03468f6331f308e2400e8ce77c03`, against review 1 and the diff from `8b62b0ad`. Code: cleverly-tmle `36e56a91`. Date: 2026-12-25.

**Counts: 0 blockers, 2 major, 6 minor, 0 nits.**

The design stands. 11 of the 14 findings are closed and 3 are closed in part. The two major findings are both new to rev 2: the public `bound_ratio` property cannot return the ratio that the status used, and the selection gate cannot see the failure it is declared to catch.

My scripts and draws were scratch under `/tmp/x340-review2`. Laws, settings and results are given with each number. Paths are under `src/cleverly/` unless they start with `tests/`.

## The 14 findings of review 1

| # | state | evidence |
| --- | --- | --- |
| 1 separable, silent `None` | closed | `separable.py:1511` is named. `_terms` masks the observed level after the product, so `excess` in place of `inverse` works there. The assertion separates the two meanings inside the fit. On the estimate they are still one (finding 1 below) |
| 2 derived contrasts | closed | `smooth_contrast`, `ratio_contrast` and `transform_estimate` each build a new estimate, and all three are named. Order of the steps: finding 6 |
| 3 hazard recipe | in part | `_Report`, per horizon and the four `excess` formulas are right. The raw-zero step cannot be done as written (finding 3) |
| 4 no gate near the cut | in part | E1 and E2 are gated, but the absolute line that review 1 asked for is gone (finding 2) |
| 5 tests that pin the old rule | in part | one test is missing and one planned assertion is false (finding 5) |
| 6 sign | closed | section 2 has minus the term, and states the one-step identity |
| 7 tuned caps | closed | `tuning_term` reads the clever covariate of the node before (`sequential.py`). It is held at the bound, stated and pinned in test 2 |
| 8 X338 and T2 | closed | section 8 keeps the exact-zero test |
| 9 label, seeds | closed | "71 estimates of 30 configurations", and results section 7. `shared.py` with the recorded arguments reproduces .88, .818 and .955 |
| 10 no gate under `auto` | closed | A1 is gated and the trigger gates are named. What A1 can show: finding 4 |
| 11 docs | closed | all five places are listed |
| 12 a user cannot read $R$ | closed as asked | the new property has its own fault (finding 1) |
| 13 line numbers | closed | the new ones are right |
| 14 "exactly" | closed | |

## New findings

### 1. Major. `bound_ratio` on an estimate is not the ratio that decided its status

Section 3 makes `bound_ratio` a property of `ParameterEstimate`, computed from two curves. Three kinds of estimate then report a wrong number, and `summary()` prints it.

- **Clustered fits.** $R$ needs cluster sums. `ParameterEstimate` holds `n_clusters` but no cluster codes (`inference/influence.py`, fields from `:2318`), which is why `transform_estimate` takes `cluster=`. The property can only use row sums. Test 4 itself asks for a frame where the two fall on opposite sides of the cut.
- **Repeats.** The status comes from the worst draw (`with_precedent_status`), and the curve from the central one (`median_estimates:5339`). A withheld median can report .98.
- **Estimates where the rule does not run.** The function returns 1 for `None`, and `None` is said to mean "nothing was clipped". A coefficient of `msm=`, `SurvivalCTMLE`, `IPSI` and a `TMLE` estimate have `None` because nothing was filed. A coefficient whose cells clip 40% would report 1. Section 1 promises the property on "every estimate". This is finding 1 of review 1 again, now in the public API.

**Remediation.** Store the number. Make `bound_ratio: float | None` a field, set where the status is decided, with the cluster codes: `None` where the rule does not run, 1 where it runs and nothing is clipped. `smooth_contrast` and `ratio_contrast` set it from the combined curve, `transform_estimate` copies it, and `median_estimates` takes the smallest over the draws. Restrict the sentence of section 1 to the estimates in scope. Tests: the field equals the deciding $R$ on the clustered frame and on a fit where one draw is under the cut, and is `None` on an `msm=` fit that clips.

### 2. Major. The selection gate passes when the ratio picks bad draws

The gate compares the shown intervals with the unclipped fit **on the same draws**. The reading of a red cell says that a lost coverage "means that the ratio picks bad draws". If $R$ picks draws on which both fits miss, the paired difference is 0 and the gate is green. The plan's own data have that case: law D at 16,000 rows shows .21 of the fits, which cover .651, and the unclipped fit covers .651 on the same draws (table.txt line 17, results section 5). The paired gate passes there. The reference gate does not help, because it reads all draws and not the shown ones.

Review 1 asked for the .925 line on the shown draws as well. Rev 2 dropped it, and its remediation table does not say so. The claim as worded is relative, so it is not false. The harm that only a data-dependent rule can do is what stays unmeasured.

**Remediation.** Add to the gate on E: the shown intervals cover at least .925 by the lower 99% limit. A second paired reading, the unclipped fit on the shown draws against the same fit on all draws, is worth reporting. Size for it: at a true .942 this passes with probability .77 at 2,500 shown draws and .87 at 3,000 (exact binomial). E2's shown fits cover .926 in the pilot (81 fits), so the pilot must place E2 before it is declared. If the absolute gate is not wanted, change the red reading and the claim to say that selection is only compared with the unclipped fit, and that law D shows the case it cannot see.

### 3. Minor. The raw-zero rule does not fit the shape of `excess`

`excess` has the shape of `inverse`, `(n, T, L)`, with no regimen axis, and is to be 0 "wherever the regimen's `q` is 0, set before the sums". `_score_block` forms one running sum at the observed level for all regimens and multiplies by `q` after (`hazard.py:2960`). One entry cannot be infinite for `never` and 0 for `always`. Measured on a held fit with two arms (`_score_terms` at a finite `excess`, one entry set to infinity):

| entry | terms that are not finite, by horizon |
| --- | --- |
| raw 0 on an arm-0 row at risk | `always` 1, 1, 1; `never` 1, 1, 1 |
| raw 0 at node 3 on an arm-1 row whose event was at node 1 | `always` 0, 0, 1; `never` 0, 0, 1 |

So `always` gets $R=0$ in the first case, which test 8 would catch. In the second case no regimen reads the entry, both get $R=0$ at horizon 3, and no test covers it: `inverse_observed` is not masked by `at_risk` on the held design (`:916`), unlike the path slots.

**Remediation.** Evaluate the omitted terms once per regimen, with `excess` set to 0 where that regimen's `q` is 0 and where the row is not at risk. Or keep infinities out of the sums: use 0 there, and mark the regimens and horizons whose scored rows have a raw 0 and a nonzero residual. Add the second row of the table to test 8.

### 4. Minor. A1 passes without the ratio

Under `"auto"` T2 withholds too. With the first trigger switched off (`_TRUNCATION_WARN_FRACTION = 1`), `law5_nv` under `auto` is still withheld in 16 of 16 draws at 8,000 rows and 20 of 20 at 32,000, for both estimates (`law5p.py`, seeds as recorded). The gate is a valid floor for the shipped status, but a dead ratio would pass it.

**Remediation.** Gate the share with $R<.95$ at .90 as well (1.00 in 35 pilot draws at 32,000), or state that A1 measures the two triggers together and is no evidence for the ratio.

### 5. Minor. The table of tests is not complete, and one planned assertion is false

I ran 769 tests of 14 files, 1,589 tests of 33 more, and part of the remaining files, with the ratio in place of the 5% line on iterated-mean, `SDR` and shared hazard fits. Separable, backward and trimmed fits kept the old rule, and no new warning was raised. One test failed.

- **Missing:** `tests/unit/test_longitudinal_repeats.py:119`, `test_one_repeat_is_bit_for_bit_today[survival]`. `risk_regimen[always @ t=3]` has a follower with raw probability 0 (.5% clipped), so $R=0$. The estimate leaves the simultaneous band, and the golden critical value moves from 2.6617 to 2.6351. The record also pins the warning texts, which the new warning can change.
- **False:** `test_riesz_longitudinal.py:178`. The plan asserts that the clustered case "still withholds". Its flagged estimates have $R=.992$ (`ey_regimen[s]`) and $.994$ (the contrast) at 9.7% clipped, so they are shown. The case needs a stronger bound or another frame.
- The guard-support fits keep every status under the ratio, so those three rows of the table hold.

**Remediation.** Correct both rows. Say that the golden record is regenerated for this reason and that band membership changes with the status. Have the implementer run the whole fast suite with the new warning on before the implementation review.

### 6. Minor. Where `smooth_contrast` applies the cut

The plan combines the omitted curve "as it does the score offset, and applies the cut". The offset is computed after `_derived_support(..., _shown_interval(status, rule))` and `_decided` have read the status (`inference/results.py:1050-1093`). A cut applied there leaves a withheld contrast with the support record of a shown Wald interval and with its degrees of freedom. `ratio_contrast` has the same order.

**Remediation.** Compute the derived $R$ and the status before `_derived_support` in both functions, and compare the support record and `reference_df` with those of `ate_regimen` in test 11.

### 7. Minor. The pass probabilities of the selection gate are too high

The plan says that a true loss of .005 with .013 discordant pairs passes with .99 at 3,000 pairs. With the upper end of Tango's score interval, which the gate uses, it is .95. A Wald interval gives .99. By shown draws, at that loss: .89 at 2,460 (E1, .59 withheld), .97 at 3,240 (E2), .99 at 4,100. The loss measured near the cut is .0053, so E1 alone falls under .90 and the joint probability with it. The other sizing numbers hold (.945, .94 and .935 at 6,000; loss .002 above .99).

**Remediation.** Correct the sentence and give E1 about 10,000 draws, or more if finding 2 is adopted.

### 8. Minor. Three promises have no test

- Section 6 cites test 10 for the ratio in `summary()`, and changes the line of `assess()`. Test 10 covers the warning only.
- The route table says that the cells of an `msm=` fit file the field and cites test 7, which reads fits where nothing is clipped. Test 3 covers only modes that are not `"off"`, so nothing checks the input that X338 needs.
- The assertion cannot check it either, because the mode of an `msm=` fit is `"off"`.

**Remediation.** Extend test 10 to `summary()` and `assess()`, and test 3 to the cells of an iterated-mean and a hazard `msm=` fit.

## Checks with no finding

- **Combination.** The omitted curve is linear in the gradient, and the log scale, a transform and a complement multiply both curves by one factor, so $R$ is unchanged. Restricted means go through `linear_functional`, per draw on a repeated fit.
- **Consumers.** The restamps, the leverage and jackknife records, `with_components`, the bootstrap summaries and `_project_fits` use `replace()` and keep the field. `_project_fits` moves only the level, so the curve is not stale. `RieszRegimenFit` copies every field. `_exact_replay_equal` compares with `equal_nan=True`, so a replay with an infinite entry still matches. `survival/result.py:1316` replaces curves only for continuous-time results, which file nothing. E-values refuse these fits.
- **The assertion on legitimate fits.** It does not fire on `msm=` (mode `"off"`), direct Riesz fits (engine `riesz_tmle`, so `"off"`), `SurvivalDRTMLE` with a guard, a bound that clips only from above, or a replay, which runs the same builders.
- **Gates C, K and D1.** They can fail for the declared reason. D1: 100 of 100 contrasts have $R<.95$, and .82 is far under .90 at about 5,280 draws.
- **Pilot numbers.** E1, E2, A1, K1, K2, D1 and C1 to C5 match table.txt and results.md. The 1,128 shown fits and their .942 follow from the table's rows.
- **Other sections.** Scope, docs and section 8 agree with the changes, except as said in findings 1 and 8.

## Remediation, plan rev 3

All 8 findings are adopted.

| finding | section changed | what |
| --- | --- | --- |
| 1 | 1, 3, 4 | `bound_ratio` is a stored field, set with the cluster codes where the status is decided; the smallest over repeats; `None` where the rule does not run; tests 4 and 5 |
| 2 | 5 | the shown intervals of E1 and E2 must also cover .925 by the lower 99% limit. Rev 2 left this line of review 1's finding 4 out, and its table did not say so. Both cells get 15,000 draws and a pilot of 4,000. The unclipped fit on shown against all draws is reported |
| 3 | 3, 4 | infinities stay out of `excess`; a second pass of the score terms at an indicator of the raw zeros marks the regimens and horizons that read one; test 8 has the row past its event |
| 4 | 5 | A1 also gates the share with $R<.95$ at .90 |
| 5 | 4, 8 | the golden record added, the Riesz case corrected, and the fast suite runs in CI before the implementation review |
| 6 | 3, 4 | the ratio and status come before `_derived_support` and `_decided`; test 11 compares the support record and `reference_df` |
| 7 | 5 | the probability corrected to .99 at 4,100 pairs, and the draws raised |
| 8 | 4 | test 10 covers `summary()` and `assess()`, test 3 the cells of two `msm=` fits |

Added without a finding: a small run with boosted trees ([results](evidence/results.md), section 6a), which rev 2 listed as unmeasured.
