# P1 plan: EP learner, parts (a) to (c) (rev 2.4)

Row P1 of `docs/roadmap.md` ("P1. EP learner", parts (a) to (c)). Code read at `b7e799cb` (the
working branch `claude/project-thread-r45xys` differs only in `docs/roadmap.md`; roadmap line
numbers below are the branch's). Author: planning subagent, rev 1 and rev 2 on 2026-11-05. Rev 1
is kept at `_p1_plan_rev1.md`; its review is `P1-plan-review.md` (34 findings). Rev 2's review is
`P1-plan-review-2.md` (0 blockers, 4 majors, 7 minors, 2 nits); rev 2.1 answers it. Reviewer and
implementer read this file with no other context.

## Change log, rev 2 to rev 2.1

Owner and coordinator inputs:
- **hapc dropped.** Eric, 2026-11-05 05:18Z: "we can drop hapc as a requirement". Removed: the
  `cleverly[hapc]` and `hapc-test` extras, the adapter, the Python 3.12 CI job, the uv conflicts,
  refusal R14 and its tests, and the review's N3 and N4 fixes, which no longer apply. Recorded as
  out of scope (1.5). The ensemble of 5.0 is unchanged. PR-b loses those steps; no study changes.
- **Q9 and Q10 answered** from the paper and hte3's code (`P1-sources.md` addendum, plans PR #478,
  `e572096f`). `theta_n0` is the oracle DR-learner, and Thms 4 and 5 carry little-o terms. The
  d = 20 law is hte3's `sim.CATEHighDim` with `positivity=FALSE`.
- **Rulings.** The bias rate stays ungated. Q11: run the budget as planned. Q12: keep the RM30 GLMs.

New probes are in `_p1_probes/`, with the review's `tctrl.py` and `ipw_ladder.py` copied there.

