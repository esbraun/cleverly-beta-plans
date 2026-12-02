# X130 Learner-assessment tools: Part B plan

Rev B4, 2026-12-02. Records the implementation's M3 confirmation and its deviations from rev B3;
no rule, threshold, count, law, pipeline or seed changes. Rev B3's text below stands except where
rev B4 notes it.

Rev B4 (implementation reviews B1 and B2, `impl-review-B1.md`, `impl-review-B2.md`):

- **M3 confirmation.** Rev B3's ladder pilots ran Q-ok and Q-ok-C with a plain logistic hazard;
  the declared pipelines use the pairwise-`W` hazard (`hazard_learner`). The confirmation ran the
  declared pipelines at the 0.7 rung (120 refits, stream `m3_confirmation`, 160 data sets,
  2.9 CPU-h, `b-pilot/m3-confirm/`). Upward rejections: Q-ins 11/20 against Q-ok 0/40 (G5),
  Q-ins-C 11/20 against Q-ok-C 1/40 (G6), Q-ins-M 16/20 against Q-ok-M 1/20 (G9). Jeffreys
  predictive pass probabilities from the confirmation alone: G5 0.99997, G6 0.9998, G9 0.99997;
  pooled with the pilots, above 0.9999999. The gates stand unchanged.
  `_learner_assessment_dose_rules.CONFIRMATION` holds the counts and the design test gates each
  rule on them.
- **Budget (5.4).** Measured at about 33 CPU-h (ladder 22.7, drift 4.6, direct simulation 4.8,
  the rest 0.7) from the property smoke on a 4-core cloud container, not 64; the design test
  recomputes it. The regeneration driver has no shard option, so the run is one runner.
- **Deviations from rev B3.** (a) The clustered and classifier-route share fits thin whole units
  (clusters on a clustered fit) by the same keys as the density's parts. (b) A two-level
  categorical factor reports one cell model, not two complementary ones. (c) `checks="all"`
  adds only the dose checks that apply. (d) The coverage test reads conservatively on a learned
  binned density (the bin edges are sample quantiles), measured and documented. (e) The study
  joins the evidence registry with its run's artifacts, as Part A did, since a registered study's
  provenance check reads its committed manifest. (f) Zhao et al. (2021) was read first-hand
  (`sources.md` [L11]), and the references say so. (g) The study's implementation key is
  `cleverly-learner-assessment-dose`; the primary phase carries the record's failure bound 0.01
  and the property phase `FAILURE_BOUND = 0`.

Rev B3, 2026-12-02. Plan only; no library code is changed by this revision.

Rev B3 remediates plan review B2 (`plan-review-B2.md`: 0 blocking, 2 major, 3 minor, 2 nits; its
remediation table names where each finding went):

- **M1:** rev B2's largest-row-share warning is replaced by a declared Hill tail-index reading
  (`q = ceil(sqrt(k))`, warning below 2.5). Its rates were measured on the true ratios: it fires
  in 0.88 of `Scale(1.5)` fits at `n = 1000` (0.76 at 250), and in 0 of 4,000 D1 fits (0.0003 at
  250). T7(h) asserts those rates, and the docs print `Scale(1.5)`'s balance level of about 0.09
  (2.3, T7).
- **M2:** a pre-study (3.1 CPU-h) ran the declared Super Learner Q-ok and Q-ok-C at the ladder's
  top rung. The rule for a high Q-ok rate was declared before any result was read. Results:
  Q-ok 2 of 50 `rho > 1` rejections (40 new data sets plus review B2's 10), Q-ok-C 1 of 40,
  Q-ins-C 38 of 80 (40 more seeds added by plan review B3). G5 and G6 stay gated, with predictive
  pass probabilities 1.000 and 1.000 (pessimistic corners 0.9999 and 0.995). The family product
  is about 0.979 (5.3, 5.5).
- **m1:** the declared-dose-mechanism rows and tests are removed; that case is X63's (1.1 to 1.4,
  2.1, T1, T6).
- **m2:** the treatment-component columns of `H` are read at `d_c` on the right side, with a T7(i)
  witness.
- **m3:** an empty or one-class kept set is padded by the smallest key and recorded (2.1, T4).
- **Nits:** C6 is 0.993; T6(b)'s p-value is uniform on the grid; G4 cites both probes.

Rev B2 remediated plan review B1 (`plan-review-B1.md`: 2 blocking, 4 major, 9 minor, 5 nits;
its remediation table names where each finding went) and added the pilots that review asked for
(section 5.5). Changes from B1, in short:

- **B1:** the coverage test regresses on the full adjustment set plus the treatment components a
  factor conditions on, and the balance functions use the full adjustment set plus every other
  treatment component, so a density or ratio fitted on a reduction of `W` is visible (2.2.2,
  2.3).
- **B2:** the default balance functions are bounded, the family critical value is Bonferroni on
  `t` with `k - 1` degrees of freedom (`k` rows or clusters), and its level was measured on the
  true ratio at the study's `n`, at `n = 250` and on the clustered law before any declaration
  (5.5). A multiplier bootstrap was measured too and rejected on that evidence. The
  finite-second-moment condition is stated (2.3).
- **M1:** F3 is withdrawn: a result's estimator already carries its resolved route
  (`estimators/tmle.py:3575-3588`). T2 tests the invariant instead; the swap case is decided; a
  dose-MSM fit has no route.
