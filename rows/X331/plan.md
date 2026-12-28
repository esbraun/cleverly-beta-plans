# X331 plan: extend the optimal rule's interval by its estimated regret

Rev 7, 2026-12-28. Rev 7 sizes the study again with X332's standard error (section 5a) and changes nothing else

Code is cited at cleverly-tmle `8edc2e2b`, the head of PR 1315 (X329), which this row builds on. `influence` is `src/cleverly/inference/influence.py`.

**In short.** The value of the optimal rule is estimated by the value of a rule learned from the data, which is lower. That gap, the regret, is ignored by the interval, so with many covariates the interval sits too low: at 2,000 rows with 20 covariates a `supported` 95% interval covers .85.
The fit already holds what is needed to estimate the regret: how much the fold rules' effect estimates differ. This row adds that estimate to the end of the interval that faces the optimal value. Coverage goes to .95. The new interval always contains today's, so it never covers less. The point estimate and standard error stay.
Every fit that gets the extension reads `experimental` (section 2b). When effects are small, no reading of the same sample tells the intervals that miss from the others.
The owner decided this on 2026-12-25 (section 2b).

## 0. What was checked, and sources

Numbers are in [regret.csv](evidence/regret.csv) and [labelled.csv](evidence/labelled.csv), from [regret_pilot.py](evidence/regret_pilot.py), a numpy copy of the fit; `labelled.csv` screens on U and the allowance only and prints its number of draws. [check_against_package.py](evidence/check_against_package.py) shows that its estimate and SE equal the package's to 2e-7 on three samples. [ep_pilot.py](evidence/ep_pilot.py) runs the EP rule through the package. "SE" is the reported standard error. Correct logistic outcome model with main terms and their products with treatment, known mechanism, 10 folds and n = 2,000 unless stated.

| # | finding | evidence |
| --- | --- | --- |
| 1 | **The finding is real.** The two-sided 95% interval covers .946 with 2 covariates, .933 with 6, .856 with 20, .742 with 40, and .865 at n = 500 with 10 | `covers`, 5,824, 3,360, 2,144, 2,112 and 3,200 draws; the package itself gives .853 with 20 ([X328](evidence/x328-drift.csv)) |
| 2 | **The regret is the cause.** It is .10, .27, .76, 1.24 and .65 SE in those fits, and the bias equals it. The same interval covers the learned rules' own value at .948, .949, .935, .928 and .924 | `regret`, `bias`, `covers_learned` |
| 3 | **It can be estimated from the fit** (section 2). Estimates .10, .26, .65, 1.01 and .52, with a spread of .04 to .07 between samples | `estimated` |
| 4 | **Extending the upper end by it repairs coverage:** .954, .959, .951, .940 and .938. With the true regret in its place: .953, .962, .963, .959 and .952 | `covers_extended`, `covers_true_regret` |
| 5 | Covariates squared over n is not the right scale. On a law with a weak effect (blip .15 W1) 2 covariates at n = 2,000 are enough for coverage of .888, inside X328's cap. On a law where treatment helps everyone (`constant_rule`) 2 covariates have no regret | `weak_blip`, `constant_rule` |
| 6 | Moving the point estimate up by the estimate is worse: .848 on the `exceptional` law with 20 covariates, against .915 today and .943 for the extended interval | `covers_shifted` |
| 7 | **The extension is not enough when the effect is small.** With 2 covariates at n = 2,000 it covers .915 on the weak-effect law and .903 where everyone gains a little (blip .15). The contrasts with treating everyone or no one do worse, .840 and .842 on the weak-effect law (.80 today). The learned rules' own value fails there too (.900 and .915): the fold rules do not settle | `weak_blip`, `small_constant`, `no_one_extended`, `everyone_extended` |
| 8 | **The fit mostly shows when that happens.** The share of rows on which a fold's rule could go either way (U, section 2) is .12 with 2 covariates on the study's law and .32 with 20, but .46 on the weak-effect law and .50 with no effect. Reading `supported` only at U of at most .35 labels all, 79%, 25% and 18% of those fits. The labelled fits cover .955, .968 and .928 on the first three laws | `unsettled`, `labelled.csv` |
| 9 | **Not when the effect is very small.** With blip .05 W1, which meets every condition of the theory, 18% of fits are labelled and they cover .858 (5,314 fits), and their contrasts .848 and .840. With a constant blip of .05: 21%, .889 and .870. U is then low only when chance made the estimated effects large, and the same chance made the value too high. The share of all fits that read `supported` and miss falls from .115 to .026, but mostly because fewer fits are labelled: taking the label from the same number of fits at random would give .017. **The [independent check](independent-plan-review-check.md) found worse:** with no effect the labelled fits cover .802 and .794 (contrast with no one), and with a learner that picks its model by BIC and a constant effect of .2, .857 and .772. There is no floor | `tiny_blip`, `tiny_constant`, `labelled_misses`; the check, finding 1 | `tiny_blip`, `tiny_constant`, `labelled_misses` |