| review 2 finding | fix | where |
| --- | --- | --- |
| N1 (major) the T-learner control cannot fail with the ensemble | declared misspecified outcome learners (CATE: per-arm main-terms linear on `d3_complex`; log-CRR: per-arm intercept, limited overlap). DR-rescue gate below `log 3` (CATE) or `log 1.5` (CRR), and the T-learner on the same learner must fail it. Probe: rescue 1.000, controls fail 1.000. The ensemble cells keep the Thm 5 gate (1.000) | 5.2, 5.3 |
| N2 (major) gate downgraded to reporting | R sized in the declaration (300, 450 or 600 for d = 3; 200, 300 or 400 for d = 20). If no allowed R powers the gates, the schedule row stays experimental; no gate is ever downgraded | 2.6, 5.2, 5.3 |
| N3, N4 (major) hapc weights; uv numpy forks | withdrawn with hapc (owner decision). Probe kept: conflicts against every extra would leave every extra at numpy 2.4.6 and only the bare fork at 2.2.6 (`uv_numpy.log`) | 1.5 |
| m1 ladder pi-side control; DR wording | `ipw` control (bias/SD 0.65 to 0.96, fails 1.000); "consistent if either nuisance is, root-n only at the product rate" | 2.4, 2.5, 2.6, 5.1 |
| m2 Method 2 in the ladder probe | recomputed with the shipped Method 1: worst bias/SD 0.138 at 1k, bound 0.998, calibration 0.953 | 2.4, 5.0, 5.1 |
| m3 learned-rule sizing not executable | 2,000-replicate sizing pilot; R = 4,800 or 7,200 by stated thresholds; below 0.96 the rows stay experimental; pre-planned split run | 5.5 |
| m4 C2 fallback triggered by the run | fallback fixed in the declaration from the pilot's nuisance-error slope at 1k, 2k, 4k | 5.0, 5.2 |
| m5 clustered cell without control | cluster-level `W1` and treatment, `u` SD 1 (iid-to-cluster SE ratio 0.78); `iid_se` control fails 1.000 | 5.1 |
| m6 R13 misses user-fitted scores | required `score_kind="external"` | 1.4, 3.5, 5.1 |
| m7 fixed-size row measured on another form | cell `ep_fixed_obs_4k` on the `obs_4k` replicates | 2.6, 5.1 |
| n1, n2 | `Pi` in `[0.60, 0.89]`; the stretched curve is labelled a deterministic resolution check | 5.1, 5.4 |
| Q9 theta_n0 (and the review's warning on the plug-in oracle) | oracle DR-learner on both scales (log-CRR by Newton with a convexity check); interim labels and the plug-in comparator dropped; the Thm 5 gate re-checked (pass 1.000) | 0, 2.5, 5.2, 5.3, 8 |
| Q10 d = 20 law | hte3 code law, `positivity=FALSE`, noise SD 1 truncated at `+-4`, plus the baseline's sine terms; re-sized by probe (pass 1.000 at R = 200) | 5.2, 8 |

Budget: about 235 CPU-hours at the planned R, up to about 340 if the sizing rules call for the
largest R (5.6).

## Change log, rev 1 to rev 2

Owner inputs folded in: the review's answers to Q1 to Q8 (adopted, including Q5 and Q7); the hapc
decision (Eric, 2026-11-05 04:14Z; withdrawn at 05:18Z, see rev 2.1); the nuisance
learner X90 picked (plans PR #477, X90-plan.md "Flexible learner"), which replaces rev 1's bare
gradient boosting. Every design number is recomputed by a script in `_p1_probes/`; section 5.0
gives the command and the output for each.

| finding | fix | where |
| --- | --- | --- |
| 1 (blocker) `assess_score` IC wrong | IC `s^2 - 2 s Dtilde - R(s) + 2 ATE (Dtilde - ATE)`; log-CRR analogue derived and Gâteaux-checked (4.81e-7 at eps 1e-7); Gâteaux tests with the rev 1 formula as mutation; cell `assess_score_2k` | 2.3, 4.2, 5.1 |
| 2 (blocker) `dr_outcome_wrong` blind | replaced by the `slow_both` ladder (1k, 4k, 16k) with a predicted product remainder; gate on bias bound and calibration; bias slope reported, not gated (gate unpowered, 0.030) | 2.4, 5.1 |
| 3 (major) controls cannot fail | `no_weight` on its own wide-overlap law (bias 4.14 SE); `t_learner` on the slow ladder (2.29 SD at 4k); `naive_se` moved to the unit tier (Gâteaux) | 4.2, 5.1 |
| 4 (major) new null and power rules | shipped `type_i` and `power` families; model `Linear(W1, W3)`, df 2; pass 1.000 and 1.000 | 5.1 |
| 5 (major) oracle undefined | comparators defined: oracle-nuisance DR fit (CATE) and plug-in oracle (both scales); owner asked for Thm 5's `theta_n0` (Q9) | 5.2, 5.3, 8 |
| 6 (major) d = 20 pole | `W = Z/2`, `Z` truncated to `[-2, 2]`, domains `[-1, 1]`; owner asked to confirm (Q10) | 5.2, 8 |
| 7 (major) learned-rule-ep cells red | 4k `interval_calibration` at R = 4,800; 2k primary under coverage floor and sanity screen; 1k `small_sample_diagnostic` | 5.5 |
| 8 (major) ISE rate statistic | gate dropped; slope reported with a per-law prediction | 5.2 |
| 9 (major) non-increase gate | one-sided independent-samples upper bound of the change below `log 1.25`, fixed now | 5.2 |
| 10 (major) assessment control | stretched curve `m + 1.5 (theta - m)`, slope exactly `1/1.5` of the curve's | 5.4 |
| 11 (major) `OptimalRuleValue` estimand | refused unless `V` is the adjustment set (R12) | 1.4, 3.7 |
| 12 (major) back-door interval | `assess_score` refuses an in-sample score and needs `computed_from` inside the adjustment set (R13) | 1.4, 3.5 |
| 13 (major) missing outcomes | implemented: projection both scales (`Delta/(pi Pi)`), cell `obs_missing_4k`, weight-mutation witness; EP curve experimental; R7 text corrected | 2.1 to 2.6, 3.3, 3.6, 5.1 |
| 14 (major) fixed size and Thms 4, 5 | fixed `k` claims the projection onto `span(phi_k)`; Thms 4, 5 only for a declared schedule `k(n)` | 2.5, 2.6 |
| 15 weights, clusters | projection cells `weighted_sl_2k`, `clustered_4k`; cluster-grouped folds from the split plan for the projection, EP outer folds and CV-size inner folds | 3.6, 5.1 |
| 16 docs pages | added | 6 |
| 17 families | `P13`, `P14` through `_AXIS_FAMILIES`; existing qualifier `known_mechanism` | 3.3 |
| 18 R10 texts | EP-specific texts | 1.4 |
| 19 `T40` taken | `T49`, `T49.optimal` | 3.7 |
| 20 clip a projection | clip only when `model=None` | 3.4 |
| 21 `Linear` domain | domain required only by bases that read it | 1.4, 3.1 |
| 22 leaf module | `Modifiers` lives in `cleverly.bases`; R6 stays in `ConditionalContrast` | 3.1 |
| 23 vocabulary | axis and family `effect_modification`; `EffectCurveResult`; `TMLEResult.effect_curve()` | throughout |
| 24 hte3 kind | comparison kind "different estimator"; range-scaling claim verified in the fixture script | 5.2 |
| 25 learned-rule budget | about 61 CPU-hours | 5.5 |
| 26 unquantified rules | sign-agreement rule with a CP bound and computed probability; MSM cross-check at oracle nuisances only | 4.3, 5.4 |
| 27 witnesses | three-arm pair, `q_bounds=(-2, 5)`, heterogeneity df and intercept, inner-level fold locality | 4.2 |
| 28 why not `MSM.linear` | stated | 3.3 |
| 29 margin before pilot | every margin fixed in this plan; pilots compute pass probabilities only | 5.2 to 5.4 |
| 30 to 34 nits | Theorem 1 cited without section; calibration cells counted (ten); offset mutation "off by the computed amount"; L-wrong Newton wording; d = 20 one propensity | 0, 4.1, 4.2, 5.1, 5.2 |

Not adopted, in part: finding 2's suggestion to gate the ladder with `rate(statistic="bias")`.
The probe gives that gate a pass probability of 0.030 at R = 2,400 per rung, so it would fail on
a correct estimator. The ladder gates the bias bound and calibration at each rung and reports the
slope (5.1). Beyond the review, one deviation from the coordinator's learner directive:
`learned-rule-ep` keeps the shipped RM30 learners, not the ensemble (5.5, Q12).

Shorthand used throughout:

- **EPL** = van der Laan, Carone and Luedtke, "Combining T-learning and DR-learning: a framework
  for oracle-efficient estimation of causal contrasts", arXiv:2402.01972**v2** (2026-03-19), a
  preprint. Every locator is v2's. Read first-hand on the owner's machine; the read is
  `P1-sources.md` in this repo. arxiv.org is blocked here, so this plan relies on that read.
- `W` the adjustment covariates, `V` the declared modifiers (`V` is a subset of `W`), `A` the
  treatment, `Y` the outcome on the package's scaled `[0, 1]` scale, `Delta` the outcome
  observation indicator, `mu(a, w) = E[Y | A=a, W=w, Delta=1]`, `pi(a | w) = P(A=a | W=w)`,
  `Pi(a, w) = P(Delta=1 | A=a, W=w)` (1 without missing outcomes), `tau(w) = mu(1, w) - mu(0, w)`,
  `phi_k(v)` a declared basis of dimension `k`.
- "curve" = a function of `V` that the fit returns for prediction; "projection" = a
  finite-dimensional coefficient vector with an interval.
- "the ensemble" = the nuisance learner of section 5.0 (the shipped `cleverly.SuperLearner` with
  X90's three candidates).

## 0. Sources read

| source | locator | what it gives this plan |
| --- | --- | --- |
| EPL (`P1-sources.md` sections 1 to 8) | Sec 2.1 | data `O = (W, A, Y)` iid, bounded `Y`, discrete `A` in the general loss (eq (1) sums over arms `s`) |
| EPL | Sec 2.2; eq (1); Example 1 eq (2); Example 2 eq (3) | estimand `theta_0 = argmin_{F closure} R_0(theta)` over a declared convex class; CATE risk `E[theta^2 - 2 theta tau]`; log-CRR risk `E[(mu1+mu0) log(1+e^theta) - mu1 theta]`; the same risks over `L2(P_V)` give the `V`-specific contrasts |
| EPL | Lemmas 15, 16 (Sec 2.2) | existence and uniqueness of `theta_0` under strong convexity; holds for CATE and CRR |
| EPL | Theorem 1, A1 | EIF of the **risk at a fixed theta**, `D = L_mu + Delta - R`, `Delta = (1/pi) sum_m H_m h_m(theta)(y - mu)`; for CATE the one-step risk is the DR-learner risk |
| EPL | Algorithm 1, Algorithm 2, eqs (6), (7) | the meta-algorithm; the pooled weighted offset regression over all rows with each row's out-of-fold nuisances; Methods 1 (offset logistic, `Y` in `[0,1]`) and 2 (offset linear) |
| EPL | App C.1 | the CATE simplification: one feature block `(2a - 1) phi_k(w)` |
| EPL | App C.2 | Method 3, bound preserving: rescale to `[a, b]`, then logistic |
| EPL | Sec 3.1, Sec 3.2, Algorithm 3 | final stage: CATE regress `mu*(1,W) - mu*(0,W)` on `V`; log-CRR weighted logistic of `mu*1/(mu*1+mu*0)` with weight `mu*1+mu*0`; the DR CRR loss is nonconvex, so EPL builds no CRR DR-learner |
| EPL | Algorithm 4 and the text after it | `k` by J-fold CV of the one-step risk; nuisance leakage noted; refitting nuisances per training fold avoids it |
| EPL | Sec 2.3 last paragraph, Sec 5.1 | `mu*` depends on all rows through `beta_n`, so the EP loss is not fold-independent; sup-norm entropy (C4) replaces sample splitting |
| EPL | Sec 4 Example 1 | with a linear class and fixed `k`, the debiasing regression is a TMLE of the best linear projection (BLP) of the CATE |
| EPL | Sec 4 after eq (6) | 1/pi weights: instability under weak overlap |
| EPL | Sec 5.1 C1 to C4, Thm 2, Lemmas 12 and 14 | rate and sieve conditions (C3a Lebesgue constant and C3b approximation rate of a **deterministic** sieve); uniform risk efficiency; risk DR when the loss is linear in `mu` (CATE and log-CRR are) |
| EPL | Sec 5.2 Thms 3 to 5, C5, C6; eq (4); `P1-sources.md` addendum A1 (plans PR #478) | the oracle learner `theta_n0 = argmin_F R_{n,pi_0,mu_0}`, the ERM of the one-step risk with the true nuisances (for the CATE, least squares of the true-nuisance DR pseudo-outcome: an oracle DR-learner); Thm 3 `||theta_n0 - theta_0|| = O_p(n^{-alpha/(2alpha+1)})`; Thm 4 `O_p(eps_n) + o_p(n^{-alpha/(2alpha+1)})`; Thm 5 `||theta*_{n,k(n)} - theta_n0|| = o_p(E||theta_n0 - theta_0||)` (little-o, correcting `P1-sources.md` section 4 and rev 2) |
| `P1-sources.md` addendum A2 (plans PR #478) | hte3 `sim.CATEHighDim` | the d = 20 law as the code draws it (`W = Z/2`, `Z` TMVN on `[-2, 2]`), and its three departures from App B.2 |
| EPL | Sec 5.1 after C3; Sec 7.1 | no theorem for CV-chosen `k` ("it can be shown"); GAM at fixed tuning is the only ERM among experiment learners; MARS, RF, xgboost are greedy and outside the theorems |
| EPL | Sec 7.1, App B.2 | simulation laws (d=3 and d=20 CATE, d=3 log-CRR), 1,000 datasets per cell, `n` 500 to 5,000, additive cosine sieve, first six frequencies by CV |
| EPL | Sec 8; `P1-sources.md` section 8 | `hte3` at `eac64673f6fdf75f130275646657f08d1cb198e9` (`Lrnr_cate_EP`, `Lrnr_crr_EP`); CATE debiasing is Method 2 (ridge, lambda 1e-8, offset `mu_n`); comparator settings: `targeting_style="dr"`, no lasso screening, declared `basisN`, declared interaction order |
| X90-plan.md "Flexible learner" (plans PR #477, as the coordinator relays it) | | the shared nuisance learner (section 5.0) |
| AGENT-BRIEF.md | "Coverage readings"; "Power-cell sizing"; "Calibration cells need R sized for pass probability"; "Reading a red calibration row" | a bare HGB propensity is miscalibrated below 10k rows; the sizing and red-cell rules |
| shipped point-treatment theory | `docs/technical-reference/point-treatment-tmle.md` "What this solves"; `src/cleverly/targets/builtin.py:64-80` (`_POSITIVITY`, `_NO_INTERFERENCE`, `_POINT_TREATMENT`) | identification: consistency, no interference, conditional exchangeability given `W`, positivity |
| shipped missing-outcome route | `src/cleverly/msm.py:414-475` (arm MSM with `delta=`); `LINEAR-REMAINDER-AUDIT.md` table row "Missing outcomes (ordinary TMLE route)"; `src/cleverly/estimators/tmle.py:1465-1469` (composite indicator, the missing-**treatment** route) | the `Delta/Pi` clever covariate with a plain product remainder |
| shipped MSM projection contract | `docs/technical-reference/msm-projections.md:40-55`; `src/cleverly/msm.py:1-95`; `src/cleverly/targets/builtin.py:438-457` | least-squares working-model projection with a **known** design; the refusal of a design computed from the sample. The cross-check of the CATE projection (4.3) |
| shipped CV-TMLE | `docs/references.md:157` (Zheng & van der Laan 2011, Section 2, Theorems 1 and 2, as the package records) | pooled fluctuation over out-of-fold nuisances, vector parameter, joint covariance from the stacked curves |
| shipped learned-rule value | `docs/technical-reference/point-treatment-tmle.md:1234-1300`, `:1370-1458`; JCI = van der Laan & Luedtke (2015), Thm 6, Cor 3, as the package records; `tests/canonical/learned_rule_learners/README.md` (pilot SE ratios 0.946, 0.955, 1.001 at n = 1k, 2k, 4k) | part (c): conditions C1 to C6; C3 for a rule learner (`:1408`); the measured SE deficit |
| shipped evidence rules | `tests/studies/evidence/property_verdicts.py:83-117` (`MINIMUM_POWER`, `power_cell_pass_probability`, `design_power`), `:380` (type-I), `tests/studies/evidence/registry.py:62`; `tests/studies/evidence/properties.py:1343` (`rate`) | the families every gate below uses |
| `LINEAR-REMAINDER-AUDIT.md` | "The pattern"; section 2 last paragraph | the test each interval is put through; the detecting-cell requirement |

Not read, so not cited: Semenova and Chernozhukov (2021) and Chernozhukov, Demirer, Duflo and
Fernández-Val (GenericML) on BLP and calibration tests; Kennedy (2023) on the DR-learner; Hubbard,
Kherad-Pajouh and van der Laan (2016) on data-adaptive targets. Where this plan would lean on them
it derives the step from standard steps instead, or withholds the claim.

## 1. Scope

### 1.1 The design in one paragraph

One estimand class, `ConditionalContrast`, asks "how does the effect of `A` change with the
modifiers `V`?" on one of two scales: the difference (CATE) or the log ratio (log-CRR). It takes an
optional finite working model `model=` (a declared basis). Two methods answer it:

- `method="tmle"` (part (a)) estimates the **projection** of the conditional contrast onto the
  declared finite model. Its coefficients are a fixed-dimension, pathwise-differentiable parameter,
  so they carry Wald intervals, a joint covariance and a heterogeneity test. It needs `model=`.
- `method="ep"` (part (b)) estimates the **curve** by EPL's efficient plug-in learner, with no
  interval. With `model=None` the target is the conditional contrast itself (approximated within
  the final learner's class); with `model=` it is the same projection as the TMLE estimates, as a
  curve.

Part (c) makes the EP curve a rule learner of the shipped learned-rule value.

### 1.2 What ships, by part

**Part (a): the effect-modification contract.**

1. `ConditionalContrast` (difference and log-ratio scales; binary treatment, or a declared pair of
   arms of a multi-arm treatment; missing outcomes under `missingness=`).
2. `cleverly.bases`, a declared, stateless basis module, and in it `Modifiers`, the modifier
   schema: columns, an optional declared domain for each continuous modifier, the declared levels
   of each categorical one, and the rule for rows outside a domain. Bases: `Constant`, `Linear`,
   `Cosine`, `BSpline`, `Indicators`, `Additive`, `Tensor` (interactions), each fixed before the
   fit, nested by size so a sieve can be truncated. X90 reuses it (section 7).
3. The projection TMLE: a new target group in the shipped point TMLE engine (`TMLE`, cross-fitted
   with the pooled fluctuation), for the CATE projection and the log-CRR projection, with
   intervals, joint covariance, the heterogeneity test, and the projection curve
   `phi(v)' beta` with pointwise intervals and a simultaneous band over a declared grid. Weights,
   clusters and missing outcomes compose.
4. `EffectCurveResult`, the curve result family: `predict()` on new rows, `to_frame()`,
   `summary()`, `save()` and `cleverly.load()`, the assessment battery. In part (a) the projection
   fit produces it through `TMLEResult.effect_curve()`.
5. Assessment of a curve: out-of-fold calibration (a refit of the producing procedure on each
   training fold), the one-step DR risk against declared comparison curves (the constant ATE, the
   T-learner, the DR-learner), stability over splits and bases, modifier stability, and support
   (overlap). Plus the inferential assessment of a **fixed external score**:
   `effect.assess_score(column, computed_from=..., score_kind="external")` (risk difference of the score against the
   constant with an interval, and its calibration projection with an interval).
6. The registered study `conditional-projection` (section 5.1).

**Part (b): the EP learner.**

1. `EPMethod`: cross-fitted `mu` and `pi` (and `Pi` under `missingness=`); the pooled debiasing
   regression (EPL Algorithm 2, the offset logistic form on the scaled outcome for both scales);
   the final-stage learner seam; the sieve size, fixed, by declared schedule `k(n)`, or chosen by
   EPL Algorithm 4 with nuisances refitted inside each CV training fold; the curve as an
   `EffectCurveResult`, with no interval.
2. The support rows and status labels of section 2.6.
3. The registered studies `ep-cate`, `ep-crr` and `ep-assessment` (sections 5.2 to 5.4), with the
   `hte3` comparator registered as pending.

**Part (c): the EP curve as a rule learner.**

1. `LearnedRule(loss="ep", modifiers=..., sieve=..., learner=...)`, the EP curve fitted inside each
   outer training fold from the shipped inner cross-fit, with the rule `1{theta_v(V) > 0}`.
2. Condition C3 restated on the EP curve; the identification record, the rule-class text and the
   support rows.
3. The registered study `learned-rule-ep` (section 5.5).

### 1.3 Which outputs carry intervals

| output | interval | why |
| --- | --- | --- |
| projection coefficients, `ConditionalContrast(model=basis)` with `method="tmle"`, both scales, with or without missing outcomes | yes, Wald, and the joint covariance | fixed-dimension pathwise-differentiable parameter; product remainder (section 2.4) |
| heterogeneity test (all non-constant coefficients zero) | yes, joint Wald chi-square, df = number of non-constant terms | a fixed-dimension stack of the coefficients |
| projection curve `phi(v)' beta` at declared points; simultaneous band over a declared finite grid | yes | linearity in `beta`; the shipped multiplier band over a fixed finite set |
| risk difference and calibration projection of a **fixed external score** (`assess_score`) | yes | EPL Theorem 1 at a fixed score for the risk; the constant enters with an envelope argument (2.3); the projection onto `(1, s(V))` with `s` fixed is a part (a) projection. In-sample scores refused (R13) |
| learned-rule value with `loss="ep"` (part (c)) | yes, the shipped CV-TMLE interval | the shipped JCI Thm 6 argument; the EP curve only sets the fold rule |
| EP curve predictions, `method="ep"` | **no** | EPL gives no limit law for `theta_0` (P1-sources section 4) |
| out-of-fold calibration, DR-risk comparison, stability readings of a fitted curve | **no**, point readings | data-adaptive targets of a fitted curve; no read source licenses them |
| EP risk process (EPL Thm 2) for the curve's own risk | **no** | a uniform statement over `F`; inference at a data-chosen `theta` is post-selection |

### 1.4 Refused, with text

Every refusal is a `Refusal` record raised before any learner, pinned by a pre-fit test with its
message (Definition of done). The texts:

- **R1. An interval for the EP curve.** `EffectCurveResult.predict(..., interval=True)` on an
  EP fit, and `EPMethod(inference=Inference(...))` with any setting other than the default:
  "The EP learner reports the conditional effect curve without confidence intervals. Its source
  (van der Laan, Carone and Luedtke, arXiv:2402.01972v2, Section 5) proves rates and the efficiency
  of the risk, not a limit law for the curve, and an interval for a nonparametric conditional
  effect at a point or over a range needs a limit theorem of a new kind." Alternative: "Declare a
  finite working model, ConditionalContrast(..., model=...), and fit method='tmle': its
  coefficients and its projection curve carry intervals."
- **R2. TMLE without a finite model.** `ConditionalContrast(model=None)` with `method="tmle"`:
  "TMLE estimates a finite-dimensional parameter, and with model=None this estimand is the
  conditional effect given the modifiers, a function that is not pathwise differentiable."
  Alternative: "Declare model=, a basis from cleverly.bases, for the projection with intervals, or
  fit method='ep' for the curve without intervals."
- **R3. A basis computed from the sample.** A basis that reads a domain (`Cosine`, `BSpline`) for a
  modifier with no declared domain; an `Indicators` basis for a modifier with no declared levels;
  `outside="clip"` without a domain; a user basis without `basis_kind="known"`; and any basis
  object whose functions are built from the rows (such as principal-component scores of a HAL
  kernel): "The working model must be a known function of the modifiers. A domain, knot, level
  set or component read off the sample makes the basis a functional of the observed law, and the
  influence curve would need a term for estimating it. For the EP sieve, EPL's Theorem 2 also
  assumes a deterministic sieve (conditions C3a and C3b)." Alternative: "Declare each needed
  domain and level set in cleverly.bases.Modifiers, and build the model from cleverly.bases."
  `Linear` and `Constant` need no domain. This mirrors `src/cleverly/msm.py:80-90`.
- **R4. A sieve chosen from the data under `method="tmle"`.** `model=` given a CV-chosen size:
  "The projection's interval holds for a basis fixed before the fit. A basis size chosen by
  cross-validation makes the target data-adaptive, and no reviewed result covers inference after
  that selection." Alternative: "Fix the size, or fit method='ep'."
- **R5. A log ratio on a shifted scale.** `scale="log_ratio"` with a continuous outcome whose
  `q_bounds` lower end is not 0: "A ratio of means changes when the outcome is shifted, so the log
  ratio is computed on the outcome's own scale, which needs q_bounds=(0, upper) for a continuous
  outcome. These q_bounds start at {a}." Alternative: "Declare q_bounds=(0, upper) for a
  nonnegative outcome, or use scale='difference'."
- **R6. A modifier outside the adjustment set.** Checked in `ConditionalContrast`'s
  identification, not in the basis: "Each modifier must be an adjustment column: the conditional
  effect given V is identified from the outcome regression given W only when V is part of W, and
  adding a column to W can break no unmeasured confounding." Alternative: "Add the column to
  PointTreatment(adjustment=...) after checking that it is a baseline covariate."
- **R7. Compositions outside P1.** One record each, `IMPLEMENTATION_GAP`, roadmap `P1` until a
  later row owns it: missing treatments; an intermediate; a continuous or vector treatment;
  `strata=` (the modifiers already condition); `repeats` above 1; the full-refit bootstrap. Text
  pattern: "ConditionalContrast does not yet compose with {axis}: {one sentence on what is
  missing}." For missing treatments: "the shipped missing-treatment route models the composite
  indicator of an observed treatment and outcome, and its clever covariate with a modifier basis
  and its study cell are not built."
- **R8. Scalar aggregates of the EP curve.** Any `average()`/`mean()` with an interval over the
  curve (roadmap P1 text, `docs/roadmap.md:1948`): "An average of the EP curve over a subgroup is a
  separate parameter, and its influence contribution is not implemented." Alternative: "For a
  subgroup's average effect, declare PointTreatment(..., strata=['V']) and fit ATE(); for a
  linear summary with intervals, fit the projection with method='tmle'."
- **R9. Sensitivity analyses and refutations on a curve result.** Each operation in the
  sensitivity and refute catalogs reads unavailable on the `effect_modification` family with an
  `IMPLEMENTATION_GAP` record: "{operation} reads an estimate with an influence curve, and this
  result is a curve without one." On the projection's `TMLEResult` (point family) the E-value,
  omitted-variable bound, tilt and simulated confounding refuse for the new axis with "{operation}
  is defined for a mean or a contrast of means, and a working-model coefficient of a conditional
  contrast has no derivation of it." Alternative for both: "Run it on ATE() or RiskRatio() on the
  same study."
- **R10. An EP rule learner beyond two arms or with an intermediate** (part (c)). The shipped X11
  (d2) and (j2) records keep their codes and gain `loss="ep"` texts (the shipped ones describe a
  pseudo-outcome learner, `learned.py:2043-2076`). Beyond two arms: "loss='ep' learns one curve,
  the outcome-regression contrast of two arms projected onto the modifiers, and a rule over more
  arms needs a curve for each pair and a rule that compares them, which is not built."
  Intermediate: "loss='ep' builds its curve from the outcome regression given the treatment and
  the adjustment columns, and a rule's value with an intermediate also needs the regression given
  the intermediate, which the EP fit does not build." Alternatives as shipped.
- **R11. The `ep` method for any other estimand** keeps a `DIFFERENT_ESTIMAND` record, updated:
  "EP estimates a ConditionalContrast." Alternative: "Request ConditionalContrast(modifiers=...)."
  (Today's text is at `src/cleverly/study.py:4364-4376`.)
- **R12. `OptimalRuleValue` with `loss="ep"` and modifiers narrower than the adjustment set.**
  `DIFFERENT_ESTIMAND`: "The EP rule learns the best rule given the modifiers, and the optimal
  value is defined over every adjustment column, so the two agree only when the modifiers are the
  whole adjustment set." Alternative: "Declare modifiers equal to the adjustment columns, or
  request LearnedRuleValue(rule=LearnedRule(loss='ep', ...)) for the value of the learned rule."
- **R13. `assess_score` on a score that is not external.** (i) The column's values match the
  stored in-sample predictions of an `EffectCurveResult` produced from this identified effect
  (`np.allclose` against each stored vector, keyed by the study fingerprint), or the column name
  carries the prefix `to_frame()` writes: "This score was fitted on the rows it would be assessed
  on, so its calibration projection is a regression on an estimated index and its interval does
  not hold." Alternative: "Read effect.assess('calibration') for out-of-fold point readings, or
  assess the score on a held-out study." (ii) `computed_from` missing, or not a subset of the
  adjustment columns (R6 applied to the score's inputs): "The score must be a known function of
  adjustment columns for its calibration to be identified from the outcome regression given W."
  Alternative: "Pass computed_from=[...] naming the adjustment columns the score was computed
  from." (iii) `score_kind` not given as `"external"` (finding m6; the pattern of `design_kind`,
  `src/cleverly/msm.py:80-90`): "assess_score gives an interval only for a score that was not
  fitted on this study's outcomes or treatments, and the score's source cannot be read from the
  column." Alternative: "Pass score_kind='external' when the score was fitted on other rows; for a
  score fitted on these rows, use effect.assess('calibration')." Detection in (i) is best effort;
  the declaration in (iii) is what the interval rests on, and the docs say so.
### 1.5 Out of scope

Lasso screening of the basis (an `hte3` option EPL does not cover). Losses other than CATE and
log-CRR (roadmap P1 text: other losses need their own derivations). The R-learner targeting
style. KNN final stage (EPL Thm 6) as a named option; a user can pass a KNN regressor through the
seam and it reads experimental. Policy learning beyond part (c). Longitudinal designs. HAL in
any form, including the optional `hapc` learner of rev 2: out of scope by owner decision (Eric,
2026-11-05 05:18Z, "we can drop hapc as a requirement"). P1 adds no extra, adapter, CI job or uv
conflict for it, and `hapc-sources.md` stays a source read only. A user can still pass any
sklearn-compatible learner through `ModelSpec`, and it gets the shipped learner handling.

### 1.6 PR sequence

One PR per part, in order, each merging when its Python studies pass (owner's Python-studies
gate):

| PR | content | merges when |
| --- | --- | --- |
| PR-a | part (a): estimands, `cleverly.bases` with `Modifiers`, projection targets (with weights, clusters, missing outcomes), curve result, assessment, `assess_score`, `conditional-projection` study, docs | the `conditional-projection` study passes |
| PR-b | part (b): `EPMethod`, `ep-cate`, `ep-crr`, `ep-assessment` studies, the pending `hte3` fixture and comparator record, docs | its three studies pass |
| PR-c | part (c): `loss="ep"`, `learned-rule-ep` study, docs; P1 leaves the roadmap | its study passes |

The projection estimator, which uses the debiasing regression, lands in part (a) (Q1, agreed by
the review): a result contract with no producer cannot be tested end to end, persisted or
assessed, and the projection is the row's only output with intervals. Part (b) reuses the same
debiasing code for the curve.

## 2. Theory

### 2.1 Estimands

For a binary `A` (or the declared pair `t`, `r` of a multi-arm `A`), with `tau_V(v) = E[tau(W) |
V = v]`:

- **CATE curve** (`scale="difference"`, `model=None`): `theta_0(v) = tau_V(v)`, the minimizer of
  `R(theta) = E[theta(V)^2 - 2 theta(V) tau(W)]` over `L2(P_V)` (EPL Example 1). The EP estimator
  minimizes it over the final learner's class `F`. If `F` cannot represent `tau_V`, the curve
  estimates the risk projection of `tau_V` onto the closure of `F` (EPL Sec 2.2), and the result
  says so in its target sentence.
- **log-CRR curve** (`scale="log_ratio"`): `theta_0(v) = log E[mu(1,W) | V=v] - log E[mu(0,W) |
  V=v]`, the minimizer of `R(theta) = E[(mu1 + mu0) log(1 + e^theta) - mu1 theta]` (EPL Example
  2). Needs `mu(0, W) > 0` and `mu(1, W) > 0` on the support.
- **CATE projection** (`model=phi`, a known basis of fixed dimension `p`):
  `beta_0 = M^{-1} E[phi(V) tau(W)]`, `M = E[phi(V) phi(V)']`, invertible (rank check before the
  fit). It is the BLP of `tau_V` onto `span(phi)`. With `phi = (1)` it is the ATE.
- **log-CRR projection**: `beta_0` solves `U(beta) = E[phi(V){(mu1 + mu0) expit(phi(V)'beta) -
  mu1}] = 0`, the risk minimizer of the log-CRR risk over `{phi' beta}` (strictly convex by EPL
  Lemma 16). With `phi = (1)`, `beta = log(E mu1 / E mu0)`, the marginal log risk ratio.

With missing outcomes every estimand is unchanged; `mu` is the regression among observed rows,
which equals `E[Y | A, W]` under the condition of 2.2. For the difference scale on a continuous
outcome with `q_bounds = (a, b)` the package reports on the outcome scale, `(b - a)` times the
scaled contrast. The log ratio needs `a = 0` (R5).

### 2.2 Identification

From the shipped point-treatment theory, with `V` a subset of `W` (R6): consistency
(`Y = Y^a` when `A = a`), no interference, no unmeasured confounding (`Y^a` independent of `A`
given `W`) and positivity (`pi(a | W) > 0` for both compared arms). Then
`E[Y^1 - Y^0 | V] = E[tau(W) | V]` and `E[Y^a | V] = E[mu(a, W) | V]`. With `missingness=`, add
outcomes missing at random (`Y` independent of `Delta` given `A, W`) and `Pi(a, W) > 0`, the
shipped missing-outcome conditions. EPL states no identification list (P1-sources section 1); the
conditions come from the shipped contract (`src/cleverly/targets/builtin.py:64-80`). A new
`Identification` record `_CONDITIONAL_CONTRAST_ID` carries them, plus: "the modifiers are
adjustment columns"; "the working model is a known function of the modifiers" (projection); "the
target of an EP curve with model=None is the conditional effect, approximated within the final
learner's class" (curve); C1 bounded outcome; C2 strong positivity with `g_bounds` regularizing
the fitted denominator only.

### 2.3 Influence curves of the inferential objects

Notation: `Dtilde = (2A - 1) Delta / (pi(A | W) Pi(A, W)) (Y - mu(A, W)) + tau(W)` (for a
multi-arm pair, `1{A=t} - 1{A=r}` in place of `2A - 1`; rows of a third arm carry 0). Without
missing outcomes `Delta = Pi = 1`.

**CATE projection.** `beta = M^{-1} m`, `m = E[phi(V) tau(W)]`. `m` is a mean of `phi(V) tau(W)`
with the known weight `phi(V)`; its EIF is `phi(V) Dtilde - m` (the shipped ATE curve, or the
shipped missing-outcome ATE curve, with a known weight: chain rule). `M` is a mean of a known
function of `V`, EIF `phi phi' - M`. The delta method on `(M, m) -> M^{-1} m` gives

`IC_beta = M^{-1} [ phi(V) (tau(W) - phi(V)' beta) + phi(V) (2A - 1) Delta / (pi(A|W) Pi(A,W)) (Y - mu(A, W)) ]`.

Standard steps only: the chain rule with a known weight, the delta method of a fixed-dimension
smooth map, a fixed-dimension stack. EPL Sec 4 Example 1 names the same estimator a TMLE of the
BLP. Verdict under Eligibility: natural extension, every step standard, no source records a step
as open.

**log-CRR projection.** `U(beta)` is linear in `mu`. For fixed `beta` its EIF (EPL Theorem 1
specialized, or the chain rule directly) is

`IC_U = phi(V) [ (mu1 + mu0) expit(eta) - mu1 ] + phi(V) Delta / (pi(A|W) Pi(A,W)) [ expit(eta) - A ] (Y - mu(A, W)) - U`,
`eta = phi(V)' beta`. The A = 1 row carries `expit(eta) - 1`, the A = 0 row `expit(eta)`. By the
implicit-function step (a stacked estimating equation), `IC_beta = - J^{-1} IC_U`, with
`J = dU/dbeta = E[phi phi' (mu1 + mu0) expit(eta)(1 - expit(eta))]`, invertible when `M` is and
`mu1 + mu0 > 0`. Standard steps only. Natural extension.

**Projection curve and band.** `phi(v)' beta` at declared points and over a declared finite grid:
linearity, then the shipped multiplier band over a fixed finite set
(`docs/references.md:465` records its basis).

**Heterogeneity test.** `H0: beta_j = 0` for every non-constant term of `phi`, a Wald chi-square
with df equal to the number of those terms, from the joint covariance of the coefficients. The
intercept is excluded. The test is of "no linear heterogeneity in the declared model", not of "no
heterogeneity"; the docs say so.

**Risk difference of a fixed external score `s`** (`assess_score`; corrected in rev 2, finding 1).
For CATE, `R(s) = E[s(V)^2 - 2 s(V) tau(W)]` with EIF `s^2 - 2 s Dtilde - R(s)` (EPL Theorem 1,
Sec 3.1). The constant comparison curve is `c = ATE`, the minimizer of `R` over constants, so
`R(c) = -ATE^2` and the functional is `E[s^2] - 2 E[s tau] + ATE^2`. Its EIF is

`IC_diff = (s^2 - 2 s Dtilde - R(s)) + 2 ATE (Dtilde - ATE)`.

The derivative of `R(c)` in `c` vanishes at `c = ATE` (envelope), so estimating `c` adds nothing
beyond the fixed-`c` term. The review's Gâteaux check: the rev 1 curve misses by 1.12 at every
step, the corrected curve converges (1.42e-4, 1.42e-5, 1.42e-6).

For the log ratio, with `L(t) = (mu1 + mu0) log(1 + e^t) - mu1 t` and
`Dlt(t) = A/pi(1|W) (Y - mu1)(log(1 + e^t) - t) + (1 - A)/pi(0|W) (Y - mu0) log(1 + e^t)` (with
`Delta/Pi` in each weight under missing outcomes), the risk at a fixed score has EIF
`L(s) + Dlt(s) - R(s)` (EPL Theorem 1 with eq (3)). The constant comparison is
`c = log(E mu1 / E mu0)`, the minimizer over constants, and the same envelope argument gives

`IC_diff = [L(s) + Dlt(s) - R(s)] - [L(c) + Dlt(c) - R(c)]`, with `c` held fixed.

Gâteaux check on a discrete law (`_p1_probes/probes.py crr_score`): maximum error 4.81e-5,
4.81e-6, 4.83e-7 at eps 1e-5, 1e-6, 1e-7, so the error is first order in eps and the derivative
matches. The calibration of `s` is the part (a) projection with `phi = (1, s(V))`, a known basis
when `s` was fitted on other rows (R13).

### 2.4 Remainders and the linear-remainder verdict

**CATE projection.** With `mu*_n` the targeted fit and `pi_n`, `Pi_n` the fitted mechanisms (all
cross-fitted, pooled fluctuation),

`R = M^{-1} P_0 [ phi(V) sum_a s_a (pi_0 Pi_0 - pi_n Pi_n)(a, W) / (pi_n Pi_n)(a, W) (mu_0(a,W) - mu*_n(a,W)) ]`

with `s_1 = 1`, `s_0 = -1`, plus the usual empirical-process term, which cross-fitting with the
pooled fluctuation controls (Zheng & van der Laan 2011 as the shipped CV-TMLE records it). It is a
product of the nuisance errors.

**Linear-remainder check** (LINEAR-REMAINDER-AUDIT.md, "The pattern"): does the estimator fit a
reduced regression or mechanism on an estimated index and then condition on `(index_n, index_0)`?
No. The debiasing regression's features are `(2A - 1) phi(V)` with weight `Delta/(pi_n Pi_n)` and
`phi` fixed and known; it is a fluctuation along a fixed submodel, the same kind as the shipped
clever covariate, not a regression of anything on `pi_n(W)` or `mu_n(A, W)` as a conditioning
variable. **Verdict: not the linear-remainder form; the remainder is a plain product.** It is
identically 0 with a known mechanism (`treatment_probabilities=`) and no missing outcomes, the H2
case. Truncation of `pi_n` at `g_bounds` adds the shipped truncation bias when it binds.

**log-CRR projection.** `U` is linear in `mu`, so at fixed `beta` the remainder of `IC_U` is the
same product with weight `phi(V)[expit(eta) - a]`; the nonlinearity in `beta` adds the standard
`O(|beta_n - beta_0|^2)` Z-estimation term. **Verdict: not the linear-remainder form.**

**Risk of a fixed score.** The CATE and log-CRR losses are linear in `mu`; the remainder is the
product (EPL Lemmas 12, 14). **Verdict: not the linear-remainder form.**

**Learned-rule value with `loss="ep"`.** The interval is the shipped one, with remainder C4 (fold
average of the product along each fold's rule). The rule is a function of the training rows only.
**Verdict: not the linear-remainder form**, as the audit records for the learned-rule rows.

**The detecting cell** (finding 2). The audit asks for a non-H1 law, a consistent but slow
nuisance that breaks the level sets of the true index, and a predicted term (audit section 2, last
paragraph). Cell family `slow_both` (5.1) does that: both nuisances are the correct family with a
declared logit offset `c n^{-1/3} h(W)`, `h = W1^2 - 1/3 + W1 W3`, which is not a function of
either true index. The predicted EP bias falls like the product, `n^{-2/3}`, so with the shipped
Method 1 fluctuation the `W1`-slope bias/SD falls (0.071, 0.060, 0.050 across 1k, 4k, 16k;
`slow_m1.py`, finding m2). A term first order in the `mu` error falls like `n^{-1/3}`, so its
bias/SD grows: the T-learner reads 1.74, 2.29, 2.98. A term first order in the `pi` error grows
too: the IPW projection reads 0.65, 0.78, 0.96 (finding m1). The cell gates each rung on the bias
bound and calibration, with both as controls. As review 2 notes, with both nuisances consistent
the audit's index term is itself a product, so the ladder shows that no term first order in
either error survives; the interval claims only the both-consistent case.

### 2.5 The EP curve: what the theory claims and what it does not

- Debiasing (EPL Algorithm 2, App C.1): pooled offset **logistic** regression of `Y` (scaled to
  `[0,1]`) on the features below, weight `Delta / (pi_n Pi_n)(A_i, W_i)`, offset
  `logit mu_n(A_i, W_i)`, each row with its out-of-fold nuisances. The logistic score equals the
  linear one, `sum (Delta/(pi Pi)) x (Y - mu*) = 0`, so this solves the same equations (6) as
  Method 2 and keeps `mu*` inside `(0, 1)`. That is EPL Method 1 (equivalently Method 3 with the
  declared `q_bounds` in place of the sample range, which the invariant against sample-derived
  outcome supports requires: `docs/architecture-invariants.md`, "A cross-fitted fit of a
  continuous outcome works on a scale the caller declared").
  - CATE features: `(2A - 1) phi_k(V)` (App C.1).
  - log-CRR features: `(phi_k(V), -A phi_k(V))` (`H_1 = 1`, `H_2 = -a` for eq (3)), 2k columns.
- Final stage (Algorithm 3): CATE, regress `mu*(1, W) - mu*(0, W)` on `V`; log-CRR, weighted
  logistic regression of `mu*1 / (mu*1 + mu*0)` on `V` with weight `mu*1 + mu*0`.
- At a **fixed** size `k` with the default final stage, the CATE curve is `phi_k' beta_n` with
  `beta_n` equal to the part (a) projection TMLE's coefficients in its weighted form (EPL Sec 4
  Example 1; unit test 4.3). It estimates the projection onto `span(phi_k)`: consistent if either
  nuisance is consistent, and root-n only when both converge at the product rate (finding m1).
  No interval is exposed (R1), and nothing claims a one-wrong interval. The log-CRR curve at a fixed `k` estimates the log-CRR
  projection, but its two-block debiasing does not solve the projection's efficient score
  `phi [expit(eta) - A]` (that covariate is not in the span of `(phi, -A phi)` unless
  `expit(eta) phi` is), so no root-n claim is made for it.
- Thms 4 and 5 (rates, oracle efficiency: `||theta*_n - theta_n0|| = o_p(E||theta_n0 -
  theta_0||)`, with `theta_n0` the oracle DR-learner) need a deterministic `k(n)` growing at their stated
  rates, ERM over a convex `F`, and C1 to C6. The package claims them only for a declared schedule
  `Sieve(size=schedule)` (a function of `n` given before the fit), under those conditions, which
  the user must judge (finding 14).
- Not covered: CV-chosen `k` (Algorithm 4; no theorem), greedy final learners (Sec 7.1), any
  data-dependent sieve (Theorem 2's C3a, C3b), any interval for `theta_0`.

### 2.6 Status labels

The `experimental` label is a property of the configuration (roadmap "Classify the analysis and
its inference"). Each curve result carries `status` and `status_reason`, from new support rows.

| configuration | label | what the label claims |
| --- | --- | --- |
| projection, `method="tmle"`, fixed declared basis, binary treatment, known or estimated `pi` | supported once `conditional-projection` passes | intervals calibrated at the measured laws; conditions C1, C2 and the product rate |
| projection with `weights=` | supported once `weighted_sl_2k` passes | as above, for the weighted law |
| projection with `id=` (clusters) | supported once `clustered_4k` passes | as above, the cluster as the unit, cluster-grouped folds |
| projection with `missingness=` | supported once `obs_missing_4k` passes | as above, under MAR and `Pi > 0` |
| projection on a multi-arm pair | supported once `multi_4k` passes | as above |
| `assess_score` risk difference and calibration | supported once `assess_score_2k` passes | as above, for an external score (R13) |
| EP curve, CATE, fixed size `k`, default final stage | supported once `conditional-projection` (including `ep_fixed_obs_4k`) passes and the equality test of 4.3 holds | the projection onto `span(phi_k)`, consistent if either nuisance is, root-n only when both converge at the product rate; no interval (R1); not Thms 4 and 5. Measured by cell `ep_fixed_obs_4k` (finding m7) |
| EP curve, log-CRR, fixed size `k` | experimental, reason "at a fixed size the log-ratio debiasing does not solve the projection's efficient score, and no study measures it" | the measured readings only |
| EP curve, declared schedule `k(n)`, default final stage | supported once the gated cells of `ep-cate` / `ep-crr` pass at an R the sizing rule powers (5.2); if the largest allowed R cannot power them, experimental with the reason "the oracle comparison is not powered within the study budget" (finding N2) | EPL Thms 4 and 5 under their stated conditions for the declared schedule, the measured comparison with the oracle DR-learner `theta_n0`, and the measured rescue of a misspecified outcome learner. No interval |
| EP curve, sieve size chosen by CV (the default) | experimental, reason "the sieve size is chosen by cross-validation, which EPL's theorems do not cover (Sec 5.1)" | the measured readings only |
| EP curve with a user final learner | experimental, reason "the theorems cover empirical risk minimization over a declared convex class, and the package cannot check that this learner is one (EPL Sec 7.1)" | the measured readings only |
| EP curve with weights, clusters or missing outcomes | experimental, reason "implemented (weighted law; cluster as the unit with cluster-grouped folds; the Delta/(pi Pi) debiasing weight) and not measured by a study" | none beyond the implementation |
| learned-rule value, `loss="ep"`, fold-evaluated, unweighted, pooled targeting, `repeats=1` | supported once `learned-rule-ep` passes | the shipped CV-TMLE interval under C1 to C6, C3 read on the EP curve |
| `OptimalRuleValue` with `loss="ep"`, modifiers equal to the adjustment set | supported with known `pi` once `ep_optimal_4k` passes; otherwise experimental | the shipped X11 (f) reading. Narrower modifiers: R12 |

## 3. Code

All anchors at `b7e799cb`. "New" means a new file or symbol.

### 3.1 Bases and the modifier schema (part (a))

- **New `src/cleverly/bases.py`**, public as `cleverly.bases`, a leaf module that imports `numpy`
  and `cleverly.exceptions` only, so X90 can import it without the estimator stack.
  - **`Modifiers`** lives here (finding 22): `columns`, `domains: Mapping[str, tuple[float,
    float]]` (optional per column), `levels: Mapping[str, tuple]`, `outside: Literal["refuse",
    "clip"] = "refuse"`. Validation at construction: no column has both a domain and levels;
    `outside="clip"` needs a domain for every continuous column. `"clip"` maps a value to the
    nearest domain end, a known fixed transform, so the class `F` is functions of the clipped
    modifier; the record says so. `Modifiers` checks rows against what it declares; it does not
    know the adjustment set. R6 is checked by `ConditionalContrast`'s identification, so X90's
    `Linear(["A"])` works with no `Modifiers` at all.
  - `Basis` protocol: `terms -> tuple[str, ...]`, `n_terms`, `evaluate(frame, modifiers=None) ->
    ndarray (n, p)`, `truncate(k) -> Basis` (nested sieve: the first `k` functions of each
    component), `max_size`, `basis_kind` ("known" for every shipped class; a user callable
    declares it, as `MSM` does at `src/cleverly/msm.py:588-605`).
  - **Stateless and declared.** No basis has a `fit`; `evaluate` is a pure function of the
    constructor arguments and the frame. Knots, domains and levels come from the constructor or
    from `Modifiers`, never from the rows. X90 builds its data-driven steps (observed levels, a QR
    drop of collinear columns) on top of these objects, outside this module.
  - `Constant()`, `Linear(columns)` (no domain), `Cosine(columns, size)` with
    `sqrt(2) cos(j pi (v - lo)/(hi - lo))`, `j = 1..size`, on the **declared** domain,
    `BSpline(columns, n_interior_knots, degree=3)` with equally spaced knots on the declared domain
    (never sample quantiles), `Indicators(column)` over declared levels (reference level dropped
    under an intercept), `Additive(*bases)` (shared intercept), `Tensor(a, b)` and
    `interactions(basis, order)`. A basis that reads a domain or levels raises R3 at `evaluate` if
    `Modifiers` lacks it.
  - The default sieve (`Sieve.default(modifiers)`): additive cosine over continuous modifiers plus
    indicators of categorical ones, interaction order 1, sizes 1 to 6 (EPL Sec 7.1).
  - `Sieve(basis_family, size)` with `size` one of: an `int` (fixed), `"cv"` (Algorithm 4), or a
    declared schedule (a callable `n -> int` or a mapping, recorded by repr in the result).
- `PointTreatment.prepare` (`src/cleverly/study.py:659`) is unchanged. `CausalStudy.identify`
  checks `Modifiers.columns` against `design.adjustment` (R6) and every row against the domains and
  levels before any learner.

### 3.2 Estimand (part (a))

- **New `ConditionalContrast`** frozen dataclass in `src/cleverly/study.py` after
  `LearnedRuleValue`/`OptimalRuleValue` (`:2041-2160`): `modifiers: Modifiers`, `scale:
  Literal["difference", "log_ratio"] = "difference"`, `model: Basis | None = None`, `treatment:
  Any = None`, `reference: Any = None`, `name = "cate"` or `"log_crr"` (`init=False`),
  `definition`. Docstring with `Examples` and `See Also` (it joins
  `tests/unit/test_documentation_api.py:39` `EXAMPLE_TARGETS`).
- Add it to the `PointEstimand` union (`src/cleverly/study.py:2378-2398`) and to
  `_STRING_ESTIMANDS` handling (`:2403`).
- `ExplicitAdjustmentProvider._identify_point` (`src/cleverly/study.py:3726`) gains the branch
  that builds the functional with `axis="effect_modification"`, the `_CONDITIONAL_CONTRAST_ID`
  record (new, `src/cleverly/targets/builtin.py` beside `_MSM_ID` at `:438`), R5 to R7, and, with
  `missingness=`, the shipped MAR conditions.
- `IdentifiedEffect.available_methods` (`src/cleverly/study.py:4250-4381`): for
  `axis="effect_modification"`, `tmle` is available iff `model` is declared (else R2); `ep` is
  available; `collaborative_tmle`, `drtmle`, `adaptive_iptw`, `sdr`, `ipsi`, `gcomp`, `ipw`,
  `parametric_gformula` refuse with `IMPLEMENTATION_GAP` and roadmap `P1`. The `ep` record for
  other estimands is R11 (`:4364-4376`; update the test at
  `tests/unit/test_capability_row_predicates.py:2241`).
- `IdentifiedEffect._method` constructors (`src/cleverly/study.py:4752-4762`) add `"ep":
  EPMethod` in part (b). `IdentifiedEffect.estimate` (`:4636-4701`) routes
  `axis="effect_modification"`: `TMLEMethod` to `_estimate_point` (`:4779`) with
  `kwargs["effect_modification"] = functional.effect_modification`; `EPMethod` to a new
  `_estimate_effect_curve`. Return annotation adds `EffectCurveResult`.

### 3.3 Projection targets in the TMLE engine (part (a))

- Why a new target group and not `MSM.linear(modifiers=V)` (finding 28): the identity-link MSM
  with an `a phi` block gives the CATE BLP onto a linear basis, but it has no multi-arm pair, no
  log-CRR projection, no heterogeneity test over the effect block, and it would fit the effect
  block jointly with a main-effect block the user did not ask for. The MSM stays as the
  cross-check (4.3).
- `ParameterAxis` (`src/cleverly/_typing.py:143`) gains `"effect_modification"`.
- Two new targets registered in `src/cleverly/targets/builtin.py`: `cate_projection` (group
  `"effect_modification"`, scale `"level"`) and `log_crr_projection` (group
  `"effect_modification_ratio"`, the R5 scale check). Reported names `cate_projection[<term>]`
  and `log_crr_projection[<term>]` through `parameter_name` (`src/cleverly/targets/base.py:84`).
  They join the oracle and evidence gates of `tests/unit/test_registry.py` (`:83`, `:106`).
- **New submodel builders** in `src/cleverly/fluctuation/submodel.py`, registered in
  `SUBMODEL_BUILDERS` (`:1213`): `effect_modification_submodel` with clever covariate
  `H = (2A - 1) phi(V) Delta / (g(A | W) Pi(A, W))` (one column per term; for a multi-arm pair
  `(1{A=t} - 1{A=r}) phi Delta / (g Pi)`), and `effect_modification_ratio_submodel` with
  `H = phi(V) (expit(eta) - A) Delta / (g Pi)`, which reads `beta`. The ratio group solves the
  fluctuation and the projection alternately through `solve_with_projection`
  (`src/cleverly/estimators/targeting.py:735`), as the logit-link MSM does
  (`docs/technical-reference/msm-projections.md:57-66`). Both follow the shipped
  `target_weights` convention (`src/cleverly/estimators/base.py:207`). The `Pi` factor reuses the
  shipped observation-mechanism fit and the arm MSM's `delta=` arithmetic
  (`src/cleverly/msm.py:414-475`).
- **New influence builders** in `src/cleverly/inference/influence.py` beside `msm_coefficients`
  (`:2483`): `effect_modification_coefficients` (the 2.3 curves, with `M_n` and `J_n` from the
  pooled rows, and the `Delta/Pi` factor) and the heterogeneity Wald statistic.
- `TMLE.__init__` and `fit` (`src/cleverly/estimators/tmle.py`) take `effect_modification=` the
  way they take `msm=` (`src/cleverly/study.py:4798-4799`), evaluate the basis once on the
  prepared data (an `EffectModificationSet`, modelled on `MSMSet` at
  `src/cleverly/msm.py:839-1180`, with the rank check of `check_projection_rank` at `:169`), and
  refuse every other axis beside it.
- Weights and clusters: the shipped paths (weighted law; the cluster as the unit of the IC). The
  folds come from the fit's split plan, which groups by cluster, not from `random_partition`
  (finding 15).
- `TMLEResult` (`src/cleverly/estimators/base.py:466`) gains `heterogeneity_test()` (refuses on
  other axes) and `effect_curve(grid=None)`, which returns an `EffectCurveResult` whose model is
  the projection, with pointwise intervals and the band over `grid`. `coefficients()` (`:1334`)
  learns the new axis.
- Inference status: the projection fit uses the shipped hook (`TMLE._inference_status`). No new
  status record.
- Support rows and families (finding 17): `_AXIS_FAMILIES` (`src/cleverly/_support.py:579`) maps
  `"effect_modification"` to `P13`; `_point_families` returns `P14` when the target is
  `log_crr_projection`, the way it special-cases `OPTIMAL_RULE_FAMILY` (`:591`). New `point_row`
  entries in `src/cleverly/_support_rows.py` (pattern at `:785-830`; the docstring's "P1 to P12"
  at `:120` becomes "P1 to P14"), with the existing qualifier `known_mechanism`
  (`src/cleverly/_support.py:693`); cases in `tests/studies/support_cases.py`.

### 3.4 Curve result (part (a))

- **New `src/cleverly/effect_curves.py`** holding `EffectCurveResult`, a frozen dataclass,
  modelled on `StructuralNestedMeanResult` (`src/cleverly/longitudinal/structural.py:2039-2120`)
  for its cache and family declarations:
  - fields: `estimand`, `identified_effect`, `method`, `modifiers`, `model` (the fitted curve
    object: `ProjectionCurve` or `EPCurve`, each with `predict(matrix)`), `scale`, `scaler`
    (`OutcomeScaler`, `src/cleverly/utils/bounds.py:202`), `in_sample` (predictions at the fit
    rows), `sieve_record` (sizes tried, CV risks, chosen size, debiasing coefficients, score
    residuals), `nuisance_summary`, `folds`, `provenance`, `status`, `status_reason`,
    `target_sentence` (nonparametric or projection), `fit_warnings`; `assessment_cache` with
    `init=False`; `assessment_family: ClassVar[str] = "effect_modification"`; `fitted_method:
    ClassVar` set per producer (`"tmle"` or `"ep"`).
  - `predict(data, *, interval=False)`: accepts a frame; checks the modifier columns, the domains
    and levels (or clips under `outside="clip"`); returns predictions on the outcome scale (the
    CATE times `b - a`; the log-CRR as is). `interval=True` works on a projection curve and refuses
    on an EP curve (R1).
  - `to_frame()` (prediction column named `effect_curve:<estimand name>`, the prefix R13 reads),
    `summary(detail=...)`, `_repr_html_`, `save(path)`.
  - Clip (finding 20): only an EP curve with `model=None` is clipped to `[-(b - a), b - a]`, the
    range of a contrast of means of an outcome in `[a, b]`; there the target lies in that range,
    so clipping never increases the pointwise error. A projection target (a BLP) can leave the
    range, so a curve with `model=` is not clipped; the result records the share of predictions
    outside the range and the summary prints it when it is not 0. The log-CRR has no clip.
  - It is not a `CausalResult` (`src/cleverly/study.py:181`): it has no scalar estimates. The
    protocol's docstring says so.
- Persistence: `src/cleverly/estimators/serialize.py:52-57` `_check_result` accepts it;
  `result.save()` and `cleverly.load()` record and warn on the version as for every result. No
  old-format test (CLAUDE.md).
- Summary: **new `src/cleverly/_summary/_effect_curve.py`**, using `_render` and
  `_summary/vocabulary.py` (`:198` already names `ep`). It prints the question, the modifiers and
  their domains, the target sentence, the status label in plain words, the sieve and the chosen
  size, the spread of the in-sample predictions (quantiles), and, for an EP curve, "This curve has
  no confidence interval" with the alternative.

### 3.5 Assessment (part (a); EP routes in part (b))

- `src/cleverly/assessment.py`: add `"effect_modification"` to `_FAMILY_METHODS` (`:317-321`)
  with `("tmle", "ep")`, and declare a row for every operation of `ASSESSMENT_CAPABILITIES`
  (`:367`) for the family. Available rows:
  - `support`: overlap of the fitted `pi` (shares at the truncation bounds, weight quantiles),
    reusing the point support report's arithmetic.
  - `calibration` (execution `"refit"`, cost `"expensive"`, `accepts_random_state=True`): refit
    the producing procedure, including its own sieve-size selection, on each outer training fold;
    predict the held-out fold; compute `Dtilde` on the held-out rows from the outer cross-fitted
    nuisances, which never saw them; report (i) the calibration slope and intercept, the
    least-squares fit of `Dtilde` on `(1, prediction)`, point only, and (ii) a table of mean
    prediction against mean `Dtilde` within declared prediction bins (default quintile bins of the
    out-of-fold predictions, labelled descriptive). For the log ratio, the analogue with the
    one-step log-CRR loss. No interval (1.3).
  - `risk_comparison`: the out-of-fold one-step DR risk of the curve against the constant
    (the ATE), the T-learner (`beta = 0`) and, for CATE, the DR-learner (the regression of
    `Dtilde` on the same basis, reusing `pseudo_outcome` at
    `src/cleverly/interventions/_rule_learners.py:97-132`). Point readings, labelled descriptive.
    EPL builds no CRR DR-learner (Sec 3.2), so the log-CRR comparison omits it and says why.
  - `stability`: refits over a declared number of split seeds (default 5) and the alternative
    basis family (cosine against B-spline at matched sizes); reports the across-refit SD of
    predictions at the fit rows relative to the spread of the curve, and the chosen sizes. The
    warning threshold is 0.5, fixed here (5.4).
  - `modifier_stability`: refit without each modifier; reports the change in out-of-fold DR risk.
  - `score_equations`: for the projection, the shipped report; for the EP curve, the debiasing
    score residuals per basis column.
  - Every sensitivity and refute operation: unavailable with R9.
- **New `IdentifiedEffect.assess_score(column, *, computed_from, score_kind, scale=...)`** for a fixed external
  score: refuses under R13, then fits the part (a) projection with basis `(1, s)` and the
  risk difference against the constant with the corrected IC of 2.3, with intervals. To support
  R13 (i), each `EffectCurveResult` produced from an identified effect registers a digest of its
  `in_sample` vector under the study fingerprint on that `IdentifiedEffect`.

### 3.6 EP learner (part (b))

- **New `EPMethod`** in `src/cleverly/methods.py` beside `TMLEMethod` (`:1055`): fields `models:
  ModelSpec` (`:422`; `outcome_by_arm` and `missingness_learner` as shipped), `cross_fitting:
  CrossFitting` (`:526`; default `n_folds=10`), `sieve: Sieve` (default `Sieve.default(...)`
  resolved at fit from the estimand's modifiers, `size="cv"`), `final_learner: Any = None`,
  `inference: Inference` (`:754`) accepting only the default (R1), `runtime: Runtime` (`:814`);
  `name = "ep"`; `with_overrides` and `estimator_kwargs` per the `EstimationMethod` protocol
  (`:846-916`). `SHORTCUTS` (`:918`) gets no new entries.
- **New `src/cleverly/estimators/ep.py`**:
  - `fit_ep(data, effect_modification, method) -> EffectCurveResult`.
  - Nuisances: `fit_nuisances` (`src/cleverly/estimators/_nuisance.py:2075`) with the method's
    learners on the outer folds of the fit's split plan (grouped by cluster under `id=`, finding
    15); `pi` truncated at the resolved `g_bounds` (`resolve_g_bounds`,
    `src/cleverly/utils/bounds.py:123`), as the shipped rule learners do
    (`src/cleverly/estimators/tmle.py:4276-4284`); `Pi` from the shipped observation fit under
    `missingness=`.
  - `debias(nuisance, y, a, delta, features, scale) -> Debiasing`: the pooled weighted offset
    logistic fit with `logistic_newton` (`src/cleverly/learners/parametric.py:102`, which takes
    fractional `y` and weights; it needs an `offset=` argument added, default `None`, keeping the
    shipped path unchanged per "Option defaults keep the shipped code path"). Weight
    `Delta/(pi Pi)` times the sample weight. Shared with the projection submodel's covariate
    builder so the two cannot diverge.
  - Final stage: `final_learner=None` is least squares on the sieve basis at the chosen size for
    CATE (`GLM(family="gaussian")`, `src/cleverly/learners/glm.py:75`) and weighted fractional
    logistic for the log ratio (`logistic_newton`); a user learner is cloned and fitted with
    `fit_learner` (`src/cleverly/learners/_fitting.py`), with `sample_weight` required for the log
    ratio (the same check as `_unweighted_member`, `src/cleverly/interventions/learned.py:482`).
  - **Sieve size by CV (EPL Algorithm 4), without leakage.** The CV folds are the outer nuisance
    folds. For CV fold `j`: refit `mu` and `pi` by an inner cross-fit of the training rows
    `T_j` (the shipped `INNER_FOLDS = 5`, `src/cleverly/interventions/_rule_learners.py:68`, with
    `inner_seed`, `:75`; inner folds grouped by cluster under `id=`), debias and fit the final
    stage on `T_j` at each size, and evaluate the one-step risk on fold `j` with the outer
    out-of-fold nuisances at fold `j`, which were trained on exactly `T_j`. So no nuisance or curve
    that is evaluated on fold `j` saw fold `j`. Then refit at the chosen size on all rows with the
    outer nuisances (Algorithm 3). This is the paper's own remedy for its leakage (text after
    Algorithm 4); the cost is five inner nuisance fits per fold.
  - Fixed size or declared schedule: skip the CV and the inner fits.
  - The result records the sieve, the CV risk table, the chosen size, `beta_n`, the score
    residuals, the inner seeds and the clipped share.
- `IdentifiedEffect._estimate_effect_curve` (new) calls `fit_ep`, stamps `identified_effect`,
  `method`, provenance with the protocol fingerprint, as `_estimate_point` does
  (`src/cleverly/study.py:4806-4825`).
- Support rows for the curve: **new `EFFECT_CURVE_ROWS`** in `src/cleverly/_support_rows.py`,
  keyed by `(scale, sieve_mode in {"fixed","schedule","cv"}, final in {"default","declared"},
  mechanism in {"known","estimated"}, weights, clusters, missingness)`, with the labels of
  2.6, read by `fit_ep`; their cases join `tests/studies/support_cases.py`.
- `docs/architecture-invariants.md:167` already names `ep` as unavailable-with-reason; update
  that paragraph when `ep` becomes available (`ep` is named, never chosen).

### 3.7 Part (c): the rule-learner seam

- `LOSSES` (`src/cleverly/interventions/learned.py:108`) gains `"ep"`; `RULE_CLASS` (`:125-145`)
  gains its text ("the rule 1{theta_v(V) > 0} of the EP curve theta_v of the blip, fitted on the
  training rows of each outer fold from the inner 5-fold cross-fit, with its sieve size chosen by
  cross-validation over the inner folds with nuisances refitted inside each, ..."); `LearnedRule`
  (`:331-421`) gains `modifiers: Modifiers | None` and `sieve: Sieve | None` (keyword-only;
  required and allowed only for `loss="ep"`; `learner` is the optional final learner);
  `_learner_refusal` (`:419-479`) gains the `ep` branch (no learner is fine; a classifier is
  refused; a `SuperLearner` that clips is refused, as for the blip).
- `OptimalRuleValue(rule=LearnedRule(loss="ep", modifiers=V))` with `V` not equal to the
  adjustment set refuses with R12 at identification (finding 11).
- R10's EP texts join the X11 (d2) and (j2) records (`learned.py:2043-2076`).
- `fit_fold_rule` (`src/cleverly/interventions/_rule_learners.py:273-369`) gains the `ep` branch:
  on `T_v`, with the inner nuisances from `fit_inner` (`:330`), call the part (b) `fit_ep` core on
  the CATE scale with the inner folds as its outer folds (so its CV-size step refits nuisances on
  inner training rows, a second nesting level), and return `FoldRule("ep", curve, False, seed,
  pseudo_outcome=Dtilde)`. `FoldRule.score` (`:160-180`) reads `curve.predict` for `ep`;
  `threshold` is 0.
- The covariates the rule reads are `V`: `FoldRule.score` receives the modifier matrix.
  `rule_learner_treat` (`:372-444`) passes the modifier columns for `ep`.
- C3 text: `_LEARNED_RULE_ID` (`src/cleverly/targets/builtin.py:167-178`) adds the sentence
  "For loss='ep' the limit score is the EP limit theta_1, the projection of the blip onto the
  closure of the final learner's class; C3 asks that theta_1(V) = 0 only on a set of probability
  zero. Because the EP risk is doubly robust, theta_1 is that projection when either the inner
  outcome fit or the inner treatment fit is consistent." The docs paragraph at
  `docs/technical-reference/point-treatment-tmle.md:1408` gets the same reading.
- Qualifier `rule_learner_ep` keys new support rows `T49` and `T49.optimal` (finding 19; `T40` to
  `T48` are taken, `_support_rows.py:894-1409`).
- `src/cleverly/_summary/vocabulary.py:457` gains `"rule_learner_ep": "a rule learner"`.

## 4. Tests (fast tier)

New files, each with the witnesses named below. "Nonzero witness" means a law where the
component's contribution is nonzero and computed exactly; "mutation" means a deliberate code
mutation (function patched in the test) that must make the witness fail.

### 4.1 Exact laws

- **L-disc** (finite support): `W = (V, W2)` with `V` in `{0, 1, 2}` and `W2` in `{0, 1}`, known
  cell probabilities, `pi(1 | W)` in `[0.3, 0.7]` and not constant, `mu(a, W)` a declared table
  with a nonconstant blip. Exact CATE per `V` cell, exact BLP onto `Linear(V)` and onto
  `Indicators(V)` (equal to the per-cell CATE), exact log-CRR projection by Newton on the
  population equation (tolerance 1e-12), exact risks. Fits are run with supplied nuisances on a
  frequency-weighted copy of the population (the pattern of
  `tests/unit/test_learned_rule_learners.py`), so estimator arithmetic equals the population
  value to `rtol=1e-10`.
- **L-wrong** (the witness law): the same cells with the supplied `mu` deliberately wrong by a
  declared function `delta(a, W)` that is not in the span of the CATE features, and `pi` exact.
  The logistic debiasing solves the population score equation (by Newton), its coefficient is
  nonzero by construction, and the debiased projection equals the truth exactly (DR, `pi` right).
  The T-learner projection (`beta = 0`) is off by an exactly computed nonzero amount.
- **L-wrong-pi**: `mu` exact, `pi` wrong: the debiasing coefficient is 0 in the population and the
  projection is exact (the other DR branch).
- **L-miss**: L-disc with `Delta` and `Pi(a, W)` in `[0.6, 0.9]`, not constant, and `mu` wrong as
  in L-wrong.
- **L-three**: L-disc with a third arm of probability 0.2 in every cell and the declared pair
  `(2, 0)`.

### 4.2 Witnesses and mutation controls

| component that can vanish at the truth | witness | mutation that must fail it |
| --- | --- | --- |
| targeting sign | L-wrong: debiased CATE projection equals truth to 1e-10 | flip `beta_n` to `-beta_n`: error doubles the T-learner's |
| basis contribution | L-wrong with `delta` chosen to load on one declared basis column: that column's score is nonzero before debiasing and below 1e-10 after | drop the column from the features: its score stays nonzero; projection off by the computed amount |
| contrast construction | L-disc with an asymmetric blip: `mu*(1) - mu*(0)` matches the exact CATE | swap to `mu*(0) - mu*(1)`: sign error |
| multi-arm pair covariate | L-three: third-arm rows carry covariate 0; projection exact | `1{A=t} - 1{A!=t}`: projection off by the computed amount |
| offset | L-wrong: with offset `logit mu_n` the projection is exact | drop the offset (fit from 0): projection off by the computed amount |
| the `(2A - 1)` factor | L-wrong: CATE score `sum (2A-1) phi / pi (Y - mu*)` solved | replace by `1`: the CATE score is not solved; projection off |
| the `1/pi` weight | L-wrong with nonconstant `pi`: score solved; projection exact | unit weights: score along `(2A-1) phi/pi` nonzero; projection off by the computed amount |
| the `1/Pi` weight | L-miss: projection exact, both scales | drop `1/Pi` (keep `Delta`): projection off by the computed amount |
| log-CRR two-block features | L-wrong, log-CRR: both blocks' scores solved; projection exact | drop the `-A phi` block: the arm-1 score is not solved |
| log-CRR `expit(eta) - A` covariate | log-CRR projection's EIF score solved after the alternation | use `-A` alone: the EIF score is not solved |
| CRR final-stage weights `mu*1 + mu*0` | L-disc saturated: final logistic recovers the exact per-cell log-CRR | unit weights: per-cell values off |
| the IC term `phi(tau - phi'beta)` (rev 1's `naive_se` control, moved here, finding 3) | Gâteaux derivative check of the IC at L-disc (pattern of `tests/unit/test_influence_gateaux_msm.py`) | drop the term: derivative mismatch (0.566 in the review's check4) |
| missing-outcome IC | Gâteaux check at L-miss, both scales | drop `Delta/Pi`: mismatch |
| `assess_score` risk-difference IC, CATE (finding 1) | Gâteaux check at L-disc with a declared non-optimal score; error first order in eps | the rev 1 formula `+2(c - E s)(Dtilde - c)`: mismatch (1.12 in the review's check1) |
| `assess_score` risk-difference IC, log-CRR | Gâteaux check (the probe's 4.81e-7 at eps 1e-7) | drop the constant's block `-[L(c) + Dlt(c) - R(c)]`: mismatch |
| `assess_score` calibration coefficients | Gâteaux check of the `(1, s)` projection IC | drop `phi(tau - phi'beta)`: mismatch |
| heterogeneity statistic df and intercept | L-disc with `Linear(V, W2)`: exact noncentrality and df 2 | include the intercept: df 3 and the noncentrality changes by the computed amount |
| `(b - a)` output factor | continuous outcome with `q_bounds=(-2, 5)`: projection and `predict` equal 7 times the scaled contrast | drop the factor: off by a factor 7 |
| clipping of CATE predictions | `model=None`, a final learner that extrapolates beyond `[-(b-a), b-a]`: predictions clipped, share recorded; with `model=`, not clipped and the out-of-range share recorded | remove the clip, or clip a projection: assertion fails |
| fold locality of the CV size step | flip the outcomes of CV fold `j`: fold `j`'s EP fits at every size are unchanged | read the outer nuisances at `T_j` rows instead of the inner refit: fold `j`'s fit moves |
| cluster grouping of EP folds | clustered frame: no cluster spans an outer fold boundary or an inner fold boundary | `random_partition` by row: a cluster is split |
| fold locality of the part (c) rule, outer level | flip validation outcomes of outer fold `v`: fold `v`'s rule unchanged | the shipped W-g style mutation reading outer predictions moves it |
| fold locality of the part (c) rule, inner level (finding 27) | flip the outcomes of inner fold `j` within `T_v`: the inner-level CV fit on fold `j` is unchanged | read inner-level nuisances fitted with fold `j`: it moves |
| R5 lower bound | log ratio with `q_bounds=(1, 5)` refuses; with `(0, 5)` the ratio equals the unscaled ratio | none (a refusal) |
| ensemble weights reach each candidate | weighted projection and EP fit with the section 5.0 ensemble whose three candidates are wrapped in a spy: each candidate's `fit` (or its pipeline's final step, `<step>__sample_weight`, `src/cleverly/learners/_fitting.py:85-101`) receives the row weights, in every outer and inner fold | strip `sample_weight` in the ensemble's member fit: the spy sees `None` |

### 4.3 Score equations, bounds and cross-checks

- After debiasing (EP) and after targeting (projection), every declared score is at most
  `1e-8 * (1 + |scale|)` on random laws (seeded property test), and at least 1e-3 before on L-wrong.
- `mu*` stays in `(0, 1)`; log-CRR `mu*` positive; CATE predictions with `model=None` within the
  range.
- **EP fixed size equals the projection (CATE).** With the projection TMLE in the weighted form,
  its coefficients equal the EP fixed-`k` default final-stage coefficients to 1e-10 at the same
  nuisances on a random law. This is the evidence behind the fixed-size row of 2.6.
- **Independent cross-check of the CATE projection** (finding 26): the shipped identity-link MSM
  (`MSMProjection` with design `(phi(V), a phi(V))`, `design_kind="known"`) estimates the same
  `beta` as its `a phi` block. Compared only at oracle nuisances on L-disc, where the two agree to
  1e-10. No learned-nuisance comparison, since its tolerance would rest on a seed.
- `phi = Constant()`: the CATE projection's point and SE match the shipped `ATE()` fit at oracle
  nuisances to 1e-10, and the log-CRR projection matches `log` of the shipped `RiskRatio()`; with
  `missingness=`, the same against the shipped missing-outcome ATE.
- `assess_score` with `s = tau_V` (the true CATE) at L-disc: calibration slope 1 and intercept 0
  exactly; risk difference equals `-Var(tau_V)` exactly.

### 4.4 Contract tests

- Persistence: `save` then `cleverly.load` gives equal `predict` output on new rows, for a
  projection curve and an EP curve (fast learners).
- `predict` refuses missing modifier columns, an unknown level, an out-of-domain row under
  `"refuse"`, and clips under `"clip"`. `Linear` evaluates with no domain.
- Every refusal R1 to R13 has a pre-fit test pinning its record and message, and a test that no
  learner ran (spy learner).
- Assessment contract: every operation declares an `effect_modification` row
  (`tests/unit/test_assessment*` contract tests).
- Registry: the two projection targets pass `tests/unit/test_registry.py` both directions, with an
  oracle in its oracle table and an evidence row in `docs/technical-reference/evidence.md`.
- Docstring examples run in the fast tier with explicit `GLM` learners (no default library).
- The `EXAMPLE_TARGETS` list grows by `ConditionalContrast`, `Modifiers`, `EPMethod`,
  `EffectCurveResult.predict`.

## 5. Studies

### 5.0 Common rules, the nuisance learner, and the design numbers

Each study is registered (`tests/studies/evidence/registry.py:121` `StudyRecord`), declared in a
commit before its run, with a design test that computes every pass probability and control power
from the law before declaration (AGENT-BRIEF "Power-cell sizing", "Calibration cells need R sized
for pass probability"). Every margin and threshold is fixed in this plan; a pilot (disjoint seeds,
excluded from the run) only estimates the variances that the pass probabilities need (finding 29).
Smoke run first, on disjoint seeds; it measures per-fit cost. Truths by quadrature or `10^7`-row
Monte Carlo with a stated MC error. Red-cell reading (declared before each run, per AGENT-BRIEF
"Reading a red calibration row"): a red calibration row is finite-sample only when its 99% SE-ratio
interval contains 1, its coverage is consistent with 0.95 and the diagnosis finds no defect; it
then goes to `reporting` with an owner. Every other red is a defect suspect: diagnose, fix, re-run
under a fresh declaration. Never move a margin, add replications, weaken a law, or drop a cell to
pass. Runner: the 4-vCPU cloud VM, `OMP_NUM_THREADS=1`, four workers.

**The nuisance learner** (X90-plan.md "Flexible learner", plans PR #477). Where a study below says
"the ensemble", it is the shipped `cleverly.SuperLearner` with three candidates:

1. a spline GLM: `SplineTransformer` (cubic) then `LogisticRegression` for a probability, or
   `LinearRegression` for a continuous outcome;
2. a shallow regularized `HistGradientBoosting` (`max_depth=3`, `learning_rate=0.05`,
   `l2_regularization=1.0`, `early_stopping=False`, so folds are deterministic);
3. the lasso (the shipped default library's lasso pipeline, `src/cleverly/learners/library.py:55-100`).

Probability models (`pi`, `Pi`, a binary `mu`) use `meta_learner="nnloglik"` with `clip` set from
the resolved `g_bounds` for `pi` and `Pi`, and from the outcome truncation the logit fluctuation
already applies for `mu`. A continuous `mu` uses `"nnls"` with `clip=(0, 1)` on the scaled
outcome. `outcome_by_arm=True` (`src/cleverly/methods.py:462`) fits `mu` per arm. Gradient
boosting is a candidate inside the ensemble, never the bare learner: AGENT-BRIEF "Coverage
readings" records that a bare HGB propensity is miscalibrated below 10k rows. Spline knots, HGB
`max_iter` and the inner fold count follow X90-plan.md; the timings below use 5 knots,
`max_iter=200` and 5 inner folds, and the smoke run replaces them. No xgboost: it is not a
dependency and P1 adds none. Weights reach each candidate (`super_learner.py:308-316`; pipelines
route `<step>__sample_weight` to the final step, `_fitting.py:85-101`; all three candidates' final
estimators accept `sample_weight` in scikit-learn 1.9.1), and the 4.2 spy test pins it. Clusters
reach the ensemble's inner split through `groups` (`super_learner.py` `fit(..., groups=)`).

**Does it meet C2?** EPL's laws (App B.2, `P1-sources.md` section 6) are additive in `W` within
each arm on the outcome's own scale (CATE) or logit scale (log-CRR baseline), with logit-linear
propensities. The spline GLM is the right additive family, so its error at the studied `n` is
mostly a fixed-knot approximation error; the ensemble's cross-validation oracle inequality gives
roughly the best candidate's error plus `O(log 3 / n)`. Plausible at `n` 1k to 4k, not proven: at
a fixed knot count the spline GLM's bias does not vanish, so C2 holds asymptotically only if a
consistent candidate (HGB is not proven to be one) carries the weight. Each EP study therefore
reports the measured L2 errors of `mu` and `pi` against the truth at every `n`, and their
product's slope. **Fallback, decided before declaration** (finding m4): the pilot runs every EP
law at n = 1k, 2k and 4k, and the design test reads the slope of the product of the measured
`mu` and `pi` L2 errors. If it does not fall faster than `n^{-1/2}`, the declaration fixes the
fallback learner, the spline GLM alone with a knot schedule growing as `ceil(2 n^{1/5})` (a
GAM-type sieve, EPL's one ERM learner), for that law. The run's own report never triggers a
re-run. For the log-CRR, `logit mu1 = logit(mu0
e^theta)` is not exactly additive; HGB covers the departure, and the same report and fallback
apply.

Cost (`_p1_probes/sltime.py`, single thread): one ensemble fit at `d = 3` takes 2.88 s
(classification) and 2.20 s (regression) at n = 2,000, 3.41 s and 2.32 s at n = 4,000; at
`d = 20`, 9.90 s and 8.65 s at n = 2,000, 11.90 s and 9.09 s at n = 4,000. Rev 1's bare HGB took
about 0.08 s. Per candidate at d = 3, n = 2,000 (`sltime2.py`): spline 0.021 s, HGB 0.256 s,
lasso 0.160 s. The ensemble is why the budget grows (5.6).

**Design numbers.** All commands run from `/home/user/cleverly-beta-plans/_p1_probes` with
`/home/user/cleverly-tmle/.venv/bin/python -I` (written `py` below); every run exited 0; the
outputs are the `.log` files beside each script. `probes.py` holds copies of the shipped
`power_cell_pass_probability` and the type-I rule, the calibration rule (99% bootstrap SE-ratio
interval inside `(0.93, 1.07)`, 99% Clopper-Pearson coverage interval inside `(0.92, 0.98)`), and
exact arm-summed population debiasing.

| number | command | output (verbatim) |
| --- | --- | --- |
| calibration pass, R = 2,400, ratio 1 | `py probes.py calib` | `calibration pass prob R=2400 SE ratio=1.0 bias/SD=0.0: 0.953` (300 sims; the review's check1 read 0.975 with 400 sims; the design test computes it exactly) |
| same, ratio 0.98; 0.965 | same | `... SE ratio=0.98 bias/SD=0.0: 0.877`; `... SE ratio=0.965 bias/SD=0.0: 0.507` |
| same, bias/SD 0.07; 0.1 | same | `... SE ratio=1.0 bias/SD=0.07: 0.970`; `... bias/SD=0.1: 0.953` |
| same, bias/SD 0.13 | `py calib3.py` | `calibration pass prob R=2400 SE ratio=1.0 bias/SD=0.13: 0.953` |
| R = 3,600 at ratio 1; 0.98; R = 4,800 at 0.98 | `py calib2.py` | `R=3600 SE ratio=1.0: 1.000`; `R=3600 SE ratio=0.98: 0.973`; `R=4800 SE ratio=0.98: 0.997` |
| R = 4,800 at 0.97; R = 7,200 at 0.97 | `py calib4.py` | `R=4800 SE ratio=0.97: 0.930`; `R=7200 SE ratio=0.97: 0.995` |
| type-I pass, size 0.05, R = 2,400 | `py probes.py calib` | `type-I pass prob (shipped rule, ceiling 0.10, CP 0.995) R=2400 size=0.05: 1.000` |
| heterogeneity power, df 2 | `py probes.py hetero` | `slope=0.1 n=4000: ... lambda=14.25 power(df=2)=0.932 P(pass shipped power rule, R=1000)=1.000`; `slope=0.1 n=2000: ... power(df=2)=0.664 P(pass ...)=0.000` |
| `no_weight` control | `py probes.py noweight` | `pi range: [0.076 0.924]`; `n=4000 1/pi-weighted bias/SE=[ 0.01 -0.07  0.06] unit-weight bias/SE=[ 4.14 -1.63  0.16] ...`; `unit-weight worst \|bias\|/SE=4.14: coverage of that term=0.015` |
| slow ladder, shipped Method 1 (used by rev 2.1) | `py slow_m1.py` | `n=1000: Method-1 EP bias/SD=[0.1383 0.0714 0.1206] P(worst inside +-0.25, R=2400)=0.998`; `n=4000: ... [0.117  0.0604 0.0993] ... 1.000`; `n=16000: ... [0.0966 0.0499 0.0806] ... 1.000`; IPW bias/SD `[ 0.002 -0.652 -0.644]`, `[ 0.029 -0.782 -0.777]`, `[ 0.05  -0.96  -0.956]`, `P(IPW control outside +-0.25, R=500)=1.000` at every rung |
| calibration at the ladder's worst bias | `py calib5.py` | `calibration pass prob R=2400 SE ratio=1.0 bias/SD=0.14: 0.953` |
| clustered control | `py clus.py` | `m=5 s=1.0: iid/cluster SE ratio per coefficient=[0.776 0.78  1.002]; W1 slope: P(iid-SE control's 99% interval lies below 0.93, R=2400)=1.000` |
| EP rescue, Thm 5 gate, d = 20 | `py n1.py cate 60`, `py n1.py crr 60`, `py n1.py d20 30 200` | 5.2, 5.3 |
| learned-rule 4k sizing, low ratios | `py calib6.py` | `R=7200 SE ratio=0.965: 0.975`; `R=7200 SE ratio=0.96: 0.920` |
| T-learner with a spline nuisance (review 2) | `py tctrl.py` | `mean log(ISE_T / ISE_oracle_dr) = 0.397 (ratio 1.49), SD 0.177, 40 reps` |
| IPW ladder (review 2, Method 2 reference) | `py ipw_ladder.py` | as `slow_m1.py`'s IPW column |
| slow ladder, linear Method 2 (rev 2, superseded) | `py probes.py slow2 5` | `EP n=1000 bias/SD=0.0541 coverage=0.9497`, `n=4000 ... 0.0459 ... 0.9498`, `n=16000 ... 0.0382 ... 0.9498`; `EP W1-slope predicted log\|bias\| slope: -0.626`; `T W1-slope ... -0.306`; worst EP coefficient `bias/SE=[0.1305 0.0541 0.1075]` at n = 1,000 |
| bias-rate gate (not adopted) | same | `P(EP passes rate gate, 99% upper end of bias slope < -0.45, R=2400 per rung): 0.030` |
| slow ladder bias bound and T-learner control | `py probes.py ctrl 5` | `c=5.0 n=1000: EP W1 bias/SD=0.0541 P(EP inside +-0.25, R=2400)=1.000 \| T-learner W1 bias/SD=1.737 coverage=0.588 P(control outside +-0.25, R=500)=1.000`; n = 4,000: `2.294 coverage=0.369 ... 1.000`; n = 16,000: `2.975 coverage=0.155 ... 1.000` |
| log-CRR `assess_score` IC | `py probes.py crr_score` | `... Gateaux max error at eps=1e-05: 4.81e-05`, `1e-06: 4.81e-06`, `1e-07: 4.83e-07` |
| ensemble cost | `OMP_NUM_THREADS=1 py -W ignore sltime.py` (log `sltime_omp1.log`); `py sltime2.py` | quoted above |

### 5.1 `conditional-projection` (part (a); gated)

**Amendment rev 2.3 (re-review of PR-a, RB1 to RB3; declared before any run).** The declaration
in `tests/studies/conditional_projection.py` supersedes this section's sizes. The re-review
leaves the table's rows in place and amends three points:

- **The ladder claims bias, not interval calibration.** The `slow_*` rows drop
  `interval_calibration`. Their claim is the standardized bias inside `+-0.25` at each rung,
  with the slope over the rungs reported. Why: the ladder's nuisances are wrong on purpose, and
  with a deliberately wrong estimated treatment model the plug-in variance overstates the
  spread. The re-review's pilot read SE ratios of 1.035 to 1.06 at 1k, with coverage 0.953 to
  0.961. That is conservative variance, not a defect, but the band would read it as one.
  Coverage is still computed and published on the bias rows, ungated. The 0.953 figure in the
  table was computed at ratio 1.
- **The ladder's outcome learner** is one pooled logistic GLM with arm interactions, on
  `[A, W1, W2, W3, A W1, A sin(pi W3)]`, which contains the true logit exactly. The original
  text said "per arm"; the pooled form is the same correct family.
- **The `iid_se` control** publishes the intercept and `W1` rows only. `W3` varies within
  clusters, so its row-level SE ratio is 0.97, and its row could not fail. The ratio is
  computed per term from the pilot (0.785, 0.772, 0.972), not copied from `clus.py`.

The pass probabilities of the calibration rows are read at piloted SE ratios
(`tests/studies/conditional_projection_pilot.csv`, stream `se_ratio_pilot`). The pilot ran
2,400 fits per GLM group and 960 of `weighted_sl_2k`, the last 720 an extension on the same
stream. The family-wise pass rate at the pooled common ratios is 0.962. R and the margins are
unchanged.

Laws (all `W` independent, bounded; binary `Y` unless stated; `V = (W1, W3)`,
`model = Linear(V)`, three coefficients):

- `trial`: `W1, W2, W3 ~ U(-1, 1)`; `A ~ Bern(0.5)` known (`treatment_probabilities=`);
  `logit mu(a, W) = -0.3 + 0.6 W1 - 0.4 W2 + a (0.3 + 0.5 W1 + 0.4 sin(pi W3))`. The CATE is not
  linear in `W3`, so the BLP is a genuine projection. H2 for `pi`.
- `observational`: same `mu`; `logit pi = 0.4 W1 - 0.5 W2 + 0.3 W3`; `pi` in about `[0.3, 0.7]`.
- `slow_both` (replaces rev 1's `dr_outcome_wrong`, finding 2): `observational`, with
  nuisances supplied by a declared slow learner: the correct-family logistic GLM (for `mu`, one
  pooled GLM with arm interactions on `[A, W1, W2, W3, A W1, A sin(pi W3)]`, which contains the
  true logit exactly; amendment rev 2.3), then a logit offset `c n^{-1/3} h(W)` for `pi` and `c n^{-1/3} (h(W) + W1)` for the arm-1
  `mu`, with `h = W1^2 - 1/3 + W1 W3` and `c = 5`. Both nuisances are consistent at rate
  `n^{-1/3}`; `h` breaks the level sets of both true indices (2.4).
- `noweight_law`: `W ~ U(-1, 1)^3`, `logit pi = 2.5 W1` (`pi` in `[0.076, 0.924]`), the `trial`
  `mu`, and a declared wrong `mu` fit: logit error `1.5 (W1^2 - 1/3)` in arm 1 and `-W1` in arm 0,
  correlated with `pi`. `pi` fitted by the correct GLM.
- `crr`: `observational` with `scale="log_ratio"`.
- `multi_arm`: three arms, pair `(2, 0)`, multinomial `pi` correct.
- `weighted`: `observational` with sampling weights `w = 0.5 + 1.5 expit(2 W1)` and `weights=`;
  the truth is the weighted-population projection.
- `clustered` (finding m5): 800 clusters of 5 rows; `W1` and the treatment are cluster level
  (`logit pi = 0.6 W1`, one draw per cluster), `W2`, `W3` row level, the `observational` `mu`
  with a cluster effect `u ~ N(0, 1)` on its logit (the projection is of the marginal law); `id=`
  declared. Rev 2's row-level treatment and `u` SD 0.5 gave an iid-to-cluster SE ratio of 1.00, so
  ignoring the clusters could not fail; here it is 0.78 on the `W1` slope (`clus.py`).
- `missing`: `observational` with `logit Pi(a, W) = 1.5 + 0.6 W1 - 0.5 a` (`Pi` in
  `[0.60, 0.89]`, nit n1), `missingness=` declared, MAR.
- `assess`: `observational`, `s(V) = 0.2 + 0.3 W1` (a declared, non-optimal score of `V`),
  `computed_from=["W1"]`, `score_kind="external"`.
- `hetero_trial`: `W ~ U(-1, 1)^3`, `A ~ Bern(0.5)` known, `mu(a, W) = 0.4 + 0.1 W2 + a (0.2 +
  s W1)` on the risk scale, `s = 0` (null) or `0.10` (power). Model `Linear(W1, W3)`, test df 2
  (the `W1` and `W3` slopes; intercept excluded).

Learners: the `trial`, `observational`, `crr`, `multi_arm`, `clustered`, `missing` and `assess`
cells use the spline-GLM candidate of 5.0 alone, per arm (the right additive family for these
laws), and a logistic GLM for `pi` and `Pi`. That is a cost choice: one fit costs 0.021 s against
about 2.9 s for the ensemble. The `weighted` cell runs the full ensemble for `mu` and `pi`, with
5 outer folds, so the study measures the ensemble's weight path end to end. The `trial` cell's
`mu` learner is consistent and its `pi` known. Folds for `clustered` come from the split plan,
grouped by cluster.

Cells (finding 31: ten calibration cells, nine with the spline GLM and one with the ensemble, plus the ladder):

| cell | law | n | R | family and claim | pass probability |
| --- | --- | --- | --- | --- | --- |
| `trial_2k` | trial | 2,000 | 2,400 | `interval_calibration`, CATE projection | 0.95 to 0.975 at ratio 1 |
| `obs_1k`, `obs_4k` | observational | 1,000; 4,000 | 2,400 each | `interval_calibration` | same |
| `crr_1k`, `crr_4k` | crr | 1,000; 4,000 | 2,400 each | `interval_calibration`, log-CRR projection | same |
| `multi_4k` | multi_arm | 4,000 | 2,400 | `interval_calibration` | same |
| `weighted_sl_2k` | weighted | 2,000 | 2,400 | `interval_calibration`, ensemble learner | same |
| `clustered_4k` | clustered | 4,000 | 2,400 | `interval_calibration`, cluster unit | same |
| `obs_missing_4k` | missing | 4,000 | 2,400 | `interval_calibration`, both scales | same |
| `assess_score_2k` | assess | 2,000 | 2,400 | `interval_calibration` of the risk difference and of the `(1, s)` coefficients | same |
| `slow_1k`, `slow_4k`, `slow_16k` | slow_both | 1,000; 4,000; 16,000 | 2,400 each | per rung: standardized bias inside `+-0.25` (shipped margin) for each coefficient; bias slope reported; coverage published, not gated (amendment rev 2.3) | bias bound 0.998, 1.000, 1.000 (worst coefficient bias/SD 0.138 at 1k, Method 1) |
| `null_2k` | hetero_trial, `s = 0` | 2,000 | 2,400 | shipped `type_i` (CP 99.5% upper end at most 0.10) | 1.000 |
| `power_4k` | hetero_trial, `s = 0.10` | 4,000 | 1,000 | shipped `power` (`MINIMUM_POWER` 0.80, `power_cell_pass_probability`) | power 0.932, pass 1.000 (n = 2,000 would give power 0.664 and pass 0.000) |
| control `t_learner` | slow_both, `beta = 0` | 4,000 | 500, shared fits | must fail the bias bound | bias/SD 2.29, coverage 0.369, P(fail) 1.000 |
| `ep_fixed_obs_4k` (finding m7) | observational, the `obs_4k` replicates | 4,000 | 2,400 (shared fits) | EP fixed `k` (`Linear(V)` basis, default final stage, the shipped covariate-form targeting elsewhere): standardized bias of each coefficient inside `+-0.25` | 1.000 (EP and the projection share the score equations; the cell measures the supported row's own estimator) |
| control `ipw` (finding m1) | slow_both, IPW projection (no outcome fit) | 1,000; 4,000; 16,000 | 500 each, shared fits | must fail the bias bound at every rung | bias/SD 0.65, 0.78, 0.96; P(fail) 1.000 |
| control `iid_se` (finding m5) | clustered, the same fits with the iid SE, intercept and `W1` only (amendment rev 2.3) | 4,000 | 2,400 (shared) | must fail the SE-ratio band: 99% interval below 0.93 | ratio 0.78, P(fail) 1.000 |
| control `no_weight` | noweight_law, unit debiasing weights | 4,000 | 500 | must fail the coverage floor | bias 4.14 SE, coverage 0.015, P(fail) 1.000; the weighted fit's bias is at most 0.07 SE |

The rev 1 `naive_se` control moved to the unit tier (4.2): on these laws the term's variance is too
small for any study cell to see it (the review's check4 ratio 0.999), while the Gâteaux mutation
misses by 0.566.

Budget: nine GLM-learner calibration cells, 9 x 2,400 at about 0.1 to 0.8 s, about 3 CPU-hours;
`weighted_sl_2k`, 2,400 x about 37 s (5 folds x 3 ensemble fits), about 25 CPU-hours; the ladder,
about 2 CPU-hours (16k rung dominates); null, power and controls under 1 CPU-hour. About 30
CPU-hours, 8 hours wall on 4 vCPU. Cloud, one run.

Comparator: none run; the MSM cross-check is a unit test (4.3), and `hte3` has no projection
estimator. The record states the absence (Theory and comparators).

### 5.2 `ep-cate` (part (b); gated)

Laws. The d = 3 laws follow EPL App B.2 with one declared change: the Gaussian noise of variance
4 is truncated at `+-8` and `q_bounds` covers the outcome range, so C1 holds (symmetric
truncation keeps the CATE). The d = 20 laws follow hte3's generator, not App B.2 (P1-sources
addendum A2: the code produced the paper's figures, and the comparator then matches).

- `d3_simple`, `d3_complex` x `moderate`, `limited` overlap (EPL App B.2 d = 3), domains `[-1, 1]`.
  The P1-sources addendum did not check hte3's d = 3 generator (`generate_data_CATE.R`) against
  App B.2. The declaration commit reads it, and if it differs, the study uses the code's law,
  records the difference, and the design test recomputes every number below.
- `d20_simple`, `d20_complex`: hte3 `sim.CATEHighDim` at `eac64673`, recorded with
  `positivity=FALSE`. `W = Z/2`, `Z` a truncated MVN on `[-2, 2]` (unit variances, covariances 0.4),
  so `W` lies in `[-1, 1]` (Q10, now confirmed). `logit pi = (W1 + W5 + W9 + W11 + W19)/1.3`.
  The baseline is App B.2's `mu0(0, w)` plus `(sin 5W1 + sin 5W5 + sin 5W9)/2`. The noise SD is 1,
  truncated at `+-4` here for C1, which moves the law by `P(|e| > 4) = 6e-5`; that is a declared
  difference from the comparator. The CATEs are the paper's. Modifier domains `[-1, 1]`.

Learners: the ensemble of 5.0 for `mu` (per arm) and `pi`, and, on `d3_complex` (both overlaps),
a **declared misspecified outcome learner** beside it (finding N1): per-arm main-terms
`LinearRegression`, with the ensemble's `pi` from the same replicate. Folds: 5 outer, 5 inner.

Estimators per replicate, sharing nuisances:

- EP with the declared schedule `k(n)` = 3, 4, 5 at n = 1,000, 2,000, 4,000 (the gated curve);
- EP with CV size (the default; one descriptive cell);
- the T-learner (`beta = 0`) on each outcome learner;
- the DR-learner (regression of `Dtilde` on the same basis), descriptive;
- **the oracle learner** `theta_n0` of EPL Thms 3 to 5 (P1-sources addendum A1, Sec 5.2, eq (4)):
  the ERM over `F` of the one-step risk with the true nuisances. For the CATE that is least squares
  of `chi_0 = mu_0(1, W) - mu_0(0, W) + (2A - 1)/pi_0(A | W) (Y - mu_0(A, W))` on the same basis:
  an oracle DR-learner. Rev 2's interim label is dropped, and so is the plug-in comparator, which is
  not Thm 5's.

Final stage: the default least squares on the sieve (ERM); a greedy HGB final learner fitted on
the first 100 replicates' nuisances of `d3_complex` moderate, descriptive.

Metric: integrated squared error `ISE = int (theta_hat - theta_0)^2 dP_V` by Monte Carlo on 20,000
fresh `V` draws (MC error recorded).

Claims and controls (margins fixed here, finding 29). Each gate reads the mean log ratio
`log ISE(EP) - log ISE(theta_n0)`, paired within replicate:

- **Thm 5 oracle comparison** (ensemble, schedule `k(n)`, every law). Thm 5 says
  `||theta*_n - theta_n0|| = o_p(E||theta_n0 - theta_0||)` (little-o, addendum A1), so the ratio
  tends to 1 when the nuisances meet C2. Pass when its 99% upper bound at n = 4,000 is below
  `log 1.5`.
- **No growth with n** (finding 9), ensemble: the one-sided 99% upper bound of the change in mean
  log ratio from n = 1,000 to n = 4,000, from an independent-samples interval, is below `log 1.25`.
- **DR rescue** (finding N1), misspecified learner, `d3_complex`, both overlaps: pass when the 99%
  upper bound at n = 4,000 is below `log 3`, and the growth gate holds as above. The margin is wider
  than Thm 5's because an inconsistent outcome fit leaves EP consistent but not oracle efficient: the
  residual `Y - mu_n` inflates the DR variance (the probe reads EP at about twice the oracle's ISE).
- **Control that must fail**: the T-learner on the misspecified learner must fail the rescue gate.
  Its 99% lower bound at n = 4,000 is above `log 3`. With the ensemble, the T-learner cannot fail
  any gate, because the spline candidate is near the right family (review 2's `tctrl.py`: log
  ratio 0.397). So the rescue cells, not the ensemble cells, are what show that debiasing does
  work. A broken debiasing would read like the T-learner and fail the rescue gate.
- **Sizing** (finding N2). The design test computes each gate's pass probability and the control's
  power from the pilot's per-replicate SDs. The declaration sets R per cell to the smallest of
  300, 450 and 600 (d = 3) or 200, 300 and 400 (d = 20) at which every gate and control reaches
  0.90. If the largest does not, the schedule row of 2.6 stays experimental, with the reason "the
  oracle comparison is not powered within the study budget", and the gate still runs as declared.
  No gate is ever downgraded to reporting.
- **Rate** (finding 8, ruling: ungated). The log-ISE slope across 1k, 2k, 4k is reported per law
  beside its prediction from the exact bias of `phi_k` and the oracle variance.
- **Nuisance errors**: the L2 errors of `mu` and `pi` and their product, from the pilot at 1k, 2k
  and 4k, fix the learner in the declaration (finding m4, 5.0). The run reports them again.
- CV-size cell (`d3_complex` moderate, n = 2,000, R = 100): declared `reporting` from the start,
  experimental row.
- DR-learner and greedy final learner: descriptive.

Design numbers (`py n1.py cate 60`, `py n1.py d20 30 200`; per-arm spline GLM as the ensemble's
proxy, a correct logistic `pi`, Method 1 debiasing, 60 or 30 replicates per cell):

| cell | EP mean log ratio (SD) at 1k; 4k | T-learner at 4k | pass probabilities at the planned R |
| --- | --- | --- | --- |
| `d3_complex` moderate, spline | 0.043 (0.115); 0.030 (0.082) | 0.083 | Thm 5 gate 1.000, growth 1.000 (R = 300) |
| `d3_complex` limited, spline | 0.070 (0.214); 0.031 (0.102) | -0.132 | 1.000, 1.000 |
| `d3_complex` moderate, main terms | 0.647 (0.434); 0.730 (0.386) | 3.153 (0.395) | rescue gate 1.000, growth 0.967, control fails 1.000 |
| `d3_complex` limited, main terms | 0.751 (0.506); 0.708 (0.358) | 2.893 (0.341) | rescue 1.000, growth 1.000, control 1.000 |
| `d20` limited (`positivity=FALSE`), spline | 0.384 (0.264); 0.094 (0.103) | -0.229 | Thm 5 gate 1.000, growth 1.000 (R = 200) |

The d = 20 probe used the complex CATE only. On d = 20 the main-terms T-learner beats the oracle
(-0.330 at 4k): the d = 20 CATE's heterogeneity is small, so the d = 20 laws carry no rescue cell.
The pilot replaces these numbers with the ensemble's.

Cells and budget:

| block | cells | n | R | per-replicate cost (est.) | CPU-h |
| --- | --- | --- | --- | --- | --- |
| d = 3, gated | 2 CATEs x 2 overlaps (rescue cells share the `d3_complex` replicates) | 1,000; 2,000; 4,000 | 300 | about 37 s (5 folds x 3 ensemble fits, plus the linear fits) | 37 |
| d = 3, CV size | `d3_complex` moderate | 2,000 | 100 | about 210 s | 6 |
| d = 20, gated | 2 CATEs | 1,000; 4,000 | 200 | about 105 s (1k) to 150 s (4k) | 28 |
| greedy final | `d3_complex` moderate | 1,000; 4,000 | 100 | shares nuisances | under 1 |
| pilots (excluded) | d = 3 laws at 1k, 2k, 4k; d = 20 at 2k | | 50 | | 9 |

About 81 CPU-hours at the planned R, in two runs: the d = 3 block (about 49 CPU-hours, 12 hours
wall) and the d = 20 block (about 32, 8 hours). At the largest R the sizing rule allows, the d = 3
block is about 80 CPU-hours (20 hours wall) and the d = 20 block about 60 (15 hours). Each run
stays under 24 hours on 4 vCPU.

Comparator (finding 24): `hte3` at `eac64673f6fdf75f130275646657f08d1cb198e9`, `Lrnr_cate_EP` with
`targeting_style="dr"`, no lasso screening, `basisN` and additive interaction order declared to
match, on the owner's local machine later; registered `pending_reference="hte3"` with
`pending_reason` naming this row (method-benchmarking "Comparator runs pending"), comparison kind
**"different estimator"**: hte3's CATE debiasing is the linear Method 2 (ridge, lambda 1e-8),
cleverly's the logistic Method 1, so they solve the same score equations with different `mu*` and
agree only to `o_p(n^{-1/2})`. The fixture of the debiasing step at supplied nuisances and a
supplied basis matrix ships pending in `tests/canonical/option_fixtures/registry.py` (architecture
invariant "Comparator fixtures ship pending") and reports the difference without a parity
tolerance. Whether hte3's `Sieve` cosine scales by the sample range is not in the source record;
the fixture script checks it by evaluating hte3's basis on a frame whose range differs from the
domain, and the run feeds both packages the same declared-domain basis matrix either way. The run
uses `sim.CATEHighDim(positivity=FALSE)` for d = 20 and the declared CRR reading.

### 5.3 `ep-crr` (part (b); gated)

Law: EPL App B.2 log-CRR d = 3, `simple` and `complex`, `moderate` and `limited` overlap. The
printed baseline formula's summation scope is ambiguous (P1-sources section 6); the study declares
`logit mu0(0, w) = -1 + 0.3 sum_k w_k + sum_k sin(4 w_k) / 3` and records the choice (Q8), and
clips nothing (a declared check over the domain keeps `mu(1, w) = mu0 exp(theta)` below 1; if it
fails, the declaration scales `theta` down and records it before any run). The declaration commit
also reads hte3's `generate_data_RR.R` (unchecked by the addendum). If it settles the scope or
differs, the code's law is used and the difference recorded.

Learners: the ensemble (classification, per arm) and the ensemble for `pi`. On `complex` with
limited overlap, a declared misspecified outcome learner sits beside it: per-arm intercept only
(`DummyClassifier(strategy="prior")`), which ignores `W` and is confounded. Estimators: EP with
the schedule `k(n)`, EP CV size (reporting), the T-learner on each learner, and the oracle learner
`theta_n0`: the ERM over `F` of the one-step log-CRR risk with the true nuisances (eq (4) with
eq (3)), solved by Newton from the plug-in fit. A positive-definite Hessian at the solution is
checked and recorded, since the DR CRR loss is not convex in general (EPL Sec 3.2). It held in
every probe replicate. A replicate whose Hessian is not positive definite records the oracle as failed for that replicate, counts against the failure bound, and is excluded from the oracle comparison; the count is reported. No DR-learner (EPL Sec 3.2), no IPW E-learner. Metric ISE of the log-CRR.

Gates as in 5.2: the Thm 5 comparison below `log 1.5` and the growth gate below `log 1.25` on the
ensemble cells. The DR rescue gate uses `log 1.5` here, because EP stays at the oracle's level
even with the intercept learner (the probe reads -0.074). The control is the intercept-only
T-learner's 99% lower bound above `log 1.5`. The sizing rule is as in 5.2 (R 300, 450 or 600, or
the row stays experimental), with the same nuisance-error report.

Design numbers (`py n1.py crr 60`): spline proxy, EP mean log ratio -0.010 (moderate) and -0.072
(limited) at 4k; Thm 5 gate and growth gate 1.000 at R = 300 in both. Intercept learner, limited,
4k: EP -0.074 (SD 0.126), T-learner 1.053 (SD 0.448); rescue gate 1.000, control fails 1.000. The
moderate-overlap intercept cell would give a control power of only 0.903, and the other
misspecified learners tried (main terms, `W1` only) do not fail the control at all. With a
noise-carrying oracle and a weak log-CRR signal, the T-learner often beats `theta_n0`. So the
rescue claim is made only at limited overlap.

Cells: 2 x 2 laws x n in {1,000, 4,000} x R = 300 = 2,400 replicates at about 40 s: 27
CPU-hours, plus a 3 CPU-hour pilot. About 30 CPU-hours, 7.5 hours wall. At the largest R, about 57
CPU-hours (14 hours). Cloud. Comparator `Lrnr_crr_EP`, pending, comparison kind "different
estimator", as in 5.2.

### 5.4 `ep-assessment` (part (b); gated)

Measures the assessment diagnostics of a curve, each with a control that can fail. Law
`d3_complex` moderate, n = 2,000, the ensemble, the schedule size `k = 4`.

- **Calibration**: 300 replicates. The mean out-of-fold calibration slope of the EP curve has a
  99% interval inside `[0.85, 1.15]`. Control (finding 10): the stretched curve
  `m + 1.5 (theta_hat - m)`, `m` the curve's mean, assessed on the same folds. It is a
  deterministic resolution check, a mutation of the reading rather than an independent failure
  (nit n2). Its out-of-fold
  slope is exactly `1/1.5` of the EP curve's on every replicate (a least-squares slope scales
  inversely with the predictor), so it must read a 99% upper bound below 0.85. That holds whenever
  the EP curve's upper bound is below 1.275, so the control fails whenever the EP claim passes;
  the design test states the identity and the pilot computes the EP claim's pass probability.
- **Stability**: 100 replicates x 5 split seeds at the strong law (`d3_complex`) and a weak law
  (CATE constant 0.1); the two basis families share each seed's nuisances. Threshold 0.5 for the
  stability ratio, fixed here. Claim: the share of strong-law replicates below 0.5 and the share
  of weak-law replicates above 0.5 each have a 99% Clopper-Pearson lower bound of at least 0.80;
  pass probabilities from the pilot, declaration refuses below 0.90.
- **Risk comparison** (finding 26): at the strong law, the share of replicates whose reported
  EP-minus-constant DR risk difference has the sign of the exact value has a 99% CP lower bound of
  at least 0.80; the design test computes its pass probability from the pilot's per-replicate
  z-scores. At the weak law the true difference is of the order of the estimation SD, so the share
  is reported only.

Budget: calibration 300 x about 210 s (the producing procedure refitted on 5 training folds) =
18 CPU-hours; stability 100 x 5 x 2 x about 35 s = 10 CPU-hours; pilot about 1.5. About 29
CPU-hours, 7.5 hours wall. Cloud.

### 5.5 `learned-rule-ep` (part (c); gated, with reporting cells)

Laws: RM30 `non_exceptional` and `misspecified_limit` (`tests/studies/_learned_rule_law.py`:
`W1 ~ U(-1, 1)`, `W2 ~ Bern(0.5)`, binary `A` and `Y`), 10 outer folds, `cv_evaluation=True`,
`LearnedRule(loss="ep", modifiers=Modifiers(["W1", "W2"], domains={"W1": (-1, 1)}, levels={"W2":
(0, 1)}))`. Truth per replicate by the shipped harness rule L4, refitting each fold's rule through
`fit_fold_rule` (`truth_varies_by_replicate=True`).

Learners: the shipped RM30 learners (main-terms outcome GLM, logistic treatment GLM), as the
learned-rule-learners study used, not the ensemble. Two reasons. The cells then compare directly
with the shipped blip study, whose pilot SE ratios size them. And the ensemble would multiply the
cost: a replicate holds 10 outer folds x (5 inner + 25 inner-inner) nuisance pairs plus the L4
truth refits, several hundred fits, which at about 3 s per ensemble fit would put one replicate
near an hour. The ensemble's use in a rule learner is left to the part (b) studies (Q12, ruled: keep
the RM30 GLMs).

Cells (finding 7, declared as the learned-rule-learners study declared its own):

| cell | law | n | R | family |
| --- | --- | --- | --- | --- |
| `ep_nonexc_4k`, `ep_misspec_4k` | non_exceptional; misspecified_limit | 4,000 | 4,800 each | `interval_calibration` |
| `ep_nonexc_2k`, `ep_misspec_2k` | same | 2,000 | 2,000 each | primary, coverage floor 0.90 and the sanity screen |
| `ep_nonexc_1k`, `ep_misspec_1k` | same | 1,000 | 2,000 each | `small_sample_diagnostic` (no verdict) |
| `ep_optimal_4k` | non_exceptional, known `pi`, `OptimalRuleValue`, modifiers equal to the adjustment set (R12) | 4,000 | 4,800 | `interval_calibration` of the optimal value |
| `ep_exceptional_2k` (reporting) | exceptional (C3 fails) | 2,000 | 2,400 | declared under-coverage reading, as the boundary study |
| control `validation_row_rule` | non_exceptional | 2,000 | 500 | fold-locality violation must resolve below its band |

Sizing of the 4k cells: the blip study's pilot SE ratios were 0.946, 0.955 and 1.001 at n = 1k,
2k and 4k (`tests/canonical/learned_rule_learners/README.md`), and an EP curve is more variable
than a linear blip, so the cells are sized at a ratio of 0.97 to 0.98, not 1. At R = 4,800 the
calibration rule passes with probability 0.997 at 0.98 and 0.930 at 0.97 (at R = 2,400 it would
be 0.877 at 0.98). The rule is executable (finding m3). A pilot of 2,000 replicates of
`ep_nonexc_4k` on its own seeds (ratio SE about 0.016, about 5.6 CPU-hours) runs first, and the
declaration reads its ratio minus one SE:
- at least 0.975: R = 4,800;
- 0.96 to 0.975: R = 7,200 (0.995 at 0.97, 0.975 at 0.965, 0.920 at 0.96; `calib6.py`);
- below 0.96: R = 7,200 still, and the `T49` rows stay experimental with the reason "the
  calibration cells are not powered at the measured SE deficit". The cells run as declared and
  are never downgraded.

Value gain over the plug-in rule and the blip learner: descriptive paired comparison.

Budget (finding 25): per replicate about 7 s at n = 2,000 (the review's scaling of the blip study's
1.25 CPU-s with 25 inner-inner pairs per outer fold and the L4 repeats), about 10 s at 4k and
5 s at 1k. 4k cells 3 x 4,800 x 10 s = 40; 2k 2 x 2,000 x 7 s = 8; 1k 2 x 2,000 x 5 s = 5.6;
exceptional 4.7; control 1; sizing pilot 5.6. About 65 CPU-hours (16 hours wall) at R = 4,800,
about 85 (21 hours) at R = 7,200. These rest on the review's unmeasured 7 s per replicate. If the
smoke run measures more than 1.5 times that, the 4k cells run as a second run of their own,
declared in advance.

### 5.6 Totals

| study | CPU-hours | wall on 4 vCPU | runs |
| --- | --- | --- | --- |
| `conditional-projection` | 30 | 8 h | 1 |
| `ep-cate` | 81 (up to 140 at the largest R) | 20 h | 2 |
| `ep-crr` | 30 (up to 57) | 7.5 h | 1 |
| `ep-assessment` | 29 | 7.5 h | 1 |
| `learned-rule-ep` | 65 (up to 85) | 16 h | 1 or 2 |
| total | about 235 at the planned R (up to about 340) | about 59 h | 6 or 7 |

Rev 2.1 adds the rescue cells (shared replicates, cheap outcome fits), the three-size pilots, and
the learned-rule sizing pilot; the controls of 5.1 share fits. The hapc removal changes no study.
Rev 1 estimated 56 CPU-hours. The increase comes from the ensemble (about 2 to 12 s per fit against
0.08 s), the projection's weighted ensemble cell, the larger learned-rule cells and the corrected
learned-rule cost. Every run fits under 24 hours on 4 vCPU. R comparator runs (`hte3`, two studies
plus the fixture) go to TRACKER's study queue for the local thread and never block. The
coordinator's ruling on Q11 is to run this budget as planned.

## 6. Docs

Each PR updates the pages its part touches, runs `python -m tests.prose` and judges every
finding, refreshes the ledger, records `accepted: <reason>` for each retained finding in
`tests/prose-report.md`, and runs `nox -s docs`. New data-scientist pages get the reader review of
`docs/development/writing-for-readers.md`.

Part (a):

- **New** `docs/user-guide/conditional-effects.md` (data-scientist reader): "Effects that differ
  between people". Leads with the projection workflow for a trial subgroup question and an uplift
  question, defines CATE and relative risk in plain words, says what a declared model means, how
  to read the heterogeneity test, how to assess an external score (and why a score fitted on the
  same rows is refused), why the curve from `method="ep"` (after part (b)) has no interval.
  Linked from `docs/user-guide/index.md`, `docs/user-guide/estimands.md` (new section after
  "Marginal structural models", `:517`), `docs/user-guide/capabilities.md`, `docs/workflow.md`.
- **New** `docs/technical-reference/conditional-effects.md` (statistician): estimands 2.1,
  identification 2.2 (with missing outcomes), the projection curves and remainders 2.3 and 2.4
  with the linear-remainder verdict, refusals, status table; linked from
  `docs/technical-reference/index.md` (a row for part (a)) and `scope-and-refusals.md` (R1 to R13).
- **New** `docs/technical-reference/method-evidence/conditional-projection.md`; its row in
  `docs/technical-reference/method-evidence/validation-grid.md` (`tests/unit/test_method_evidence.py:2384`
  requires one per registered study) and its toctree entry in `method-evidence/index.md`; a row in
  `docs/technical-reference/evidence.md` (instruments: exact law, Gâteaux, mutation, MSM
  cross-check at oracle nuisances, study).
- `docs/user-guide/results-assessment.md`: the curve result, `predict`, persistence (section
  "Persistence and replayability", `:1197`), the curve assessment rows.
- API: `docs/api/estimands.md` (`ConditionalContrast`), `docs/api/learners.md` (`cleverly.bases`,
  `Modifiers`), `docs/api/results-assessment.md` (`EffectCurveResult`, `assess_score`),
  `docs/api/object-index.rst`.
- `docs/references.md`: move the EPL entry (`:2567-2570`) out of "Proposed methods on the roadmap"
  into a new section "Conditional effects", cite `arXiv:2402.01972v2` with the v2 locators of
  section 0, state that it is a preprint and that the claims are not peer reviewed.
- `docs/architecture-invariants.md`: the `effect_modification` result family; curves carry no
  interval; bases and modifier domains are declared, never read off the sample; update `:165-178`.
- `README.md` capability list (`:43`): conditional effects with intervals for a declared model.
- `docs/roadmap.md`: P1 part (a) row removed from the part table; the P1 section keeps (b) and
  (c).

Part (b):

- `docs/user-guide/conditional-effects.md`: the EP curve workflow (predict for targeting,
  out-of-fold calibration before acting on it), the experimental label in plain words.
- `docs/user-guide/methods-learners.md`: one section on `EPMethod`.
- `docs/user-guide/capabilities.md` and `README.md` (`:43`): the EP curve.
- **New** example notebook `docs/examples/conditional-effects.ipynb` (marketing uplift and a trial
  subgroup), executed by `scripts/execute_notebook.py`, with a slow-tier refit cell; registered in
  `docs/examples/index.md`. Shows working workflows only; uses the ensemble with small `n`.
- `docs/technical-reference/conditional-effects.md`: the EP algorithm, Algorithm 4 with nuisance
  refits, final-stage seam, the schedule versus fixed-size claims, status table, theorems' scope.
- **New** evidence pages `ep-cate.md`, `ep-crr.md`, `ep-assessment.md`, each labelled "Python
  property evidence, with comparator runs pending" for `hte3`; their `validation-grid.md` rows and
  `method-evidence/index.md` entries; `evidence.md` rows; a `docs/technical-reference/index.md`
  row.
- `docs/api/methods.md` (`EPMethod`).
- Roadmap: part (b) row removed.

Part (c):

- `docs/technical-reference/point-treatment-tmle.md` "Rule learners" (`:1370-1458`): the `ep`
  loss, C3 read on the EP curve (`:1408`), R12, cost.
- `docs/user-guide/estimands.md` "Learned treatment rules" (`:180`).
- `docs/api/interventions.md`: the new `LearnedRule` fields `modifiers` and `sieve`.
- `docs/technical-reference/scope-and-refusals.md`: the rule-learner row (`:104`) gains `ep`, R10,
  R12.
- `docs/user-guide/capabilities.md`: the EP rule learner.
- `docs/examples/treatment-rules.ipynb`: one cell fitting `loss="ep"` (re-executed).
- **New** evidence page `learned-rule-ep.md` with its `validation-grid.md` row and index entry;
  `evidence.md` row; `docs/technical-reference/index.md` row.
- Roadmap: P1 leaves `docs/roadmap.md` (grid row `:165`, priority tier 1 `:184`, section
  `:1938-1964`); cross-references from X90 and the priority table updated.

## 7. Order of work and dependencies

1. PR-a: `cleverly.bases` with `Modifiers` first (no dependency), then the estimand and
   identification, the projection targets (with weights, clusters, missing outcomes), the curve
   result, assessment and `assess_score`, the study declaration, the run, docs.
2. PR-b on PR-a: `EPMethod`, debiasing reuse, CV size with inner refits, studies, docs.
3. PR-c on PR-b: the rule-learner seam and its study.

**What X90 can reuse.** X90 needs a declared dictionary (main terms, splines, pairwise
interactions) and lasso working-model selection with a refit (`X90-sources.md`, section 8).

- `cleverly.bases` lands in **PR-a**, a leaf module, declared and stateless, with `Modifiers`
  inside it and R6 kept out of it, so X90 can start as soon as PR-a merges and does not wait for
  the EP learner. X90 builds its data-driven steps (observed levels, the QR drop) on top of it,
  in its own code. `Tensor` of a basis with the treatment indicator works through
  `Linear(["A"])`, which needs no `Modifiers`. X90 adds its own least-squares lasso (the shipped
  `L1Logistic`, `src/cleverly/learners/_l1_logistic.py:826`, is the binomial path only); P1 adds no
  lasso.
- The **ensemble** of 5.0 is X90's pick, used unchanged; P1 adds no learner code for it.

Other rows: none blocks P1. X11 shares `LearnedRule` with part (c); serialize any concurrent edit
of `src/cleverly/interventions/learned.py`.

## 8. Open questions

Resolved by the review (rev 2 adopts each answer):

- **Q1. Projection estimator in part (a).** Agreed: ship it in (a).
- **Q2. Ship the BLP with intervals.** Agreed for both scales and the heterogeneity test;
  `assess_score` ships with the corrected IC, its Gâteaux tests, cell `assess_score_2k`, R13 and
  R6 on its inputs.
- **Q3. Default sieve size.** Agreed: CV by default, experimental; a fixed size claims the
  projection only, and a declared schedule claims Thms 4 and 5 (finding 14).
- **Q4. Default final stage.** Agreed: least squares on the sieve basis.
- **Q5. Missing outcomes.** Implemented (finding 13): the projection on both scales with cell
  `obs_missing_4k`; the EP curve with the `Delta/(pi Pi)` weight, experimental.
- **Q6. Calibration intervals for the package's own curve.** Agreed: point readings only.
- **Q7. Weights and clusters.** The projection gets `weighted_sl_2k` and `clustered_4k` and reads
  supported once they pass; the EP curve stays experimental, with its outer and inner folds
  grouped by cluster.
- **Q8. CRR baseline reading.** Agreed: the declared reading of 5.3, used by the `hte3` run too.

Answered since rev 2:

- **Q9. EPL Thm 5's `theta_n0`.** Answered from the paper (P1-sources addendum A1, plans PR
  #478): the oracle DR-learner, the ERM over `F` of the one-step risk with the true nuisances
  (eq (4), Sec 5.2), and Thm 5 is little-o. 5.2 and 5.3 use it as the comparator on both scales.
  The interim labels and the plug-in comparator are gone.
- **Q10. The d = 20 covariate law.** Answered from hte3's code (addendum A2): `W = Z/2` with `Z`
  a TMVN on `[-2, 2]`, as rev 2 read it. The study uses the code's law with
  `positivity=FALSE`, and the hte3 run uses the same.
- **Q11. Study budget.** Ruling: run as planned, after N1 (5.6).
- **Q12. Learners of `learned-rule-ep`.** Ruling: keep the shipped RM30 GLMs (5.5). The
  `misspecified_limit` law already exercises the EP rule with a misspecified outcome GLM and a
  correct treatment GLM.

No question is open for the owner in rev 2.1. The declaration commits still read hte3's d = 3 and
CRR generators (5.2, 5.3).


## Rev 2.2 note (review 3 minors)

- Review 3 verdict: implement. Minor 2 is fixed in the ep-crr oracle paragraph (a non-positive-definite Hessian marks that replicate's oracle as failed and is reported).
- Minor 3: if hte3's d=3 or CRR generator differs from this plan's reading when the declaration commit reads it, the declared margins and thresholds stay fixed; only R is recomputed by the N2 rule, and the law follows hte3's code.
- Minor 1 is accepted as stated: on the CRR ensemble cells the oracle comparison says little about debiasing; the rescue cell carries that claim.


## Amendment rev 2.4 (PR-b declarations; declared before any run)

Coordinator rulings on PR-b's first report. The declarations in `tests/studies/ep_cate.py`,
`ep_crr.py` and `ep_assessment.py` (branch `p1-prb`) supersede 5.2 to 5.4 where they differ.

**5.2 `ep-cate`: the rescue gate moves to App B.2's noise.** This departs from rev 2.2 minor 3,
which made hte3's code the law and kept the margins.

- *Why.* The first pilot (stream `ise_ratio_pilot`, 20 replicates per cell) used hte3's noise
  SD 1. It read the misspecified-learner EP at a mean log ISE ratio of 1.456 (SD 0.37,
  moderate overlap) and 1.448 (SD 0.43, limited) at 4k, against the margin `log 3 = 1.099`, so
  the gate passes with probability about 0 at any R.
- *Mechanism.* The 5.2 margin came from a probe of App B.2's law (noise variance 4). With a
  wrong outcome regression, the residual `Y - mu_n` enters EP's variance but not the oracle's.
  With little outcome noise the residual dominates, and EP's ISE is about four times the
  oracle's rather than twice. The rescue claim therefore depends on the noise level, and the
  paper makes it at App B.2's noise.
- *Change.* The margin stays at `log 3`. Two rescue laws, `d3_complex_{moderate,limited}_noise2`,
  are the code laws with noise SD 2 truncated at `+-8` (tail mass 6.3e-5). They fit only the
  misspecified learner (with the ensemble `pi`), at 1k and 4k, and carry the rescue gate, its
  growth gate and the T-learner control.
- *Code-law rows.* The code-law `d3_complex` laws keep the misspecified fit at 4k as an ungated
  diagnostic row. The technical reference says the rescue claim is conditional on the noise
  level.
- *Rescue pilot* (stream `rescue_noise_pilot`, 40 replicates per cell, about 0.7 CPU-h):

  | overlap | EP at 1k | EP at 4k | T-learner at 4k |
  | --- | --- | --- | --- |
  | moderate | 0.756 (0.468) | 0.709 (0.374) | 3.174 (0.371) |
  | limited | 0.759 (0.440) | 0.639 (0.371) | 2.833 (0.334) |

  At R = 300 the rescue, rescue-growth and control pass probabilities are 1.000, >0.9999 and
  1.000.
- *Cost.* The code-law `d3_complex` laws drop from R = 600 to the sized 300 (Thm 5 and growth:
  1.000). The d = 3 2k groups feed only the ungated rate report (finding 8), so they run 100
  replicates. Declared run about 89 CPU-hours (22 h on 4 vCPU). Every law is powered at the
  smallest candidate R: 300 (d = 3 and rescue) and 200 (d = 20).

**5.2 and 5.3: four implementation choices** (accepted by the coordinator).

- The 4.3 equality of EP with the weighted-form projection TMLE is not testable, because the
  engine refuses `target_weights` with more than one column per row. It is replaced by three
  checks: the projection estimating equation (both parts < 1e-10), exact equality at the
  oracle, and TMLE closeness on a learned law.
- The harness's primary rows need an interval, which an EP curve lacks. The primary phase of
  each EP study is therefore the projection TMLE of `obs_4k` (PR-a's design) on that study's
  own seed.
- The hte3 comparator is a declared `Comparator` record beside the `StudyRecord`, not
  `pending_reference`, which pairs the primary rows. Its R runners are untested.
- Every bound is one-sided 99% Student, except ep-assessment's calibration interval, which is
  two-sided 99%.

**5.3 `ep-crr`.**

- *Law.* hte3's `generate_data_RR.R` settles the baseline:
  `logit mu0 = -1 + 0.3 (sum w + sum sin 4w)`. Under rev 2.2 minor 3 the code is the law. The
  largest `mu(1, w)` is 0.79, so nothing is clipped.
- *Sizes.* n is {1k, 4k}. The CV-size reporting cell is `d3_complex_moderate` at 1k with
  R = 100 (5.3 named no n).
- *Hessian check.* A replicate whose oracle Hessian is not positive definite is excluded from
  its group's comparisons. A gated row is red when its group excluded more than
  `floor(0.01 R)` replicates.
- *Pilot* (stream `crr_ise_ratio_pilot`, 24 replicates per cell, about 3 CPU-h).
  - EP mean log ratio at 4k: -0.024, -0.034, -0.051 and -0.081.
  - Intercept-learner EP at 4k: -0.085 (SD 0.100). Its T-learner reads 1.023 (SD 0.537); the
    5.3 probe read 1.053 (0.448).
  - Every gate passes with probability > 0.999 at R = 300.
  - The nuisance-product slopes run from -0.89 to -0.95.
  - No non-positive-definite Hessian in 240 checks. P(a group stays within the bound) is
    0.996 at the Jeffreys rate and 0.78 at the 95% upper rate; the pilot cannot resolve a
    rate near 1%.
- *Cost.* About 34 CPU-hours.

**5.4 `ep-assessment`.**

- *Laws.* The strong law is `ep-cate`'s code-law `d3_complex_moderate` (noise SD 1). The weak
  law is the same law with CATE 0.1.
- *Sharing.* The strong stability replicates are the first 100 calibration replicates and
  share their EP fit. Calibration and the risk comparison read the same out-of-fold refits.
- *No alternative basis.* The default sieve is additive over modifiers, so `stability()`
  reports no alternative basis family. The "two basis families" clause is moot.
- *Pilot* (stream `assessment_pilot`, 10 replicates per law, about 2.1 CPU-h):
  - calibration slope 0.987 (SD 0.005), with the stretched control at 0.658;
  - sign share 10/10;
  - pass probabilities 1.0 for calibration, the control, the strong stability share and the
    sign share.
- **Stability is reported only** (ruling: option (a)). The weak-law share claim and the
  strong-law share claim are withdrawn. No stability cell is gated. The run reports
  `relative_sd` and whether it exceeds 0.5 at both laws.
  - *Reason.* At the weak law the pilot reads `relative_sd` at 0.088 (SD 0.027), against the
    0.5 threshold. At the strong law it reads 0.009. The refits under other split seeds reuse
    the same draw, and a curve of noise at a constant effect varies with the draw, not with the
    split. A claim on the weak law therefore fails at any R, and no control could make the
    warning fail.
  - *The reading stays as it is.* The 0.5 warning stays and is now described as a
    split-sensitivity warning. The docstrings of `stability()` and `CurveStability`, the user
    guide and the technical reference say it measures sensitivity to the cross-fitting split on
    the same data, not sampling noise. They also say a low value does not mean the curve is well
    determined, and point to `heterogeneity_test()` and the projection's intervals.
- *Cost.* About 33 CPU-hours at the plan's R: calibration 300 x 214 s, stability 100 x 178 s
  extra, weak law 100 x 368 s, primary 0.2 CPU-h.

## Amendment rev 2.5 (PR-b design review B1, B2, S1 to S6; declared before any run)

**Sizing reads assurance (B2).** The N2 rule (target 0.9) reads each gate's pass probability
averaged over the pilot's uncertainty: 20,000 draws of the mean (normal) and the SD (scaled
chi-squared) per gate. The margins do not move.

**Reading (a), declared before data.** A growth row that is red while its 1k mean log ratio is
below 0 and the same estimator's 4k gate is green reads as EP approaching the oracle from below.
It is reported, not a defect suspect, and the 4k verdict stands. Each growth gate's design
numbers give `pass`, `reading_a` and `suspect`. The family numbers are `pass` (every gate green)
and `no_suspect` (every gate green or under reading (a)).

**5.2 `ep-cate`.** R stays 300 (d = 3 and rescue laws) and 200 (d = 20). Family pass 0.926,
no suspect 0.967. The weakest gates are noise-2 moderate rescue growth (suspect 0.032) and
`d3_simple_moderate` growth (reading (a) 0.037). Cost 89.0 CPU-h.

**5.3 `ep-crr`.**

- *Growth pilot* (stream `crr_growth_pilot`, `d3_simple_limited`, 100 replicates per end, about
  2.2 CPU-h): EP -0.139 (SD 0.285) at 1k and -0.080 (0.151) at 4k. Pooled with the first pilot,
  its growth assurance at R = 300 is 0.999 (it was 0.833 before this pilot).
- *The intercept rescue is restated (B1).* It shows that the debiasing corrects an
  intercept-only `mu` at this law. It does not witness the `1 / pi` weight: a debiasing without
  it is a consistent per-arm sieve regression here (a 6-replicate probe read -0.16).
- *Offset rescue cell (B1), gated.* Learner `OffsetOutcome`: the true regression with the
  treated arm's logit off by `2 {(sum W)^2 - 1}`; its cross terms (about 83% of the variance)
  lie outside the additive sieve. Its T-learner is the control. Pilot `b1_offset_pilot_scale2`,
  31 replicates per end:
  - at 4k: EP 0.246 (SD 0.344), T 1.346 (0.351), unit-weight mutation 1.717 (0.341);
  - at 1k: EP 0.162 (0.463), T 0.232 (0.520), mutation 0.833 (0.592).

  At R = 300 the rescue gate's assurance is 0.954, the control's 1.0, and the mutation fails
  the rescue gate with probability above 0.999.
- *A first pilot at scale 1 was underpowered.* Its control read T 0.476 (SD 0.447) at 4k
  against the margin 0.405, so the scale moved to 2 on a new stream. Total B1 pilot cost is
  about 1 CPU-h.
- *The offset growth row is reported, not gated.* The EP ratio rises from 0.16 to 0.25. With
  `mu` wrong outside the sieve, the remainder is first order in the error of `pi`, so no
  theorem bounds the growth. Gated, its assurance would be 0.78 even at R = 600.
- *Hessian (S1).* The oracle-only pilot made 24,000 checks (3,000 per law and n) and found 0
  that were not positive definite. At that rate the 1% exclusion bound leaves every group green
  with family probability above 0.9999, and also at the 95% upper rate (8e-5).
- *Totals.* R = 300 for every law. Family pass 0.930, no suspect 0.953. Cost 36.9 CPU-h.

**5.4 `ep-assessment`.** Continuous cells read their mean through `mean_interval` (S4). The
limits of the sign claim are stated (S5). Family pass is about 1.

**S2 and S3.** A red that comes only from a failed replicate is read from the recorded
exception. The shared bias, coverage and rejection columns are blank on ratio rows.

**Runner brief.** One run per study. Run `ep-cate` on at least 16 vCPU (about 5.6 h of wall
time). With fewer, resume from checkpoints with a new empty `--output` and no `--fresh`.

## Amendment rev 2.6 (learned-rule-ep resized after its pilots; declared before any declared draw)

**Reason.** The 5.5 sizing pilot (2,000 draws of `ep_nonexc_4k`) read an SE ratio of 0.970 and
an oracle-SE ratio of 0.969: the reported SE is right for the realized rules, and rule learning
adds about 6.5% to the error variance at n = 4,000. Ratio less one SE is 0.953, below 0.96, so
under rev 2.5 the run could not add the `T49` rows; the assurance of the three 4k cells was 0.74,
0.81 and 0.85. The maintainer chose to pilot a larger n and redeclare. This changes the cells'
size and count only; no margin, band, law, learner, control or red-cell reading moves.

**Size pilot** (`tests/studies/learned_rule_ep_size_pilot.py`, record seed 20261131, streams
`se_ratio_size_pilot_1` and `se_ratio_size_pilot_1_folds`, disjoint from every declared seed and
the first pilot; about 10 CPU-h). Each draw also fits the limit-rule fit (rule fixed at the EP
limit rule, same sample and folds), whose error correlates with the learned fit's at 0.95 to
0.97.

| cell | n | draws | SE ratio | oracle-SE ratio | coverage | variance ratio to limit fit | paired SE ratio |
| --- | --- | --- | --- | --- | --- | --- | --- |
| non_exceptional | 8,000 | 600 | 1.018 | 1.018 | 0.950 | 0.974 (0.023) | 1.014 (0.012) |
| non_exceptional | 16,000 | 1,400 | 0.997 | 0.996 | 0.953 | 0.993 (0.015) | 1.004 (0.008) |
| misspecified_limit | 16,000 | 1,400 | 1.011 | 1.010 | 0.942 | 1.008 (0.014) | 0.997 (0.007) |
| optimal_known_g | 16,000 | 1,400 | 1.009 | 1.008 | 0.955 | 1.034 (0.015) | 0.983 (0.007) |

Excess error variance at `non_exceptional`: 0.13 (0.09) at 2k, 0.065 (0.033) at 4k, -0.026
(0.023) at 8k, -0.007 (0.015) at 16k. The 4k-to-16k drop is 0.072 (0.037). Four sizes do not pin
a power-law rate.

**Redeclaration.** `ep_nonexc`, `ep_misspec` and `ep_optimal` calibration cells move from
n = 4,000 to n = 16,000. The 5.5 rule, read on the 16k `non_exceptional` cell (0.997 - 0.020 =
0.977), gives R = 4,800 and admits the `T49` rows. At 4,800 the `misspecified_limit` cell's
assurance is 0.85 (B2 target 0.9), so R = 7,200, the rule's other count. At 7,200 every gated
cell reaches the target on the unpaired reading (0.965, 0.917, 0.953) and on the paired reading
(1.000, 0.972, 0.996), which takes the limit-rule fit's SE ratio as 1. Every other cell is
unchanged: the primary phase at 2k (2,000 per law), the 1k diagnostic, the 2k exceptional
report, and the 500-draw 2k control. The record seed is 20261481 (the rev 2.5 search rule at
R = 7,200, also clear of the size pilot).

**Cost.** Calibration about 89 CPU-h, the rest about 23, about 112 CPU-h in all: about 29 h of
wall time on 4 vCPU, or 7 h on 16. One run, which resumes from its checkpoints. This replaces
the 5.5 budget line (65 to 85 CPU-h) and the 5.6 row for `learned-rule-ep`.

## Amendment rev 2.7 (PR-c reviews; declared before any declared draw)

**Reason.** The PR-c implementation review (M2) and design review (S1 to S5) found the limit
misnamed, the family-wise assurance unstated, a likely red without a reading, and the `T49`
scope silent on the size move. No declared draw has happened. No margin, band, law, learner,
control, count or seed moves.

**Limit (impl M2).** The EP limit is the P0 projection of the effect onto the span of the
default sieve's largest member (six cosines of `W1` plus the indicator of `W2`, 8 columns), not
the additive projection. At a fixed size the doubly robust convergence to that member's span
holds (EP paper). With the size chosen by CV over the finite family, convergence of the chosen
size to the largest member is the package's own argument; the EP paper proves no limit for a
selected size. A declared final learner carries no limit claim. Recomputed:

| quantity | `non_exceptional` | `misspecified_limit` |
| --- | --- | --- |
| thresholds (W2 = 0, W2 = 1) | -0.077024, -0.116253 | 0.284089, 0.260469 |
| limit-rule SD of the EIF (efficiency bound) | 0.664747 | 0.663107 |
| gap to the additive projection (sup) | 0.008 | 0.016 |

Against `d0` at `non_exceptional` the limit rule differs on 0.975% of the population, regret
2.4259e-5, about 0.005 SE at n = 16,000. The size pilot's paired fit ran with the additive rule;
its paired truths are that rule's value, so its readings stand.

**Family assurance (design S1).** At R = 7,200 (`test_learned_rule_ep_design.py` computes each):

| reading | `non_exceptional` | `misspecified_limit` | `optimal_known_g` | family |
| --- | --- | --- | --- | --- |
| unpaired | 0.965 | 0.917 | 0.953 | 0.84 |
| pooled: paired x pooled limit-fit ratio 1.011 (SD 0.012) | 0.973 | 0.965 | 0.994 | 0.94 |
| paired, limit-fit ratio = 1 | 1.000 | 0.972 | 0.996 | 0.97 |

The per-cell 0.9 target (rev 2.5 B2) holds on every reading. The paired reading assumes the
limit-rule fit's SE ratio is 1, which theory does not give at `misspecified_limit`. The unpaired
family reaches 0.90 only at about R = 9,600 (0.94 at 14,400). The 5.5 rule allows only 4,800 or
7,200, so R stays at 7,200. The predicted false-red rate (16% unpaired, 6% pooled) is absorbed by
the readings below.

**Limit-rule paired fit and its reading (design S2).** Every calibration replicate also fits the
limit-rule fit (same estimator, sample and folds, rule fixed at the EP limit rule; about
1.5 CPU-h) and publishes `limit_estimate`, `limit_std_error` and `limit_truth` as descriptive
columns. New reading: a `<law>__declared` or `optimal_known_g__declared` cell red above the band
whose limit-rule fit's SE ratio is above 1 by about the same amount reads as the fixed-rule
CV-TMLE's conservative variance; published red under `reporting` with owner P1, no `T49` row
for that law, not a rule-learner defect. Reading 1 (below the band with the oracle-SE ratio
below one alike) now covers `optimal_known_g__declared` too. "Error variance within about 1.5%
of the limit fit" holds for the learned-value cells only; the optimal cell reads 3.4% (SD 1.5%).

**Exceptional reading (S3).** `summarize_properties` publishes the declared reading of the
exceptional cell in a `reading` column (the smoke label off budget, rule L9).

**Rule quality (S4).** Only `optimal_known_g__declared` sees the learned rule's quality; the EP
curve's `1/g` term is seen only by unit witness W-c1. Stated in the study docstring and the
technical reference.

**`T49` scope (S5).** Every `T49` and `T49.optimal` row's limits carry
`learned_rule_ep_properties.T49_LIMITS`: calibrated at n = 16,000 at these laws, and the
n = 4,000 pilot's SE ratio 0.970, coverage 0.9365, about 6.5% excess error variance, whatever
the run shows.

**Roadmap (impl m8).** Plan 1.6 says P1 leaves the roadmap at PR-c. It stays instead: the
refusals still route to it and the `learned-rule-ep` run has not happened. P1 leaves when the
studies run; the coordinator reserves a successor ID for the remaining compositions then.

**Cost.** About 114 CPU-h (calibration 90, the rest 23), replacing rev 2.6's 112.
