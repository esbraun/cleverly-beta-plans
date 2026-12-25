# X331 plan: extend the optimal rule's interval by its estimated regret

Rev 1, 2026-12-25

Code is cited at cleverly-tmle `8edc2e2b`, the head of PR 1315 (X329), which this row builds on. `influence` is `src/cleverly/inference/influence.py`.

**In short.** The value of the optimal rule is estimated by the value of a rule learned from the data, which is lower. That gap, the regret, is ignored by the interval, so with many covariates the interval sits too low: at 2,000 rows with 20 covariates a `supported` 95% interval covers .85.
The fit already holds what is needed to estimate the regret: how much the fold rules' effect estimates differ. This row adds that estimate to the end of the interval that faces the optimal value. Coverage goes to .95. The new interval always contains today's, so it never covers less. The point estimate and standard error stay.
Past the largest estimated regret that a new study measured, the label reads `experimental`.

## 0. What was checked, and sources

Numbers are in [regret.csv](evidence/regret.csv), from [regret_pilot.py](evidence/regret_pilot.py), a numpy copy of the fit. [check_against_package.py](evidence/check_against_package.py) shows that its estimate and SE equal the package's to 1e-7 on three samples. "SE" is the reported standard error. Correct logistic outcome model with main terms and their products with treatment, known mechanism, 10 folds and n = 2,000 unless stated.

| # | finding | evidence |
| --- | --- | --- |
| 1 | **The finding is real.** The two-sided 95% interval covers .946 with 2 covariates, .930 with 6, .856 with 20, .742 with 40, and .874 at n = 500 with 10 | `covers`, 3,488, 1,648, 1,232, 2,112 and 1,328 draws; the package itself gives .853 with 20 ([X328](../X328/evidence/drift.csv)) |
| 2 | **The regret is the cause.** It is .10, .27, .77, 1.24 and .65 SE in those fits, and the bias equals it. The same interval covers the learned rules' own value at .947, .948, .939, .928 and .931 | `regret`, `bias`, `covers_learned` |
| 3 | **It can be estimated from the fit** (section 2). Estimates .10, .26, .65, 1.01 and .52, with a spread of .04 to .07 between samples | `estimated` |
| 4 | **Extending the upper end by it repairs coverage:** .954, .954, .951, .940 and .946. With the true regret in its place: .952, .958, .965, .959 and .959 | `covers_extended`, `covers_true_regret` |
| 5 | Covariates squared over n is not the right scale. On a law with a weak effect (blip .15 W1) 2 covariates at n = 2,000 are enough for coverage of .891, inside X328's cap. On a law where treatment helps everyone (`constant_rule`) 2 covariates have no regret | `weak_blip`, `constant_rule` |
| 6 | Moving the point estimate up by the estimate is worse: .848 on the `exceptional` law with 20 covariates, against .915 today and .943 for the extended interval | `covers_shifted` |

Sources: `docs/technical-reference/point-treatment-tmle.md:2742-2765` (the licence and conditions C3f, C7, C8, from van der Laan and Luedtke 2015, *Journal of Causal Inference*, section 7.2 and Lemma 1, as that page cites them). No paper was read for this plan and none is cited for the regret estimate, which is the package's own step. The proof that the interval stays valid needs none (section 2).

**Severity: S2.** `supported` intervals miss at sizes people use, and nothing tells the user. The estimate itself is the documented one.

## 1. Scope

**What ships**

1. A regret estimate for every cross-fitted fit of `ey_optimal_rule` with two arms and at least two folds, whose rule is the plug-in rule, `loss="blip"` or `loss="ep"`.
2. The interval, p-value, simultaneous band and omitted-variable limits of the optimal value and of `ate_optimal_rule` allow for it, on the side where the target can lie.
3. The estimate is printed with the interval: "The upper end includes 0.0098 for the gap between the learned rules and the best rule (0.65 standard errors)."
4. The label reads `experimental` when the estimated regret is above .8 SE, or the fit has fewer than 5 folds. The reason names the cause and points to `ey_learned_rule`, whose interval does not depend on the regret.

**Per row**

