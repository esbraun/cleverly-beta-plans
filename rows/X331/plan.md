# X331 plan: extend the optimal rule's interval by its estimated regret

Rev 4, 2026-12-25

Code is cited at cleverly-tmle `8edc2e2b`, the head of PR 1315 (X329), which this row builds on. `influence` is `src/cleverly/inference/influence.py`.

**In short.** The value of the optimal rule is estimated by the value of a rule learned from the data, which is lower. That gap, the regret, is ignored by the interval, so with many covariates the interval sits too low: at 2,000 rows with 20 covariates a `supported` 95% interval covers .85.
The fit already holds what is needed to estimate the regret: how much the fold rules' effect estimates differ. This row adds that estimate to the end of the interval that faces the optimal value. Coverage goes to .95. The new interval always contains today's, so it never covers less. The point estimate and standard error stay.
The label reads `experimental` where the extension is not enough: when the fold rules leave many rows unsettled, or the estimated regret is large.
One gap stays. When the true effect is very small, about a fifth of the fits still read `supported`, and those cover .86. Today all of them do, and cover .89.

## 0. What was checked, and sources

Numbers are in [regret.csv](evidence/regret.csv) and [labelled.csv](evidence/labelled.csv), from [regret_pilot.py](evidence/regret_pilot.py), a numpy copy of the fit. [check_against_package.py](evidence/check_against_package.py) shows that its estimate and SE equal the package's to 2e-7 on three samples. [ep_pilot.py](evidence/ep_pilot.py) runs the EP rule through the package. "SE" is the reported standard error. Correct logistic outcome model with main terms and their products with treatment, known mechanism, 10 folds and n = 2,000 unless stated.

| # | finding | evidence |
| --- | --- | --- |
| 1 | **The finding is real.** The two-sided 95% interval covers .946 with 2 covariates, .933 with 6, .856 with 20, .742 with 40, and .865 at n = 500 with 10 | `covers`, 5,824, 3,360, 2,144, 2,112 and 3,200 draws; the package itself gives .853 with 20 ([X328](../X328/evidence/drift.csv)) |
| 2 | **The regret is the cause.** It is .10, .27, .76, 1.24 and .65 SE in those fits, and the bias equals it. The same interval covers the learned rules' own value at .948, .949, .935, .928 and .924 | `regret`, `bias`, `covers_learned` |
| 3 | **It can be estimated from the fit** (section 2). Estimates .10, .26, .65, 1.01 and .52, with a spread of .04 to .07 between samples | `estimated` |
| 4 | **Extending the upper end by it repairs coverage:** .954, .959, .951, .940 and .938. With the true regret in its place: .953, .962, .963, .959 and .952 | `covers_extended`, `covers_true_regret` |
| 5 | Covariates squared over n is not the right scale. On a law with a weak effect (blip .15 W1) 2 covariates at n = 2,000 are enough for coverage of .888, inside X328's cap. On a law where treatment helps everyone (`constant_rule`) 2 covariates have no regret | `weak_blip`, `constant_rule` |
| 6 | Moving the point estimate up by the estimate is worse: .848 on the `exceptional` law with 20 covariates, against .915 today and .943 for the extended interval | `covers_shifted` |
| 7 | **The extension is not enough when the effect is small.** With 2 covariates at n = 2,000 it covers .915 on the weak-effect law and .903 where everyone gains a little (blip .15). The contrasts with treating everyone or no one do worse, .840 and .842 on the weak-effect law (.80 today). The learned rules' own value fails there too (.900 and .915): the fold rules do not settle | `weak_blip`, `small_constant`, `no_one_extended`, `everyone_extended` |
| 8 | **The fit mostly shows when that happens.** The share of rows on which a fold's rule could go either way (U, section 2) is .12 with 2 covariates on the study's law and .32 with 20, but .46 on the weak-effect law and .50 with no effect. Reading `supported` only at U of at most .35 labels all, 79%, 25% and 18% of those fits. The labelled fits cover .955, .968 and .928 on the first three laws | `unsettled`, `labelled.csv` |
| 9 | **Not when the effect is very small.** With blip .05 W1, which meets every condition of the theory, 18% of fits are labelled and they cover .858 (5,314 fits), and their contrasts .848 and .840. With a constant blip of .05: 21%, .889 and .870. U is then low only when chance made the estimated effects large, and the same chance made the value too high. The share of all fits that read `supported` and miss falls from .115 to .026, but mostly because fewer fits are labelled: taking the label from the same number of fits at random would give .017 | `tiny_blip`, `tiny_constant`, `labelled_misses` |

