# P1 plan review (plan rev 1, code `b7e799cb`)

**Verdict: amend then implement.** The estimands, identification, the two projection influence
curves, their product remainders and the linear-remainder verdict are right. One shipped interval
formula is wrong (`assess_score`), and the study designs have cells and controls that cannot do
their job on the plan's own laws. Every fix stays inside P1; none needs a replan.

Counts: **2 blockers, 12 majors, 15 minors, 5 nits.**

Reviewer: adversarial statistician and code reviewer, 2026-11-05. All code anchors were opened at
the working tree (`git diff b7e799cb --stat` shows only `docs/roadmap.md` changed). Probe scripts
are under `/tmp/claude-0/-home-user/b1a57f55-acf2-574c-a239-db51ada81161/scratchpad/p1review/`
(`check1.py` to `check5.py`, `time_hgb.py`), run with `.venv/bin/python -I`. Their outputs are
quoted below.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| Identification list `_POSITIVITY`, `_NO_INTERFERENCE`, `_POINT_TREATMENT` at `targets/builtin.py:64-80` (0, 2.2) | verified |
| `_MSM_ID` at `builtin.py:438`; `_LEARNED_RULE_ID` C1 to C4 at `:160-180` (C3 at `:167-178`) | verified |
| `msm.py:80-90` refuses a design computed from the sample; `check_projection_rank` at `:169`; `MSMSet` at `:839`; `design_kind` rule at `:588-605` | verified |
| `msm-projections.md:40-55` identity-link clever covariate `h phi / g`; `:57-66` the link case | verified |
| `references.md:157` Zheng & van der Laan (2011); `:465` the multiplier-band row; `:2567-2570` the EPL entry (now `:2568-2571`) | verified (EPL entry is off by one line) |
| shipped `simultaneous_bands` over a fixed set of estimates (`inference/multiplier.py:489`) | verified |
| `study.py`: `prepare` `:659`, ATE `:1729`, `LearnedRuleValue`/`OptimalRuleValue` `:2041-2160`, `PointEstimand` `:2378-2398`, `_STRING_ESTIMANDS` `:2403`, `_identify_point` `:3726`, `available_methods` `:4250`, `ep` refusal `:4364-4376`, `estimate` `:4636`, constructors `:4754-4764`, `_estimate_point` `:4779`, `msm=` `:4798-4799`, `CausalResult` `:181` | verified |
| `methods.py`: `ModelSpec` `:422`, `CrossFitting` `:526` (default `n_folds=10`, pooled targeting), `Inference` `:754`, `Runtime` `:814`, protocol `:846`, `SHORTCUTS` `:918`, `TMLEMethod` `:1055` | verified |
| `_typing.py:143` `ParameterAxis`; `targets/base.py:84` `parameter_name`; `submodel.py:1213` `SUBMODEL_BUILDERS`; `targeting.py:735` `solve_with_projection`; `estimators/base.py:207` `target_weights`, `:466` `TMLEResult`, `:1334` `coefficients` | verified |
| `inference/influence.py:2483` `msm_coefficients`; `_nuisance.py:2075` `fit_nuisances`; `crossfit.py:1273` `random_partition`; `bounds.py:123` `resolve_g_bounds`, `:202` `OutcomeScaler` | verified |
| `parametric.py:102` `logistic_newton` takes fractional `y` and weights and has no `offset=` | verified (the plan's "needs an `offset=`" is right) |
| `learned.py`: `LOSSES` `:108`, `RULE_CLASS` `:125`, `LearnedRule` `:331`, `_learner_refusal` `:419`, `_unweighted_member` `:482`; X11 (d2), (j2) records `:2043-2076` | verified |
| `_rule_learners.py`: `INNER_FOLDS = 5` `:68`, `inner_seed` `:75`, `pseudo_outcome` `:97`, `FoldRule.score` `:160`, `fit_fold_rule` `:273`, `fit_inner` `:330`, `rule_learner_treat` `:372` | verified |
| `tmle.py:4276-4284` rule learners truncate at the resolved `g_bounds` | verified |
| `_support_rows.py:785-830` the `T39.<loss>` rule-learner row pattern | verified; but `T40` is taken (finding 19) |
| `vocabulary.py:198` names `ep`; `:457` rule-learner entries | verified |
| `structural.py:2039` `StructuralNestedMeanResult`; `serialize.py:52-57` `_check_result`; `assessment.py:317` `_FAMILY_METHODS`, `:367` `ASSESSMENT_CAPABILITIES` | verified |
| `architecture-invariants.md:165-178` (`ep` named as unavailable at `:167`); `:313` the declared-scale invariant | verified |
| tests: `test_documentation_api.py:39` `EXAMPLE_TARGETS`; `test_capability_row_predicates.py:2241` the `ep` record; `test_registry.py:83`, `:106`; `registry.py:121` `StudyRecord`; `properties.py:1343` `rate` | verified; `rate` does not take an ISE statistic (finding 8) |
| roadmap P1 at `:1938`, grid `:165`, tier `:184`; docs anchors `estimands.md:180`, `:517`, `results-assessment.md:1197`, `point-treatment-tmle.md:1234`, `:1370`, `:1408` | verified |
| CATE projection IC `M^{-1}[phi(tau - phi'beta) + phi (2A-1)/pi (Y - mu)]` (2.3) | **verified** by a Gâteaux check: error 6.06e-4, 6.06e-5, 6.06e-6 at eps 1e-5, 1e-6, 1e-7; dropping the `phi(tau - phi'beta)` term gives 0.566 |
| log-CRR projection IC `-J^{-1} IC_U` with `[expit(eta) - A]` (2.3) | **verified**: error 2.09e-3, 2.09e-4, 2.09e-5 at the same eps |
| CATE remainder is the product `M^{-1} P0[phi sum_a s_a (pi0-pin)/pin (mu0-mu*)]`, identically 0 at known `pi` (2.4) | verified by derivation (standard TMLE second-order expansion of `E[phi tau]`; `M` is empirical and exact) |
| log-CRR remainder: same product with weight `phi(expit(eta) - a)` plus `O(|beta_n - beta_0|^2)` (2.4) | verified |
| linear-remainder audit test: no reduced regression on a fitted index; debiasing is a fluctuation along `(2A-1)phi(V)/pi_n` with `phi` known (2.4) | **passes** the `LINEAR-REMAINDER-AUDIT.md` test. The only regression on a fitted index is the calibration slope, which ships no interval |
| band over a declared grid: a linear image of a fixed-dimension Gaussian, shipped multiplier band (2.3) | verified |
| EP curve carries no interval (1.3, R1) | verified for `predict`, `summary`, assessment; one back door through `assess_score` (finding 12) |
| EP debiasing: Method 1 offset logistic gives the same score equations (6) as Method 2; log-CRR features `(phi, -A phi)` from `H_1 = 1`, `H_2 = -a` (2.5) | verified against `P1-sources.md` sec 2-3 and eq (3) |
| CV sieve size step is leak-free: the fold-`j` risk uses outer nuisances trained on `T_j` and a curve built from inner nuisances on `T_j` (3.6) | verified |
| `MSMProjection` with design `(phi, a phi)` estimates the BLP as its `a phi` block (4.3) | verified by derivation; the identity-link covariate span contains `(2A-1)phi/g` |
| SE-ratio calibration pass probability 0.95 at R = 2,400 under perfect calibration (5) | recomputed: **0.975** (check1.py, 400 sims); 0.795 at R = 1,600. The coverage-floor claim (> 0.98) also holds |
| HGB per-fit cost about 0.1 s (5) | recomputed: 0.071 to 0.081 s at d = 3, 0.154 s at d = 20 (time_hgb.py, one thread); the ep-cate budgets hold |
| ep-crr law keeps `mu(1, w) < 1` without scaling (5.3) | verified: max 0.619 (simple), 0.823 (complex); min `mu(0, w)` 0.0848 (check5.py) |
| source locators of section 0 against `P1-sources.md` | all match, except Thm 1's "Sec 2.3" (not in the record, finding 30) and the Thm 5 oracle (finding 5) |

Commands and outputs quoted in findings:

```text
$ python -I check1.py          # pass probabilities and Gateaux checks
calibration pass prob R=1600 true SE ratio=1.0: 0.795
calibration pass prob R=1600 true SE ratio=0.965: 0.350
calibration pass prob R=2400 true SE ratio=1.0: 0.975
calibration pass prob R=2400 true SE ratio=0.965: 0.520
calibration pass prob R=2400 true SE ratio=0.95: 0.163
type-I rule R=2400 true size=0.05 cap=0.065 (CP level 0.99): pass iff rejections<=128; P(pass)=0.789
type-I rule R=2400 true size=0.05 cap=0.1 (CP level 0.995): pass iff rejections<=202; P(pass)=1.000
heterogeneity power df=1 lambda=13.32: 0.954   P(99% CP lower >= 0.90 | R=1000) = 1.000
heterogeneity power df=2 lambda=13.32: 0.915   P(99% CP lower >= 0.90 | R=1000) = 0.229
CATE projection IC (plan 2.3) Gateaux max error: 6.06e-05
   mutation (drop phi(tau - phi'beta)) max error: 5.66e-01
log-CRR projection IC (plan 2.3) Gateaux max error: 2.09e-04
assess_score risk diff: plan IC [+2(c-Es)(D-c)] Gateaux max error: 1.12e+00
assess_score risk diff: corrected IC [+2c(D-c)] Gateaux max error: 1.42e-05
$ python -I check2.py          # dr_outcome_wrong law, n = 4,000, terms (intercept, W1, W3)
beta0: [0.0716 0.1099 0.0856]  SE at n=4000: [0.0155 0.0263 0.0269]
per-arm main terms: T-learner bias/SE = [-0.01 -0.03  0.04]
per-arm main terms: unit-weight debiased bias/SE = [-0.01 -0.02  0.04]
pooled main terms: T-learner bias/SE = [-0.01 -4.05 -3.16]
pooled main terms: unit-weight debiased bias/SE = [-0.01 -0.12 -0.03]
$ python -I check3.py          # oracle ISE = bias^2 + variance under the plan's k(n) = 2,3,4,5
moderate simple  ... | log-log slope of ISE = -0.63
moderate complex ... | log-log slope of ISE = -1.39
limited  simple  ... | log-log slope of ISE = -0.63
$ python -I check4.py          # naive_se control on the observational law
terms (intercept, W1, W3); SE ratio naive/full: [0.9992 0.9992 0.999 ]
Var(tau - phi'beta) = 0.00165  Var(h) = 0.957
$ python -I check5.py
d20 term 1/(1.5 + w) over w in [-2.0, 2.0]: max |value| = inf
d20 term 1/(1.5 + w) over w in [-1.0, 1.0]: max |value| = 2
```

## Findings

### Blockers

**1. blocker: the `assess_score` risk-difference influence curve is wrong, and nothing would catch it.**
Plan 2.3 says the constant `c = ATE` "adds `2(c - E s)(Dtilde - c)` by the chain rule". The
functional is `Delta(P) = E[s^2] - 2E[s tau] + ATE^2`, since `R(ATE) = ATE^2 - 2 ATE^2`. Its EIF is
`(s^2 - 2 s Dtilde - R(s)) + 2 ATE (Dtilde - ATE)`. The derivative of `R(c)` in `c` is 0 at
`c = ATE` (envelope), so plugging in the estimated `c` adds nothing beyond the fixed-`c` term
`-2c(Dtilde - ATE)`. Gâteaux check (check1.py): the plan's curve misses the derivative by 1.12 at
every eps; the corrected curve converges (1.42e-4, 1.42e-5, 1.42e-6). The plan's tests check
only the point value (`-Var(tau_V)`, 4.3), no Gâteaux check covers `assess_score`, and no study
cell measures its interval. So a wrong standard error would ship as an interval.
*Remediation:* use `IC = s^2 - 2 s Dtilde - R(s) + 2 ATE (Dtilde - ATE)` (and the log-CRR analogue,
with the marginal log RR as the constant; derive it the same way and Gâteaux-check it). Add
`assess_score` (risk difference and the `(1, s)` calibration coefficients) to the Gâteaux tests
of 4.2, with the plan's formula as the mutation that must fail. Add one `assess_score` cell to
`conditional-projection` (a fixed score `s = ` a declared non-optimal function of `V`, R = 2,400),
or label the interval experimental until a cell measures it.

**2. blocker: the `dr_outcome_wrong` cell cannot see a linear remainder, and its declared reading is unsupported.**
Plan 2.4 and 5.1 present it as the audit's detecting cell. On the plan's own law (check2.py), a
per-arm main-terms logistic `mu` is almost correct: the T-learner bias is 0.01 to 0.04 SE, so the
cell is effectively a both-correct cell and would pass whatever the remainder's form. Under the
other reading (pooled main terms), the `mu` error is O(1) (T-learner slope bias -4.05 SE). Then
the ordinary product remainder is first order in the booster's `pi` error, and the cell measures
the known one-wrong failure of a plain TMLE interval, not a linear term. The declared
"conservative projection" reading holds only for a correctly specified parametric MLE `pi`
(`LINEAR-REMAINDER-AUDIT.md`, "The pattern"), not for a booster. So the cell can pass for the
wrong reason (per-arm) or red for a predicted reason that the red-cell rule then calls a defect
suspect (pooled). The audit's requirement for a detecting cell is a non-H1 law, a slow
level-set-breaking consistent nuisance and a predicted term (audit section 2, last paragraph).
*Remediation:* replace the cell with a `slow_both` ladder. Both nuisances are consistent but slow:
a correct-family `pi` with a logit offset `c n^{-1/3} h(W)`, and `mu` with an offset
`c n^{-1/3} k(W)`, as the audit's `pislow`. Run it at n = 1k, 4k, 16k, with the predicted
remainder computed by quadrature before the run. A product remainder is `O(n^{-2/3})`, so its
bias/SD falls like `n^{-1/6}`. A linear term would grow like `n^{1/6}`. Read it with the shipped
`rate(statistic="bias")` family (`properties.py:1343`, docstring), which exists to separate first-
from second-order bias. If the owner wants the one-wrong behaviour shown, add it as a `reporting`
cell with its predicted product term declared, not as a calibration cell.

### Majors

**3. major: three `conditional-projection` controls cannot fail on the stated laws.**
- `naive_se` drops `phi(tau - phi'beta)`. On `observational` the term's variance is 0.00165
  against 0.957 for the residual term, so the naive SE ratio is 0.999 (check4.py), well inside
  [0.93, 1.07].
- `no_weight` (unit debiasing weights) moves the slope by 0.12 SE at most (check2.py, pooled
  reading), because `pi` lies in [0.3, 0.7].
- `t_learner` fails only under the pooled reading of "main-terms logistic". Under the per-arm
  reading its bias is 0.04 SE.

The plan says the "law is tuned so each control's bias is at least 3 SE", but the stated laws do
not deliver that, so the design test would refuse the declaration.
*Remediation:* give each control its own law, chosen so that its exact effect is at least 3 SE,
and compute that in the design test. Use a strongly nonlinear CATE with low outcome noise (a
continuous outcome) for `naive_se`. Use wide overlap ([0.05, 0.95]) with a `mu` error correlated
with `pi` for `no_weight`. Write the `t_learner` learner as pooled main terms `(A, W1, W2, W3)`.
The Gâteaux mutation already proves the IC term (0.566 error), so `naive_se` may move to the unit
tier if no law gives it power.

**4. major: the heterogeneity null and power cells use new rules, whose pass probabilities fail the floor.**
`null_2k` declares "type-I at most 0.05 (one-sided 99% bound below 0.065)". At true size 0.05 and
R = 2,400 that passes with probability 0.789 (check1.py). The shipped type-I rule is a
Clopper-Pearson upper end at most `alpha + type_i_margin = 0.10` (`property_verdicts.py:380`,
`registry.py:62`), which passes with probability 1.000. `power_4k` leaves the model and the rule
open. With `V = (W1, W3)` the test has 2 df, and the power is 0.915. A CP-lower-bound-at-0.90
rule then passes with probability 0.229. The shipped floor `MINIMUM_POWER = 0.80`
(`property_verdicts.py:83`) passes with probability 1.000.
*Remediation:* use the shipped `type_i` and `power` families, size them with
`power_cell_pass_probability` (`property_verdicts.py:99`), and state the model and df of each
cell.

**5. major: the oracle learner of the oracle-efficiency gate is not defined by the source record, and is undefined for the CRR.**
Plan 5.2 calls "the same final stage fitted to `Dtilde` built from the true `mu` and `pi`" "EPL
Thm 5's `theta_n0`". `P1-sources.md` section 4 states Thm 5's conclusion but never defines
`theta_n0`. If it is the minimizer of the empirical oracle plug-in risk `P_n L_{mu_0}` (the oracle
T-learner, with no `Dtilde` noise), the margin 1.5 tests a different and much stricter claim. For
the log-CRR (5.3, "Claims, controls and margins as in 5.2") the DR-type oracle loss is nonconvex
(`P1-sources.md` sec 3, Sec 3.2), so the plan's oracle does not exist as stated.
*Remediation:* have the owner add the definition of `theta_n0` (with its v2 locator) to
`P1-sources.md`. Build the CATE and CRR oracles to that definition. If the source gives no
convex CRR oracle, define the CRR comparator as the true-`mu` plug-in fit and label the claim
"against the plug-in oracle", not "Thm 5".

**6. major: the d = 20 law has a pole on the plan's declared domain.**
`mu0` contains `1/(1.5 + w15)` and `1/(1.5 + w10)` (`P1-sources.md` sec 6). With the declared
domain `[-2, 2]` the term is unbounded (check5.py: `inf`), so the outcome mean does not exist and
no `q_bounds` can cover it. The source reads "W/2 truncated MVN on [-2, 2]", which is consistent
only with `W` in `[-1, 1]` (max 2, check5.py).
*Remediation:* declare `W = Z/2` with `Z` truncated to `[-2, 2]`, modifier domains `[-1, 1]`.
Have the owner confirm the reading from the HTML LaTeX, and record it in the declaration as Q8
does.

**7. major: the `learned-rule-ep` calibration cells at n = 1k and 2k are predictably red.**
The shipped rule-learner rows read an SE that is "about 3.5% to 5% small" at n = 1k and 2k
(`_support_rows.py:815-819`; learned-rule-learners `performance-tests.csv`: 0.964 at n = 2,000).
The study declared n = 2,000 as primary under the sanity screen and only n = 4,000 as
`interval_calibration`. The deficit "grows with the learner's variability", and a CV-sieve EP
curve is more variable than a linear blip. At a true ratio of 0.965 the calibration rule passes
with probability 0.520, and at 0.95 with 0.163 (check1.py). Its 99% interval then excludes 1, so
the red-cell reading calls it a defect suspect.
*Remediation:* declare the cells as the learned-rule-learners study did: 4k
`interval_calibration`, 2k primary under the coverage floor and the sanity screen, 1k
`small_sample_diagnostic`. Size the 4k cell's pass probability at a measured deficit from the
blip study, not at perfect calibration.

**8. major: the convergence claim uses a statistic the shipped `rate` family does not have, and its outcome was not predicted.**
`rate` regresses the log SD, log |bias| or log reported SE of the estimates on log n
(`properties.py:1343-1380`). "Mean ISE" is a new statistic. Under the plan's deterministic
`k(n) = 2, 3, 4, 5`, the oracle's own ISE slope on `d3_simple` is -0.63 (check3.py), so "excludes
a rate slower than `n^{-1/2}`" has a margin of 0.13 in slope with an unknown pass probability.
On `d3_complex` the slope (-1.39) is driven by the k = 2 bias at n = 500, which is not a rate of
the estimator.
*Remediation:* add the ISE statistic to `rate` with its own tests. Predict the slope per law from
the exact bias and variance, as check3.py does. Gate on agreement with the prediction and compute
the pass probability, or drop the gate and report the slope.

**9. major: the "ratio does not increase" gate passes on non-rejection.**
"Paired interval of the change contains or lies below 0" passes whenever the data are noisy, and
the cells at n = 1k and 4k are independent datasets, so no pairing exists across n.
*Remediation:* gate on a one-sided upper bound of the change in mean log ratio below a declared
margin, with an independent-samples interval, and compute its pass probability.

**10. major: the `ep-assessment` calibration control probably cannot fail.**
The control is a deep tree (`min_samples_leaf=1`) fitted to `mu*(1, W) - mu*(0, W)` on `V = W`.
That target is a smooth, noise-free function of `V` built from boosted `mu`, so the tree
interpolates it and its out-of-fold slope stays near 1. The overfitting that lowers a
calibration slope needs a noisy target.
*Remediation:* use a deliberate mutation with a computable slope. Take the stretched curve
`mean + 1.5 (theta_hat - mean)`, whose expected slope is about `1/1.5`. Alternatively use a deep
tree fitted to the noisy pseudo-outcome `Dtilde` (an overfit DR-learner), with its slope
computed from the pilot. Also compute the sign-agreement probability of the risk-comparison
claim (finding 26).

**11. major: `OptimalRuleValue` with `loss="ep"` and modifiers narrower than the adjustment set estimates a different estimand.**
`OptimalRuleValue` targets `d_0(w) = argmax_a Qbar_0(a, w)` over all of `W` (`study.py:2100-2108`).
The EP rule converges to `1{tau_V(V) > 0}`, which is the optimal rule only when `V = W` or
`sign tau(W)` is `V`-measurable. Plan 2.6 and 5.5 make it supported. The study cell uses
`V = W`, so it cannot show the gap.
*Remediation:* refuse `OptimalRuleValue(rule=LearnedRule(loss="ep", modifiers=V))` unless `V`
equals the adjustment set, with a `DIFFERENT_ESTIMAND` text: "the EP rule learns the best rule
given the modifiers, and the optimal value is defined over every adjustment column".
`LearnedRuleValue` with `V` a subset of `W` stays valid.

**12. major: `assess_score` gives the EP curve an interval through the back door, in the pattern of the linear-remainder audit.**
The natural workflow is to fit EP, write `predict()` into a column and call `assess_score` on the
same study. Then `s` is a fitted index of the same rows, and the calibration projection onto
`(1, s)` is a regression on an estimated index, so the interval is invalid. The plan relies on a
docstring (3.5). Identification also needs `s` to be a function of the adjustment columns, which
R6 does not say for a score column.
*Remediation:* `assess_score` refuses a column produced by a `ConditionalEffectResult` of this
study (tag the frame column, or compare against the stored `in_sample` predictions and the study
fingerprint). It applies R6 to the score column. Its docs point to out-of-fold calibration (point)
for a curve fitted on these rows, and to a held-out study for an interval.

**13. major: refusing missing outcomes (Q5) is the weaker option, and R7's text is wrong.**
The shipped arm MSM already composes with `delta=` (`msm.py:414-475`, alternative "fit the arm
MSM with delta="). The audit lists the ordinary-TMLE missing-outcome route as a plain product
remainder (audit table, "Missing outcomes (ordinary TMLE route)"). So the CATE projection with
MAR outcomes is the shipped `Delta/Pi`-weighted clever covariate with the known weight `phi(V)`:
standard steps, one study cell. R7's text cites "the composite-indicator step that the shipped
arm means use", but the composite indicator is the missing-*treatment* route
(`tmle.py:1465-1469`). Trials and policy evaluations, which are the owner's audiences, routinely
have missing outcomes.
*Remediation:* implement `missingness=` for the projection (both scales) with one cell
`obs_missing_4k` (R = 2,400) and its weight-mutation witness. For the EP curve, use the debiasing
weight `Delta/(pi Pi)`, labelled experimental until a cell measures it. Correct the text of any
refusal that remains.

**14. major: the "supported" EP row claims Thms 4 and 5 for a fixed size, which the theorems do not cover.**
Plan 2.6 row 4 claims "the rate and oracle-efficiency statements of EPL Thms 4 and 5" for
`Sieve(size=k)`. Those theorems need a deterministic `k(n)` growing at stated rates
(`P1-sources.md` sec 4). At a fixed `k` the curve estimates the projection onto `span(phi_k)`, at
root-n and doubly robust (the part (a) argument).
*Remediation:* for a fixed `k`, the label claims the projection onto the declared span (with
no interval, R1). Claim Thms 4 and 5 only for a declared size schedule `k(n)`, which the study
uses, and say so in the status reason.

### Minors

**15. minor: Q7, weights and clusters.** For the projection, the inferential product, one weighted
cell and one clustered cell cost about 2 x 2,400 x 0.5 s, about 40 CPU-minutes. Adding them lets
the row read supported instead of experimental, which the best-option rule favours. EP folds and
the CV-size inner folds must be grouped by cluster: the plan names `random_partition`
(`crossfit.py:1273`), which is row-level, so use the fit's split plan.

**16. minor: the docs list misses pages.**
- `docs/technical-reference/method-evidence/validation-grid.md`: `test_method_evidence.py:2384`
  requires one row per registered study.
- `method-evidence/index.md` (toctree).
- `docs/technical-reference/index.md` rows for parts (b) and (c).
- `scope-and-refusals.md`: R1 to R11, and the rule-learner row at `:104` for part (c).
- `docs/api/interventions.md`: the new `LearnedRule` fields.
- `user-guide/capabilities.md` for parts (b) and (c).
- `README.md`'s capability list (`:43`).

**17. minor: the support-family wiring is incomplete.** Families map by axis in `_support.py:579`
(`_AXIS_FAMILIES`), so one `"conditional"` axis cannot give two families `P20` and `P21` without
a name-level map, and `point_row`'s docstring says "P1 to P12" (`_support_rows.py:120`). Use
P13 and P14 or explain the gap. The existing qualifier `known_mechanism` (`_support.py:693`)
already covers `conditional_known_mechanism`.

**18. minor: R10 reuses texts that misdescribe EP.** X11 (d2) and (j2) say "Its pseudo-outcome
(2A - 1) / g(A | W) (Y - Qbar(A, W)) + ..." and "Luedtke and van der Laan 2016 state both
losses" (`learned.py:2043-2076`). Neither fits `loss="ep"`. Write EP-specific sentences.

**19. minor: `T40` is taken.** `T40.binary`, `T40.continuous` and their weighted rows already exist
(`_support_rows.py:894`). Pick a free id.

**20. minor: clipping a projection target.** With `model=` the EP target is a BLP, which can leave
`[-(b - a), b - a]`. There the clip can increase the error to the target. Clip only when
`model=None`, or record the target's range.

**21. minor: R3 is stricter than needed for `Linear`.** `Linear(V)` is a known function without a
domain (`MSM.linear(modifiers=...)` needs none). Require a domain only where the basis reads it
(`Cosine`, `BSpline`, and the `outside=` rule).

**22. minor: `cleverly.bases` cannot be a leaf if `evaluate` takes a `Modifiers` from `study.py`.**
Put `Modifiers` (or a plain domain mapping) in the leaf module. Keep R6 in `ConditionalContrast`,
not in the basis, so X90's `Linear(["A"])` works.

**23. minor: vocabulary collision.** The package already says "conditional effect" for ATT and ATC
(`submodel.py:984`, `:1206`; `influence.py:1686`; `datasets/synthetic.py:1622`). An axis and
family named `"conditional"` and `TMLEResult.conditional_effect()` would read as those. Use an
axis name such as `"effect_modification"` or `"cate"`.

**24. minor: the hte3 parity fixture is declared as a match, but the estimators differ.** hte3's
CATE EP debiasing is the linear Method 2 (ridge with lambda = 1e-8, offset `mu_n`; `P1-sources.md`
sec 8). Plan 2.5 uses the logistic Method 1. Same score equations, different `mu*`, so the curves
agree only to `o_p(n^{-1/2})`. Declare comparison kind "different estimator", or add a Method 2
path for the fixture. The claim that hte3's `Sieve` scales by the sample range is not in the
source record; verify it in the fixture script.

**25. minor: the `learned-rule-ep` budget is low by about 3 to 4 times.** The shipped blip study
costs 1.25 CPU-s per fit at n = 2,000 with 10 x 5 inner fits plus the L4 truth refits
(`tests/canonical/learned_rule_learners/README.md`). EP adds 25 inner-inner pairs per outer fold,
and L4 repeats them. My scaling estimate (a derivation, not a measurement) is about 7 s per
replicate, about 40 CPU-hours and about 11 hours wall: still under 24 hours. Let the smoke run
fix it.

**26. minor: assessment and cross-check rules are not quantified.**
- "Sign agreement in at least 90% of replicates" (5.4) has no interval and no computed
  probability, and at the weak law the true risk difference is of the order of the estimation
  variance.
- The MSM cross-check's "within 0.1 SE on a random law" (4.3) is a seed-dependent pass. Pin the
  seed and justify the tolerance, or compare only at oracle nuisances.

**27. minor: missing witnesses.**
- A three-arm exact law for the declared pair: third-arm rows carry a zero covariate; the mutation
  `1{A=t} - 1{A!=t}` must fail.
- A continuous outcome with `q_bounds = (-2, 5)` for the `(b - a)` output factor, which vanishes
  at `b - a = 1`.
- The heterogeneity statistic's df and exclusion of the intercept: an exact-law noncentrality,
  with "intercept included" as the mutation.
- Inner-level fold locality for part (c): flip the outcomes of inner fold `j` within `T_v`.

**28. minor: reuse the MSM for the linear CATE projection, or say why not.** `MSM.linear(modifiers=V)`
with the interaction term already yields the BLP onto `(1, V)` with intervals. The plan should
state why a new target group is better (the multi-arm pair, the log-CRR, non-linear bases), and
keep the MSM as the cross-check.

**29. minor: the 1.5 margin "declared from ... a pilot".** Fix it before any pilot. Use the pilot
only to compute the pass probability and the control's power; never choose the margin from it.

### Nits

**30. nit:** "Thm 1 (Sec 2.3)" is not in `P1-sources.md`, which gives no section for Theorem 1.
Cite "Theorem 1" only, or have the owner add the section.

**31. nit:** 5.1 says 8 calibration cells. The table has 7 (`trial_2k`, `obs_1k`, `obs_4k`,
`dr_wrong_4k`, `crr_1k`, `crr_4k`, `multi_4k`).

**32. nit:** 4.2's offset mutation does not give "the IPW projection". A logistic fit from 0 on
`(2A - 1)phi` gives another curve. The mutation still fails, so state "off by the computed
amount".

**33. nit:** 4.1 L-wrong says `beta_n` "equals the exact population projection of the error". For
the logistic debiasing it solves the population score equation by Newton. The debiased projection
is still exact.

**34. nit:** 5.2 labels the d = 20 law "moderate overlap". EPL App B.2 gives one propensity for
d = 20.

## Open questions

- **Q1 (projection TMLE in part (a)): agree.** A contract with a producer can be tested end to
  end.
- **Q2 (ship the BLP with intervals): agree for both scales and the heterogeneity test**,
  conditional on findings 1 and 12. `assess_score` needs the corrected curve, a Gâteaux test, a
  cell or an experimental label, R6 on the score column, and the in-sample refusal.
- **Q3 (CV size by default, experimental): agree.** Fixed `Sieve(size=k)` reads supported only
  with the claim of finding 14.
- **Q4 (least squares on the sieve as the default final stage): agree.** It is ERM over a finite
  linear class. At a fixed size it equals the projection TMLE (EPL Sec 4 Example 1).
- **Q5 (missing outcomes): disagree** (finding 13). Implement them for the projection in this row,
  with one cell. The EP curve uses the `Delta/(pi Pi)` weight, labelled experimental.
- **Q6 (no calibration intervals for the package's own curve): agree.** The slope is a regression
  on an estimated index (the audit pattern), and no read source licenses an interval.
- **Q7 (weights and clusters experimental): agree for the EP curve.** For the projection, add the
  two cheap cells and cluster-grouped folds (finding 15).
- **Q8 (CRR baseline reading): agree.** Record the declared reading, and also the d = 20 domain
  reading of finding 6. Have the hte3 run use both.