| row | after |
| --- | --- |
| `T46`, `T57.weighted`, `.strata`, `.known_regimes`, `.intermediate` | extended interval, limit .8 SE, new study cited |
| `T51.optimal` (EP rule) | the same. The estimate reads the fold curves. The gap between the EP limit rule and the optimal rule is not in it, and the row's limits already say so |
| `T57.in_sample` | no change: one rule, so no fold spread. The row already stops at 6 outcome-model columns and 2,000 rows (`LEARNED_RULE_DESIGN`), where its bias is +.10 SE |
| experimental fits (estimated mechanism, clusters, repeats, stacked, fold targeting, `loss="blip"`) | extended interval, same label |
| three or more arms, `loss="weighted_classification"`, a frozen-rule replay | no estimate, today's interval, already `experimental`; the note says that the interval does not allow for the regret |
| `ey_learned_rule`, `ate_learned_rule` | no change: their target is the learned rules' own value |

**Answers to the scope file.** (1) The label reads the estimated regret, not covariates squared over n, and the interval is repaired. (2) `ate_optimal_rule` and the `T57` rows need the same. (3) The docs keep the optimal value where a user asks for it, and say that with many covariates `ey_learned_rule` is the narrower and safer number.

**Relation to X328.** Not reused: its cap reads covariates (finding 5) and would leave few real analyses labelled `supported` (2 covariates at 2,000 rows). X328 keeps its cap on the *license* of the omitted-variable limits. Those one-sided limits move outward here but still cover less than .95 (`upper_extended` .928 with 20 covariates), so its cap stands unless a later study widens it.

**Fallbacks, if the challenge rejects the extension**

| fallback | cost |
| --- | --- |
| A. Label only: `experimental` above X328's cap, or above an estimated regret of about .25 SE | the interval stays too low; most fits with 6 or more covariates at 2,000 rows lose the label |
| B. Label kept, with a caution when the estimated regret is large | an interval known to cover .85 still reads `supported` |

**Refused or left out.** A correction at exceptional laws, where theory gives no interval (roadmap F27). A gap that no fold spread shows: a learner whose limit rule is wrong (`wrong_limit` covers .09 and still will), and shrinkage bias (section 2a).

## 2. Theory

Notation: blip b(W) = Q(1, W) - Q(0, W); b_v its estimate by fold v; V folds. The estimate less the target is the learned-rule error, mean about zero, minus the regret R = V^-1 sum_v E[ |b| 1{d_v != d_0} ] >= 0.

**The estimate.** At each row i, with b_bar the mean of b_v(W_i) over all V folds,

    s_i^2 = sum_v (b_v(W_i) - b_bar_i)^2,        R_hat = mean_i |b_bar_i| Phi(-|b_bar_i| / s_i).

The fold fits share most of their rows, so they differ less than independent fits do. By the grouped jackknife the variance of a full-sample blip is (V - 1)/V times that sum, and one fold's rule, learned on (V - 1)/V of the rows, has V/(V - 1) times the full-sample variance. The factors cancel. On 60 samples with 20 covariates s^2 averages .0112 against a true variance of .0110 ([jackknife_check.py](evidence/jackknife_check.py)).
If b_v(W_i) is normal around b(W_i) with that variance, its expected loss at the row is |b| Phi(-|b|/s). Averaged over a blip with density f at 0, this is f(0) s^2 / 2 to first order, whether b or b_bar is plugged in. The mean over rows takes the estimate's own weights: fold, stratum, observation.

**Validity needs nothing about R_hat.** R_hat >= 0 is added to an end, so the new interval contains the old one in every sample. Wherever the old interval has asymptotic coverage of at least .95, so has the new one, for any learner.
**No asymptotic cost under the conditions.** Under C7 and C8 with a parametric or fast enough learner, s_i shrinks like b_v - b, so sqrt(n) R_hat goes to 0 as sqrt(n) R does, and the extended interval is asymptotically the old one. At an exceptional law sqrt(n) R_hat does not vanish and the interval is wider, where today's is too short.

**Which side.** A value or contrast that adds the optimal value can lie above what the estimate centres on. One that subtracts it (`reference=` names the learned rule) can lie below. Each estimate carries two nonnegative numbers, `below` and `above`. For a linear combination with gradient c: above = sum c+ above_k + c- below_k, and below the reverse. A nonlinear contrast takes the delta-method gradient.

**Linear remainder.** The form does not arise. No regression is fitted on an estimated index, and the regret is second order.

## 2a. Early challenge

**1. Can it work at all?** Yes (findings 3 and 4). The version that knows the true regret covers .952 to .966 in the 10-fold fits of findings 1 to 4; the estimated one reaches .940 to .954 there. With 20 covariates the target needs +.09 of coverage, the oracle gives +.11 and the estimate +.095.