Sources: `docs/technical-reference/point-treatment-tmle.md:2742-2765` (the licence and conditions C3f, C7, C8, from van der Laan and Luedtke 2015, *Journal of Causal Inference*, section 7.2 and Lemma 1, as that page cites them). No paper was read for this plan and none is cited for the regret estimate, which is the package's own step. The proof that the interval stays valid needs none (section 2).

**Severity: S2.** `supported` intervals miss at sizes people use, and nothing tells the user. The estimate itself is the documented one.

## 1. Scope

**What ships**

1. A regret estimate for every cross-fitted fit of `ey_optimal_rule` with two arms and at least two folds, whose rule is the plug-in rule, `loss="blip"` or `loss="ep"`.
2. The interval, p-value, simultaneous band and omitted-variable limits of the optimal value and of `ate_optimal_rule` allow for it, on the side where the target can lie.
3. The estimate is printed with the interval: "The upper end includes 0.0098 for the gap between the learned rules and the best rule (0.65 standard errors)."
4. The label reads `experimental` when any of these holds, and the reason names which one:
   - U is above .35: the fold rules are unsettled on too many rows;
   - the allowance is above .8 of the estimate's own SE, so a contrast is read against its own SE;
   - the fit has fewer than 5 folds.
   The reason points to `ey_learned_rule` for a large regret. It does not for a large U, because that value under-covers there too.

**Per row**

| row | after |
| --- | --- |
| `T46`, `T57.weighted`, `.strata`, `.known_regimes`, `.intermediate` | extended interval, the three label conditions, new study cited |
| `T51.optimal` (EP rule) | the same, with a study cell of its own (E1): its fold curves are noisier than the plug-in's, so about one fit in eight with 2 covariates at 2,000 rows loses the label. The estimate reads the fold curves. The gap between the EP limit rule and the optimal rule is not in it, and the row's limits already say so |
| `T57.in_sample` | no change: one rule, so no fold spread. The row already stops at 6 outcome-model columns and 2,000 rows (`LEARNED_RULE_DESIGN`), where its bias is +.10 SE |
| experimental fits (estimated mechanism, clusters, repeats, stacked, fold targeting, `loss="blip"`) | extended interval, same label |
| three or more arms, `loss="weighted_classification"`, a frozen-rule replay | no estimate, today's interval, already `experimental`; the note says that the interval does not allow for the regret |
| `ey_learned_rule`, `ate_learned_rule` | no change: their target is the learned rules' own value |

**Answers to the scope file.** (1) The label reads the estimated regret and the unsettled share, not covariates squared over n, and the interval is repaired. (2) `ate_optimal_rule` and the `T57` rows need the same. (3) The docs keep the optimal value where a user asks for it, and say that with many covariates `ey_learned_rule` has the shorter interval and needs no allowance.

**Relation to X328.** Not reused: its cap reads covariates (finding 5) and would leave few real analyses labelled `supported` (2 covariates at 2,000 rows). X328 keeps its cap on the *license* of the omitted-variable limits. Those one-sided limits move outward here but still cover less than .95 (`upper_extended` .924 with 20 covariates), so its cap stands unless a later study widens it.

**Fallbacks, if the challenge rejects the extension**

| fallback | cost |
| --- | --- |
| A. Label only: `experimental` above X328's cap, or above an estimated regret of about .25 SE | the interval stays too low; about half the fits with 6 covariates at 2,000 rows and nearly all with 20 lose the label |
| B. Label kept, with a caution when the estimated regret is large | an interval known to cover .85 still reads `supported` |

**Refused or left out.** A correction at exceptional laws, where theory gives no interval (roadmap F27). `ey_learned_rule` keeps its own label where U is large: its interval covers .906 on the weak-effect law. That is condition C3 of row `T39`, already in its limits, and whether its label should read U too is a row of its own, [X332](../X332/scope.md). A gap that no fold spread shows: a learner whose limit rule is wrong (`wrong_limit` covers .09 and still will), and shrinkage bias (section 2a).

## 2. Theory

Notation: blip b(W) = Q(1, W) - Q(0, W); b_v its estimate by fold v; V folds. The estimate less the target is the learned-rule error, mean about zero, minus the regret R = V^-1 sum_v E[ |b| 1{d_v != d_0} ] >= 0.

**The estimate.** At each row i, with b_bar the mean of b_v(W_i) over all V folds,

    s_i^2 = sum_v (b_v(W_i) - b_bar_i)^2,        R_hat = mean_i |b_bar_i| Phi(-|b_bar_i| / s_i).