Sources: `docs/technical-reference/point-treatment-tmle.md:2742-2765` (the licence and conditions C3f, C7, C8, from van der Laan and Luedtke 2015, *Journal of Causal Inference*, section 7.2 and Lemma 1, as that page cites them). No paper was read for this plan and none is cited for the regret estimate, which is the package's own step. The proof that the interval stays valid needs none (section 2).

**Severity: S2.** `supported` intervals miss at sizes people use, and nothing tells the user. The estimate itself is the documented one.

## 1. Scope

**What ships**

1. A regret estimate for every cross-fitted fit of `ey_optimal_rule` with two arms and at least two folds, whose rule is the plug-in rule, `loss="blip"` or `loss="ep"`.
2. The interval, p-value, simultaneous band and omitted-variable limits of the optimal value and of `ate_optimal_rule` allow for it, on the side where the target can lie.
3. The estimate is printed with the interval: "The upper end includes 0.0098 as an estimate of the gap between the learned rules and the best rule (0.65 standard errors)." The note never says that the interval covers the whole gap. The count of standard errors is on the reported scale.
4. U and the allowance are printed as diagnostics. They set no label.
5. The label of section 2b, for the optimal value in every form, in-sample fits included.

**Per row**

| row | after |
| --- | --- |
| `T46`, `T57.weighted`, `.strata`, `.known_regimes`, `.intermediate` | extended interval, `experimental` |
| `T51.optimal` (EP rule) | the same, with a study cell of its own (E1). The estimate reads the fold curves. The gap between the EP limit rule and the optimal rule is not in it, and the row's limits already say so |
| `T57.in_sample` | today's interval: one rule, so no fold spread. `experimental` too. Its bias is +.10 SE on the study's law only. With no effect it is +.97 SE and the interval covers .869, less than the extended one (.909). Left `supported`, it would send users to the worse interval |
| experimental fits (estimated mechanism, clusters, repeats, stacked, fold targeting, `loss="blip"`) | extended interval, same label |
| three or more arms, `loss="weighted_classification"`, a frozen-rule replay | no estimate, today's interval, already `experimental`; the note says that the interval does not allow for the regret |
| `ey_learned_rule`, `ate_learned_rule` | no change: their target is the learned rules' own value |

**Answers to the scope file.** (1) The interval is repaired. The label reads no property of the fit (section 2b). (2) The same holds for `ate_optimal_rule` and the `T57` rows. (3) The docs keep the optimal value where a user asks for it, and say that with many covariates `ey_learned_rule` has the shorter interval and needs no allowance.

**Relation to X328.** Not reused: its cap reads covariates (finding 5) and misses small effects. X328 keeps its cap on the *license* of the omitted-variable limits. Those one-sided limits move outward here but still cover less than .95 (`upper_extended` .924 with 20 covariates), so its cap stands unless a later study widens it.

**Fallback, if the study rejects the extension** (section 2a.4): today's interval, with the label of section 2b and a note that the interval does not allow for the regret.

**Refused or left out.** A correction at exceptional laws, where theory gives no interval (roadmap F27). `ey_learned_rule` keeps its own label where U is large: its interval covers .906 on the weak-effect law. That is condition C3 of row `T39`, already in its limits, and whether its label should read U too is a row of its own, [X332](../../archive/closed/2026-12-28-X332.md), to be judged by the standard of section 2b. A gap that no fold spread shows: a learner whose limit rule is wrong (`wrong_limit` covers .09 and still will), and shrinkage bias (section 2a).

## 2. Theory

Notation: blip b(W) = Q(1, W) - Q(0, W); b_v its estimate by fold v; V folds. The estimate less the target is the learned-rule error, mean about zero, minus the regret R = V^-1 sum_v E[ |b| 1{d_v != d_0} ] >= 0.

**The estimate.** At each row i, with b_bar the mean of b_v(W_i) over all V folds,

    s_i^2 = sum_v (b_v(W_i) - b_bar_i)^2,        R_hat = mean_i |b_bar_i| Phi(-|b_bar_i| / s_i).

The fold fits share most of their rows, so they differ less than independent fits do. By the grouped jackknife the variance of a full-sample blip is (V - 1)/V times that sum, and one fold's rule, learned on (V - 1)/V of the rows, has V/(V - 1) times the full-sample variance. The factors cancel. This assumes folds of about equal size and a learner whose estimate is close to an average over rows. **It fails for a learner that selects** (BIC, AIC, a pretest, a sparse lasso): its folds agree with each other, so the spread is small while the regret is large (section 2a.3). On 60 samples with 20 covariates s^2 averages .0112 against a true variance of .0110 ([jackknife_check.py](evidence/jackknife_check.py)).
If b_v(W_i) is normal around b(W_i) with that variance, its expected loss at the row is |b| Phi(-|b|/s). Averaged over a blip with density f at 0, this is f(0) s^2 / 2 to first order, whether b or b_bar is plugged in, provided f is flat over a few s around 0. Row by row it is not unbiased: at b = 0, s/2, s, 2s and 3s the plug-in averages .117, .114, .103, .062 and .022 of s where the loss is 0, .154, .159, .046 and .004. So R_hat runs low when most effects sit near one s (37% low for a constant effect of about one s) and high when they are zero or a few s. No plug-in avoids this, since the data do not tell a zero effect from one of size s. The mean over rows takes the estimate's own weights: fold, stratum, observation. A row where every fold says exactly 0 (b_bar = s = 0, as when a lasso drops the treatment) adds nothing to R_hat.