**2. Which routes reach the code?**

| route | state |
| --- | --- |
| folds | 5 and 10 covered by study cells; 2 to 4 `experimental` (V = 2 covers .906); one fold has no estimate |
| repeats | the largest estimate of the draws; `experimental` already; unit test |
| clusters | same formula, since folds keep clusters whole; `experimental` already; unit test |
| weights, strata, intermediate levels | the mean takes the weights, the stratum's rows, the level's blips; a study cell each and a unit test each |
| contrasts | `ate_optimal_rule` in both directions, `result.contrast` over strata, MOVER and range-logit intervals, transforms; unit tests |
| refits (`benchmark`, `simulated_confounding`, bootstrap) | a refit computes its own estimate. Percentile and BCa intervals are unchanged and `experimental`. Frozen-rule replays compare point estimates and have none |
| retargets | the fold moments are stored with the nuisances, so a retarget reads them again |
| stored copies | the two numbers are fields of the estimate; pickle test |
| empty cells | a stratum with no rows keeps its refusal |
| unconverged fits | the outcome model's own warnings; the spread then grows and the interval widens |
| equal blips in every fold (s = 0) | R_hat = 0 |

**3. Which input would break the rule?**

| input (n = 2,000) | true, estimated regret | today | extended |
| --- | --- | ---: | ---: |
| ridge penalty 20, 20 covariates: shrinkage bias is not in the fold spread | .89, .52 | .833 | .927 |
| 2 folds, 20 covariates | 1.18, .76 | .722 | .906 |
| weak effect, 2 covariates | .34, .28 | .891 | .918 |
| exceptional law (no effect), 2 covariates: no downward bias at all | 0, .29 | .895 | .916 |
| exceptional law, 20 covariates | 0, .76 | .915 | .943 |
| everyone benefits, 2 and 20 covariates | 0 and .12, 0 and .24 | .944, .948 | .944, .961 |
| 50 covariates | 1.41, 1.16 | .672 | .925 |

Two weaknesses. It runs low by 15% to 20% when the regret is large. It is positive at an exceptional law where there is no regret: the interval is then up to .76 SE longer than the bias asks for, and still covers no more than .95. The forest, boosting and lasso lines of the file have 16 to 64 draws and show only that the estimate is of the right size.
On the weak and exceptional laws the learned rules' own value under-covers too (.908 and .895), because the fold rules do not settle. That is condition C7, which the row's limits state, and not this row's defect.

**4. What ends the row?** The extension is dropped for fallback A if (a) the study's cells with 20 covariates at 5 or 10 folds fail their floor, or (b) the challenge shows a correctly specified parametric fit at a law that meets C3f, C7 and C8, with an estimated regret at most .8 SE and at least 5 folds, whose extended interval covers less than .92 over at least 3,000 draws. The weak-effect line above is close to (b), at .918: its blip has density about 14 per unit of effect at 0, against 2 on the study's law, so nearly every row is within one SE of a tie. It is a declared diagnostic cell with its limit stated, and question 9.1 asks whether it should gate.

## 3. Code

1. **Fold blips.** `_pooled_rule_arm` (`estimators/_nuisance.py:2703`) and the by-arm step beside it reduce each fold's predictions to one-byte arms inside the worker. For a two-arm fit whose estimands name the optimal value they also return the blip, `float32`. The parent accumulates the mean and the sum of squared deviations, two arrays per level, and drops the slabs. Cost: 4 n V bytes at the peak, 40 MB at a million rows with 10 folds. Other fits hand back what they do today.
2. **Rule learners.** `learned_rule_treat` accumulates `FoldRule.margin` (`interventions/_rule_learners.py:236`) for `blip` and `ep`, whose score is on the effect scale. An `ep` score on another scale than the difference is refused already; a test pins it.
3. **`src/cleverly/estimators/_regret.py`** (new): `estimated_regret(mean, spread, weights, rows)`, on the outcome's reported scale. It joins an area of `tests/docs_map.py`.
4. **`ParameterEstimate.target_gap: tuple[float, float] = (0.0, 0.0)`** (`influence:1945`): below, above.
   - `_interval_limits` (`influence:2811`) forms today's interval, then moves the ends on the reported scale and clips them to `bounds`. One place serves `ci`, `plugin_interval` and `interval_reference`.
   - `_plugin_wald_test`: the p-value is the largest of today's p-values over nulls from null - above to null + below, so 1 when that range holds the estimate. This inverts the interval exactly.
   - `_band_endpoints` (`inference/multiplier.py:1657`) moves its ends the same way.
   - `_clamped_limit` (`sensitivity/omitted_variable.py`) moves its limit, so at zero strength it is still the interval's end. The robustness value solves the same function.
   - The builders that must carry it: `results.py:1050`, `:1268`, `:1939`, `delta_method` (`delta.py:783`), the median over repeats (`influence:4750`), the fold average (`tmle.py:12246`), `_strata.py:930`. A test lists every construction site and fails on a new one that neither carries nor waives it.
