# X319: check of the [independent review](independent-review.md)

Reviewed at cleverly-tmle `f419db36`, against base `ecf4ec94`. Probes ran the shipped API or shipped functions in that checkout. No study and no test suite was run. The implementation review of this commit could not be read: the plans branch `claude/project-thread-95tudv` does not exist on the remote, and `main` holds only the six plan reviews. "Known" below covers those reviews, the pilot, the plan and `progress.md`.

| # | reviewer | verdict | my severity | already in an earlier review, or known? |
| --- | --- | --- | --- | --- |
| 1 | blocker | confirmed | major | partly known: `progress.md` choice 13 says nothing is withheld there. Not the false docs sentence, nor the supported interval |
| 2 | blocker | confirmed; the size error is 0 to 2 points | major | no |
| 3 | major | partly confirmed: the arithmetic holds, the docs do not make the claim, the plan does | minor | partly known: `progress.md` choice 12 |
| 4 | major | confirmed | minor | no |
| 5 | major | confirmed: the fit raises `ValueError` | major | no |
| 6 | major | partly confirmed: the stated condition is wrong, the effect is not visible | minor | the movement is known (limit 6), the wrong condition is not |
| 7 | minor | confirmed | nit | no |

**Before the study.** Fix finding 2 before the sizing pilot and the declaration: it changes the p-values of the joint test in `rows_difference`, `packed`, `packed_joint` and `dense_joint`. `progress.md` lists no running job, so nothing needs a stop. The other findings do not change a gated number on the study's laws.

## 1. An empty treatment cell keeps a supported interval

**Evidence.** Configuration of row `T49.known`: binary outcome, `outcome_by_arm=True`, declared mechanism, five folds, n = 2,000, basis `(1, V)`, 60 rows with `V = 1` and declared probability 0.95 there. In 150 outcome draws with all 60 treated:

| | value |
| --- | --- |
| status and label of the V coefficient | `influence_curve`, `supported`, `T49.known`, in 150 of 150 |
| row count, `stamped_df` | 74, none (normal reference) |
| root-mean-square SE, SD of the estimate | 0.069, 0.173 |
| coverage of the true slope 0.071 | 0.52 |

- A continuous outcome gives SE 0.148 against SD 0.360 and coverage 0.13. That fit matches no row, so it reads `experimental`, but it has no few-rows label.
- The event has probability 0.95^60 = 0.046 under this mechanism. With 30 thin rows at 0.4, as in the study, it is below 1e-6.
- The reason: the signed column pools the arms (`influence.py:6395`). The fluctuation moves the empty arm by `eps / 0.05`, and the curve holds only the treated residuals.
- `docs/technical-reference/inference.md`, "Limits", says that such an estimate "has a small count and carries the label". That is false here. Plan section 4 asked that "the coefficients that read the empty cell are withheld"; the test does this for an MSM only.
- With two controls and different outcomes, 44 of the 54 shown fits are also unlabelled. Their intervals are too wide, not too narrow (SE 0.489 against SD 0.145), because the fitted variance of a separated cell is near 0 and leaves the count.

I rate it major and not blocker: the first-order interval of the base commit has the same gap, and the event is rare. The docs sentence is new and wrong.

**Independence.** `progress.md` choice 13: "The difference projection pools the arms in one contrast column, so nothing is withheld there." Plan limit 2 states the extrapolation at 12 rows and claims the label. Nobody showed a large count or the supported label.

**Fix.** On a saturated projection, withhold the coefficients that read a cell with no row of a contrasted arm. The cell scan exists: `_pattern_has_constant_cell` (`tmle.py:11993`) skips an empty cell through `cell.size and ...`. Correct the docs sentence for every other basis, where no check exists. Add the all-treated projection as a test.

## 2. The joint test leaves the intercept out of its residual maker

**Evidence.** `_joint_law` passes only the tested coefficients, and `_whitened` reduces every unit to that q x q block. On the reviewer's design (three levels, four rows each) the shipped maps give a variance of S11 of 0.333, and the shipped law simulates 0.291. Both numbers of the finding are right.