**The unsettled share.** U = mean_i 2 Phi(-|b_bar_i| / s_i), with the same weights. It estimates the mass of rows whose effect is within the noise of a fold's rule. It tends to 0 when no mass of rows has a zero effect and, besides, the fold blips converge fast enough that s_i / |b(W_i)| tends to 0 for almost every row. C3 and C7 alone do not give that: they bound the rules and not the blips. When it stays large the fold rules differ at random, the learned value's error has an extra part that its SE does not hold, and the regret estimate is least accurate. Both theory conditions are then in doubt, whatever learner was used. A row with b_bar = s = 0 counts as U = 1: the fit says nothing about it. U reads the estimated effects, so it cannot tell a very small effect that looks large by chance from a real one (finding 9).

**Validity needs nothing about R_hat.** R_hat >= 0 is added to an end, so the new interval contains the old one, within `bounds`, in every sample. Wherever the old interval has asymptotic coverage of at least .95, so has the new one, for any learner. This says nothing where the old one fails, as at an effect of about one SE.
**No asymptotic cost under the conditions.** Under C7 and C8, and with a parametric or fast enough learner whose blips also converge on the rows it was trained on, s_i shrinks like b_v - b, so sqrt(n) R_hat goes to 0 as sqrt(n) R does, and the extended interval is asymptotically the old one. At an exceptional law sqrt(n) R_hat need not vanish. Where it does not, the interval is wider, and today's is too short there.

**Which side.** A value or contrast that adds the optimal value can lie above what the estimate centres on. One that subtracts it (`reference=` names the learned rule) can lie below. The code reads the sign that the builder used for the contrast, never the regime reference code: with the natural course as the only comparator that code is 0 and the contrast is still rule less natural course (`targets/builtin.py:858-901`). Each estimate carries two nonnegative numbers, `below` and `above`. For a linear combination with gradient c: above = sum c+ above_k + c- below_k, and below the reverse. A nonlinear contrast takes the delta-method gradient on the reported scale. For a ratio that includes the ratio itself as a factor.

**Linear remainder.** The form does not arise. No regression is fitted on an estimated index, and the regret is second order.

## 2a. Early challenge

**1. Can it work at all?** Yes on laws with settled rules (findings 3 and 4): with 20 covariates the target needs +.094 of coverage, the version that knows the true regret gives +.107 and the estimate +.095. No on laws with small effects (finding 7): even the true regret restores only .90 to .94, because the rest is not regret. Hence section 2b.

**2. Which routes reach the code?**

| route | state |
| --- | --- |
| folds | 5 and 10 covered by study cells; 2 to 4 not measured in the study, and the note says that the estimate runs low there (V = 2 covers .906); one fold has no estimate |
| repeats | each draw carries its own numbers. The estimate is the mean over the draws, so its gap is the mean regret and it takes the mean of `below`, `above` and U. `contrast()` and `ratio()` read the mean estimates, so they apply the side rule to the mean record. A unit test of each |
| clusters | same formula, since folds keep clusters whole; `experimental` already; unit test |
| weights, strata, intermediate levels | the mean takes the weights, the stratum's rows, the level's blips; study cells C1, C2 and C4 and a unit test each |
| contrasts | `ate_optimal_rule` in both directions, against static regimes and the natural course, alone and together; `result.contrast` over strata, MOVER and range-logit intervals, transforms; unit tests |
| refits (`benchmark`, `simulated_confounding`, bootstrap) | a refit computes its own estimate. The full-refit bootstrap of a learned-rule fit is refused already. Frozen-rule replays have none. The `negative_control_outcome` test reads a p-value on a fit that learns its rules again, so it takes the allowance (section 6) |
| retargets | the fold moments are stored with the nuisances, so a retarget reads them again and keeps the allowance. A direct `TMLE.retarget()` applies no label added after the fit, as its docstring says of the sparse-arm label; the label of section 2b comes from the support key, so it is there too |
| stored copies | the two numbers are fields of the estimate; pickle test |
| empty cells | a stratum with no rows keeps its refusal |
| unconverged fits | the outcome model's own warnings; the spread need not grow, so the interval may not allow for it |
| equal blips in every fold (s = 0) | R_hat = 0; U = 0 at the row, or 1 where the blip is 0 too |
| a contrast with SE 0 (the rule copies the comparator) | today [0, 0], no p-value and `supported`, on 13% of fits of one law. After: the end moves by the allowance and the p-value follows section 3.4. With an allowance of 0 the interval stays [0, 0], and a note says that the rule copied the comparator in every fold |
| EP rule | study cell E1 |