The fold fits share most of their rows, so they differ less than independent fits do. By the grouped jackknife the variance of a full-sample blip is (V - 1)/V times that sum, and one fold's rule, learned on (V - 1)/V of the rows, has V/(V - 1) times the full-sample variance. The factors cancel. On 60 samples with 20 covariates s^2 averages .0112 against a true variance of .0110 ([jackknife_check.py](evidence/jackknife_check.py)).
If b_v(W_i) is normal around b(W_i) with that variance, its expected loss at the row is |b| Phi(-|b|/s). Averaged over a blip with density f at 0, this is f(0) s^2 / 2 to first order, whether b or b_bar is plugged in, provided f is flat over a few s around 0. Row by row it is not unbiased: at b = 0, s/2, s, 2s and 3s the plug-in averages .117, .114, .103, .062 and .022 of s where the loss is 0, .154, .159, .046 and .004. So R_hat runs low when most effects sit near one s (37% low for a constant effect of about one s) and high when they are zero or a few s. No plug-in avoids this, since the data do not tell a zero effect from one of size s. The mean over rows takes the estimate's own weights: fold, stratum, observation. A row where every fold says exactly 0 (b_bar = s = 0, as when a lasso drops the treatment) adds nothing to R_hat.

**The unsettled share.** U = mean_i 2 Phi(-|b_bar_i| / s_i), with the same weights. It estimates the mass of rows whose effect is within the noise of a fold's rule. Conditions C3 and C7 send it to 0: the fold rules converge, and no mass of rows has a zero effect. When it stays large the fold rules differ at random, the learned value's error has an extra part that its SE does not hold, and the regret estimate is least accurate. Both theory conditions are then in doubt, whatever learner was used. A row with b_bar = s = 0 counts as U = 1: the fit says nothing about it. U reads the estimated effects, so it cannot tell a very small effect that looks large by chance from a real one (finding 9).

**Validity needs nothing about R_hat.** R_hat >= 0 is added to an end, so the new interval contains the old one in every sample. Wherever the old interval has asymptotic coverage of at least .95, so has the new one, for any learner.
**No asymptotic cost under the conditions.** Under C7 and C8 with a parametric or fast enough learner, s_i shrinks like b_v - b, so sqrt(n) R_hat goes to 0 as sqrt(n) R does, and the extended interval is asymptotically the old one. At an exceptional law sqrt(n) R_hat does not vanish and the interval is wider, where today's is too short.

**Which side.** A value or contrast that adds the optimal value can lie above what the estimate centres on. One that subtracts it (`reference=` names the learned rule) can lie below. Each estimate carries two nonnegative numbers, `below` and `above`. For a linear combination with gradient c: above = sum c+ above_k + c- below_k, and below the reverse. A nonlinear contrast takes the delta-method gradient.

**Linear remainder.** The form does not arise. No regression is fitted on an estimated index, and the regret is second order.

## 2a. Early challenge

**1. Can it work at all?** Yes on laws with settled rules (findings 3 and 4): with 20 covariates the target needs +.094 of coverage, the version that knows the true regret gives +.107 and the estimate +.095. No on laws with small effects (finding 7): even the true regret restores only .90 to .94, because the rest is not regret. Hence the second label condition.

**2. Which routes reach the code?**

| route | state |
| --- | --- |
| folds | 5 and 10 covered by study cells; 2 to 4 `experimental` (V = 2 covers .906); one fold has no estimate |
| repeats | each draw carries its own numbers. The estimate is the mean over the draws, so its gap is the mean regret and it takes the mean of `below`, `above` and U. A `contrast()` goes through the median and takes the largest of each. `experimental` already; a unit test of both |
| clusters | same formula, since folds keep clusters whole; `experimental` already; unit test |
| weights, strata, intermediate levels | the mean takes the weights, the stratum's rows, the level's blips; study cells C1, C2 and C4 and a unit test each |
| contrasts | `ate_optimal_rule` in both directions, `result.contrast` over strata, MOVER and range-logit intervals, transforms; unit tests |
| refits (`benchmark`, `simulated_confounding`, bootstrap) | a refit computes its own estimate. The full-refit bootstrap of a learned-rule fit is refused already. Frozen-rule replays have none. The `negative_control_outcome` test reads a p-value on a fit that learns its rules again, so it takes the allowance (section 6) |
| retargets | the fold moments are stored with the nuisances, so a retarget reads them again |
| stored copies | the two numbers are fields of the estimate; pickle test |
| empty cells | a stratum with no rows keeps its refusal |
| unconverged fits | the outcome model's own warnings; the spread then grows and the interval widens |
| equal blips in every fold (s = 0) | R_hat = 0; U = 0 at the row, or 1 where the blip is 0 too |
| EP rule | study cell E1 |