5. **Stamping.** `TMLE._composition_labelled` (`estimators/tmle.py:5446`) already finds each learned value by stratum with its reported weights (X329). It sets `target_gap` there and applies the label. Contrasts are stamped from `reads` and their sign.
6. **Label.** `REGRET_LIMIT = 0.8` and `REGRET_FOLDS = 5` in `_support_rows.py`, beside the study that measured them. Past either, the estimate takes an `experimental` reason, as the sparse-arm count does after the fit. No learner class or setting is read: the number is a term of the estimate's own error, condition C8, computed from its fold rules. A small number is not reported as a pass of the learner.
7. **Text.** The note of section 1 in the estimates table and the learned-rule record; `to_dict()` gains `target_gap` when it is not zero. `limits` of the six rows lose "covers the optimal value only up to the regret" and state what the extension does and does not cover.

## 4. Tests

| rule | witness | mutation control |
| --- | --- | --- |
| R_hat | hand-computed on 3 rows and 3 folds, with weights and a stratum | (V - 1)/V factor; mean in place of the sum; unweighted mean |
| it estimates the regret | the discrete law of `tests/discrete_law.py`, exact regret of each fold rule, mean of 200 fits within 25% | zero in place of R_hat |
| the side | the optimal value, `ate_optimal_rule`, and the same with `reference=` the learned rule | swap below and above |
| contains today's | every scale: range-logit, MOVER, identity, transform, ratio; ends inside `bounds` | subtract in place of add |
| p-value | below alpha exactly when the null is outside the interval, on a grid of nulls, each scale | leave the p-value at today's |
| propagation | difference of two strata, whose allowances sit on opposite sides; a stored fit; a retarget | drop the field at each construction site in turn |
| band and limits | zero-strength limit equals the interval's end; band contains today's | |
| label | R_hat just under and over .8 SE; 4 and 5 folds | raise the limit by 1% |
| no other fit moves | `ey_learned_rule` on the same data keeps its interval bit for bit; point, SE and curve of the optimal value equal it bit for bit | |
| refused routes | three arms, `weighted_classification`, replay: no allowance, with the note | |

`test_learned_rule_optimal.py` and `test_learned_rule_optimal_compositions.py` assert that the *interval* equals the learned-rule fit's. That assertion changes to point, SE and curve, plus the exact allowance. No threshold is loosened.

## 5. Study: `learned-rule-optimal-regret`, new, gated

Law `non_exceptional` of `_learned_rule_law.py` with independent normal noise covariates, a correct logistic outcome learner (main terms and products with treatment), known mechanism. The verdict reads the package's interval against the optimal value.

| cell | n, covariates, folds | role and gate |
| --- | --- | --- |
| P1 | 2,000, 2, 10 | positive: the 99% Clopper-Pearson interval of coverage inside .92 to .98 |
| P2 | 2,000, 20, 10 | the same |
| P3 | 2,000, 30, 10: mean estimate .85 SE, just past the label's limit | the same |
| P4 | 2,000, 20, 5 | the same |
| P5 | 500, 10, 10 | the same |
| P6 | 10,000, 40, 10 | the same |
| C1 to C4 | weights, strata (each stratum), contrast in both directions, intermediate (each level), 2,000 with 20 | the same |
| N1 | P2's draws with the allowance removed | control: the upper end of the coverage interval below .92 |
| N2 | P2 with the allowance on the other side | control: the same |
| D1 to D3 | weak effect with 2, exceptional with 20, ridge with 20 | reported, no verdict |