**3. Which input would break the rule?**

| input (n = 2,000) | true, estimated regret | today | extended, all fits | inside U <= .35 and allowance <= .8 SE: share, coverage | inside and missing |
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
| **BIC picks among no, constant and varying effect; constant effect .2** (the check) | 2.33, .20 | .280 | .316 | .12, .857 | .017 |
| AIC, the same (the check) | not quoted | .695 | .739 | .51, .957 | .022 |
| ridge penalty 20, 20 covariates: shrinkage bias is not in the fold spread | .89, .52 | .832 | .923 | .64, .956 | .028 |
| 2 folds, 20 covariates | 1.18, .76 | .722 | .906 | none: too few folds | 0 |
| 50 covariates | 1.41, 1.16 | .672 | .925 | none: above .8 SE | 0 |
| 10 covariates at n = 500 | .65, .52 | .865 | .938 | .28, .954 | .013 |
| everyone benefits, 2 and 20 covariates | 0 and .13, 0 and .23 | .944, .943 | .944, .956 | 20 covariates: 1.00, .953 | .048 |

What remains. For correct parametric fits with at least 5 folds the estimate runs 15% to 20% low when the regret is large and up to 37% low for small effects. It is 35% low with 2 folds and 42% low under the ridge penalty. With BIC it is under a tenth of the regret: the interval is then hardly longer than today's, and the user-facing text says so. The forest, boosting and lasso lines of the file have 16 to 64 draws and show only that the estimate is of the right size.
**4. What ends the row?** The extension is judged on all draws. If P1, P2 or the primary fails its floor, the extension does not ship and the fallback of section 1 does. This rule was written after the pilots, so the study reads it on fresh draws. The label has no gate, because no evidence in this row can earn it (section 2b).

## 2b. The label

**Decided by the owner on 2026-12-25: always `experimental`,** out of the three options below. No new row to earn the label back was asked for.

**Every fit whose target is the optimal value reads `experimental`,** contrasts and in-sample fits included. This is the independent check's recommendation, and it replaces the label conditions of revs 1 to 4.

Reasons:

- Label conditions on U, the allowance and the folds pick the wrong fits when the effect is about one SE or less. The limit moves with the SE, so more rows do not help: at 8,000 rows and half the effect the labelled value covers .869.
- It is general. If a share p of fits keeps the label, up to .025 / p of those can miss on the lower side alone. A label read from the same sample has no floor.
- A user cannot see that they are in this case, and risk differences up to about .025 at 2,000 rows are ordinary.
- No gate would show it. Rev 4's stop rule would have fired with probability 3 in 100,000 at the pilots' values.

Cost: fits on which the word was right lose it, such as all of them on the study's law with 2 covariates (.954) and 78% with 20 (.968).

**How.** `T46`, `T51.optimal` and all `T57` rows leave the support registry (`_support_rows.py`), so family `P12` matches no row and reads `experimental` by the ordinary rule. The reason printed for `P12` is its own: the interval can miss when effects are small, whatever the fit shows. The text points to U and the allowance. The removed rows' measured limits move to the reference page. No constant, no learner class and no setting is read.

**Options not taken**

| option | what changes in this plan |
| --- | --- |
| `experimental` now, and a new row to earn the label back | nothing here. The new row tests the conditions of rev 4 with the lower end at 2.58 SE. The check measured .935 at worst where at least 10% of fits are labelled, .906 at 5% and .82 at 2%, after choosing 2.58 on the same draws, so it needs fresh ones |
| keep `supported` when effects look clear | rev 4's three conditions return (`git show 4793afe8d:rows/X331/plan.md`, sections 1 and 3.6) with the check's list of coverages in the limits and no stated floor. The allowance is compared as a product, above .8 x SE with the SE on the reported scale, so at SE 0 any allowance above 0 is `experimental`. The label is set after the draws are combined. A gate at .92 on labelled draws at D5, D6 and D7 is expected to fail, and the limits say so. `T57.in_sample` still loses its label. A repeat of the independent challenge reads that part |

## 3. Code