**3. Which input would break the rule?**

| input (n = 2,000) | true, estimated regret | today | extended, all fits | labelled `supported`: share, coverage | labelled and missing |
| --- | --- | ---: | ---: | --- | ---: |
| **very small effect (blip .05 W1), 2 covariates** | .16, .29 | .885 | .910 | .18, **.858** | .026 |
| its contrasts with no one, everyone | | .807, .805 | .876, .874 | .16, **.848** and .16, **.840** | .025, .026 |
| very small constant effect (.05), 2 covariates | .29, .28 | .876 | .906 | .21, .889 | .023 |
| its contrast with no one | | .810 | .843 | .20, .870 | .026 |
| weak effect (blip .15 W1), 2 covariates | .34, .28 | .888 | .915 | .25, .928 | .018 |
| its contrasts with no one, everyone | | .80, .80 | .842, .840 | .23, .906 and .23, .905 | .022, .022 |
| small constant effect (.15), 2 covariates | .40, .26 | .874 | .903 | .48, .941 | .028 |
| constant effect .2, 2 covariates | .34, .24 | .877 | .905 | .64, .958 (the others .810) | .027 |
| exceptional law (no effect, no downward bias), 2 covariates | 0, .29 | .890 | .909 | .18, .823 | .032 |
| the same, 20 covariates | 0, .76 | .915 | .943 | not run | |
| ridge penalty 20, 20 covariates: shrinkage bias is not in the fold spread | .89, .52 | .832 | .923 | .64, .956 | .028 |
| 2 folds, 20 covariates | 1.18, .76 | .722 | .906 | none: too few folds | 0 |
| 50 covariates | 1.41, 1.16 | .672 | .925 | none: above .8 SE | 0 |
| 10 covariates at n = 500 | .65, .52 | .865 | .938 | .28, .954 | .013 |
| everyone benefits, 2 and 20 covariates | 0 and .13, 0 and .23 | .944, .943 | .944, .956 | 20 covariates: 1.00, .953 | .048 |

What remains. For correct parametric fits with at least 5 folds the estimate runs 15% to 20% low when the regret is large and up to 37% low for small effects. It is 35% low with 2 folds and 42% low under the ridge penalty. The forest, boosting and lasso lines of the file have 16 to 64 draws and show only that the estimate is of the right size.
**What the label does and does not do.** The labelled coverage is partly selection: the label keeps the samples whose effects look settled. On most laws those are the better samples (constant effect .2: .958 inside the label, .810 outside). On very small effects they are the worse ones, .858 against .922. So labelled coverage is not evidence that the interval works on a law, and every place that prints it, the `limits`, the docs and the study, prints the coverage over all fits beside it, for the value and for each contrast. The limits say that with a very small effect the coverage of a `supported` value can fall to about .82, and that of its contrasts to about .78. The pilots' lowest are .840 and .815 (blip .02 W1, [last check](plan-review-rev3.md)), and .823 and .780 with no effect at all.
No limit on U repairs this. At .30 the very small effect still labels 10% of fits, and the law with 20 covariates keeps 34%.

**4. What ends the row?** Rev 1 had a stop rule: drop the extension if a law meeting C3f, C7 and C8 covers below .92 with an estimated regret of at most .8 SE. Its own weak-effect line met that rule. The rule asked the extension to repair a shortfall that is not regret, and rev 1 had no label condition for it. The rule was rewritten in rev 2 after those numbers were seen, and part (c) in revs 3 and 4, after finding 9 was seen. So neither part is a prediction. The study reads both on fresh draws.

- (a) P1 or P2 fails its floor in the study: the extension ends, fallback A.
- (b) At a law that meets C3f, C7 and C8, with a correctly specified parametric fit, **most fits read `supported`** and those that do cover the optimal value less than .92, over at least 3,000 labelled draws: the extension ends, fallback A. The challenge may bring any such law. In the study P1 and P2 are read this way. P4, P6, the C cells and E1 have a narrower outcome in section 5, and that one holds.
- (c) At D5 or D6 the observed coverage of the labelled fits is less than the limits tell users, .82 for the value or .78 for a contrast: the label goes, not the extension. Every row that gets the extension reads `experimental` at every fit.

**A choice, not a test.** Keeping the label while very small effects cover .858 inside it is a choice. Part (c) only checks that the stated numbers are not too kind. The reasons for the choice: U, read from one sample, cannot separate these fits (finding 9); today every one of them is labelled, at .885 for the value and .81 for the contrasts; and the label's other uses, many covariates and moderate effects, are where it works. The alternative is `experimental` at every fit. A lower limit on U makes it worse: at .30 the labelled fits of blip .05 W1 cover .821. The independent challenge is asked to accept or reject this choice.