Size of the shipped reference, with the shipped corrected curves, normal errors, an intercept fitted and not tested (120,000 to 400,000 samples; standard error near 0.0006 at 0.05):

| design | at 0.05 | at 0.01 |
| --- | --- | --- |
| three levels of 4 rows | 0.061 | 0.014 |
| five levels of 4 rows | 0.065 | 0.016 |
| 40 clusters, a cluster-level factor of 8 levels | 0.061 | 0.014 |
| 40 clusters, 10 levels | 0.068 | 0.017 |
| 48 clusters, 12 levels | 0.069 | 0.017 |
| 60 clusters, 12 levels | 0.060 | 0.013 |
| 60 clusters, 5 levels | 0.051 | 0.011 |
| 240 rows, one thin term of five, 2 or 5 terms | 0.050, 0.051 | 0.010, 0.010 |
| 240 rows, four thin terms of five and four dense | 0.053 | 0.011 |
| 60 clusters, 5 dense terms; the same with one thin | 0.050, 0.053 | 0.011, 0.011 |

- The cluster designs are at or above 40 clusters, so the Hotelling bound does not cover them. The chi-square rejects 0.27 to 0.46 on the first three of them, so the new test is still a large improvement.
- The same simulation over the full solved space, then restricted to the tested terms, gives 0.049 and 0.050 on five levels of 4 and eight of 5. So the proposed fix is right.
- The error is largest for a factor whose levels each rest on few units. On the study's kind of design it is at most 0.3 points, which is why the pilot read 4.7% to 5.1%. The study would pass without showing it.
- `test_joint_reference.py` builds the residual maker from the tested columns only.

I rate it major and not blocker: the over-rejection is at most 2 points, but "reads its own law" is false as written.

**Independence.** Not found. Plan review 3 did test "all but the intercept" with the full root (`plan-review-3.md:112`), on random dense and thin terms, where the error does not show. Its 6.0% at 8 terms was accepted.

**Fix.** Whiten and draw over all the coefficients of the design record, apply the root there, then select the tested combinations for `S` and `w`. Add a cluster-level factor of 10 levels on 40 clusters as a size test, with the intercept fitted and not tested; the present rule must fail it. Repeat the joint-test pilot readings.

## 3. Unbiasedness of the reported variance

**Evidence.** Exact expectation through `correct` and `influence_variance`, as an SE ratio against the truth:

| design | SE ratio |
| --- | --- |
| intercept only, 12 rows | 1.0445 |
| the same as 12 singleton clusters | 1.0000 |
| 200 rows, 5 thin, with or without lognormal weights | 1.0025 |
| 20 equal clusters, with or without row weights | 0.9997 to 1.0000 |
| 20 unequal clusters, 4 thin, weights of log SD 0.75 | 0.978 for the thin term |
| 54 to 56 unequal clusters, 5 thin, weights of log SD 0 to 0.75 | 0.997 to 1.000 |

The excess on rows is `n / (n - 1)` in variance: 0.025% of the SE at n = 2,000. The docs claim exactness for "the sum of squares of the corrected scores", which is true. The plan's "exactly unbiased" with clusters and unequal weights is true of the sum of squares only.

**Independence.** `progress.md` choice 12 records the `sqrt((n - 1)/n)` between singleton clusters and rows. The recentering term of unequal clusters is not recorded.

**Fix.** One sentence in the docs: the reported variance adds a factor `n / (n - 1)` on rows and recentres the cluster totals, which moved the SE by at most 0.3% on designs of about 55 clusters and 2% on 20 very unequal ones. No code change and no effect on the study.

## 4. A dense contrast of two withheld coefficients on 24 clusters

**Evidence.** `U = 1 - 2V`, the level `V = 1` in one cluster, `contrast(intercept + U)`:

| clusters | contrast | curve point at the same value |
| --- | --- | --- |
| 100 and 50 | `influence_curve`, interval shown | the same interval |
| 24 (n = 240, 480, 1,200), one split and three | `few_deciding_units_plugin`, no interval | shown, for example 0.469 to 1.111 |