1. **Fold blips.** `_pooled_rule_arm` (`estimators/_nuisance.py:2703`) and the by-arm step beside it reduce each fold's predictions to one-byte arms inside the worker. For a two-arm fit whose estimands name the optimal value they also return the blip, `float32`. The parent accumulates the mean and the sum of squared deviations, two arrays per level, stores them with the nuisances and drops the slabs. Cost: 4 n V bytes at the peak, 40 MB at a million rows with 10 folds. Other fits hand back what they do today.
2. **Rule learners.** `learned_rule_treat` accumulates `FoldRule.margin` (`interventions/_rule_learners.py:236`) for `blip` and `ep`. **Two scales:** the plug-in blip and the `blip` score are on the outcome scaled to [0, 1] (`:109-133`, `:394-399`), and the `ep` curve is on the outcome's own scale (`:619`). Each source is converted to the reported scale where it is accumulated, so what is stored has one scale.
3. **`src/cleverly/estimators/_regret.py`** (new): from the mean, the spread, the weights and the rows it returns R_hat and U, with U = 1 at a row where both are 0. It joins an area of `tests/docs_map.py`.
4. **`ParameterEstimate.regret: RegretAllowance | None = None`** (`influence:1945`), a frozen record of `below`, `above` and `unsettled`.
   - `_interval_limits` (`influence:2811`) forms today's interval, then moves the ends on the reported scale and clips them to `bounds`. It serves `ci` and `plugin_interval`.
   - `_plugin_wald_test`: the largest of today's p-values over nulls from null - above to null + below. That is today's p-value at the point of the range nearest the estimate, and 1 when the range holds the estimate. The caller's null is read first, as today (`_null_inference_value`, `influence:2869`): one outside the domain of a transform or a ratio is refused, and on the range-logit scale one at or past a bound has p-value 0. New, for an estimate with an allowance above 0: a null strictly outside `bounds` has p-value 0 on every scale, because the clipped interval excludes it (a clustered fit reads the identity scale and has no such rule today). Then the range is clipped to the open domain. A null exactly on a bound uses that range, because the clipped interval can now end there; an estimate with no allowance keeps today's p-value everywhere. At SE 0 with an allowance above 0, p is 1 for a null inside the interval and 0 outside. A status that withholds inference is read first and keeps `nan`, for the ends and for p. The p-value inherits the inversion of today's interval: the two agree exactly where today's limits are nested in the level, which the hand-built MOVER case of the check (finding 2) is not. The `WaldTest` keeps the caller's null. Its statistic is the one at the null that gave the p-value, and 0 when the range holds the estimate.
   - `_band_endpoints` (`inference/multiplier.py:1656`) moves its ends the same way.
   - **The omitted-variable limits add it once.** `bound_limits` and `moved_mean_half_width` (`sensitivity/_limits.py`) call `interval_reference`, which calls `_interval_limits`, and the second multiplies what it reads by a ratio of standard errors. So `_clamped_limit` reads an estimate with `regret=None` and adds the allowance to its finished limit, at both of its returns (`sensitivity/omitted_variable.py:4058`, `:4059`). The robustness value solves the same function.
5. **Where it is set.** In the target builders `_ey_optimal_rule` and `_ate_optimal_rule` (`targets/builtin.py`), through `ctx.finish` and `make_estimate` (`influence:4383`). They run once per draw, fold and stratum, so draws, fold reports and strata all hold it. What combines estimates carries it:

   | builder | rule |
   | --- | --- |
   | fold average (`tmle.py:12246`) | mean over the folds, which is the reported weighting |
   | strata marginal (`_strata.py:930`) | the same share mixture as the estimate |
   | mean over repeats, `mean_over_splits` (`interventions/learned.py:1649`), which a learned-rule estimate uses | the mean of `below`, `above` and U over the draws |
   | median over repeats, `median_estimates` (`influence:4750`) | not reached by a learned-rule fit; it refuses an estimate that holds a record |
   | stratum embedding, `embedded` (`tmle.py:11313`), which rebuilds every stratum's estimate from named fields | carried unchanged |
   | contrasts (`results.py:1050`, `:1268`, `:1939`) | the side rule of section 2, the largest U of the two; the scale factor of a ratio or transform |
   | intermediate levels, `at_level` (`_nuisance.py:1124`) | swaps the moments with the level |

   A test lists every construction site of `ParameterEstimate` and `make_estimate` in `src/`, and every `replace` that sets `psi`, and fails on a new one that neither carries nor waives the record.
6. **Label.** Section 2b.
7. **Text.** The note of section 1 in the estimates table and the learned-rule record; `to_dict()` gains the record when there is one. The reference page states what the extension does and does not cover, the learners that select included.

## 4. Tests