## 3. Code

1. **Fold blips.** `_pooled_rule_arm` (`estimators/_nuisance.py:2703`) and the by-arm step beside it reduce each fold's predictions to one-byte arms inside the worker. For a two-arm fit whose estimands name the optimal value they also return the blip, `float32`. The parent accumulates the mean and the sum of squared deviations, two arrays per level, stores them with the nuisances and drops the slabs. Cost: 4 n V bytes at the peak, 40 MB at a million rows with 10 folds. Other fits hand back what they do today.
2. **Rule learners.** `learned_rule_treat` accumulates `FoldRule.margin` (`interventions/_rule_learners.py:236`) for `blip` and `ep`. **Two scales:** the plug-in blip and the `blip` score are on the outcome scaled to [0, 1] (`:109-133`, `:394-399`), and the `ep` curve is on the outcome's own scale (`:619`). Each source is converted to the reported scale where it is accumulated, so what is stored has one scale.
3. **`src/cleverly/estimators/_regret.py`** (new): from the mean, the spread, the weights and the rows it returns R_hat and U, with U = 1 at a row where both are 0. It joins an area of `tests/docs_map.py`.
4. **`ParameterEstimate.regret: RegretAllowance | None = None`** (`influence:1945`), a frozen record of `below`, `above` and `unsettled`.
   - `_interval_limits` (`influence:2811`) forms today's interval, then moves the ends on the reported scale and clips them to `bounds`. It serves `ci` and `plugin_interval`.
   - `_plugin_wald_test`: the largest of today's p-values over nulls from null - above to null + below. That is today's p-value at the point of the range nearest the estimate, and 1 when the range holds the estimate. The caller's null is read first, as today (`_null_inference_value`, `influence:2869`): one outside the domain of a transform or a ratio is refused, and on the range-logit scale one at or past a bound has p-value 0. New, for an estimate with an allowance above 0: a null strictly outside `bounds` has p-value 0 on every scale, because the clipped interval excludes it (a clustered fit reads the identity scale and has no such rule today). Then the range is clipped to the open domain. A null exactly on a bound uses that range, because the clipped interval can now end there; an estimate with no allowance keeps today's p-value everywhere. The `WaldTest` keeps the caller's null. Its statistic is the one at the null that gave the p-value, and 0 when the range holds the estimate.
   - `_band_endpoints` (`inference/multiplier.py:1656`) moves its ends the same way.
   - **The omitted-variable limits add it once.** `bound_limits` and `moved_mean_half_width` (`sensitivity/_limits.py`) call `interval_reference`, which calls `_interval_limits`, and the second multiplies what it reads by a ratio of standard errors. So `_clamped_limit` reads an estimate with `regret=None` and adds the allowance to its finished limit, at both of its returns (`sensitivity/omitted_variable.py:4058`, `:4059`). The robustness value solves the same function.
5. **Where it is set.** In the target builders `_ey_optimal_rule` and `_ate_optimal_rule` (`targets/builtin.py`), through `ctx.finish` and `make_estimate` (`influence:4383`). They run once per draw, fold and stratum, so draws, fold reports and strata all hold it. What combines estimates carries it:

   | builder | rule |
   | --- | --- |
   | fold average (`tmle.py:12246`) | mean over the folds, which is the reported weighting |
   | strata marginal (`_strata.py:930`) | the same share mixture as the estimate |
   | mean over repeats, `mean_over_splits` (`interventions/learned.py:1649`), which a learned-rule estimate uses | the mean of `below`, `above` and U over the draws |
   | median over repeats, `median_estimates` (`influence:4750`), which `contrast()` uses through `median_derived` | the largest of each |
   | stratum embedding, `embedded` (`tmle.py:11313`), which rebuilds every stratum's estimate from named fields | carried unchanged |
   | contrasts (`results.py:1050`, `:1268`, `:1939`) | the side rule of section 2, the largest U |

   A test lists every construction site of `ParameterEstimate` and `make_estimate` in `src/`, and every `replace` that sets `psi`, and fails on a new one that neither carries nor waives the record. The label of item 6 is set in `_composition_labelled` (`estimators/tmle.py:5446`), and `_carry_support` copies it to the draws as it does the sparse-arm label. A contrast formed later reads its own SE, so `result.contrast` applies the .8 condition again.