With `V` as the coding, the intercept of the same 24-cluster fit shows 0.469 to 1.111. The cause is the last line of `_status_before_deciding` (`results.py:947`). The error is on the safe side, but the reason printed ("fewer than three units decide it") is false, and the docs promise that a recoding changes no interval. A factor coded against a rare reference level reaches it. I rate it minor.

**Independence.** Not found. `progress.md` choice 6 states the intended behaviour without this exception. The comment in the code shows that the case was seen and left.

**Fix.** Keep the fit's own status on the estimate (or on its deciding record) when the coefficient is withheld, and return it there. Run the `turned` test at 24 clusters too. No effect on the study.

## 5. A repeated longitudinal fit with an unsolved score raises

**Evidence.** `LTMLE(msm=)`, row `G44.law_m` (binary outcome, two nodes, censoring, five folds), n = 600, 36 rows with `V = 1`, `repeats=3`:

| | four seeds |
| --- | --- |
| default | all four fits complete |
| `step_bound=1e-4`, which leaves the score unsolved | all four raise `ValueError: msm_regimen[v] carries different support records across repeats` |

On seed 0 the counts of V are 4.9, 6.4 and 4.7. `_with_score_verdict` labels each draw (`estimator.py:6451`), and the sentence of `sparse_rows_note` prints the count. `label_sparse_rows` does not exist at the base commit, so this is a regression. The user loses the whole fit, with a message that names an internal check. It needs a matched support row, an unsolved score and a thin coefficient together. `max_iter=1` alone did not reach it.

**Independence.** Not found.

**Fix.** In `_with_score_verdict`, do not label the draws of a repeated fit: the median carries every draw's record, and the default route shows that the label is then set after the median. Or give the draws one sentence, from the smallest count. Add a three-draw test through `fit`. No effect on the study, whose fits have one split.

## 6. When the projection absorbs the fluctuation

**Evidence.** Recomputed: `1 / (g (1 - g))` is (4, 6.25, 4), its projection on `(1, V)` with equal masses is 4.75, and the rest is (-0.75, 1.5, -0.75). So a propensity that depends on the modifiers alone is not enough. The right condition is that `phi / (g_1 g_0)` lies in the span of the basis, which a saturated basis gives.

The size, from shipped fits with a linear fluctuation and an outcome GLM in sample:

| law | coefficient | SE over SD, basis `(1, V)` | SE over SD, saturated basis |
| --- | --- | --- | --- |
| g = (0.5, 0.2, 0.5), 15 rows a level, 2,500 fits | intercept | 0.955 | 0.942 |
| the same, 20 rows a level, 1,200 fits | V | 1.023 | 1.022 |
| g = (0.5, 0.5, 0.15), 20, 960 and 20 rows, 1,200 fits | V | 0.956 | 0.964 |

The simulation errors are 0.014 to 0.020. The saturated basis has no omitted term and reads the same, so the omission is not visible. By hand it adds about 0.1% to the variance of the intercept at 45 rows. I rate it minor: a wrong sentence.

**Independence.** The movement is known: `plan-review-1.md:150`, finding 11, and plan limit 6 (SE ratio up to 1.12 at 12 thin rows). The wrong condition is in the plan and in the docs limit, and no review names it.

**Fix.** Docs limit: "Where `phi / (g_1 g_0)` is not in the span of the basis, as when the propensity depends on more than the modifiers, ...". A test is optional. No effect on the study: its mechanism is constant.

## 7. The tolerance of the dense-width test

**Evidence.** The test (`test_projection_deciding_units.py:99`) allows 1.5% on the SE at n = 400. The plan says less than 0.5% on width.

| n | intercept width | X width |
| --- | --- | --- |
| 400 | +0.28% | +1.17% |
| 2,000 | +0.05% | +0.09% |
| 4,000 | +0.03% | +0.05% |

At n = 400 with two folds the 0.5% rule would fail, so the test was loosened. At the study's size the rule holds with room, and the study gates it.

**Independence.** Not in `progress.md` or a review.

**Fix.** Use n = 2,000 in this test, compare widths and hold 0.5%.