| rule | witness | mutation control |
| --- | --- | --- |
| R_hat and U | hand-computed on 3 rows and 3 folds, with weights and a stratum; a learner that never uses the treatment has U = 1; fold blips .01, .01, .01, .01, .21 give .0195 and U .780; equal wrong blips give 0 and 0 | U = 0 at such a row; (V - 1)/V factor; mean in place of the sum; unweighted mean |
| R_hat against the regret | a law with a continuous blip, flat near 0: mean of 400 fits within 15% of the exact mean regret of their fold rules | zero in place of R_hat |
| R_hat row by row | the plug-in's own exact expectation at b = 0, s and 3s (section 2), by quadrature | |
| scale | a bounded continuous outcome under each of the three losses: outcome and bounds times 10 give the allowance times 10 and the same U | apply the range to `ep`; leave it off the plug-in |
| the side | the optimal value, `ate_optimal_rule`, and the same with `reference=` the learned rule; the natural course alone and beside a static regime, each with and without `reference=`; the values of the known regimes and the natural course carry no record | swap below and above; read the regime reference code |
| contains today's | every scale: range-logit, MOVER, identity, transform, ratio; within `bounds`; one clustered value near 1; one constant arm cell, which keeps `nan` | subtract in place of add |
| p-value | on MOVER pairs from real fits, after asserting that their limits are nested: below alpha exactly when the null is outside the interval, on a grid of nulls, each scale, and nulls near the edge of a transform's domain; a null outside a transform's or ratio's domain is refused; one outside a value's bounds has p-value 0, on the range-logit and the identity scale (estimate .95, above .3, null 1.2); one on a bound agrees with the interval; the statistic is finite whenever the clipped range is not empty, 0 when it holds the estimate; a fit whose rule treats everyone, at SE 0 | leave the p-value at today's |
| propagation | difference of two strata, whose allowances sit on opposite sides; each stratum and the marginal of a stratified fit against hand values; a repeated fit whose draws have different allowances, its own estimate, `contrast()` and `ratio()` from the mean record; `ratio()` with the rule on top and then below, and the odds ratio, against hand values far from 1; the two levels of an intermediate, with different values; a stored fit; a retarget | drop the field at each construction site in turn; take the first draw's record, or the largest, for the mean; leave out the factor of the ratio |
| band and limits | the band contains today's; the omitted-variable limit moves by exactly the allowance at zero and at nonzero strength, for a value and a MOVER contrast | add it again inside `interval_reference` |
| label | value, both contrasts, EP, weights, strata, levels, in-sample, a direct retarget: `experimental`, with the `P12` reason; `ey_learned_rule` on the same data keeps its label | put `T46` back |
| no other fit moves | `ey_learned_rule` on the same data keeps its interval bit for bit; point, SE and curve of the optimal value equal it bit for bit | |
| refused routes | three arms, `weighted_classification`, replay: no allowance, with the note | |

`test_learned_rule_optimal.py` and `test_learned_rule_optimal_compositions.py` assert that the *interval* equals the learned-rule fit's. That assertion changes to point, SE and curve, plus the exact allowance. No threshold is loosened.

## 5. Study: `learned-rule-optimal-regret`, new, gated

Law `non_exceptional` of `_learned_rule_law.py` with independent normal noise covariates, a correct logistic outcome learner (main terms and products with treatment), known mechanism. The verdict reads the package's interval against the optimal value.

| cell | n, covariates, folds | role and gate |
| --- | --- | --- |
| P1 | 2,000, 2, 10 | positive: the 99% Clopper-Pearson interval of coverage inside .92 to .98, all draws |
| P2 | 2,000, 20, 10 | the same |
| P3 | 2,000, 30, 10: a large regret, 1.02 SE | the same |
| P4 | 2,000, 20, 5 | the same |
| P5 | 500, 10, 10 | the same |
| P6 | 10,000, 40, 10 | lower end at or above .92 only: the pilot reads .972 |
| C1 to C4 | weights, strata (marginal and each stratum), contrasts with no one and everyone (each in one direction, one with `reference=` the learned rule), intermediate (each level), 2,000 with 20 | reported on all draws, no verdict: the compositions read `experimental`. Eight readings: one, three, two, two |
| E1 | EP rule: `optimal_estimator` of `_learned_rule_ep_law.py`, 2,000 with 2, 10 folds, on `non_exceptional` | reported, as the C cells |
| N1 | P2's draws with the allowance removed | control: the upper end of the coverage interval below .92 |
| N2 | P2 with the allowance on the other side | control: the same |
| D1 | weak effect (blip .15 W1), 2,000 with 2: value and both contrasts | reported, no verdict |
| D2 | small constant effect (blip .15), 2,000 with 2, the same readings | reported |
| D5, D6 | very small effects, blip .05 W1 and constant .05, 2,000 with 2, the same readings | reported |
| D7 | a learner that picks by BIC among no, constant and varying effect; constant effect .2; 2,000 with 2, 5 folds | reported |
| D3, D4 | ridge with 20; exceptional with 20 | reported |