6. **Label.** `UNSETTLED_LIMIT = 0.35`, `REGRET_LIMIT = 0.8` and `REGRET_FOLDS = 5` in `_support_rows.py`, beside the study that measured them. No learner class or setting is read: both numbers are terms of the estimate's own error, conditions C3, C7 and C8, computed from its fold rules. A small number is not a pass of the learner, and the note says so.
7. **Text.** The note of section 1 in the estimates table and the learned-rule record; `to_dict()` gains the record when there is one. `limits` of the six rows lose "covers the optimal value only up to the regret" and state what the extension does and does not cover, with the two coverages of section 2a.3 side by side.

## 4. Tests

| rule | witness | mutation control |
| --- | --- | --- |
| R_hat and U | hand-computed on 3 rows and 3 folds, with weights and a stratum; a learner that never uses the treatment has U = 1 and is not `supported` | U = 0 at such a row; (V - 1)/V factor; mean in place of the sum; unweighted mean |
| R_hat against the regret | a law with a continuous blip, flat near 0: mean of 400 fits within 15% of the exact mean regret of their fold rules | zero in place of R_hat |
| R_hat row by row | the plug-in's own exact expectation at b = 0, s and 3s (section 2), by quadrature | |
| scale | a bounded continuous outcome under each of the three losses: outcome and bounds times 10 give the allowance times 10 and the same U | apply the range to `ep`; leave it off the plug-in |
| the side | the optimal value, `ate_optimal_rule`, and the same with `reference=` the learned rule | swap below and above |
| contains today's | every scale: range-logit, MOVER, identity, transform, ratio; ends inside `bounds` | subtract in place of add |
| p-value | below alpha exactly when the null is outside the interval, on a grid of nulls, each scale, and nulls near the edge of a transform's domain; a null outside a transform's or ratio's domain is refused; one outside a value's bounds has p-value 0, on the range-logit and the identity scale (estimate .95, above .3, null 1.2); one on a bound agrees with the interval; the statistic is finite whenever the clipped range is not empty, 0 when it holds the estimate | leave the p-value at today's |
| propagation | difference of two strata, whose allowances sit on opposite sides; each stratum and the marginal of a stratified fit against hand values; a repeated fit whose draws have different allowances, its own estimate (the mean) and its `contrast()` (the largest); a stored fit; a retarget | drop the field at each construction site in turn; take the first draw's record for the mean |
| band and limits | the band contains today's; the omitted-variable limit moves by exactly the allowance at zero and at nonzero strength, for a value and a MOVER contrast | add it again inside `interval_reference` |
| label | each condition just under and over; a contrast past .8 of its own SE beside a value inside; 4 and 5 folds | raise each limit by 1%; read the value's SE for the contrast |
| no other fit moves | `ey_learned_rule` on the same data keeps its interval bit for bit; point, SE and curve of the optimal value equal it bit for bit | |
| refused routes | three arms, `weighted_classification`, replay: no allowance, with the note | |

`test_learned_rule_optimal.py` and `test_learned_rule_optimal_compositions.py` assert that the *interval* equals the learned-rule fit's. That assertion changes to point, SE and curve, plus the exact allowance. No threshold is loosened.

## 5. Study: `learned-rule-optimal-regret`, new, gated

Law `non_exceptional` of `_learned_rule_law.py` with independent normal noise covariates, a correct logistic outcome learner (main terms and products with treatment), known mechanism. The verdict reads the package's interval against the optimal value.

| cell | n, covariates, folds | role and gate |
| --- | --- | --- |
| P1 | 2,000, 2, 10 | positive: the 99% Clopper-Pearson interval of coverage inside .92 to .98, all draws |
| P2 | 2,000, 20, 10 | the same |
| P3 | 2,000, 30, 10: past both limits on average | the same |
| P4 | 2,000, 20, 5 | the same |
| P5 | 500, 10, 10 | the same |
| P6 | 10,000, 40, 10 | lower end at or above .92 only: the pilot reads .972 |
| C1 to C4 | weights, strata (marginal and each stratum), contrasts with no one and everyone (each in one direction, one with `reference=` the learned rule), intermediate (each level), 2,000 with 20 | the claim each row makes: among draws labelled `supported`, lower end at or above .92, with at least 4,000 labelled draws of 8,000. All draws are reported beside it. Eight readings: one, three, two, two |
| E1 | EP rule: `optimal_estimator` of `_learned_rule_ep_law.py`, 2,000 with 2, 10 folds, on `non_exceptional` | as the C cells; the share labelled is reported |
| N1 | P2's draws with the allowance removed | control: the upper end of the coverage interval below .92 |
| N2 | P2 with the allowance on the other side | control: the same |
| L1 | exceptional law, 2,000 with 2 | label control: the upper end of the 99% interval of the share labelled `supported` below .30 |
| L2 | weak effect (blip .15 W1), 2,000 with 2 | the same below .35 |
| L3 | P1 | label positive: the lower end of that share above .95 |
| D1 | L2's draws: value and both contrasts, all and labelled draws | reported, no verdict |
| D2 | small constant effect (blip .15), 2,000 with 2, the same readings | reported |
| D5, D6 | very small effects, blip .05 W1 and constant .05, 2,000 with 2, the same readings | reported, and read by stop rule (c) |
| D3, D4 | ridge with 20; exceptional with 20 | reported |