- **Why coverage and not the SE ratio.** The interval is no longer the estimate plus or minus 1.96 SE. The regret adds spread that the SE does not hold (error SD 1.12 SE with 20 covariates), and the allowance is there to absorb it. The SE ratio is reported against the learned rules' value.
- **Replications:** 8,000 a positive cell, 2,000 a diagnostic cell. The binding pilots read .942 (P4, 4,816 draws) and .943 (P3, 1,872 draws). At a true coverage of .94 the lower end clears .92 with probability above .999, and at .935 with probability .997. The pilots' own error is .004 to .005, so the design test recomputes this from 4,000 fresh draws a cell with the package before the declaration. The family of 13 readings then passes with probability above .98. N1 at .856 fails its ceiling with certainty.
- **Primary:** P2's first 1,600 draws are not reused; the primary cell has its own seeds, n = 2,000 with 20 covariates, coverage floor .90, bias reported and not gated, because the point estimate is biased by design. The harness's bias leg gets a declared exemption for this study with that reason, for the design review to accept or refuse.
- **Red-cell reading:** P3 red lowers the label's limit to P2's mean estimate, .65. P4 red raises the fewest folds to 10. P2 red ends the extension (section 2a). A red composition cell drops that `T57` row's claim to the study's limit and makes it `experimental` past its own cell's estimate.
- **Budget:** .07 to .15 s a fit at 2,000 rows and about .7 s at 10,000: under 8 CPU-hours. One cloud runner.
- **Comparator:** none exists, as for `learned-rule-optimal-value`.

**Studies that stand.** `learned-rule-optimal-value`, `learned-rule-optimal-compositions`, the optimal cells of `learned-rule-ep` and `learned-rule-ep-declared`, and S7 of the omitted-variable studies. Their intervals only get longer, so no passing coverage floor can fail for being too low. The over-coverage ceiling .98 is not at risk at an allowance of .1 SE (.946 becomes .954). Each gets a row in `recorded-before.md`. Their negative controls miss by far more than the allowance.

## 6. Plots and assessment

No new estimator, engine, target, estimand, result class or support key. One new reason and one note code.

| reader | after |
| --- | --- |
| forest and estimate plots, band plots | supported: they draw `ci`, now asymmetric; a test draws one |
| omitted-variable bound, contour, robustness value | supported: limits move (section 3); the point bound does not |
| `benchmark()`, `simulated_confounding` | unchanged: they read point estimates or refit |
| `refute`, validation, positivity | unchanged: they compare point estimates or read nuisances |
| E-value, missingness tilt | refused already (F27) |
| `CoverageStudy` | supported: reads `ci` and the p-value |

## 7. Docs

- `point-treatment-tmle.md`, "The value of the optimal rule": the estimate, why the interval stays valid, the side, the label's limit, and the table of compositions. The sentence that the interval is the learned-rule fit's changes.
- `inference.md`: the allowance among the interval rules, and the p-value.
- `docs/user-guide/learned-rules.md:181`: one paragraph. The best rule's value is higher than the learned rule's by an amount that grows with the covariates; the interval allows for it; with many covariates report `ey_learned_rule`.
- `validation-methods.md`: the omitted-variable limits at zero strength.
- Method evidence: a page for the new study, the recorded-before notes, `evidence.md`, the validation grid.
- `treatment-rules.ipynb` prints an optimal value: run again.
- The roadmap has no X331 section. F27 keeps the exceptional law.

## 8. Order and dependencies

1. The plan review, then the independent challenge. No library code before its checked findings are closed.
2. X329 merges (`_composition_labelled`, `_own_regime`).
3. Code, tests, implementation review and independent review. Then the study's design review, the run, docs, one PR.

X328 edits the license of the same limits in `_interpretation.py`: no shared lines. X330 moves `_support_rows.py`: this row merges first, or adds its two constants to the new module. X316 also edits shared support: agree the order in both logs.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Should the weak-effect cell gate? | No. Its extended interval covers .918, better than today's .891, and the shortfall that remains is the learned value's own (.908), which `ey_learned_rule` has too. The limits state it |
| 2. Correct the 15% to 20% that the estimate runs low? | No. Any factor would be fitted to this law, and coverage does not need it inside the limit |
| 3. Report a longer interval or move the estimate? | Longer interval (finding 6) |
| 4. Extend the bootstrap intervals too? | Not here: they are `experimental` for this target, and their centring differs |

**For the independent challenge.** Please test the estimate itself with examples of your own: where it is noisy (few folds, small n, adaptive learners), and where the value is not biased downward (no effect, one treatment best for everyone, a rule learned almost perfectly). Also whether the label's limit, which reads the same sample, selects samples whose interval misses. In the pilots the fits inside the limit cover more than the rest (with 5 folds .953 against .852 for the tenth outside, with 30 covariates .984 against .931).