- **M2:** each policy component's balance moments read only its `component_rows`.
- **M3:** a dose ladder pilot ran (5.5, 58 CPU-minutes). In-sample random-forest pipelines read
  `rho` about 1.12 to 1.18 against about 0.95 to 1.0 for the correct ones, on D1, D1-C and D1-M,
  so the ladder rules are recast as separation rules (rate in the `rho > 1` direction above
  Q-ok's), with their power printed rather than floored at 0.80.
- **M4:** every gate and gated-to-fail control is listed with a measured or computed
  probability, and the family product is recomputed (5.3).
- Minors and nits: the tie-broken p-value, the mixed-density PIT and the vector-atom refusal, the
  Bernoulli unit thinning, the estimator's own refit refusal, the vector's categorical
  components, the bounded ratio on the vector route, more nonzero
  witnesses, R-B6's reason, Bonferroni for local points, the scalar `subset` on designs,
  class-level markers in T3, drift movement of a ratio on the log scale, and `coverage_basis`.

Code is cited at cleverly-tmle main `f87df5c7` (the tree read was `d502d02d`, which differs only
in `docs/user-guide/methods-learners.md`). Part A's plan is `plan.md` rev 32; where this file and
`plan.md` sections 1, 2.5.2, 3 to 8 disagree about Part B, this file governs.

**Framing (Eric, 2026-11-30).** The three principles of `plan.md` hold: users bring their own
nuisance estimators, own their validation, and the library provides the tools. Every Part B check
reads the user's fitted pipeline, says what it found and what it cannot show, and never prints
that a learner or density is adequate. TMLE estimators only (`guide/decisions.md`, 2026-11-30).
No estimator is added, and no learner is recalibrated.

**What Part B is.** Four things, one cleverly-tmle PR:

1. Lift Part A's continuous-dose refusal, so `result.diagnostics.learners()` and the subsample
   ladder run on point `TMLE` fits of a continuous dose, alone or as a component of a vector
   treatment. This needs two refit fixes (section 2.1): the share of a density or ratio fit is
   drawn over units, not expanded records, and the share wrapper forwards the learner
   declarations the dose code reads.
2. Cover fits with observation processes (missing outcome, missing treatment, intermediate) and
   clustered fits, which Part A's code already reaches without validation: state what each check
   does there, fix the two defects found (section 2.4), refuse what is not derived, and validate
   in the study.
3. Add the density checks: the global and local coverage tests of Zhao et al. (L11, Alg. 3 and
   Alg. 1), replacing the global PIT uniformity test of `plan.md` sec. 2.5.2, and the balance
   identity of a density ratio.
4. Add the docs sentence from `progress.md`: the library ships no recalibrator; a user who wants
   to know whether calibrating their weights would move the estimate wraps a calibrated learner
   and runs the swaps.

**What Part B is not.** The learned plasmode and every learned-law piece of `plan.md` sec. 1's
Part B paragraph (the conditional-density generator, the frozen observation models of a learned
law, the learned random intercept) are withdrawn to Part A3 (`plan.md` rev 27). Part B adds no
generator, no `LearnedLaw` and no `learned_plasmode` test, and it does not wait for A3.

## 0. Sources

### Cited

| ref | source | locator | recorded read in | what Part B takes |
| --- | --- | --- | --- | --- |
| [7] | Politis and Romano 1994, *Ann. Statist.* 22(4) | Thm. 2.1, Remark 2.1, Cor. 2.1, sec. 2.4 | `sources-local.md` sec. 1 | the ladder's two regimes, unchanged from Part A; the unit of a clustered subsample is the cluster |
| [10] | Gneiting, Balabdaoui, Raftery 2007, *JRSSB* 69(2) | Def. 1(a), sec. 3.1, Thm. 2; Section 1 (Hamill's forecaster) | `sources-local.md` sec. 4 | a uniform PIT is necessary, not sufficient, for a correct forecast; the forecast must be issued before the observation, so only out-of-fold densities are tested; the PIT histogram is kept as a picture |
| L11 | Zhao, Dalmasso, Izbicki, Lee, UAI 2021, arXiv 2102.10473v6 | sec. 2 (Defs. 1 to 3); Thm. 1; Thm. 2, Cor. 1, eq. 5; sec. 3.1; Alg. 1; Alg. 3 (Supp. B) | `sources.md`, entry [L11] (rev B2; read first-hand by plan review B1) | Thm. 1: a model equal to the true conditional law given a reduction `g(x)` has a uniform PIT, so a global PIT test passes it at every `n`, and so does a regression on `g(x)` alone; Thm. 2, Cor. 1: local calibration iff `r_alpha(x) = P(PIT < alpha | x) = alpha` for every `alpha`, with `r_alpha` the regression of `I(PIT < alpha)` on `X`; sec. 3.1 and Alg. 1, 3: statistics `T(x)` and `S`, any regression method, a null by redrawn uniforms independent of `X` and a refitted regression, on test data not used to fit the density; Benjamini-Hochberg advocated for several local tests; power tracks the regression's MSE |
| CGH | Czado, Gneiting and Held, "Predictive model assessment for count data", September 5, 2007 manuscript (University of Washington technical report) | eqs. (1), (2), sec. 2.1, p. 4; eq. (B.1), App. B, pp. 23-24 | `sources-local.md` sec. 7 (plans main #1232) | the construction of the randomized PIT for a discrete forecast, `u = P_{x-1} + v (P_x - P_{x-1})`. The manuscript gives no uniformity proof, no mixed-forecast formula and no test; the published *Biometrics* numbering was not checked, so the manuscript's locators are cited |

Not taken from any source, and marked **[derivation]** where used: the tie-broken Monte Carlo
p-value (2.2.2), the randomized PIT at a declared atom of a mixed density and its uniformity
(2.2.1), the one-row-per-cluster null (2.2.3), the balance identity and its reduced-ratio
analogue of L11 Thm. 1 (2.3), and the Bernoulli unit thinning (2.1). Each is restated in
`validation-methods.md` with its conditions.

### Unread sources (for the local research thread)

1. **Díaz, Williams, Hoffman and Schenck (2023), sec. 5.4**, and **Díaz Muñoz and van der Laan
   (2011)**. The code cites both (`learners/density_ratio.py:1-31`, `learners/density.py:31`).
   Part B takes no claim from them: the balance identity holds for any ratio estimator (2.3).
2. **Smith (1985), Frühwirth-Schnatter (1996), Liesenfeld, Nolte and Pohlmeier (2006)**, which
   CGH cites for the randomized PIT's uniformity. Part B's uniformity argument is its own (2.2.1);
   a read would let the docs cite a proof.
3. **Kim et al. (2019)**, cited by L11 sec. 3.1 for power tracking the regression's MSE. Part B
   uses a fixed basis and measures power, so it does not rely on it.
4. **Any source on PIT diagnostics under within-cluster dependence.** None was searched; the
   one-row rule needs no source, and a source could offer a more powerful clustered null.

Closed since rev B1: Zhao et al. (entry added to `sources.md`, including sec. 3.1) and Czado et
al. (read locally, `sources-local.md` sec. 7).

## 1. Scope

### 1.1 Which point fits use a dose (from the code)

`CausalData.has_arms` is `treatment_kind == "discrete"` (`data/causal_data.py:1272-1281`), so a
fit "with a continuous dose" is `treatment_kind in ("continuous", "vector")`. On such a fit:

- **Methods.** Only `TMLE` and its presets fit a dose. `DRTMLE` refuses it
  (`estimators/drtmle.py:1730-1731`, `:1760-1761`), and `CTMLE` refuses it
  (`estimators/ctmle.py:4334-4344`).
- **Targets.** A modified treatment policy (`policies=[...]`: `Shift`, `Scale`,
  `ModifiedPolicy` with pieces, caps, bands, randomizers, fold-tuned, fold-average and fitted
  policies), and on a scalar dose a dose MSM (`msm=MSM.linear(doses=...)`). A fixed-dose arm
  mean is refused as not pathwise differentiable (`estimators/tmle.py:6410-6434`). A vector
  treatment admits joint policies only (`tmle.py:6381-6393`).
- **Mechanism routes** (`estimators/_nuisance.py:2726-2812`; the route rule is
  `_ratio_route.py`):

| route | when | stored mechanism | fitted by |
| --- | --- | --- | --- |
| scalar density | scalar dose on the density route; a dose MSM | `nuisance.density`, a `ConditionalDensity` (or `MixedDensity` with `dose_atoms`), out of fold at every row and bin (`_nuisance.py:796-800`) | `fit_conditional_density` / `fit_mixed_density`: one binary classifier on a long `(unit, bin)` expansion (`learners/density.py:1-30`, `:2100-2114`) |
| scalar classifier | scalar dose with `policies=` on the classifier route | no density; `nuisance.policies.ratio` `(n, C)` | `classifier_ratio` on two stacked copies of the units (`learners/density_ratio.py:1-31`, `:216-238`) |
| vector density | vector, route not `"classifier"` | `nuisance.policies.joint`, a `JointDensityParts`: per-dose `ConditionalDensity` at its observed design and the categorical factor `cell_probabilities` (`interventions/joint_density.py:633-667`) | the chain rule (`interventions/policy.py:4784-4800`, `joint_density.py:1696`) |
| vector classifier | vector on the classifier route | `nuisance.policies.ratio` | `classifier_ratio` on the vector design |

On every policy fit, `PolicySet.ratio[:, c]` is `h_c(A_i, W_i)`, the untruncated out-of-fold
ratio at the observed treatment, and `PolicySet.shifted[:, c]` is `d_c(A_i, W_i)`
(`interventions/policy.py:4291-4306`). On a fold-average policy each component reads only its
fold's held-out rows, `component_rows[:, c]`, and its ratio is zero elsewhere
(`policy.py:4328-4333`). A fold-tuned or fitted policy keeps each fold's resolved map in
`fold_policies` (`policy.py:4341-4345`); `shifted` holds the doses those maps assign.

**Route.** A result records an estimator whose `ratio` is the resolved route: `TMLE.fit` fits
through `_resolved` (`tmle.py:2376-2379`), which copies the estimator with `ratio` set and the
rule recorded (`:3575-3588`), and `ratio_route` returns that recorded route without resolving
again (`:3560-3562`). Every Part A refit copies `result.estimator` through `_bandless`
(`validation/refute.py:5117-5133`), so a refit reads the fit's route. A dose-MSM fit has no
policy and no route (`config.ratio_route` is `None`, `estimators/base.py:183-184`).

### 1.2 Which observation-process and cluster structures exist (from the code)

Probed at `f87df5c7` with `TMLE(policies=[Shift(0.5, cap=None)])` on a scalar dose, both routes:

| structure | arm-coded point fit | dose fit |
| --- | --- | --- |
| missing outcome (`delta=`) | in sample and cross-fitted (the two audited X53 contracts) | **in sample only**: a cross-fitted policy target with missing outcomes is refused, X53 (`estimators/tmle.py:5110-5129`) |
| missing treatment (`treatment_delta=`) | in-sample `TMLE` and `DRTMLE`, in-sample per-arm OAT `CTMLE` (`data/causal_data.py:2515-2526`) | **does not exist**: refused at data construction, `INVALID_DECLARATION` (`causal_data.py:2527-2535`) |
| intermediate (`intermediate=`) | one result per level | one result per level, in sample and cross-fitted |
| clusters (`id=`) | runs; folds by cluster | runs on both routes; folds by cluster |
| two-phase, case-control designs | runs today under Part A, unvalidated | two-phase reaches the density's `fit_mask` (`_nuisance.py:2690-2700`) |

Part A refuses none of these rows except the dose column (`validation/_learner_refusals.py:126-132`).
A declared (known) dose density does not exist: `CausalData` refuses `treatment_probabilities=` on
a continuous treatment (`data/known_mechanism.py:129-135`, X63), and the continuous branch of
`_nuisance.py:2765-2812` always fits the density. That case belongs to X63; Part B has no rows for
it (rev B2's, from review B1 m7, are withdrawn per review B2 m1).

### 1.3 What ships in Part B

| structure | `learners()` checks | ladder | density checks |
| --- | --- | --- | --- |
| scalar dose, density route, policy | all, with the refit fixes of 2.1 | yes | coverage tests on `nuisance.density`; balance on each policy component |
| scalar dose, dose MSM | all | yes | coverage tests; balance refused (R-B5) |
| scalar dose, classifier route | all | yes | balance; coverage refused (R-B4) |
| vector, density route | all | yes | coverage per dose factor without atoms, refused per factor with atoms (R-B10); balance per component; the categorical factor joins the calibration family |
| vector, classifier route | all | yes | balance; coverage refused (R-B4) |
| dose + missing outcome (in sample) | calibration, drift (in-sample note), swaps; overfit gap refused with the estimator's X53 text (R-B9) | yes | coverage refused as in sample (R-B3); balance on every row (the treatment is always recorded) |
| dose + intermediate, per level | all | yes | as the route |
| arm-coded + missing outcome, missing treatment, intermediate | as Part A, with R-B9 | yes | none (no dose) |
| clustered, either treatment kind | all; overfit gap's fold cap fixed (2.4); drift draws whole clusters | yes, over clusters | coverage tests on one row per cluster (2.2.3); balance with the cluster sandwich |
| two-phase or case-control | refused (R-B2) | refused | refused |

### 1.4 What is refused, with exact text

Every refusal is a `Refusal` from `_learner_refusals.py` or a `LearnerCheck` with
`status="refused"`, and `planned_refits` raises the same record (Part A's rule, `plan.md` sec. 4
test 17).

R-B1. **Removed:** the continuous-dose gap, `_learner_refusals.py:126-132` ("`<what>` refuses a
fit with a continuous dose: the learner tools for a continuous dose are Part B of X130."). The
`learners` capability row follows, since it resolves through `learner_tools_refusal`.

R-B2. Sampling designs (thread decision Q2: Part D owns them). `learner_tools_refusal` returns
`IMPLEMENTATION_GAP`, roadmap X130, on a point fit with `data.two_phase` or `data.case_control`:
"`<what>` refuses a fit with a sampling design (two-phase or case-control): the share refits and
the subsample reference treat the rows as draws from one law, and no derivation in X130 covers a
design that fixed which rows were measured or sampled. The learner tools for sampling designs
are Part D of X130." Alternative: "Read the out-of-fold nuisance fits with
diagnostics.nuisance_models()." It covers `learners()`, the tuple `subset_fraction` and the
capability row. The scalar `subset` keeps running as today: it predates X130, it has been a
reading with no verdict on point fits since `plan.md` rev 12, and Part B does not change a test
it does not own; `refutation.md` gains a sentence that its reference does not account for the
design. The plotting-matrix expectation `point_tmle_two_phase`
(`tests/unit/test_plotting_result_matrix.py:427`, `:663`) changes for `learners` (T1).

R-B3. Coverage tests on an in-sample, estimated density (a check status, not a raise):
"Refused: the density was fitted in sample, on the rows it would be tested on, so its PIT values
are not uniform even when the density is right ([10] sec. 3.1 takes each forecast as issued
before its observation). The PIT histogram is drawn with no test; cross-fit the fit to test it."

R-B4. Coverage tests on a classifier-route fit: "Refused: the fit estimated each policy's
density ratio by classification (ratio='classifier') and fitted no dose density, so there is no
conditional distribution to transform. The ratio balance check reads the ratio."

R-B5. Balance on a fit with no policy (a dose MSM): "Refused: the fit declares no modified
treatment policy, so it has no density ratio to balance. The coverage tests read the fitted
density."

R-B6. Coverage tests on a clustered fit with fewer than `COVERAGE_MIN_CLUSTERS = 100` clusters:
"Refused: on a clustered fit the coverage test reads one row per cluster, so that its Monte Carlo
null holds, and `<G>` clusters are fewer than the 100 it needs. The PIT histogram of every row is
drawn with no test." The 100 is a declared power floor, not a theorem: the null stays exact at
any `G` (the basis falls back to keep 20 rows per column, 2.2.2), but with under 100 independent
rows the test can see only gross miscalibration.

R-B7. Coverage tests on a weighted dose fit (`data.is_weighted`): `IMPLEMENTATION_GAP`, roadmap
X130 (B2): "Refused: a weighted fit's density describes the weighted law, and the coverage
test's null treats each row as one draw from the law the density describes; no derivation here
covers observation weights. The PIT histogram is drawn with the weights." The balance check runs
on weighted fits (2.3).

R-B8. Density checks requested by name on an arm-coded fit: "Refused: the treatment is
arm-coded, so its mechanism is a probability per arm, which the calibration check reads; the
density checks read a fitted dose density or ratio." The default `checks=None` does not request
them there.

R-B9. Overfit gap whose other mode the estimator refuses before fitting: "Refused before any
refit: the `<cross-fitted or in-sample>` refit is refused by the estimator: `<the refusal's
message>`". The refusal is `TMLE._refit_configuration_refusal(data)` (`tmle.py:5049-5088`) on the
switched estimator, the chain `refit()` and `replayability` read. It covers the X53 refusal of a
cross-fitted dose fit with missing outcomes and the in-sample-only missing treatment.

R-B10. Coverage test of a vector dose factor with declared atoms: "Refused: this dose
component has declared atoms, and the fit keeps only the continuous part of its factor
(fitted on the rows off the atoms), so the probability of each atom given the other components
and covariates, which the transform needs, is not stored. The other factors are tested." The
factor is fitted with `fit_mask=train & continuous` (`joint_density.py:1710`) and
`JointDensityParts.densities` holds that continuous part only.

Unchanged: the non-TMLE `API_REDIRECTION` and the Part C and D gaps of `_learner_refusals.py`.

### 1.5 Out of scope

- The learned plasmode and every learned-law piece (Part A3).
- `dose_response` and longitudinal continuous nodes: the coverage test reaches them in Parts D
  and C (`progress.md`, "For the Part B, C and D plan revisions").
- Any cut-off that turns a check into "adequate", and any recalibration of a density or ratio.
- Surfacing the density checks in `nuisance_models()` (thread decision Q4).

## 2. Theory and design

### 2.1 Refits on a dose fit: two fixes and one invariant

Part A's drift wraps each role learner in `_TrainingShare` (`learners/_training_share.py:39-147`)
through `_shared_estimator` (`validation/_learner_assessment.py:375-424`), the treatment learner
as a classifier (`:354-359`, `:398-406`).

**F1. The share is drawn over records, not units, on the density route.** `_TrainingShare._rows`
(`_training_share.py:68-98`) draws by group when `groups` reaches it, and otherwise within each
class of the target. The density route passes `groups` only on a clustered fit
(`density.py:2112-2113`), and its target is the long expansion's 0/1 hazard label. A probe at
`f87df5c7` (scalar shift, `n = 600`, 3 folds, share 0.5) showed the wrapper receiving 4,117
records from 400 training units and keeping 2,059 records stratified by label. That is not "the
learner loses half its training units", the quantity drift defines (`plan.md` sec. 2.3): records
of one unit are dependent, so thinning records keeps more information than dropping units, and
the drift understates the remainder's change. The classifier route already passes `groups=unit`
(`density_ratio.py:198`, `:237`) and drew 200 of 400 units with both copies; with `id=` both
routes drew 40 of 80 clusters.

Fix:

- `fit_learner` (`learners/_fitting.py`) gains `units: IntArray | None`, the data unit index of
  each training record. It reaches a learner whose `fit` names `units`, including a pipeline's
  final step through `_qualified`, exactly as `groups` does (`_fitting.py:218-228`, `:508-509`).
  Only `_TrainingShare` names it.
- Every fit inside a dose mechanism passes `units`: the hazard fit of `fit_conditional_density`
  (`units=rows[source]` beside `density.py:2113`), the atom and hazard fits of
  `fit_mixed_density`, each factor of the chain rule (`joint_density.py:1696`, the categorical
  factor included), and `classifier_ratio` (`units=unit`, beside `groups=unit`).
- `_TrainingShare._rows(y, groups, units)`: `groups` first (Part A's rule, unchanged); else, with
  `units`, **Bernoulli unit thinning [derivation]**: `keys = default_rng(seed).random(max(units) +
  1)`, keep every record of each unit `u` with `keys[u] < share`; else Part A's row draw,
  unchanged.
- Why thinning and not "the `ceil(share m)` smallest keys". A PCG64 stream's first `j` doubles do
  not depend on how many are requested, so `keys[u]` depends only on `(seed, u)`, and the kept set
  of a share refit is one global set `K = {u : keys[u] < share}`. Every fit that sees unit `u`
  keeps or drops it alike, whatever its expansion or row subset: one density's atom and hazard
  parts (the atom part sees every unit, the hazard part the off-atom ones), a vector's dose factor
  and its scalar reading, and every fold. The smallest-`k` rule is not consistent across subsets:
  review B1 found 279 against 281 kept units in an atom and hazard pair (m3). The cost is a random
  count, `Binomial(m, share)`, whose spread (SD 11 units at `m = 800`, share 0.5) is part of the
  share draw's noise, which drift's interval already carries.
- **An empty or one-class kept set (review B2 m3).** Part A's draws keep at least one row or
  group (`max(1, ceil(share * m))`, `_training_share.py:80`, `:90`, `:96`); thinning keeps no unit
  of a fit with probability `(1 - share)^m`, and no unit of one class of a binary target (an atom
  fit with few atom units, a hazard fit's event rows in a sparse bin) with `(1 - share)^{m_c}`.
  Declared rule: when the kept set restricted to a fit's units is empty, the unit with the
  smallest key among that fit's units is kept; when a binary target's kept rows hold one class,
  the unit with the smallest key among the units carrying the missing class is added. The padding
  is deterministic in `(seed, u)`, recorded on the wrapper (`padded_units`), and counted in drift's
  reading ("`<j>` of `<J>` share fits were padded to keep a class"). Consistency across subsets
  (above) holds for every fit the rule does not touch; a padded fit can keep a unit its sibling
  drops, and the record says so. Reporting the share fit as failed was the alternative; padding
  is chosen because a failed atom fit at share 0.5 would drop the whole drift draw for a
  low-probability event the reading can name.
- Arm-coded fits never pass `units`, so Part A's draws and its registered study are unchanged.

**F2. The wrapper hides the learner declarations the dose code reads.** The fitting code reads
`policy_steps` (`density_ratio.py:81`) and `bin_design` (`density.py:1440-1441`) from the
treatment learner, and `learner_for_rows` checks `isinstance(learner, ScreenedLearner)`
(`learners/screeners.py:629`). `getattr(wrapper, "policy_steps")` is `None` on `_TrainingShare`,
so under a share refit a learner that omits policy steps receives step columns and an index-only
learner receives the dense design, and a share-1 refit does not reproduce the fit. This is the
likeliest cause of the CI finding of rev 28 ("a vector fit and its scalar reading drawing
different share subsamples"): the h1 test's treatment learner is `_NoStepsLogit`
(`tests/unit/test_point_vector_treatment.py:664-667`) and its scalar reading holds a capped
shift, which has step columns. A probe on h1's own pair (`_sample_fits`, `:670-705`) found the
dose factor's share draws identical on both readings and both routes; its saturated law gives
0.492 either way, so it cannot show a design change. Part B does not claim to reproduce the CI
failure; F1, F2 and T2 close every cause found.

Fix: `_TrainingShare` forwards `FORWARDED_DECLARATIONS = ("policy_steps", "bin_design")` to the
wrapped learner through `__getattr__`, as `ScreenedLearner.__getattr__` already forwards such
flags (`screeners.py:559-567`). T3 keeps the list complete. The wrapper sits inside the screen
(`screened_learner` wraps after `_shared_estimator`, `_nuisance.py:2707`), so `learner_for_rows`
still sees the `ScreenedLearner`. `_sparse_route` keys on `type(learner) is LogisticRegression`
(`density.py:1448-1466`), so a wrapped liblinear learner gets the dense design; its docstring
states both inputs give the same model bit for bit, so this changes memory, not results.

**The route is an invariant, not a fix (rev B1's F3 withdrawn).** Section 1.1 shows that a
result's estimator carries its resolved route and that every refit copies it, so drift, the
overfit gap, the swaps and the ladder all refit on the fit's route. T2 asserts it. Two cases need
a decision:

- **A swap whose alternative declares something the route ignores.** On a resolved route
  (`_resolved_reason != REQUESTED`), `ratio_route` returns before `resolve_ratio`, so
  `refuse_classifier_settings` (`_ratio_route.py:93-128`) never sees the swapped learner, and a
  `bin_design` learner swapped onto a classifier-route fit runs on the classifier route with its
  `bin_design` unread. Decision: the swap runs on the fit's route, because a swap reads "this
  learner in the fit's pipeline", and a route change would read a different estimator. The
  reading names the route and lists each alternative declaration the route does not read
  (`bin_design` on the classifier route; `policy_steps` on the density route). On a route the user
  requested (`REQUESTED`), `resolve_ratio` runs and the estimator's own refusal fires; the swap
  reports that alternative as refused with the estimator's text and keeps the others.
- **A dose MSM** has no policy ratio and no route; nothing is read or pinned.

**What each check refits on a dose fit:**

| check | refits | notes |
| --- | --- | --- |
| calibration | none | the outcome slope (Part A); a vector fit's categorical factor adds one tested slope per cell (one-vs-rest `_binary_report` on `cell_probabilities`) to the Bonferroni family |
| density (coverage tests, PIT) | none | reads `nuisance.density` or `joint.densities`; 199 null draws of a linear smoother (2.2.2), seconds at `n = 10^5` |
| ratio balance | none | reads `policies.ratio`, `policies.shifted`, `policies.component_rows` |
| overfit gap | 1 | on the fit's route |
| drift | 10 to 80 (plus 1 for an unseeded fit) | unit thinning for the density and ratio fits; Part A's draw for the outcome, missingness and intermediate learners. Movement adds the RMS change of `log g_hat(A_i | x_i)` and of each policy's `log r_hat(A_i, W_i)` (log scale, so the largest ratios do not dominate; rows with `r = 0` off a fold-average component are skipped), `treatment_observation` and `intermediate`, to `_predictions` (`_learner_assessment.py:544-559`), which today reads no dose mechanism. |
| swaps | 3 per alternative plus 3 | on the fit's route (above); `GLM()` as the treatment learner is a logistic hazard or label classifier |
| subsample ladder | 240 (120 below 800 units or clusters) | `refute` path, unchanged |

Timing at `f87df5c7` (scalar shift on law D1 below, 5 folds, logistic treatment learner): 0.40 to
0.51 s per fit on the density route at `n = 1000` (20 bins), 3.2 to 3.7 s at `n = 4000` (32
bins); 0.04 to 0.22 s and 0.06 to 0.51 s on the classifier route. The ladder pilot (5.5) measured
0.12 to 0.42 s per subsample refit at the 0.7 rung (15 to 50 s per 120-refit rung, by pipeline
and law; a polynomial or random-forest outcome, not the Super Learner).

### 2.2 The coverage tests (replacing the global PIT test of `plan.md` sec. 2.5.2)

#### 2.2.1 The PIT

For each out-of-fold dose density `g_hat(. | x)` and row `i`, `u_i = F_hat(A_i | x_i)`, where
`x_i` is the density's own conditioning design (the mechanism covariates on a scalar fit; on a
vector fit the factor's design from `joint.densities`).

- **`ConditionalDensity`:** `F_hat(t | x_i) = mass_between(e_0, t)` (`density.py:1180-1199`),
  with `e_0` the lowest edge.
- **`MixedDensity` (declared atoms `a_1 < ... < a_K`):** `mass_between` is the probability that
  the dose has no atom and lies in the interval (`density.py:1385-1390`), so the CDF adds the atom
  masses: `F_hat(t | x) = mass_between(e_0, t) + sum_{k: a_k < t} p_hat_k(x)`. At a row whose dose
  is an atom `a`, the randomized PIT `u_i = F_hat(a- | x_i) + V_i (F_hat(a | x_i) - F_hat(a- |
  x_i))`, with `F_hat(a | x) - F_hat(a- | x) = p_hat(a | x)` and `V_i ~ U(0, 1)` from the check's
  seed; elsewhere `u_i = F_hat(A_i | x_i)`. The construction is CGH's eqs. (1), (2) and (B.1)
  (manuscript sec. 2.1, p. 4; App. B, pp. 23-24), written for a mixed law. **Uniformity
  [derivation]:** if the mixed law is the true one, then for `t` in `(0, 1)`, `P(u <= t | x) =
  t`. Off the atoms `F` is continuous and strictly increasing on the support, so `P(F(A) <= t,
  A off atoms) ` is the continuous mass below `F^{-1}(t)`; at an atom `a` with
  `F(a-) < t < F(a)` the event is `A < a` off atoms plus `A = a` and `V <= (t - F(a-)) / p(a)`,
  whose probability is `F(a-) + t - F(a-) = t`. CGH gives no proof (`sources-local.md` sec. 7).
- **Vector factor with atoms:** refused (R-B10).
- **Repeats.** A repeated fit is read on its first draw, as `nuisance_diagnostics` reads it
  (`validation/nuisance.py:931-934`), and the reading says so.
- **What uniformity means.** If `g_hat` is the true conditional density, the `u_i` are i.i.d.
  `U(0, 1)` and independent of every covariate (L11 Thm. 2, Cor. 1). A uniform PIT histogram is
  necessary, not sufficient ([10] Section 1, Thm. 2), and L11 Thm. 1 shows what it misses: a
  density equal to the true law given a reduction `g(x)` has an exactly uniform PIT. The marginal
  uniformity test is dropped and the histogram is kept as a picture.

#### 2.2.2 The global test (L11 Alg. 3) and the local test (L11 Alg. 1)

- **Regressors (rev B2, review B1 B1).** `r_alpha` is regressed on `X`, the full conditioning
  set the true law of the factor depends on, not on the density's own inputs:
  - a scalar dose: every adjustment covariate (`data.covariate_names`, categorical columns
    one-hot), whatever `treatment_covariates=` declared;
  - a vector dose factor: the full adjustment set plus the treatment components the chain rule
    conditions that factor on (its `NodeLayout` position; one-hot for categorical components).
    Later components are not included, because a correct factor's PIT is uniform given its own
    conditioning set and not given components that depend on its dose.
  Why: L11 Thm. 1's proof needs only `f_hat(y|x) = f(y|g(x))`, and a regression on `g(x)` alone
  recovers `r_alpha = alpha` exactly, so a test whose regressor sees only the density's inputs
  inherits the blindness it was brought in to fix. Review B1's probe (`cov.py`, D1, 40 data sets
  each): Q-drop (density on `W` without `W2` via `treatment_covariates`) rejected 40 of 40 with
  the basis on all of `W`, 5 of 40 on the declared `W_g`, 0 of 40 with the intercept only; a
  Q-ok-like density rejected 10, 9 and 2 of 40.
- **What a rejection means on a restricted fit.** With `treatment_covariates=`, the fit's
  interval needs the declared restriction (`data/treatment_covariates.py:39`,
  `RESTRICTION_TEMPLATE`: the treatment's law given `W` depends on `W` only through `W_g`). The
  coverage test then also reads that restriction: a rejection can mean the restriction fails,
  which the user needs to know. The reading says so on every restricted fit.
- **Grid.** `alpha` in `ALPHAS = (0.1, 0.2, ..., 0.9)` (L11 leaves the grid to the user).
- **Basis.** A least-squares linear smoother on a fixed basis `B(x)`: an intercept, a cubic
  B-spline of each continuous column with 4 interior degrees of freedom
  (`SplineTransformer(n_knots=3, degree=3)` without its constant column), and indicators of each
  binary or categorical column (one level dropped). With more than `n / 20` columns it falls back
  to the intercept and the standardized linear terms, and above `n / 20` again to the intercept
  and the leading `floor(n / 20) - 1` principal components. `r_hat_alpha = H 1{u < alpha}`, `H`
  the hat matrix of `B`.
  - Why this regressor. L11 sec. 3.1 allows any regression method and reports that power tracks
    the regression's MSE, recommending the regressor with the smallest validation MSE. That
    choice depends on the data, and the Monte Carlo null stays exact only if every null draw
    repeats it. A fixed linear smoother keeps the null exact with each null draw one product with
    `H` (a QR factorization once): seconds even at `n = 10^5`. The additive spline basis has
    power against miscalibration that varies smoothly with one covariate (the Thm. 1 case) and
    little against one that lives only in an interaction; the reading says so. `coverage_basis=`
    (a callable `x -> B(x)`) replaces it; its docstring states that it must depend on `x` alone
    and be fixed before the PITs are seen, or the null is no longer exact.
- **Statistic.** `S = (1/n) sum_i (1/9) sum_alpha (r_hat_alpha(x_i) - alpha)^2` (L11 sec. 3.1,
  Alg. 3).
- **Null and p-value [derivation].** Draw `M = COVERAGE_NULL_DRAWS = 199` vectors `U*` of i.i.d.
  `U(0, 1)` independent of `x` and recompute `S*` with the same `H` (L11 Alg. 1, 3). The p-value
  is the tie-broken Monte Carlo p-value `p = (1 + #{S* > S} + V #{S* = S}) / (M + 1)`, `V ~ U(0,
  1)` from the check's seed. `S` depends on the `u_i` only through which of the 10 intervals of
  `ALPHAS` each falls in, so it is discrete, and ties occur on an indicator or intercept basis
  (review B1's `ties.py`: 0.4% of data sets at `n = 1000` with the intercept only, level 0.0488
  with `>=`). With the random tie break and `0.05 (M + 1) = 10` an integer, the test at 5% has
  level exactly 0.05 when the `u_i` are i.i.d. uniform and independent of `x`. L11's own p-value
  is `B^-1 sum_b I(S < S^(b))` with no `+1`, slightly anti-conservative; the form above is the
  standard Monte Carlo test, not L11's.
- **Local tests (L11 Alg. 1).** `T(x0) = (1/9) sum_alpha (B(x0)' beta_hat_alpha - alpha)^2` at
  evaluation points `x0`, with the same null draws and tie break. Default points: the three rows
  nearest the 10th, 50th and 90th percentiles of the first principal component of the
  standardized design `X` above. `density_points=` (a frame of `X` rows) replaces them. Their
  p-values are Bonferroni-adjusted over the points and printed as where to look; they never set
  `flagged`. Bonferroni rather than L11's Benjamini-Hochberg: the reading names each point that
  is off, which is a family-wise statement, and with three points the two differ little.
- **Reading.** `flagged` is `True` when the global test rejects at 5%. A vector fit tests each
  tested factor and adjusts by Bonferroni over them. The reading prints `S`, its p-value, the
  regressor set and basis, the local `T(x0)` with adjusted p-values, and the PIT histogram (10
  bins). `cannot_show`: "A density can pass and still be wrong in a direction this regression
  cannot see (an interaction), and the test's null is exact calibration of the fitted density,
  which a learned density never meets: at a large n almost any learned density is rejected, and at
  a small n a poor one may pass. A rejection says the fitted density is miscalibrated given the
  covariates by more than this n can hide; whether that moves the estimate is what drift and the
  swaps read."
- **Size for a learned density.** The null is exact for the true density, not a fitted one. A
  Q-ok-like learned density rejected 10 of 40 at `n = 1000` (review B1, `cov.py`). The study
  measures Q-ok's rate (cell B1) and the docs quote it; no rule is gated on it.

#### 2.2.3 Clustered fits [derivation]

Rows of one cluster can share a cluster-level dose effect the covariates do not hold. Their PITs
are then uniform given `x` but dependent, and an i.i.d. null understates the spread of `S`. Part
B tests one row per cluster: the check's seed picks one row of each cluster, the test runs on
those `G` rows, and the regressor set and basis are built on them. The rows are independent when
clusters are, so the null is exact. Review B1's probe (`oracle.py`, D1-C, `G = 200`, 600 oracle
data sets): the one-row rule rejected 27 (0.045) and the all-rows i.i.d. null 80 (0.133).

### 2.3 The balance identity of a policy ratio [derivation]

Let `d_c` be one deterministic component of a declared policy (a randomized policy contributes
one component per randomizer value, `policy.py:4278-4283`), `g` the law of `A` given `W`, and
`g^{d_c}` the law of `d_c(A, W)` given `W`. If `g^{d_c}` is absolutely continuous with respect to
`g` (the support conditions the fit checks before any learner, `tmle.py:6395-6403`), then for
every bounded `h`, by a change of variables,

`E[r_c(A, W) h(A, W)] = E[h(d_c(A, W), W)]`, with `r_c = g^{d_c} / g`.

No invertibility of `d_c` is needed (piecewise policies included), and `A` may be a vector. For a
fold's map (fold-tuned, fitted or fold-average policies), the identity holds conditionally on
that fold's training rows, on its held-out rows, which is where the out-of-fold ratio is read.

- **The reduced-ratio analogue of L11 Thm. 1 [derivation] (review B1 B1).** Let `W_g` be a
  reduction of `W` and `d_c` depend on `(A, W_g)` only (a shift, a scale, a cap). The ratio of the
  reduced law, `r_g = g_g^{d_c} / g_g` with `g_g` the law of `A` given `W_g`, satisfies
  `E[r_g h(A, W_g)] = E[h(d_c(A, W_g), W_g)]` for every `h` of `(A, W_g)`, by the same change of
  variables given `W_g`. So a ratio fitted on a reduction balances every function of the
  reduction exactly; only functions that involve the omitted covariates can fail. Example: in D1
  without `W2`, `A | W_g` is `N(mu_g, 1.25)` with `mu_g` linear in `W_g`'s terms, so `log r_g` is
  linear in `(a, w_g)` and a logistic classifier on `(a, w_g)` converges to `r_g`. Review B1's
  probe (`bal.py`, 40 data sets each): such a classifier was flagged in 40 of 40 with `H` on all of
  `W` and in 0 of 40 with `H` on `W_g`.
- **Moments.** `phi_{c,h,i} = r_hat_c(A_i, W_i) h(A_i, W_i) - h(d_c(A_i, W_i), W_i)`, from the
  stored out-of-fold `PolicySet.ratio` and `PolicySet.shifted`, **on the rows
  `component_rows[:, c]` only** when the policy set has them (review B1 M2). Over all rows a
  fold-average component's `phi` is `0 - h(d_c)` on the other folds' rows, so the `1` moment would
  have mean `-(1 - 1/K)` and flag every fold-average fit.
- **Default functions (rev B2, review B1 B1 and B2).** Bounded transforms of the standardized
  dose and of `X`, where `X` is the full adjustment set (`data.covariate_names`, categorical
  columns one-hot) plus, on a vector fit, every treatment component other than the dose `h` is
  built on (categorical ones one-hot, continuous ones standardized and transformed): with
  `t(z) = tanh(z)` applied to standardized continuous columns and centred indicators left as
  they are, `H = {1, t(A~), t(A~)^2, X~_j, t(A~) X~_j}`, over each continuous dose component `A~`.
  With more than 10 columns in `X~`, `X~_j` runs over `t` of the leading 10 principal components.
  The standardization uses the observed dose's mean and SD for both sides of the identity.
  **Treatment-component columns on the right side (review B2 m2).** Every column of `X~` built
  from a treatment component (a categorical component's indicators, another continuous
  component's transform) is evaluated on the left side at the observed `A_i` and on the right
  side at the value `d_c(A_i, W_i)` assigns to that component (`PolicySet.shifted`, `(n, C, d)` on
  a vector), with the observed data's standardization constants on both sides; only the
  covariate columns are shared. Reading the observed component on both sides would turn its
  moments into `E[(r_c - 1) h(F)]`, which cannot see an error in the categorical factor's part of
  the ratio. On a scalar fit `X~` holds covariates only and the distinction is empty.
  `balance_functions=` (name to callable `(dose, covariates, components) -> (n,)`, bounded)
  replaces or adds to them.
  - Why bounded. The rev B1 polynomials `A~^2` and `A~ W~_j` made the sandwich's normal
    approximation poor at the Bonferroni tail: review B1 measured a family rate of 0.058 on 4,000
    data sets at `n = 1000` and 0.082 at `n = 250` with the true ratio, the `r A~^2` moment
    rejecting at 0.021 against its share of 0.0019. Bounded functions remove the polynomial tail;
    the ratio's own tail remains (below).
  - Correction to `plan.md` sec. 2.5.2, which said a function of `W` alone "checks nothing beyond
    the mean of `r`". It checks `E[r_c | W] = 1` along `h(W)`, which the density route meets by
    construction up to a declared support's truncation and the classifier route does not; so `1`
    and the `X~_j` stay.
- **Test (rev B2).** `z_{c,h} = phi_bar / se`, with `se` the sandwich standard error of the mean
  over `k` units (rows, or cluster sums with the `k / (k - 1)` factor on a clustered fit, `k = G`).
  `flagged` when `max |z| > t_{k - 1}(1 - 0.025 / m)` over the `m` moments of all components
  (Bonferroni on Student's `t` with `k - 1` degrees of freedom). Measured on the true ratio (5.5):
  0.0415 at `n = 1000` and 0.041 at `n = 250` (4,000 data sets each), 0.045 on D1-C with the
  cluster sandwich (4,000). A Gaussian multiplier bootstrap of `max |z|` (999 draws), which would
  use the moments' correlation, over-rejected: 0.0495 at `n = 1000` but 0.0575 at `n = 250` (4,000
  each) and 0.064 on D1-C (2,000); studentized Rademacher and Mammen variants did worse (0.061 to
  0.065). Bonferroni-`t` is kept on that evidence: it holds the level at every size measured, and
  the separation cell (B2) shows it keeps power where the ratio is wrong.
- **Moment condition.** The sandwich needs `E[r_c^2 h^2] < infinity`; with bounded `h` that is a
  finite chi-square divergence of `g^{d_c}` from `g`, `E[r_c^2] < infinity`. It can fail for a
  well-posed policy: `Scale(1.5)` on a Gaussian dose has `r` of order `exp(0.28 a^2)` and
  `E[r^2] = infinity`. The fit's influence curve needs the same condition, so a fit where it fails
  has a broken interval as well. No test can confirm a moment from one sample, so the reading is
  a warning, never a verdict. Rev B2's largest-row share is withdrawn (review B2 M1: it fired in
  under 1 in 10 `Scale(1.5)` fits at `n = 1000`). In its place, per component, the reading prints
  the Hill estimate of the tail index of `r_hat` over the `k` units it reads,
  `alpha_hat = 1 / mean_{i <= q} log(r_(i) / r_(q+1))` on the order statistics
  `r_(1) >= r_(2) >= ...`, `q = ceil(sqrt(k))` (cluster sums of `r_hat` on a clustered fit,
  `component_rows` on a fold-average one). It warns when `alpha_hat < BALANCE_TAIL_INDEX = 2.5`
  (declared constants: the estimator, `q`, and 2.5): "The ratio's estimated tail index is `<a>`,
  near or below 2, where its second moment would be infinite. The balance test's normal
  reference is then unreliable, so its flags and its passes both carry less weight here, and
  the fit's interval may be unreliable too."
  The threshold sits above 2 because the Hill estimate is noisy at `q = 32`, and a tail index
  just above 2 already costs the test its level (below). Measured on the true ratios
  (`b-pilot/tail/hill.py`, `hill2.py`, `results.txt`; seeds fixed; 4,000 data sets for the D1 and
  `Scale(1.5)` rows and 2,000 for the balance columns):

  | ratio (tail index) | `n` | warning rate | balance test's rejection rate on the true ratio |
  | --- | --- | --- | --- |
  | `Scale(1.5)` on a Gaussian dose (1.80, `E[r^2]` infinite) | 250 | 0.76 | 0.130 |
  | `Scale(1.5)` | 1000 | 0.88 | 0.094 (review B2: 0.086) |
  | `Scale(1.3)` (2.45, finite) | 250 / 1000 | 0.34 / 0.34 | 0.071 / 0.067 |
  | `Scale(1.2)` (3.27) | 250 / 1000 | 0.059 / 0.017 | 0.066 / 0.051 |
  | D1's shift ratio (lognormal, every moment finite) | 250 / 1000 | 0.0003 / 0.0000 | 0.041 / 0.0415 |

  (`Scale(s)` on `A ~ N(0.5 W1, 1)` has tail index `s^2 / (s^2 - 1)`.) So the warning fires in
  most fits that break the condition, almost never on D1's ratio, and in about a third of fits
  of a ratio with a finite but heavy second moment, where the test's level is already 0.07. The
  design test recomputes the warning rates of `Scale(1.5)` and D1 at both `n` from the declared
  seeds before the declaration. `validation-methods.md` states the condition, says no test can
  confirm it, and prints `Scale(1.5)`'s level (about 0.09 at `n = 1000`) as the measured cost of
  violating it.
  - **The warning is a reading about the ratio, not an explanation of a given flag (review B3
    m1).** In `hill2.py` the warning and a false flag go together less often than the warning
    fires overall. Of the true-ratio data sets the test flagged, the warning had fired in 0.61
    (`Scale(1.5)`, `n = 1000`; 0.057 of 0.094), 0.29 (`Scale(1.5)`, `n = 250`) and 0.05
    (`Scale(1.3)`, `n = 1000`; 0.0095 of 0.067), against unconditional rates of 0.90, 0.75 and
    0.34. A sample that holds the extreme ratios lowers the Hill estimate and widens the sandwich,
    so it rarely flags. A sample that misses them understates the SE and can flag with no
    warning. The reading therefore does not attribute a flag to the tail, and
    `validation-methods.md` says that a flag without the warning is not evidence that the tail is
    harmless. The design test recomputes these conditional rates beside the warning rates.
  - **Edge cases.** The estimate is read over the positive `r_hat` among the `k` units. With
    fewer than `q + 1` positive values, or a tie at `r_(q+1)` that makes the estimate undefined,
    the reading says it was not computed and does not warn.
- **Weights.** Weighted means and a weighted sandwich with `data.weights`; the identity is then
  the same statement under the weighted law, the law the fit's ratio estimates.
- **The vector density route's bounded factor (review B1 m6).** Targeting bounds the categorical
  factor by `g_bounds` (`PolicySet.design_at`, `policy.py:5035-5066`), while `PolicySet.ratio` is
  unbounded. The check balances the unbounded estimated ratio, which is the object being
  checked, and the reading says the estimate uses the bounded one.
- **Size for an estimated ratio.** Given the training folds, a held-out mean of `phi` has mean
  `E[(r_hat - r) h]`, of the order of the ratio's error. Measured: a correctly specified logistic
  ratio (Q-ratio-ok) was flagged in 3 of 400 data sets at `n = 1000` (5.5). Learned ratios will
  differ; the study prints their rates.
- `cannot_show`: "Balance on finitely many functions is necessary only: a ratio can balance every
  function here and still be wrong. A failure says which function the ratio does not balance;
  whether that moves the estimate is what drift and the swaps read." On a restricted fit, the
  reading adds that a failure on an omitted covariate can mean the declared restriction fails.
- Fix-18 (`plan.md` sec. 2.5.2) motivates the check and does not block it.

### 2.4 Observation processes and clusters in the existing checks

| check | missing outcome | missing treatment (arm-coded, in sample) | intermediate (per level) | clusters |
| --- | --- | --- | --- | --- |
| calibration | `missingness` is a tested binary report (`nuisance.py:1020-1032`); unchanged | `treatment_observation` and the propensity on recorded rows (`nuisance.py:934-967`); unchanged | `intermediate` report (`nuisance.py:1034-1046`); unchanged | cluster sandwich (`tests/unit/test_learner_assessment.py:472-516`); unchanged |
| drift | `missingness_learner` wrapped (`_learner_assessment.py:357`, `:391-406`); unset, it falls back to the wrapped treatment learner (`:395-397`). Movement has `missingness` (`:557-558`) | `treatment_observation` is fitted with the missingness role (`_nuisance.py:2958`), so it is wrapped. **Change:** movement adds it | wrapped (`:358`). **Change:** movement adds `intermediate` | groups reach the wrapper, which draws whole clusters (`_training_share.py:77-82`) |
| overfit gap | **Defect:** an in-sample dose fit's cross-fitted refit is refused by the estimator (X53), and today reads `status="failed"`. **Fix:** R-B9, through `_refit_configuration_refusal` (`tmle.py:5049-5088`), beside the existing outcome-scale refusal (`_learner_assessment.py:654-667`) | **same defect and fix** | refit through `_intermediate_option` | **Defect:** the cross-fitted refit of an in-sample fit sets `n_folds = resolve_n_folds(5, data.n)` (`_learner_assessment.py:643-644`) without the cluster cap (`learners/crossfit.py:1136-1142`). **Fix:** pass `cluster=data.cluster` |
| swaps | unchanged | unchanged | unchanged | unchanged |
| ladder | subsets of units; the reference holds for any asymptotically linear estimator ([7] Thm. 2.1 at the small rung; the linear term at the top rung, `plan.md` sec. 2.2) | same | same | subsets of clusters (`refute.py:5643-5651`); the reference uses the cluster count (`_learner_assessment.py:1286-1287`); the small rung needs 800 clusters |

These structures change which rows and learners a refit touches, not a check's statistic. Their
unit tests are exactness witnesses (T2, T8), and the study measures the ladder on one
missing-outcome law (cell B5) and one clustered law (cell B4).

### 2.5 Sampling designs

A two-phase or case-control fit fixes which rows were measured or sampled. A subsample of rows
changes the phase-two fraction or the case-control ratio, and a share draw inside a role learner
ignores the design, so neither the ladder's reference nor drift's definition is derived there.
Part B refuses them (R-B2); Part D owns them (thread decision Q2).

### 2.6 The summary call

`result.diagnostics.learners(checks=None, *, estimand=None, alternatives=None, random_state=None,
plan_only=False, density_points=None, coverage_basis=None, balance_functions=None)`.

- `ALL_CHECKS` gains `"density"` and `"ratio_balance"`. `checks=None` adds each on a dose fit
  where it applies; neither refits.
- `plan_only=True` reports them with 0 refits.
- `LearnerAssessment.plot()` gains a PIT histogram panel per tested density.
- The three new keywords raise `ValueError` naming the check when it is not requested.
- The coverage test and the balance check each keep their own 5% family (thread decision Q5), and
  the report says so.

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/validation/_learner_refusals.py:100-133` | remove the dose branch (R-B1); add the sampling-design gap (R-B2) |
| `src/cleverly/learners/_fitting.py` (`fit_learner`) | `units=` keyword, routed like `groups` through `_qualified` |
| `src/cleverly/learners/_training_share.py:68-147` | `_rows(y, groups, units)` with Bernoulli unit thinning; `fit(..., units=None)`; `FORWARDED_DECLARATIONS` through `__getattr__` |
| `src/cleverly/learners/density.py:2100-2114`, the mixed-density fit (`:2288-2332`) | pass `units` |
| `src/cleverly/learners/density_ratio.py:237` | pass `units=unit` |
| `src/cleverly/interventions/joint_density.py:1696` and the categorical factor's fit | pass `units` |
| `src/cleverly/validation/_density_checks.py` (new) | the PIT (mixed CDF, randomized at atoms), the regressor set and basis, `coverage_test` (global `S`, local `T(x0)`, the 199-draw null, the tie break), the one-row-per-cluster selection, the bounded balance functions, the moments on `component_rows`, their sandwich and the Bonferroni-`t` rule, the Hill tail-index warning (`BALANCE_TAIL_INDEX`); pure functions on arrays |
| `src/cleverly/validation/_learner_assessment.py` | the `density` and `ratio_balance` checks; R-B9 and the cluster fold cap in `_overfit_gap_check` (`:640-667`); dose and observation-process entries in `_predictions` (`:544-559`); the swap reading's route sentence; the categorical factor's slopes in `_calibration_check`. No route pin |
| `src/cleverly/validation/nuisance.py` | the vector categorical factor's per-cell `_binary_report` |
| `src/cleverly/assessment.py` | `DiagnosticsFacade.learners` gains the three keywords |
| `src/cleverly/_summary/vocabulary.py` | labels for `density` and `ratio_balance` |
| `tests/docs_map.py:620-623` | add `validation/_density_checks.py` to the learner-assessment area |
| `tests/tiers.py` | the new design test and study modules |

## 4. Tests

Fast tier. Each test of a term that vanishes at the truth carries a nonzero witness or a
deliberate-mutation control that fails when the term is wrong.

T1. **Refusal lifted.** `test_a_continuous_dose_is_refused_until_part_b`
(`tests/unit/test_learner_assessment.py:567-586`) is replaced: on `KINDS["shift"]`, `"band"`,
`"atoms"`, `"policy_means"` and a vector kind, `learners()` runs, the `learners` capability row
is available, and the ladder runs. R-B2 to R-B10 each
raise or report their exact text; `planned_refits` raises R-B2; the plotting-matrix case
`point_tmle_two_phase` (`test_plotting_result_matrix.py:663`) expects the R-B2 refusal for
`learners`.

T2. **Share-1 exactness and the route invariant.** For the scalar density route, the mixed
density, the scalar classifier route, the vector density and vector classifier routes, a
screened treatment learner, a learner with `policy_steps = "omit"` and one with `bin_design`, a
clustered dose fit, an in-sample dose fit with missing outcomes, a dose fit at each intermediate
level, and arm-coded fits with missing outcomes and a missing treatment: a refit through
`_shared_estimator(result, 1.0, s)` reproduces every estimate and SE to `1e-12`, and every refit
of drift, the overfit gap, the swaps and the ladder has `config.ratio_route.route` equal to the
fit's. Mutation controls: without `FORWARDED_DECLARATIONS` the `policy_steps` and `bin_design`
cases differ; setting `ratio = None` on the copied estimator makes the `bin_design` case resolve
the density route on a classifier-resolved fit, and the route assertion fails. Swap case: a
`bin_design` alternative on a classifier-resolved fit runs on the classifier route and its
reading names the unread declaration; on a user-requested classifier route it is reported refused
with the estimator's text.

T3. **Forwarded declarations are complete.** A scan of `src/cleverly/learners/`,
`src/cleverly/interventions/` and `src/cleverly/_ratio_route.py` for `getattr(` reads of a learner
attribute; each name is in `FORWARDED_DECLARATIONS` or in a commented list of names that are not
declarations (`classes_`, `diagnostics_`, `get_params`, ...). Class-level markers read through
constants on `type(learner)` (`getattr(cls, LEARNER_FAMILY_MARKER)` and `DENSITY_MARKER`,
`_support.py:954-957`) are listed as not declarations: they feed support keys, which no learner
check reads (the checks read estimates and SEs), and a share refit's support key is not reported.

T4. **Unit thinning.** On the density route at share 0.5, the refit's out-of-fold density equals
`fit_conditional_density` run on the kept units' rows of each training fold, with the fit's
edges, to `1e-10`; every unit's records are all kept or all dropped. On a `MixedDensity`, the
atom fit and the hazard fit keep exactly `K = {u : keys[u] < 0.5}` restricted to the units each
sees. A screened pipeline treatment learner receives `units` at its final step. Mutation
controls: Part A's label-stratified record draw keeps partial units and fails; the smallest-`k`
rule fails the atom and hazard consistency assertion. Arm-coded draws are unchanged: a pinned
digest of `_rows` for Part A's three cases. Few atom units (review B2 m3): a `MixedDensity` fit
with 3 atom units of 200 at share 0.2, on a seed whose thinning keeps none of them, keeps the
atom unit with the smallest key, fits two classes, and records it in `padded_units`; an empty
kept set keeps the unit with the smallest key; mutation: without the rule the atom fit raises.

T5. **Vector against its scalar reading.** h1 (`tests/unit/test_point_vector_treatment.py:737`)
compares `diagnostics.learners` on both readings, both routes, at `checks=("drift", "density",
"ratio_balance")` with drift's draws fixed at 5: every value equal to `1e-10`. This needs the
dose factor's regressor set and `H` to contain `F` on the vector (an earlier component, or
another component for `H`), as the scalar reading has `F` among its covariates
(`test_point_vector_treatment.py:699-701`); T5 asserts the two readings build the same columns.
Nonzero witness: with the vector's `F` moved by a policy the comparison differs.

T6. **Coverage test.** (a) Level: on 2,000 seeds of i.i.d. uniform `u` independent of a 3-column
`x`, the 5% rejection count lies in its 99% binomial range, `[76, 126]` of 2,000; repeated on an
indicator-only basis, where ties occur, with the tie break (still in range) and with `>=`
(mutation: conservative, below the range's centre on 20,000 seeds). (b) The p-value takes values
in `[1/200, 1]` and, under the null, satisfies `P(p <= k/200) = k/200` for `k = 1, ..., 200` (a
discrete uniform on the grid, review B2 N1; KS against that grid on 2,000 seeds). (c) Power witness, the Thm. 1
case, through `learners()`: on D1 at `n = 1000` with `treatment_covariates` dropping `W2`
(coefficient -0.5 in `mu`, 0.45 of the dose's conditional SD of 1.118 under the reduction), the
global test rejects in at least 0.9 of 60 seeds, while the regression restricted to the declared
`W_g` (mutation) and the intercept-only basis reject at most at their 99% binomial upper bound
for 5%. (d) Randomized PIT on a real `MixedDensity` fitted with the true law's oracle learner and
a 30% atom: uniform (KS over `10^5` draws); mutations `V_i = 1/2` and the CDF without the atom
masses fail. (e) R-B3 on an in-sample dose fit. (f) The basis fallbacks at `n /
20`. (g) R-B10 on a vector factor with atoms.

T7. **Balance identity.** On an exact law (Gaussian dose, shift `delta = 0.5`), the true ratio
gives `phi_bar` within 4 SE of 0 for each default `h`, over `10^5` rows. Mutation controls: (a)
`h(A, W)` on the right side instead of `h(d(A, W), W)` gives `|z| > 20` for `h = t(A~)`, and the
same mutation at `delta = 0` changes nothing, which shows the witness is the shift; (b) the ratio
replaced by 1 fails; (c) **the reduced-ratio blind spot:** a logistic classifier ratio on `(a,
W_g)` passes every moment built on `W_g` alone and fails the moments on the dropped column. (d)
Level at the study's size: on 2,000 oracle data sets of D1 at `n = 1000`, the default test's
rejection count is at most 125 (one-sided, the 99% binomial upper bound for 5%; measured 0.0415,
5.5). (e) A fold-average shift on the exact law with the true fold ratios passes; the mutation
that reads all rows instead of `component_rows` fails the `1` moment. (f) Weighted law with known
weights: the weighted identity holds; unweighted means (mutation) fail. (g) The cluster sandwich
on D1-C exceeds the row sandwich by its design effect within 10%. (h) The tail-index warning, on the
true ratios at `n = 1000`, 200 fixed seeds each: it fires in at least 150 of 200 on `Scale(1.5)`
(measured 0.88, whose 99% binomial lower limit at 200 is 164)
and in at most 2 of 200 on D1's shift ratio (measured 0 of 4,000). Mutation: rev B2's top-row
share at 0.05 fires in fewer than 150 of 200 on `Scale(1.5)` (review B2: 0.069). (i) Vector components on the right side (review B2 m2): on an exact
law with a binary `F` and a vector policy that moves `F` only (sets `F = 1`), the true ratio
passes every moment over `10^5` rows; the mutation that reads the observed `F` in `X~` on the
right side fails the `F` moments (`|z| > 20`).

T8. **Observation processes and clusters.** The overfit gap on an in-sample dose fit with missing
outcomes and on a missing-treatment fit reports R-B9 with `_refit_configuration_refusal`'s message
and refits nothing; mutation: without it, the check reads `failed`. The clustered in-sample fit
with 3 clusters asks for 3 folds. Drift's movement entries (log density, log ratio,
`treatment_observation`, `intermediate`) are exactly 0 at share 1 and nonzero at share 0.5.

T9. **Calibration of the categorical factor.** A vector fit whose cell model is scaled toward
uniform (a miscalibrated cell learner) is flagged by its cell slope; a correct cell model is not
flagged on that seed.

T10. **Plot, summary and docs runtime.** The PIT panel draws; `summary()` carries each check's
`cannot_show`; the new user-guide example on a shift fit runs in the fast tier with cheap
learners.

The capability sweep keeps `learners: {"checks": ("calibration",)}`
(`tests/unit/_capability_sweep_support.py:4272`), so its group stays within `tests/ci-budget.json`.

## 5. Study: `learner-assessment-dose`

Python study on Part A's pattern (`tests/studies/learner_assessment_point.py`, its properties,
rules and design test). It validates the tools, not the learners. Every pipeline is declared
before the pilot reads results, and a pipeline that fails its entry rule is printed as of
unestablished status (Part A's rule), not retuned after the run. Policy `reporting` with gated
rules read by the properties module, failures not accountable (`FAILURE_BOUND = 0`) (thread
decision Q3).

### 5.1 Laws

- **D1** (scalar dose). `W = (W1, ..., W4, B1)`, four standard normal and a fair coin,
  independent. `mu(W) = 0.6 W1 - 0.5 W2 + 0.4 B1 + 0.5 W3 B1`, `A = mu(W) + e_A`, `e_A ~ N(0, 1)`.
  `Y = A (1 + 0.4 W1) - 0.15 A^2 + 0.5 W1^2 + 0.8 W2 W3 + B1 + e_Y`, `e_Y ~ (0.6 + 0.4 |W1|) N(0, 1)`.
  Target `Shift(0.5, cap=None)`; `psi = 0.94 - 0.15 x 2.265 + 1.0 =` **1.60025** (review B1
  checked). The true log ratio `0.5 (A - mu(W)) - 0.125` is linear in `A` and in `mu`'s terms, so
  a logistic classifier on `[a, W1, ..., W4, B1, W3 B1]` represents it exactly, and `E[r^2] =
  exp(0.25) < infinity`.
- **D1-M** (missing outcome). D1 with `logit P(Delta = 1 | A, W) = 1.5 + 0.5 W1 - 0.4 A` (about
  80% observed), MAR; same `psi`.
- **D1-C** (clusters). `G = 200` clusters of 5 rows; D1 plus a cluster covariate `W5_g ~ N(0, 1)`
  entering `mu` as `+0.4 W5` and `Y` as `+0.5 W5`, a cluster dose effect `u_g ~ N(0, 0.5^2)` added
  to `A` (not in `W`), and a cluster outcome effect `v_g ~ N(0, 0.7^2)`. **`psi_C = 1.53875`**
  (review B1 checked).

### 5.2 Pipelines

Cross-fitted (5 folds) `TMLE` unless marked in sample. Status from the direct simulation (`R =
2000` at `n = 1000`; the band rule of `EquivalenceBands`, Part A's entry rules), or by
construction where it is the density's or ratio's.

| pipeline | law | outcome | treatment mechanism | known status |
| --- | --- | --- | --- | --- |
| Q-ok | D1 | Super Learner: degree-2 polynomial `GLM` of `(A, W)` and extremely randomized trees (40 trees, leaf 10) | density route, logistic hazard on `[W, bins]` with pairwise `W` terms | estimator inside its bands (entry); density close but not exact |
| Q-drop | D1 | as Q-ok | density route, Q-ok's learner with `treatment_covariates` dropping `W2` | density equal to the true law given the reduction that drops `W2` (L11 Thm. 1's case); the declared restriction is false. Estimator status printed |
| Q-ratio-ok | D1 | as Q-ok | classifier route, logistic on `[a, W, W3 B1]`, `C = 1e4` | ratio correctly specified |
| Q-ratio-mis | D1 | as Q-ok | classifier route, the same logistic with `treatment_covariates` dropping `W2` (as Q-drop) | reduced ratio (2.3's analogue); balances every function of `W_g`, fails on `W2` |
| Q-ratio-int | D1 | as Q-ok | classifier route, without `W3 B1` | ratio misspecified, subtle; printed only |
| Q-ins | D1 | in sample, random forest outcome | Q-ok's density | SE short: pilot (5.5) mean SE over the spread of `psi` 0.88 on 20 data sets, ladder `rho` median 1.11; status from its direct simulation |
| Q-slow | D1 | `k`-nearest-neighbour outcome, `k = round(n^0.3)` | Q-ok's density | Part A's P-slow entry (i), `R = 2000` at `n = 1000` and `n = 4000` |
| Q-ok-M, Q-ins-M | D1-M | in sample: degree-2 polynomial `GLM` (correct), or random forest | Q-ok's density; missingness logistic main terms (correct) | Q-ok-M inside its bands; Q-ins-M by direct simulation |
| Q-ok-C, Q-ins-C | D1-C | Q-ok's, or in-sample random forest | Q-ok's density | by direct simulation on D1-C |
| oracle | D1, D1-C | none | the true conditional CDF and ratio, fed to `_density_checks` directly | exact level (coverage); measured level (balance) |

### 5.3 Cells, rules and their probabilities (`n = 1000`)

**B1. Coverage tests.** 200 data sets each of Q-ok and Q-drop through `learners(checks=("density",))`;
1,000 oracle data sets through `coverage_test`.

- G1, B1-level: the oracle's 5% rejection count in `[33, 69]` (99% range of `Bin(1000, 0.05)`).
  Exact level with the tie break, so pass probability 0.993 (review B1 measured 43 of 1000 with
  the rev B1 basis).
- G2, B1-sep: Q-drop's count at least 172 of 200 (Clopper-Pearson lower bound at least 0.80) and
  its lower bound above Q-ok's upper bound. Review B1's probe: Q-drop 40 of 40 with the full-`W`
  basis (Clopper-Pearson lower bound 0.91), Q-ok-like 10 of 40. At a true Q-drop rate of 0.95 or
  more and Q-ok at 0.25 the rule passes with probability about 1.00; at 0.90 with 0.973.
- C1, gated to fail: the intercept-only basis (rev B1's global PIT test) on Q-drop's PITs from the
  same runs must fail B1-sep. Review B1: 0 of 40. Probability of failing as required: about 1.
- C2, gated to fail: the regression restricted to the declared `W_g` on Q-drop's PITs must fail
  B1-sep. Review B1: 5 of 40 (0.125, upper bound 0.27). Probability of failing: about 1.
- Printed: Q-ok's rate (the docs quote it), the local tests, Q-drop's PIT histogram, the direct
  simulations.

**B2. Ratio balance.** 200 data sets each of Q-ratio-ok, Q-ratio-mis and Q-ratio-int, and the
balance readings of B1's Q-ok and Q-drop (no new fits); 1,000 oracle data sets.

- G3, B2-level: the oracle's count at most 69 of 1,000 (one-sided; the rule is conservative by
  design). Measured level 0.0415 (5.5), so pass probability 1.000 (0.9965 even at 0.05).
- G4, B2-sep: Q-ratio-mis against Q-ratio-ok, as B1-sep. Measured (5.5, the plan's estimator
  re-implemented on stacked logistic fits): Q-ratio-mis flagged in 200 of 200 (CP lower bound
  0.982) and Q-ratio-ok in 3 of 400 (upper bound 0.022) at the rev B2 rule. Review B1's probe
  through the library's classifier route agrees: 40 of 40 against 0 of 40 (review B2 N2). Pass
  probability about 1.
- C3, gated to fail: the right side read at `h(A, W)` must push the oracle count above 69 (it
  rejects in every data set at `delta = 0.5`). Probability about 1.
- C4, gated to fail: `H` built on `W_g` only must fail B2-sep on Q-ratio-mis (review B1: 0 of 40).
  Probability about 1.
- Printed: the tail-index warning's rate on every fitted ratio of B1 and B2 (Q-ok, Q-drop,
  Q-ratio-ok, Q-ratio-mis, Q-ratio-int; no new fits). The warning was measured only on true
  ratios, and a binned density's ratio near its edges can be heavier-tailed than the truth, so
  this is its false-warning rate on learned ratios whose truth has every moment (review B3 m2).
- Printed: Q-ratio-int's, Q-ok's and Q-drop's rates. The pilot read Q-ratio-int at 5 of 200, the
  null rate: the default `H` holds no product of covariates, so a ratio missing the `W3 B1`
  interaction passes it. The docs say so, and that a user `balance_functions` holding the product
  would see it.

**B3. Dose ladder and drift.** 200 data sets each of Q-ok and Q-ins for the ladder
(`subset_fraction=(0.7, 0.2005)`, 120 refits per rung); 200 each of Q-ok and Q-slow for drift.

- G5, B3-ladder: at the 0.7 rung, count the data sets whose ladder rejects at 5% with `rho > 1`
  (the SE-too-short direction). Q-ins's count's Clopper-Pearson 95% lower bound must lie above
  Q-ok's upper bound. Measured (5.5): Q-ins 33 of 60 (pilot plus review B2), the declared
  Super Learner Q-ok 2 of 50 (pre-study plus review B2). See "Ladder rules after
  the pilot" for why the rule is a separation rule and its pass probability.
- Printed: each rung's rejection rates in both directions with intervals, the mean `log rho`
  and its spread, the small rung, and the direct-simulation SE ratio.
- Drift: readings only, as in Part A. The unit thinning is checked exactly by T4.

**B4. Clusters.** D1-C, `G = 200`.

- G6, B4-ladder: as G5 on Q-ok-C and Q-ins-C, top rung only (`G < 800`). Measured: Q-ins-C 18 of
  40 (pilot plus pre-study), the declared Super Learner Q-ok-C 1 of 40 (pre-study).
- G7, B4-level coverage: the one-row-per-cluster coverage test's count in `[33, 69]` on 1,000
  oracle data sets. Exact null, pass probability 0.993 (review B1: 27 of 600).
- G8, B4-level balance: the cluster-sandwich balance test's count at most 69 of 1,000. Measured
  0.045 on 4,000 (5.5): pass probability 0.9998 at 0.045 (0.99 at the measurement's upper 95%
  bound 0.052).
- C5, gated to fail: the all-rows i.i.d. coverage null must exceed 69 of 1,000. Review B1: 0.133;
  probability of exceeding about 1.
- C6, gated to fail: the row sandwich must exceed 69 of 1,000. Measured 0.091 (5.5): probability
  of exceeding 0.993 (`P(X > 69)`, `Bin(1000, 0.091)`).

**B5. Missing outcome.** D1-M, in sample, 200 data sets each of Q-ok-M and Q-ins-M, ladder
`(0.7, 0.2005)`. G9, B5-ladder: as G5, at the 0.7 rung. Pilot: Q-ins-M 14 of 20, Q-ok-M 1 of 20. Printed: drift of Q-ok-M and the overfit gap's
R-B9 reading (a declaration check pinned by T8, not a rule).

**Ladder rules after the pilot.** Rev B1 copied Part A's floor (Q-ins rejecting in at least
0.80 of data sets). The pilot (5.5) measured the dose pipelines' power at `n = 1000`, top rung,
120 refits: Q-ins 0.45 (CP 95% interval 0.23 to 0.68), Q-ins-C 0.55 (0.32 to 0.77), Q-ins-M
0.70 (0.46 to 0.88). The in-sample random forest makes the dose fit's SE short by about 10 to 25%
(mean SE over the spread of `psi`: 0.88, 0.75, 0.89; Q-ok 1.07, Q-ok-C 0.91, Q-ok-M 1.04, each on
20 data sets). A one-shot ladder at 120 refits detects a 12% SE shortfall about half the time,
so a 0.80 floor would fail for a reason that is the instrument's honest power, not a defect.
Declared now, before any study run (`guide/studies.md`, "Power cells": the floor is the study's
to declare and must be reached before the declaration):

- G5, G6 and G9 are separation rules: the Q-ins pipeline's count of `rho > 1` rejections has a
  CP lower bound above the Q-ok pipeline's upper bound, on 200 data sets each. The rate itself is
  printed with its interval, and the docs quote it as the ladder's measured power against this
  SE shortfall at `n = 1000`; they do not say the ladder catches a short SE reliably.
- **Pre-study and the rule if Q-ok reads high (rev B3, review B2 M2; declared 2026-12-02 at
  02:52 UTC, four minutes after launch (`b-pilot/prestudy/started.txt`), when the first data sets
  had been written but none had been read; the 0.90 threshold and its boundary were computed from
  review B2's data alone).** The pilot's Q-ok and Q-ok-C were polynomial stand-ins; G5
  and G6 compare against the declared Super Learner (5.2). The pre-study runs it at the top rung,
  120 refits, `n = 1000`: Q-ok on D1, seeds 400 to 439, and Q-ok-C on D1-C, seeds 400 to 439
  (`b-pilot/prestudy/prestudy.py`, derived from review B2's `lp.py`, `OMP_NUM_THREADS=1`). Q-ok
  pools review B2's 10 recorded Super Learner data sets on D1 (seeds 301 to 310, `review2/sl_*.jsonl`;
  its timing run on seed 300 was not recorded). No seed collides: the pilot used 100 to 119,
  review B2's Q-ins 200 to 239. Q-ins's rate is the pooled 33 of 60 (pilot plus review B2);
  Q-ins-C's is the pilot's 20 pooled with 20 more data sets run beside the pre-study (seeds 140
  to 159), since 20 left G6's Q-ins-C side loose. Declared rule, for each of G5 and G6
  separately: the rule stays gated if the predictive pass probability at 200 data sets each
  (Jeffreys posteriors on both rates, 40,000 draws, `b-pilot/prestudy/passprob.py`) is at least
  0.90, and the family table carries that probability. Otherwise the rule is printed, not gated:
  both rates with their intervals, and the docs say that the declared valid pipeline itself reads
  `rho > 1` at its rate. With Q-ins at 33 of 60, 0.90 is crossed near a Q-ok count of 14 of 50
  (0.28); this is the "about 0.25" boundary. Q-ok's learner is not changed after the pre-study,
  whichever way it reads, and Q-ins's is not tuned toward a larger gap.
- Whatever the pre-study reads, the docs say that a valid adaptive pipeline can read `rho > 1`
  at Q-ok's measured rate, so a ladder rejection is a reading about the SE, not a finding that the
  pipeline is wrong.
- **Pre-study result (3.1 CPU-h, 03:34 UTC; 5.5).** The declared Super Learner Q-ok read `rho > 1`
  in 0 of 40 pre-study data sets and 2 of review B2's 10, 2 of 50 pooled (CP 0.005 to 0.14),
  median `rho` 0.963. Q-ok-C read 1 of 40 (CP 0.001 to 0.13), median 0.967. The extra Q-ins-C
  seeds read 7 of 20, 18 of 40 pooled (0.29 to 0.62). Predictive pass probabilities: G5 1.000,
  G6 0.999, both above 0.90, so **G5 and G6 stay gated**. The pessimistic corners (each rate at
  its opposite 95% bound) were G5 0.9999 and G6 0.864. To tighten G6's corner, plan review B3 ran
  40 more Q-ins-C data sets (seeds 500 to 539, `prestudy.py`, `ins-C_r5*.jsonl`, 30 CPU-minutes).
  They read 20 of 40, so Q-ins-C pools to **38 of 80** (CP 0.36 to 0.59). G6 is now 1.000
  predictive and **0.995** at the corner (Q-ins-C 0.362 against Q-ok-C 0.132; `passprob.py`
  conventions, 40,000 draws). The added seeds widen only the Q-ins-C side, and the gate rule
  above does not depend on them, since G6 was gated before they ran. G9 is unchanged: Q-ok-M is
  the declared in-sample polynomial GLM, so its pilot was the real pipeline.
- **Rev B4: confirmation on the declared pipelines.** G5 11/20 against 0/40, G6 11/20 against
  1/40, G9 16/20 against 1/20; each predictive pass probability from the confirmation alone is
  at least 0.9998 (rev B4 note at the top).
- G5' stays: the arithmetic check of Part A's cell 2 (the stored SE scaled by 0.8 moves every
  `rho` by exactly 1.25, `plan.md` sec. 5, cell 2), an exactness check with probability 1.

**Primary rows.** Q-ok's shift on 1,000 draws of D1, a sanity row no verdict reads.

**Seeds.** Declared `seed` and `resampling_seed`; every family draws from its own labelled stream
(`tests/studies/evidence/seeds.py`, `stream_seed`).

**Family pass probability (M4).** Gates after the pilot: G1, G2, G3, G4, G5, G5' (exact
arithmetic, probability 1), G6, G7, G8, G9; gated-to-fail controls C1 to C6.

| item | probability of the required outcome | source |
| --- | --- | --- |
| G1 | 0.993 | exact null, binomial |
| G2 | about 1.00 (0.973 at a Q-drop rate of 0.90) | review B1 probe, 40 of 40 |
| G3 | 1.000 | measured 0.0415 on 4,000 |
| G4 | about 1.00 | measured 200 of 200 against 3 of 400 (stacked logistic re-implementation); review B1's library-route probe 40 of 40 against 0 of 40 |
| G5 | 1.000 predictive (0.9999 with Q-ins at its CP lower bound 0.42 and Q-ok at its upper bound 0.14) | Q-ins 33 of 60 against the declared Q-ok 2 of 50 (5.5) |
| G5' | 1 | exact arithmetic |
| G6 | 1.000 predictive (0.995 with Q-ins-C at 0.36 and Q-ok-C at 0.13) | Q-ins-C 38 of 80 against the declared Q-ok-C 1 of 40 (5.5; review B3 added seeds 500 to 539) |
| G7 | 0.993 | exact null |
| G8 | 0.9998 (0.99 at the upper bound) | measured 0.045 on 4,000 |
| G9 | about 1.00 (1.000) | ladder pilot, 14 of 20 against 1 of 20 |
| C1, C2, C3, C4, C5 | about 1 each | probes |
| C6 | 0.993 | measured 0.091 on 4,000 |
| product | **about 0.979** at the measured rates (0.993 x 0.993 x 0.9998 x 0.993 for G1, G7, G8, C6, the rest about 1); about 0.94 if G2, G6 and G8 all sit at their conservative ends at once (0.81 before review B3 widened Q-ins-C) | |

The design test recomputes the product from the declared pilots.

### 5.4 Budget and placement

| part | fits | CPU-h |
| --- | --- | --- |
| direct simulations, `R = 2000` at `n = 1000`: Q-ok, Q-drop, Q-ratio-ok, Q-ratio-mis, Q-ins, Q-slow, Q-ok-M, Q-ins-M, Q-ok-C, Q-ins-C; Q-slow at `n = 4000` | 22,000 | about 9 |
| primary: Q-ok, 1,000 draws | 1,000 | about 0.6 |
| B1 and B2 fits (200 x 5 pipelines) and the oracle tests (no fits) | 1,000 | under 1 |
| B3 ladder readings: 200 x (Q-ok, Q-ins) x 240 refits | 96,000 | about 18 |
| B3 drift: 200 x (Q-ok, Q-slow) x up to 80 refits | 32,000 | about 11 (review B1) |
| B4 ladder readings: 200 x 2 x 120 refits | 48,000 | about 13 |
| B5 ladder readings: 200 x 2 x 240 refits | 96,000 | about 11 |
| smoke | | about 1 |
| total | about 296,000 | **about 64**, plus or minus half (rev B4: measured about 33) |

The ladder cells keep 200 data sets per pipeline: at 100, G6's pass probability at its
pessimistic corner falls from 0.866 to 0.45 (predictive 0.996). Refit times: the pilot's 0.12 to
0.42 s, and the declared Super Learner Q-ok's 131 to 139 s per data set (about 1.1 s per refit,
pre-study, 5.5), both within this table's rate.

Placement (`guide/studies.md`, "Where a study runs"): no R phase. Cloud: four shards of about 16
CPU-h, about 4 h each on 4-core runners plus 1 h to set up, about 5 h to a pushed result. Local:
the Study queue's wait plus 64 CPU-h at the laptop's latest comparable rate. Recommendation:
cloud, unless the local queue can start within an hour without Eric; the brief states both
estimates from the smoke.

### 5.5 Pilots run for rev B2

All on cleverly-tmle `d502d02d`, `OMP_NUM_THREADS=1`. Scripts and outputs are in `b-pilot/`
(`balpilot.py`, `balvar.py`, `balt.py`, `ladderpilot.py`, `ladder_results.jsonl`; rev B3's
`tail/` and `prestudy/`); not study code.

**Balance level and power** (no fits except the stacked logistic ratios; under 5 CPU-minutes).
The true ratio is `exp(0.5 (A - mu) / v - 0.125 / v)`, `v = 1` on D1 and 1.25 on D1-C. Default
`H` is rev B2's bounded set on all of `X` (13 moments on D1, 15 on D1-C).

| setting | data sets | Bonferroni-`t` (rev B2) | Bonferroni-`z`, bounded | Gaussian multiplier bootstrap | studentized Mammen / Rademacher |
| --- | --- | --- | --- | --- | --- |
| D1 oracle, `n = 1000` | 4,000 | **0.0415** | 0.046 | 0.0495 | |
| D1 oracle, `n = 250` | 4,000 / 2,000 | **0.041** | 0.0485 | 0.0575 (4,000); 0.0595 (2,000) | 0.0635 / 0.0625 |
| D1-C oracle, cluster sandwich, `G = 200` | 4,000 / 2,000 | **0.045** | 0.058 | 0.064 (2,000); 0.056 (2,000) | 0.065 / 0.061 |
| D1-C oracle, row sandwich (control C6) | 4,000 / 1,000 | **0.091** | 0.107 | 0.113 | |
| Q-ratio-ok (correct logistic ratio, 5-fold) | 400 / 200 | **3 / 400** | 4 / 200 | 4 / 200 | |
| Q-ratio-mis (ratio without `W2`) | 200 | **200 / 200** | 200 / 200 | 200 / 200 | |
| Q-ratio-int (ratio without `W3 B1`) | 200 | **5 / 200** (0.025; the omitted `W3 B1` term is invisible to the default `H`, which has no product of covariates) | | | |

**Ladder** (cells B3, B4, B5; 58 CPU-minutes on 4 cores, about 15 minutes of wall time). Top
rung 0.7 only, 120 refits per data set, 20 data sets per pipeline, `Shift(0.5, cap=None)` on the
density route with a logistic hazard, `n = 1000` (`G = 200` on D1-C), through
`refute(..., tests=("subset",))` with Part A's dose refusal lifted in the script. Q-ok stand-ins
used a degree-2 polynomial `LinearRegression` outcome (the true basis) instead of the Super
Learner, to fit the budget: cross-fitted on D1 and D1-C, in sample on D1-M (as Q-ok-M). The Q-ins
pipelines used `RandomForestRegressor(n_estimators=50)` in sample.

| pipeline | law | `rho > 1` rejections (CP 95%) | `rho < 1` rejections | mean `log rho` (SD) | median `rho` | mean SE / SD of `psi` | s per data set |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Q-ok stand-in | D1 | 0 / 20 (0 to 0.17) | 3 / 20 | -0.057 (0.109) | 0.951 | 1.07 | 22.0 |
| Q-ins | D1 | **9 / 20** (0.23 to 0.68) | 0 / 20 | 0.115 (0.073) | 1.110 | 0.88 | 27.3 |
| Q-ok-C stand-in | D1-C | 0 / 20 (0 to 0.17) | 1 / 20 | -0.024 (0.073) | 0.997 | 0.91 | 36.6 |
| Q-ins-C | D1-C | **11 / 20** (0.32 to 0.77) | 0 / 20 | 0.121 (0.061) | 1.134 | 0.75 | 50.4 |
| Q-ok-M | D1-M | 1 / 20 (0 to 0.25) | 3 / 20 | -0.020 (0.089) | 0.974 | 1.04 | 14.6 |
| Q-ins-M | D1-M | **14 / 20** (0.46 to 0.88) | 0 / 20 | 0.176 (0.075) | 1.179 | 0.89 | 24.3 |

Rejection is the two-sided chi-square test on `(k - 1) rho^2` at 5% (the library's
`statistic_pvalue`, which the script's own computation reproduced to 1e-12), split by the side of
`rho`. The "mean SE / SD of `psi`" column is a 20-data-set reading, so each value is uncertain by
about 16%: it corroborates the ladder's direction and is not a direct simulation. Q-ok's three
`rho < 1` rejections include one data set (seed 105) whose SE was 0.118 against a median 0.072, a
conservative reading. The `psi` means are 1.612, 1.589, 1.603 and 1.572 on D1 and D1-M (truth
1.60025) and 1.562 and 1.542 on D1-C (truth 1.53875).

**Pre-study (rev B3, review B2 M2): the declared Super Learner Q-ok and Q-ok-C.** 3.1 CPU-h on
4 cores shared with another job, 02:48 to 03:34 UTC, `OMP_NUM_THREADS=1`. Settings as the ladder
pilot above, with Q-ok's declared outcome: a `SuperLearner` of a degree-2 polynomial
`LinearRegression` and `ExtraTreesRegressor(40 trees, min_samples_leaf=10)`, 3 inner folds,
cross-fitted with 5 folds (review B2's `lp.py`, pipeline `oksl`). Outputs, checkpointed one line
per data set: `b-pilot/prestudy/*.jsonl`, `summary.txt` (from `summary.py`), `passprob.py`. The
rule applied to these numbers was declared in 5.3 before any was read.

| pipeline | law, seeds | data sets | `rho > 1` rejections (CP 95%) | `rho < 1` | median `rho` | mean `log rho` (SD) | mean SE / SD of `psi` | s per data set |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q-ok (Super Learner), pre-study | D1, 400 to 439 | 40 | 0 (0 to 0.09) | 4 | 0.959 | -0.041 (0.073) | 1.21 | 131 |
| Q-ok (Super Learner), review B2 | D1, 301 to 310 | 10 | 2 (0.03 to 0.56) | 0 | 0.995 | +0.016 (0.089) | 1.19 | 139 |
| Q-ok (Super Learner), pooled | D1 | **50** | **2** (0.005 to 0.14) | 4 | 0.963 | -0.030 (0.079) | 1.22 | 133 |
| Q-ok-C (Super Learner) | D1-C, 400 to 439 | **40** | **1** (0.001 to 0.13) | 3 | 0.967 | -0.028 (0.075) | 0.87 | 137 |
| Q-ins-C, extra seeds | D1-C, 140 to 159 | 20 | 7 (0.15 to 0.59) | 0 | 1.115 | +0.109 (0.047) | 0.79 | 26 |
| Q-ins-C, review B3 seeds | D1-C, 500 to 539 | 40 | 20 (0.34 to 0.66) | 0 | 1.128 | +0.124 (0.058) | 0.91 | 45 |
| Q-ins-C, pooled | D1-C | **80** | **38** (0.36 to 0.59) | 0 | 1.124 | +0.119 (0.056) | 0.84 | 41 |

Review B2's Q-ins, 24 of 40 on seeds 200 to 239, pools with the pilot's 9 of 20 to 33 of 60 (0.42
to 0.68). The declared Q-ok sits between the stand-in (median `rho` 0.951) and review B2's first
ten data sets (0.995). Its `rho > 1` rate is near the nominal one-sided 0.025, and its SE is, if
anything, long (1.21 of the spread of `psi`, a 50-data-set reading). The direct simulations of 5.4
(`R = 2000`) give each pipeline's status before the declaration.

## Thread decisions on the open questions (2026-12-02)

- Q1: yes. Zhao et al. gets a `sources.md` entry before the review closes; the plan review reads arXiv 2102.10473v6 first-hand if the cloud reaches it, else the read goes to the local research thread. Czado et al. (2009) goes to the local research thread.
- Q2: Part D owns two-phase and case-control fits; Part B ships refusal R-B2.
- Q3: `reporting` with gated rules, as Part A.
- Q4: the density checks stay out of `nuisance_models()` in Part B.
- Q5: the coverage and balance tests each keep their own 5% family, stated as such in the report.