- **Why coverage and not the SE ratio.** The interval is no longer the estimate plus or minus 1.96 SE. The regret adds spread that the SE does not hold, and the allowance is there to absorb it. The SE ratio is reported against the learned rules' value, and is expected near .93 with 20 covariates. Both tails are reported in every cell: with 20 covariates the target lies above the interval in more samples than below it (4.2% of samples in the pilot).
- **All draws gate.** No verdict reads a label. U, the allowance and the coverage inside U <= .35 and allowance <= .8 SE are reported in every cell, for a later row that may want the label back.
- **Replications:** 8,000 for P1 to P6, N1 and N2; 4,000 for C1 to C4, E1, D1, D2 and D5 to D7; 2,000 for D3 and D4.
- **Chance to pass** ([pass_probability.py](evidence/pass_probability.py), exact binomial sums at the pilots' values). P1 to P6 together at least .9998, and at least .96 with the pilots' own error averaged in, as one minus the sum of the failure chances. The weakest is P5: .938 over 3,200 draws of the copy, and .934 in the check's package fits, where it passes with probability .986. P6 has no ceiling because a longer interval is no defect there. The design test runs 4,000 fresh package fits of P5 and recomputes the family chance before the declaration. If it falls below .90, the cells get more draws before the declaration, never after.
- **Primary:** its own seeds, n = 2,000 with 20 covariates, coverage floor .90. Bias is reported and not gated, because the point estimate is biased by design. The harness's bias leg gets a declared exemption for this study with that reason, for the design review to accept or refuse.
- **Red-cell reading, declared before the run**

  | red cell | what happens |
  | --- | --- |
  | P1, P2 or the primary, below the floor | the extension does not ship: the fallback of section 1 |
  | P3, P4 or P5, below the floor | the extension ships, and the reference page says that it fails with 30 covariates at 2,000 rows, with 5 folds, or at 500 rows |
  | P6, below the floor | the row waits: the scaling claim of section 2 is wrong and gets a diagnosis |
  | N1, N2 | the study cannot see the allowance: void, redesign |
  | any positive cell above .98 only | the extension ships, and the page states the over-coverage |

- **Budget:** .07 to .15 s a fit at 2,000 rows and about .7 s at 10,000: under 10 CPU-hours (measured on the pilots' copy and three package fits). E1 takes about 3.3 s a fit, 4 more hours. One cloud runner.
- **Comparator:** none exists, as for `learned-rule-optimal-value`.

**Rev 7: section 5a replaces the sizes and chances above, which were computed before X332.**

### 5a. The study as declared, with X332's standard error

Declared at cleverly-tmle `7245d8dd`, after the [design review](design-review.md) of `a64fb690`. X332 adds the covariance between folds to the standard error, so every number above was measured again on fresh fits of the package itself (`tests/studies/learned_rule_optimal_regret_pilot.csv`, 29,500 fits, none failed).

| cell | draws of the pilot | coverage | without the allowance | regret, allowance (SE) | chance to pass at 8,000 |
| --- | ---: | ---: | ---: | --- | ---: |
| P1 `covariates_2` | 4,000 | .958 | .951 | .09, .10 | 1.000 |
| P2 `covariates_20` | 4,000 | .965 | .885 | .71, .60 | .9995 |
| P3 `covariates_30` | 4,000 | .961 | .834 | .94, .77 | 1.000 |
| P4 `covariates_20_5_folds` | 4,000 | .963 | .881 | .75, .61 | 1.000 |
| P5 `covariates_10_500_rows` | 8,000 | .964 | .911 | .58, .47 | 1.000 |
| P6 `covariates_40_10000_rows` | 1,500 | .970 | .903 | .70, .66 | 1.000 |
| N1 no allowance, N2 wrong side (P2's draws) | 4,000 | .885, .889 | | | 1.000, 1.000 |

- **All gated cells pass together with a chance of at least .999,** with the pilot's own error averaged in and the misses added. The .98 ceiling is not at risk, and the check of P5 that section 5 asked for is this pilot.
- **The controls keep their power.** The longer standard error closes about .03 of the shortfall of .095 at 20 covariates and the allowance closes the rest.
- **Changes from section 5.** The primary is P1's setting on its own seeds, not P2's. With 20 covariates the estimate is biased by design (-.71 error SDs), so the harness's bias leg would need an exemption; with 2 it is -.10 and the primary passes all its legs without one. P2 gates the 20-covariate claim, with the stricter floor of .92. C3 is two settings, one for each direction, and both contrasts are read in each.
- **The red-cell table of section 5 is replaced by this list.** A coverage cell is red when its 99% interval does not meet the gate. When several readings apply, the first one holds, and 4 and 5 can both hold:
  1. N1 or N2: the study is void.
  2. The primary's coverage leg, P1 or P2 red at the floor: the extension does not ship (section 1, fallback).
  3. The row waits for a diagnosis: P6, whose allowance is then too small at 10,000 rows; the primary's bias or SE-ratio leg; any cell or the primary with more than 1% failed fits.
  4. P3, P4 or P5 red at the floor: the extension ships, and the reference page says that it fails with 30 covariates at 2,000 rows, with 5 folds or at 500 rows.
  5. P1 to P5 red only above .98: the extension ships, and the page states the over-coverage.

  A cell that ships red is diagnosed first. With no defect found, the study is registered as `reporting` with an owner row.
- **What the gates can see:** the mean size of the allowance to about 40% either way. An allowance 1.2 times too large passes most cells. Its construction is tested by hand values in the unit tests. The primary covers the same with and without the allowance, so no page cites it for the allowance.
- **D3's ridge learner** is a logistic model with penalty 20. D4 has 20 covariates and no effect.
- **Budget, measured:** 33 CPU-hours, of which the EP cell takes 15 (14 s a fit, because the covariance refits the rule without each pair of folds). Three shards on 4-core cloud runners take about 3 hours each.

**Studies that stand.** `learned-rule-optimal-value`, `learned-rule-optimal-compositions`, the optimal cells of `learned-rule-ep` and `learned-rule-ep-declared`, and S7 of the omitted-variable studies. Their intervals only get longer, so no passing coverage floor can fail for being too low. The over-coverage ceiling .98 is not at risk at an allowance of .1 SE (.946 becomes .954). Their verdicts do not read the label. With their rows gone from the registry they stay as evidence for the reference page. Each gets a row in `recorded-before.md`. Their negative controls miss by far more than the allowance.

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

- `point-treatment-tmle.md`, "The value of the optimal rule": the estimate, why the interval stays valid, the side, why the label is `experimental`, where the estimate fails (learners that select, few folds, small effects), and the table of compositions, now `experimental`. The sentence that the interval is the learned-rule fit's changes.
- `inference.md`: the allowance among the interval rules, and the p-value.
- `docs/user-guide/inference.md` and `reading-output.md`: the allowance, U and the new reason. `cv-tmle.md:192`: with fewer than 5 folds the allowance runs low. `scope-and-refusals.md`: the routes with no estimate.
- `docs/user-guide/learned-rules.md:181`: two paragraphs. The best rule's value is higher than the learned rule's by an amount that grows with the covariates; the interval allows for an estimate of it, which can be far too low when the learner selects variables; with many covariates `ey_learned_rule` asks an easier question. When effects are small, no interval here is reliable, that of `ey_learned_rule` included, with the numbers.
- `validation-methods.md`: the omitted-variable limits at zero strength.
- Method evidence: a page for the new study, the recorded-before notes, `evidence.md`, the validation grid. The rows of the optimal value leave the lists of supported rows, and pages and notebooks that call it `supported` change.
- `treatment-rules.ipynb`: its text says that the optimal value's numbers are the learned rules' and quotes the interval, so the text changes and the page is run again.
- The roadmap has no X331 section. F27 keeps the exceptional law.

## 8. Order and dependencies

1. [X332](../../archive/closed/2026-12-28-X332.md) takes the label of `ey_learned_rule` where effects are small, by the standard of section 2b. It should be decided soon after, because that value stays `supported` with an interval that covers .887 with no effect.
1. The [independent challenge](independent-plan-review.md) is [checked](independent-plan-review-check.md) and answered in section 10.
2. X329 merges (`_own_regime`).
3. Code, tests, implementation review and independent review. Then the study's design review, the run, docs, one PR.

X328 edits the license of the same limits in `_interpretation.py`: no shared lines. X330 moves `_support_rows.py`: this row merges first, or removes the rows from the new module. X316 also edits shared support: agree the order in both logs.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Should the weak-effect cell gate on coverage? | No. Most of its shortfall is not regret (the true regret restores .92). The label says it instead |
| 2. Correct the 15% to 20% that the estimate runs low? | No. Any factor would be fitted to this law. A bound that holds for any effect size (.17 s at every row) reaches only .91 to .94 on the weak laws (`covers_bound`) and adds .43 SE where .10 is right (`upper_bound`) |
| 3. Report a longer interval or move the estimate? | Longer interval (finding 6) |

## 10. The independent challenge, answered

| finding | checked severity | answer | where |
| --- | --- | --- | --- |
| 1 the label selects misses | major | adopted: no label from the sample. Closed by the owner's decision | 2b, 0 (finding 9) |
| 10 no gate tests the label; missing outcomes | major | adopted: label gates and conditions are gone, every gated cell and the primary has one outcome | 2a.4, 5 |
| 2 MOVER | minor | adopted: the exact claim, and real pairs in the test | 3.4, 4 |
| 3 repeats | minor | adopted: the mean record; `median_estimates` refuses a record | 2a.2, 3.5, 4 |
| 4 assumptions of the estimate | minor | adopted, with the learners that select in the table, a cell (D7) and the text for users | 2, 2a.3, 4, 5, 7 |
| 5 U and exceptional laws | minor | adopted | 2 |
| 6 units, SE 0, clipping | minor | adopted | 1, 2, 2a.2, 3.4, 4 |
| 7 direct retarget | minor | mostly gone: the label comes from the support key | 2a.2, 4 |
| 8 natural course, ratios, levels | minor | adopted | 2, 2a.2, 3.5, 4 |
| 9, 11 pilots | nit | adopted | 0, 5 |

The check also found that MOVER intervals are far too wide for two nearly equal means on a `supported` row (`T31.incremental`). That does not belong to this row: [X334](../X334/scope.md).