- **Why coverage and not the SE ratio.** The interval is no longer the estimate plus or minus 1.96 SE. The regret adds spread that the SE does not hold, and the allowance is there to absorb it. The SE ratio is reported against the learned rules' value, and is expected near .93 with 20 covariates. Both tails are reported in every cell: with 20 covariates the target lies above the interval in more samples than below it (4.2% of samples in the pilot).
- **Why all draws gate and labelled draws are reported.** The label conditions keep the better samples, so gating on all draws is the stricter test for P1 to P6. The C cells cannot take it: the contrast with everyone covers .925 over all draws, below what a floor of .92 can pass with this many draws, and the label is what the `T57` rows claim. So they gate on labelled draws, and the limits state the coverage over all draws. Coverage among labelled draws and their share are reported in every cell.
- **Replications:** 8,000 a positive, C, E or control cell and for D1, D2, D5 and D6; 2,000 for D3 and D4.
- **Chance to pass** ([pass_probability.py](evidence/pass_probability.py), exact binomial sums at the pilots' values). P1 to P6 together: .9998, and .96 when the pilots' own error is averaged over. The binding one is P5, .938 over 3,200 draws, .9998 and .97. With E1 and the eight C readings: .9998 and .94. The family target of .90 is met. P6 has no ceiling because a longer interval is no defect there. L1 and L2 read .18 and .25 and pass with certainty.
  The C pilots are the review's package fits (352 to 752 fits each) and `labelled.csv` for the contrasts: labelled shares .68 to 1.00, labelled coverage .959 to .982. E1, from 978 package fits ([ep.csv](evidence/ep.csv)): .938 today, .965 extended, .965 on the .88 that are labelled. These are small, so the design test runs 4,000 fresh package fits for every C cell and E1 and recomputes every chance before the declaration. If the family falls below .90, the cells get more draws before the declaration, never after.
- **Primary:** its own seeds, n = 2,000 with 20 covariates, coverage floor .90. Bias is reported and not gated, because the point estimate is biased by design. The harness's bias leg gets a declared exemption for this study with that reason, for the design review to accept or refuse.
- **Red-cell reading, declared before the run**

  | red cell | what happens |
  | --- | --- |
  | P1 or P2 | the extension ends: fallback A (stop rules a and b) |
  | D5 or D6 under stop rule (c) | every row that gets the extension reads `experimental` |
  | P3 | the extension stays, and the limits say that the interval over all fits fails with 30 covariates at 2,000 rows. The label stays if P3's labelled draws have a lower end at or above .92; otherwise every row that gets the extension reads `experimental` |
  | P4 | the fewest folds become 10 |
  | P5 | the label needs 2,000 rows, as `T57.in_sample` does |
  | P6, stop rule (b) included | the row waits: the scaling claim of section 2 is wrong and gets a diagnosis |
  | a C cell or E1 | that `T57` row (`T46` for the contrasts, `T51.optimal` for E1) reads `experimental` |
  | a C cell or E1 with fewer than 4,000 labelled draws | undecided: the row reads `experimental` |
  | N1, N2 | the study cannot see the allowance: void, redesign |
  | L1, L2, L3 | the condition on U does not do its work: no label ships, and the row returns to its plan |
  | a positive cell above .98 | the label stays, and the limits state the over-coverage |

  **No limit is chosen from this run.** The limits .35, .8 and 5 folds stay as declared or the label goes. The two exceptions are declared above and only narrow the claim: P4 (10 folds) and P5 (2,000 rows). A better limit found in these draws needs a new declaration with its own review and fresh seeds.

- **Budget:** .07 to .15 s a fit at 2,000 rows and about .7 s at 10,000: under 10 CPU-hours (measured on the pilots' copy and three package fits). E1 takes about 3.3 s a fit, 8 more hours. One cloud runner.
- **Comparator:** none exists, as for `learned-rule-optimal-value`.

**Studies that stand.** `learned-rule-optimal-value`, `learned-rule-optimal-compositions`, the optimal cells of `learned-rule-ep` and `learned-rule-ep-declared`, and S7 of the omitted-variable studies. Their intervals only get longer, so no passing coverage floor can fail for being too low. The over-coverage ceiling .98 is not at risk at an allowance of .1 SE (.946 becomes .954). Their plug-in fits at 2,000 rows with 2 covariates stay labelled (L3; the review measured 1.00 for weights, strata and both intermediate levels). The two EP studies' fits do not all: about .88 do (E1's pilot). Their verdicts do not read the label. Each gets a row in `recorded-before.md`. Their negative controls miss by far more than the allowance.

## 6. Plots and assessment

No new estimator, engine, target, estimand, result class or support key. One new reason and one note code.

| reader | after |
| --- | --- |
| forest and estimate plots, band plots | supported: they draw `ci`, now asymmetric; a test draws one |
| omitted-variable bound, contour, robustness value | supported: limits move (section 3); the point bound does not |
| `benchmark()`, `simulated_confounding` | unchanged: they read point estimates or refit |
| `refute` with `negative_control_outcome` | changed: it reads the p-value (`validation/refute.py:7612`). Its null is no effect of the rule, and the allowance makes it reject less. Its `z` clause takes the same allowance; test on a known-mechanism contrast |
| the other `refute` tests, validation, positivity | unchanged: they compare point estimates or read nuisances |
| E-value, missingness tilt | refused already (F27) |
| `CoverageStudy` | supported: reads `ci` and the p-value |

## 7. Docs

- `point-treatment-tmle.md`, "The value of the optimal rule": the estimate, why the interval stays valid, the side, the label's limit, and the table of compositions. The sentence that the interval is the learned-rule fit's changes.
- `inference.md`: the allowance among the interval rules, and the p-value.
- `docs/user-guide/inference.md` and `reading-output.md`: the allowance and the new label reasons. `cv-tmle.md:192`: fewer than 5 folds now changes a label. `scope-and-refusals.md`: the routes with no estimate.
- `docs/user-guide/learned-rules.md:181`: two paragraphs. The best rule's value is higher than the learned rule's by an amount that grows with the covariates; the interval allows for it; with many covariates report `ey_learned_rule`. When the effect is very small, no interval here is reliable, also under a `supported` label, with the numbers.
- `validation-methods.md`: the omitted-variable limits at zero strength.
- Method evidence: a page for the new study, the recorded-before notes, `evidence.md`, the validation grid.
- `treatment-rules.ipynb`: its text says that the optimal value's numbers are the learned rules' and quotes the interval, so the text changes and the page is run again.
- The roadmap has no X331 section. F27 keeps the exceptional law.

## 8. Order and dependencies

0. [X332](../X332/scope.md) takes the label of `ey_learned_rule` on fits whose fold rules are unsettled (section 1). It follows this row.
1. The plan review, then the independent challenge. No library code before its checked findings are closed.
2. X329 merges (`_composition_labelled`, `_own_regime`).
3. Code, tests, implementation review and independent review. Then the study's design review, the run, docs, one PR.

X328 edits the license of the same limits in `_interpretation.py`: no shared lines. X330 moves `_support_rows.py`: this row merges first, or adds its three constants to the new module. X316 also edits shared support: agree the order in both logs.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Should the weak-effect cell gate on coverage? | No. Most of its shortfall is not regret (the true regret restores .92). It gates the label instead (L2), and the limits state the coverage of the fits that stay labelled and of all fits |
| 2. Correct the 15% to 20% that the estimate runs low? | No. Any factor would be fitted to this law. A bound that holds for any effect size (.17 s at every row) reaches only .91 to .94 on the weak laws (`covers_bound`) and adds .43 SE where .10 is right (`upper_bound`) |
| 3. Report a longer interval or move the estimate? | Longer interval (finding 6) |
| 4. Is .35 the right limit on U? | Yes, from the pilots: .30 loses two thirds of the fits with 20 covariates, .40 keeps 37% of weak-effect fits (`labelled_30`, `labelled_40`). The study tests it on fresh draws |

**For the independent challenge.** Please test the estimate itself with examples of your own: where it is noisy (few folds, small n, adaptive learners), and where the value is not biased downward (no effect, one treatment best for everyone, a rule learned almost perfectly). Also whether the label's conditions, which read the same sample, select samples whose interval misses, and whether U separates laws where the interval works from those where it does not. Finding 9 is a law where it does not: should the label be kept on the reasons in 2a.4, or should every fit read `experimental`?
