# X130 Learner-assessment tools: Part B plan

Rev B1, 2026-12-02. Plan only; no library code is changed by this revision.

Code is cited at cleverly-tmle main `f87df5c7` (the working tree read was `d502d02d`, which
changes only `docs/user-guide/methods-learners.md`). Part A's plan is `plan.md` rev 32; where
this file and `plan.md` sections 1, 2.5.2, 3 to 8 disagree about Part B, this file governs.
Sources: `sources.md`, `sources-local.md`, and the survey's record `survey.md` sec. 1 (L11) with
its first-hand check in `split-review.md` ("What was checked and holds"). Section 0 says exactly
what is cited and lists what is unread.

**Framing (Eric, 2026-11-30).** The three principles of `plan.md` hold unchanged: users bring
their own nuisance estimators, own their validation, and the library provides the tools. Every
Part B check reads the user's fitted pipeline, says what it found and what it cannot show, and
never prints that a learner or density is adequate. TMLE estimators only (`guide/decisions.md`,
2026-11-30). No estimator is added, and no learner is recalibrated.

**What Part B is.** Four things, one cleverly-tmle PR:

1. Lift Part A's continuous-dose refusal, so `result.diagnostics.learners()` and the subsample
   ladder run on point `TMLE` fits of a continuous dose, alone or as a component of a vector
   treatment. This needs three refit fixes found while planning (section 2.1): the share of a
   density or ratio fit is drawn over units, not over expanded records; the share wrapper
   forwards the learner declarations the dose code reads; and every refit pins the fit's
   resolved ratio route.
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

### Cited, with where the reading is recorded

| ref | source | locator | recorded read in | what Part B takes |
| --- | --- | --- | --- | --- |
| [7] | Politis and Romano 1994, *Ann. Statist.* 22(4) | Thm. 2.1, Remark 2.1, Cor. 2.1, sec. 2.4 | `sources-local.md` sec. 1 | the ladder's two regimes, unchanged from Part A; the unit of a clustered subsample is the cluster |
| [10] | Gneiting, Balabdaoui, Raftery 2007, *JRSSB* 69(2) | Def. 1(a), sec. 3.1, Thm. 2; Section 1 (Hamill's forecaster) | `sources-local.md` sec. 4 | a uniform PIT is necessary, not sufficient, for a correct forecast; the forecast must be issued before the observation, so only out-of-fold densities are tested; the PIT histogram is kept as a picture |
| L11 | Zhao, Dalmasso, Izbicki, Lee, "Diagnostics for conditional density models and Bayesian inference algorithms" (UAI 2021), arXiv 2102.10473v6 | Thm. 1; Thm. 2 and Cor. 1; Alg. 1; Alg. 3 and the statistic `S` | `survey.md` sec. 1 row L11 ("read"), and `split-review.md` lines 44-48, read first-hand by the split review. **Not in `sources.md` or `sources-local.md`** | Thm. 1: a model equal to the true conditional law given a reduction `g(w)` has a uniform PIT, so a global PIT test passes it at every `n`; Thm. 2 and Cor. 1: local calibration holds iff `r_alpha(w) = P(PIT <= alpha | w) = alpha` for every `alpha`; Alg. 1 and 3: regress `1{PIT < alpha}` on `w`, statistic `S` the mean over rows of the squared deviation of the fitted `r_alpha` from `alpha`, null by Monte Carlo, redrawing `U ~ U(0, 1)` independent of `w` and refitting the regression, on test data not used to fit the density |

Everything else in this plan that has no reference is marked **[derivation]**: the balance
identity of a policy ratio (section 2.3), the randomized PIT at a declared atom (section 2.2.1),
the one-row-per-cluster null (section 2.2.3), the unit-key share draw (section 2.1) and the size
arguments of section 5. Each is short and is restated in `validation-methods.md` with its
conditions, so the reviewer can check it without a source.

### Unread sources (for the local research thread)

1. **Zhao et al. (L11), as a `sources.md` entry.** The survey and the split review read it, but
   the row's source files do not record it. The plan cites only the locators above. Wanted: an
   entry in `sources.md` (cloud; arXiv is reachable) giving the version and these locators, so
   the row's source record is complete before Part B's review. Also unread at any record: L11
   sec. 3.1 (how power depends on the regressor), which the survey's T2 row quotes but its L11
   row does not list. Part B does not rely on it; its regressor choice (section 2.2.2) is argued
   on its own terms and measured.
2. **Czado, Gneiting and Held (2009), "Predictive model assessment for count data",
   *Biometrics* 65(4).** The usual citation for the randomized PIT of a discrete or mixed
   forecast. Part B uses the randomized PIT at a declared dose atom and states it as its own
   derivation (section 2.2.1); a read would let the docs cite it.
3. **Díaz, Williams, Hoffman and Schenck (2023), sec. 5.4**, and **Díaz Muñoz and van der Laan
   (2011)**. The code cites both for the classifier ratio (`learners/density_ratio.py:1-31`) and
   the binned density (`learners/density.py:31`). Part B takes no claim from them: the balance
   identity holds for any ratio estimator (section 2.3). Listed because a reviewer may ask.
4. **Any source on PIT diagnostics under within-cluster dependence.** None was searched. Part B's
   one-row-per-cluster rule is a derivation that needs no source; a source could offer a more
   powerful clustered null.

## 1. Scope

### 1.1 Which point fits use a dose (from the code)

`CausalData.has_arms` is `treatment_kind == "discrete"` (`data/causal_data.py:1272-1281`), so a
fit "with a continuous dose" is `treatment_kind in ("continuous", "vector")`. On such a fit:

- **Methods.** Only `TMLE` and its presets fit a dose. `DRTMLE` refuses it
  (`estimators/drtmle.py:1730-1731`, `:1760-1761`), and `CTMLE` refuses it
  (`estimators/ctmle.py:4334-4344`). So Part B's dose structures are all `TMLE` fits.
- **Targets.** A modified treatment policy (`policies=[...]`: `Shift`, `Scale`,
  `ModifiedPolicy` with pieces, caps, bands, randomizers, fold-tuned and fitted policies), and on
  a scalar dose a dose MSM (`msm=MSM.linear(doses=...)`). A fixed-dose arm mean is refused as not
  pathwise differentiable (`estimators/tmle.py:6410-6434`). A vector treatment admits joint
  policies only (`tmle.py:6381-6393`).
- **Mechanism routes** (`estimators/_nuisance.py:2726-2812`; the route rule is
  `_ratio_route.py`):

| route | when | stored mechanism | fitted by |
| --- | --- | --- | --- |
| scalar density | scalar dose, `ratio="density"` or resolved so (`_ratio_route.py:1-10`) | `nuisance.density`, a `ConditionalDensity` (or `MixedDensity` with `dose_atoms`), out of fold at every row and bin (`_nuisance.py:796-800`) | `fit_conditional_density` / `fit_mixed_density`: one binary classifier on a long `(unit, bin)` expansion (`learners/density.py:1-30`, `:2100-2114`) |
| scalar classifier | scalar dose with `policies=` and the classifier route | no density; `nuisance.policies.ratio` `(n, C)` | `classifier_ratio`: one classifier on two stacked copies of the units (`learners/density_ratio.py:1-31`, `:216-238`) |
| vector density | vector, route not `"classifier"` | `nuisance.policies.joint`, a `JointDensityParts`: per-dose `ConditionalDensity` at its observed design and the categorical factor `cell_probabilities` (`interventions/joint_density.py:633-667`) | the chain rule (`interventions/policy.py:4784-4800`, `joint_density.py:1696`) |
| vector classifier | vector with the classifier route | `nuisance.policies.ratio` | `classifier_ratio` on the vector design |

On every policy fit, `PolicySet.ratio[:, c]` is `h_c(A_i, W_i)`, the untruncated out-of-fold
ratio at the observed treatment, and `PolicySet.shifted[:, c]` is `d_c(A_i, W_i)`
(`interventions/policy.py:4291-4306`). Those two arrays are all the balance check needs.

### 1.2 Which observation-process and cluster structures exist (from the code)

Probed at `f87df5c7` with `TMLE(policies=[Shift(0.5, cap=None)])` on a scalar dose, both routes
(scratch script, not kept):

| structure | arm-coded point fit | dose fit |
| --- | --- | --- |
| missing outcome (`delta=`) | in sample and cross-fitted (the two audited X53 contracts) | **in sample only**: a cross-fitted policy target with missing outcomes is refused, X53 (`estimators/tmle.py:5110-5129`) |
| missing treatment (`treatment_delta=`) | in-sample `TMLE` and `DRTMLE`, in-sample per-arm OAT `CTMLE` (`data/causal_data.py:2515-2526`) | **does not exist**: refused at data construction, `INVALID_DECLARATION` (`causal_data.py:2527-2535`) |
| intermediate (`intermediate=`) | one result per level | one result per level, in sample and cross-fitted (missingness beside it is X53) |
| clusters (`id=`) | runs; folds by cluster | runs on both routes; folds by cluster |
| two-phase, case-control designs | runs today under Part A, unvalidated | two-phase reaches the density's `fit_mask` (`_nuisance.py:2690-2700`) |

Part A refuses none of these rows except the dose column (`validation/_learner_refusals.py:129-132`):
`learners()` already runs on arm-coded fits with missing outcomes, missing treatments,
intermediates, clusters and sampling designs. Its study read none of them.

### 1.3 What ships in Part B

| structure | `learners()` checks | ladder | density checks |
| --- | --- | --- | --- |
| scalar dose, density route (policy or dose MSM) | all, with the refit fixes of 2.1 | yes | coverage tests on `nuisance.density`; balance on each policy component (not on a dose MSM) |
| scalar dose, classifier route | all, with 2.1 | yes | balance; the coverage tests are refused (no density was fitted) |
| vector, density route | all, with 2.1 | yes | coverage tests per dose factor; balance per component; the categorical factor joins the calibration family |
| vector, classifier route | all, with 2.1 | yes | balance; coverage tests refused |
| dose + missing outcome (in sample) | calibration, drift (in-sample note), swaps; overfit gap refused with the estimator's X53 text (2.4) | yes | as the route; the PIT and balance read every row (the treatment is always recorded) |
| dose + intermediate, per level | all | yes | as the route |
| arm-coded + missing outcome, missing treatment, intermediate | as Part A, with the overfit-gap fix of 2.4 | yes | none (no dose) |
| clustered, either treatment kind | all; the overfit gap's fold cap fixed (2.4); drift draws whole clusters | yes, over clusters | coverage tests on one row per cluster (2.2.3); balance with the cluster sandwich |
| two-phase or case-control | refused (2.5) | refused | refused |

### 1.4 What is refused, with exact text

Every refusal is a `Refusal` from `_learner_refusals.py` or a `LearnerCheck` with
`status="refused"`, and `planned_refits` raises the same record (Part A's rule, `plan.md` sec. 4
test 17).

R-B1. **Removed:** the continuous-dose gap, `_learner_refusals.py:126-132` ("`<what>` refuses a
fit with a continuous dose: the learner tools for a continuous dose are Part B of X130."). The
`learners` capability row follows, since it resolves through `learner_tools_refusal`.

R-B2. Sampling designs (new; see 2.5 and open question Q2). `learner_tools_refusal` returns
`IMPLEMENTATION_GAP`, roadmap X130, on a point fit with `data.two_phase` or `data.case_control`:
"`<what>` refuses a fit with a sampling design (two-phase or case-control): the share refits and
the subsample reference treat the rows as draws from one law, and no derivation in X130 covers a
design that fixed which rows were measured or sampled." Alternative: "Read the out-of-fold
nuisance fits with diagnostics.nuisance_models()." It covers `learners()`, the tuple
`subset_fraction` and the capability row; the scalar `subset` keeps running as today.

R-B3. Coverage tests on an in-sample density (a check status, not a raise): "Refused: the
density was fitted in sample, on the rows it would be tested on, so its PIT values are not
uniform even when the density is right ([10] sec. 3.1 takes each forecast as issued before its
observation). The PIT histogram is drawn with no test; cross-fit the fit to test it."

R-B4. Coverage tests on a classifier-route fit: "Refused: the fit estimated each policy's
density ratio by classification (ratio='classifier') and fitted no dose density, so there is no
conditional distribution to transform. The ratio balance check reads the ratio."

R-B5. Balance on a fit with no policy (a dose MSM): "Refused: the fit declares no modified
treatment policy, so it has no density ratio to balance. The coverage tests read the fitted
density."

R-B6. Coverage tests on a clustered fit with fewer than `COVERAGE_MIN_CLUSTERS = 100` clusters:
"Refused: on a clustered fit the coverage test reads one row per cluster, so that its Monte Carlo
null holds, and `<G>` clusters are fewer than the 100 it needs. The PIT histogram of every row is
drawn with no test." The 100 is a declared constant, not a theorem: below it the regression of
2.2.2 has under 20 rows per column at its smallest basis.

R-B7. Coverage tests on a weighted dose fit (`data.is_weighted`): `IMPLEMENTATION_GAP`, roadmap
X130 (B2): "Refused: a weighted fit's density describes the weighted law, and the coverage
test's null treats each row as one draw from the law the density describes; no derivation here
covers observation weights. The PIT histogram is drawn with the weights." The balance check runs
on weighted fits (2.3 gives the weighted identity).

R-B8. Density checks requested by name on an arm-coded fit: "Refused: the treatment is
arm-coded, so its mechanism is a probability per arm, which the calibration check reads; the
density checks read a fitted dose density or ratio." The default `checks=None` does not request
them there.

R-B9. Overfit gap whose other mode the estimator refuses before fitting (2.4): "Refused before
any refit: the `<cross-fitted or in-sample>` refit is refused by the estimator: `<the
estimator's own refusal message>`". This covers the X53 refusal of a cross-fitted dose fit with
missing outcomes and the in-sample-only missing treatment.

Unchanged: the non-TMLE `API_REDIRECTION` and the Part C and D gaps of `_learner_refusals.py`.

### 1.5 Out of scope

- The learned plasmode and every learned-law piece (Part A3).
- `dose_response` and longitudinal continuous nodes: the coverage test reaches them in Parts D
  and C (`progress.md`, "For the Part B, C and D plan revisions").
- Any cut-off that turns a check into "adequate", and any recalibration of a density or ratio
  (an estimator change; `survey.md` sec. 4.3).
- Surfacing the density checks in `nuisance_models()` (open question Q4).

## 2. Theory and design

### 2.1 Refits on a dose fit: three fixes

Part A's drift wraps each role learner in `_TrainingShare` (`learners/_training_share.py:39-147`)
through `_shared_estimator` (`validation/_learner_assessment.py:375-424`), with the treatment
learner wrapped as a classifier (`:354-359`, `:398-406`). Three things break on a dose fit.

**F1. The share is drawn over records, not units, on the density route.** `_TrainingShare._rows`
(`_training_share.py:68-98`) draws by group when `groups` reaches it, and otherwise within each
class of the target. The density route passes `groups` only on a clustered fit
(`density.py:2113`), and its target is the long expansion's 0/1 hazard label. A probe at
`f87df5c7` (scalar shift, `n = 600`, 3 folds, share 0.5) showed the wrapper receiving 4,117
records from 400 training units and keeping 2,059 records stratified by label: some of each
unit's bin records are kept and others dropped. That is not "the learner loses half its training
units", the quantity drift defines (`plan.md` sec. 2.3): records of one unit are dependent, so
thinning records keeps more information than dropping units, and the drift understates the
remainder's change. The classifier route is already right: it passes `groups=unit` always
(`density_ratio.py:198`, `:237`), so the wrapper drew 200 of 400 units with both copies. With
`id=` both routes drew 40 of 80 clusters.

Fix **[derivation of invariance below]**:

- `fit_learner` (`learners/_fitting.py`) gains a keyword `units: IntArray | None`, the data unit
  index of each training record, forwarded only to a learner whose `fit` names `units`, as
  `groups` is today. Only `_TrainingShare` names it, so no other learner sees a change.
- Every fit inside a dose mechanism passes `units`: the hazard fit of `fit_conditional_density`
  (`units=rows[source]` beside `density.py:2113`), the atom and hazard fits of
  `fit_mixed_density`, each factor of the chain rule (`joint_density.py:1696`, including the
  categorical factor), and `classifier_ratio` (`units=unit`, beside the existing `groups=unit`).
- `_TrainingShare._rows(y, groups, units)`: `groups` first (Part A's rule, unchanged); else, with
  `units`, the **unit-key draw**: `keys = default_rng(seed).random(max(units) + 1)`, keep the
  `ceil(share * m)` distinct units of the `m` present with the smallest `keys[u]`, and return all
  records of the kept units in order; else Part A's row draw, unchanged.
- Invariance: a PCG64 stream's first `j` doubles do not depend on how many are requested, so
  `keys[u]` depends only on `(seed, u)`. Two learners that see the same training units keep the
  same units, however each expands them. That makes one density's atom part and hazard part, and
  a vector's dose factor and its scalar reading, train on one unit subset by construction rather
  than by coincidence.
- Arm-coded fits never pass `units`, so Part A's draws, and its registered study, are unchanged.

**F2. The wrapper hides the learner declarations the dose code reads.** The dose code reads
attributes of the treatment learner: `policy_steps` (`density_ratio.py:81`), `bin_design`
(`density.py:1440-1441` for the index-only design; `_ratio_route.py:89-90` for the route rule),
and `isinstance(learner, ScreenedLearner)` (`learners/screeners.py:629`). `_TrainingShare` is a
`BaseEstimator` with four parameters, so `getattr(wrapper, "policy_steps")` is `None`. Under a
share refit a learner that omits policy steps would receive step columns, an index-only learner
would receive the dense design, and so a share-1 refit would not reproduce the fit. This is the
likeliest cause of the CI finding recorded at rev 28 ("a vector fit and its scalar reading
drawing different share subsamples"): the h1 test's treatment learner is `_NoStepsLogit`
(`tests/unit/test_point_vector_treatment.py:664-667`) and its scalar reading holds a capped
shift, which has step columns. A probe at `f87df5c7` on h1's own pair (`_sample_fits`,
`test_point_vector_treatment.py:670-705`) found the share draws of the dose factor identical on
both readings and both routes, and the vector density route making 18 more draws (the `F | W`
factor); the saturated law gives 0.492 either way, so the pair cannot show a design change.
Part B does not claim to have reproduced the CI failure; the fixes and test T2 close every cause
found.

Fix: `_TrainingShare` forwards a declared tuple `FORWARDED_DECLARATIONS = ("policy_steps",
"bin_design")` through `__getattr__` to the wrapped learner. A test (T3) scans `learners/`,
`interventions/` and `_ratio_route.py` for `getattr(<learner>, "<name>"` reads and fails when a
name is neither forwarded nor listed as not a declaration. The wrapper is applied inside the
screen (`screened_learner` wraps the role learner after `_shared_estimator` has wrapped it,
`_nuisance.py:2707`), so `learner_for_rows` still sees the `ScreenedLearner`; T2 pins it with a
screened dose fit. `_sparse_route` keys on `type(learner) is LogisticRegression`
(`density.py:1448-1466`), so a wrapped liblinear learner gets the dense design; its docstring
states the two inputs give the same model bit for bit, so this changes memory, not results, and
is left.

**F3. A refit re-resolves the ratio route.** `ratio=None` is resolved per fit
(`_ratio_route.py:1-10`) from the learner (`bin_design`) and `density_bins`. A swap to a learner
that declares `bin_design`, or a wrapped learner before F2, can move a refit to the other route,
so the check would read a different estimator. Fix: drift, the overfit gap and the swaps copy the
fit's resolved route (`result.config.ratio_route.route`) into the refit estimator's `ratio`. A
swap whose alternative the pinned route refuses (for example `ratio="classifier"` beside a
learner that declares `bin_design`, `_ratio_route.py:93-128`) reports that alternative as
refused with the estimator's text and keeps the others. The ladder refits through `refute`
(`_bandless`, `validation/refute.py:5117-5133`) with the fit's own learner, which resolves the
same route, so it needs no pin; T2 checks it.

**What each check refits on a dose fit:**

| check | refits | notes |
| --- | --- | --- |
| calibration | none | the outcome slope (Part A); a vector fit's categorical factor adds one tested slope per cell (one-vs-rest `_binary_report` on `cell_probabilities`) to the Bonferroni family |
| density (coverage tests, PIT) | none | reads `nuisance.density` or `joint.densities`; 199 Monte Carlo null draws of a linear smoother (2.2.2), seconds at `n = 10^5` |
| ratio balance | none | reads `policies.ratio` and `policies.shifted` |
| overfit gap | 1 | route pinned |
| drift | 10 to 80 (plus 1 for an unseeded fit) | unit-key share for the density and ratio fits; Part A's draw for the outcome, missingness and intermediate learners; route pinned. Movement adds `log density` at the observed dose and each policy's ratio at the observed dose (RMS change) to `_predictions` (`_learner_assessment.py:544-559`), which today reads no dose mechanism |
| swaps | 3 per alternative plus 3 | route pinned; `GLM()` as the treatment learner is a logistic hazard or label classifier |
| subsample ladder | 240 (120 below 800 units or clusters) | `refute` path, unchanged |

Pilot timing at `f87df5c7` (scalar shift on law D1 below, 5 folds, logistic treatment learner):
0.40 to 0.51 s per fit on the density route at `n = 1000` (20 bins) and 3.2 to 3.7 s at
`n = 4000` (32 bins); 0.04 to 0.22 s and 0.06 to 0.51 s on the classifier route. Drift on a
density-route fit at `n = 1000` therefore costs up to about 40 s, and the ladder about 2 min.

### 2.2 The coverage tests (replacing the global PIT test of `plan.md` sec. 2.5.2)

#### 2.2.1 The PIT

For each out-of-fold dose density `g_hat(. | x)` and row `i`, `u_i = F_hat(A_i | x_i)`, read as
`mass_between(lower edge, A_i)` of the stored `ConditionalDensity` (`density.py:1180-1199`).
`x_i` is the density's conditioning design: the mechanism covariates on a scalar fit, and on a
vector fit the factor's own design (earlier components and covariates), one PIT per dose factor
from `joint.densities`.

- **Declared atoms** (`MixedDensity`, `density.py:1291-1435`): **[derivation]** at a row whose
  dose is an atom `a`, `u_i = F_hat(a- | x_i) + V_i p_hat(a | x_i)` with `V_i ~ U(0, 1)` drawn from
  the check's seed; elsewhere `u_i = F_hat(A_i | x_i)`. If the mixed law is the true one,
  `P(u <= t | x) = t` for every `t`: below the atom's interval the event is `A < a` and the
  continuous part, inside it the uniform splits the atom's mass linearly. Czado et al. (2009) is
  the usual citation and is unread (section 0).
- **Repeats.** A repeated fit is read on its first draw, as `nuisance_diagnostics` reads it
  (`validation/nuisance.py:931-934`), and the reading says so.
- **What uniformity means.** If `g_hat` is the true conditional density, the `u_i` are i.i.d.
  `U(0, 1)` and independent of `x_i` (L11 Thm. 2 and Cor. 1 give the converse at the level of
  `r_alpha`). A uniform PIT histogram is necessary, not sufficient ([10] Section 1, Thm. 2), and
  L11 Thm. 1 shows what it misses: a density equal to the true law given a reduction `g(x)`, for
  example one that ignores a covariate, has an exactly uniform marginal PIT at every `n`. That is
  why the marginal uniformity test is dropped and the histogram is kept only as a picture.

#### 2.2.2 The global test (L11 Alg. 3) and the local test (L11 Alg. 1)

- **Grid.** `alpha` in `ALPHAS = (0.1, 0.2, ..., 0.9)`.
- **Regressor.** A least-squares linear smoother on a fixed basis `B(x)`: an intercept, a cubic
  B-spline of each continuous column with 4 interior degrees of freedom
  (`SplineTransformer(n_knots=3, degree=3)` without its constant column), and indicators of each
  binary or categorical column (one level dropped). If the basis has more than `n / 20` columns,
  it falls back to the intercept and the standardized linear terms, and above `n / 20` again to
  the intercept and the leading `floor(n / 20) - 1` principal components of the standardized
  columns. `r_hat_alpha = H 1{u < alpha}`, with `H` the hat matrix of `B`.
  - Why this regressor. L11 lets the regressor be any regression method, and the Monte Carlo null
    is exact for any of them (below). A linear smoother makes each null draw one product with a
    fixed `H` (a QR factorization once), so 199 draws times 9 levels cost seconds even at
    `n = 10^5`; a boosted classifier would cost minutes to hours per call at that size. The
    additive spline basis has power against miscalibration that varies smoothly with any single
    covariate, which is the Thm. 1 case (an omitted or mis-shaped covariate effect). It has little
    power against a departure that lives only in an interaction, and the reading says so. A user
    who wants another regressor passes `coverage_basis=` (a callable `x -> B(x)`).
- **Statistic.** `S = (1/n) sum_i (1/9) sum_alpha (r_hat_alpha(x_i) - alpha)^2` (L11 Alg. 3).
- **Null and p-value.** Draw `M = COVERAGE_NULL_DRAWS = 199` vectors `U*` of i.i.d. `U(0, 1)`,
  independent of `x`, refit with the same `H`, and take `p = (1 + #{S* >= S}) / (M + 1)`. With
  `M = 199`, `0.05 (M + 1) = 10` is an integer, so the test at 5% has level exactly 0.05 when the
  `u_i` are i.i.d. uniform and independent of `x` (ties have probability zero). The null is
  exact whatever the regressor, because the same procedure is applied to the observed and the
  null data. A test on out-of-fold PITs meets L11's requirement that the test data were not used
  to fit the density, as `split-review.md` records for Alg. 1 and 3.
- **Local tests (L11 Alg. 1).** `T(x0) = (1/9) sum_alpha (B(x0)' beta_hat_alpha - alpha)^2` at
  evaluation points `x0`, with the same null draws. Default points: the three rows nearest the
  10th, 50th and 90th percentiles of the first principal component of the standardized
  conditioning design, so the reading says where along the main axis of the covariates the
  density is off. `density_points=` (a frame of covariate rows) replaces them. Their p-values are
  Bonferroni-adjusted over the points, printed as where to look, and never set `flagged`.
- **Reading.** `flagged` is `True` when the global test rejects at 5%, `False` otherwise. A vector
  fit tests each dose factor and adjusts by Bonferroni over the factors. The reading prints `S`,
  its p-value, the basis used, the local `T(x0)` with adjusted p-values, and the PIT histogram (10
  bins) as a picture. `cannot_show`: "A density can pass and still be wrong in a direction this
  regression cannot see (an interaction), and the test's null is exact calibration of the fitted
  density, which a learned density never meets: at a large n almost any learned density is
  rejected, and at a small n a poor one may pass. A rejection says the fitted density is
  miscalibrated given the covariates by more than this n can hide; whether that moves the
  estimate is what drift and the swaps read."
- **Size for a learned density.** The null is exact for the true density, not for a fitted one.
  A consistent fitted density has PIT departures of the order of its own error, shared by every
  held-out row of a fold, so the realized rejection rate of a reasonable pipeline exceeds 5% by
  an amount no theorem here gives. The study measures it for Q-ok (cell B1) and the docs quote
  it; no rule is gated on it.

#### 2.2.3 Clustered fits **[derivation]**

On a clustered fit, rows of one cluster can share a cluster-level dose effect the covariates do
not hold. Their PITs are then marginally uniform given `x` but dependent, and an i.i.d. null
understates the spread of `S`. Part B therefore tests one row per cluster: the check's seed
picks one row of each cluster, and the test runs on those `G` rows, which are independent when
clusters are. The null is again exact. The cost is power (`G` rows instead of `n`); with fewer
than 100 clusters the test is refused (R-B6). Cell B4 measures the level of this rule and the
inflation of the all-rows i.i.d. null on a law with a cluster dose effect.

### 2.3 The balance identity of a policy ratio **[derivation]**

Let `d_c` be one deterministic component of a declared policy (a randomized policy contributes
one component per randomizer value; `PolicySet` stores them so, `policy.py:4278-4283`), `g` the
law of `A` given `W`, and `g^{d_c}` the law of `d_c(A, W)` given `W`. If `g^{d_c}` is absolutely
continuous with respect to `g` (the support conditions the fit already checks before any learner,
`tmle.py:6395-6403`), then for every bounded `h`, by a change of variables,

`E[r_c(A, W) h(A, W)] = E[h(d_c(A, W), W)]`, with `r_c = g^{d_c} / g`.

This needs no invertibility of `d_c` (piecewise policies included) and holds for a vector `A`.
It holds for the estimated ratio only if `r_hat_c = r_c`, so it is a necessary check of the
ratio, whichever route estimated it.

- **Moments.** `phi_{c,h,i} = r_hat_c(A_i, W_i) h(A_i, W_i) - h(d_c(A_i, W_i), W_i)`, from the
  stored out-of-fold `PolicySet.ratio` and `PolicySet.shifted`. On a fold-tuned or fitted policy
  `shifted` already holds each fold's map (`policy.py:4341-4345`).
- **Default functions** `H`, on standardized `A~` (each continuous component) and `W~` (the
  mechanism covariates, categorical columns one-hot): `1`, `A~`, `A~^2`, each `W~_j`, and each
  `A~ W~_j`. With more than 10 covariate columns, `W~_j` runs over the leading 10 principal
  components. `balance_functions=` (name to callable `(dose, covariates) -> (n,)`) adds or
  replaces them.
  - Correction to `plan.md` sec. 2.5.2, which said a function of `W` alone "checks nothing beyond
    the mean of `r`". It checks `E[r_c | W] = 1` along `h(W)`: the ratio integrates to one given
    the covariates. The density route meets it by construction up to a declared support's
    truncation; the classifier route does not, and a classifier that omits a confounder fails it
    (cell B2's Q-ratio-mis). So `1` and the `W~_j` stay in the default set; the `A~` terms check
    the ratio's dependence on the dose.
- **Weights and rows.** Weighted means with `data.weights`; on a weighted fit the identity is the
  same statement under the weighted law, which is the law the fit's ratio estimates.
- **Test.** `z = phi_bar / se`, `se` the sandwich standard error of the mean (rows, or cluster
  sums with the `G / (G - 1)` factor on a clustered fit). `flagged` when `max |z| > z_{1 - 0.025/m}`
  over the `m` moments of all components (Bonferroni). Printed per moment: `phi_bar` in units of
  `sd(h)`, `z`, and the adjusted p-value.
- **Size for an estimated ratio.** Given the training folds, a held-out mean of `phi` has mean
  `E[(r_hat - r) h]`, of the order of the ratio's error. For a correctly specified parametric
  ratio that is `O(n^{-1/2})`, the order of `se`, so the realized rejection rate exceeds the
  nominal level by an amount that partly cancels across folds and is not derived here. The study
  measures it (cell B2's Q-ratio-ok) and gates the level only for the true ratio.
- `cannot_show`: "Balance on finitely many functions is necessary only: a ratio can balance every
  function here and still be wrong. A failure says which function the ratio does not balance;
  whether that moves the estimate is what drift and the swaps read."
- **Fix-18** (`plan.md` sec. 2.5.2) located its classifier ratio's shortfall in this ratio term;
  it motivates the check and does not block it.

### 2.4 Observation processes and clusters in the existing checks

What each Part A check does on these structures, from the code, and what Part B changes:

| check | missing outcome | missing treatment (arm-coded, in sample) | intermediate (per level) | clusters |
| --- | --- | --- | --- | --- |
| calibration | the `missingness` model is a tested binary report (`nuisance.py:1020-1032`); unchanged | `treatment_observation` and the propensity on recorded rows (`nuisance.py:934-967`); unchanged | `intermediate` report (`nuisance.py:1034-1046`); unchanged | cluster sandwich (`tests/unit/test_learner_assessment.py:472-516`); unchanged |
| drift | `missingness_learner` wrapped (`_learner_assessment.py:357`, `:391-406`); when unset it falls back to the wrapped treatment learner (`:395-397`). Movement adds `missingness` (`:557-558`) | `treatment_observation` is fitted with the missingness role (`_nuisance.py:2958`), so it is wrapped. **Change:** movement adds `treatment_observation` | wrapped (`:358`). **Change:** movement adds `intermediate` | groups reach the wrapper, which draws whole clusters (`_training_share.py:77-82`; probe above) |
| overfit gap | **Defect:** an in-sample dose fit with missing outcomes refits cross-fitted, which the estimator refuses (X53), and today that reads `status="failed"` with the error. **Fix:** before refitting, run the refit estimator's `_preflight_fit_configuration(result.data)` (`tmle.py:3875`) and report its refusal as R-B9 | **Same defect and fix:** a missing treatment is in sample only | refit through `_intermediate_option` as today | **Defect:** an in-sample fit's cross-fitted refit sets `n_folds = resolve_n_folds(5, data.n)` (`_learner_assessment.py:643-644`) without the cluster cap that `resolve_n_folds` takes (`learners/crossfit.py:1136-1142`). **Fix:** pass `cluster=data.cluster` |
| swaps | unchanged; missingness learner not swapped | unchanged | unchanged | unchanged |
| ladder | subsets of units; the reference holds for any asymptotically linear estimator ([7] Thm. 2.1 at the small rung; the linear term at the top rung, `plan.md` sec. 2.2) | same | same | subsets of clusters (`refute.py:5643-5651`); the reference uses the cluster count (`_subsample_request`, `_learner_assessment.py:1286-1287`); the small rung needs 800 clusters |

None of these structures changes a check's statistic; they change which rows and learners a refit
touches. So their unit tests are exactness witnesses (T2, T8), and the study measures the ladder
on one missing-outcome law (cell B5) and one clustered law (cell B4).

### 2.5 Sampling designs

A two-phase or case-control fit fixes which rows were measured or sampled. A subsample of rows
changes the design's phase-two fraction or case-control ratio, and a share draw inside a role
learner ignores the design, so neither the ladder's reference nor drift's definition is derived
there. Part A runs on them silently. Part B refuses them (R-B2) rather than leave an unvalidated
reading; which part plans them is open question Q2.

### 2.6 The summary call

`result.diagnostics.learners(checks=None, *, estimand=None, alternatives=None, random_state=None,
plan_only=False, density_points=None, coverage_basis=None, balance_functions=None)`.

- `ALL_CHECKS` gains `"density"` and `"ratio_balance"`. `checks=None` adds each one on a dose fit
  where it applies (density: the density routes; balance: a policy fit); neither refits, so both
  are cheap by `plan.md` sec. 2.6's rule.
- `plan_only=True` reports them with 0 refits.
- `LearnerAssessment.plot()` gains a PIT histogram panel per tested density beside the drift
  ladder.
- The three new keywords are refused with `ValueError` naming the check when the check is not
  requested.

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/validation/_learner_refusals.py:100-133` | remove the dose branch (R-B1); add the sampling-design gap (R-B2) |
| `src/cleverly/learners/_fitting.py` (`fit_learner`) | `units=` keyword, forwarded only to a learner whose `fit` names it |
| `src/cleverly/learners/_training_share.py:68-147` | `_rows(y, groups, units)` with the unit-key draw; `fit(..., units=None)`; `FORWARDED_DECLARATIONS` through `__getattr__` |
| `src/cleverly/learners/density.py:2100-2114`, the mixed-density fit (`:2288-2332`) | pass `units` |
| `src/cleverly/learners/density_ratio.py:237` | pass `units=unit` |
| `src/cleverly/interventions/joint_density.py:1696` and the categorical factor's fit | pass `units` |
| `src/cleverly/validation/_density_checks.py` (new) | the PIT (randomized at atoms), the basis, `coverage_test` (global `S`, local `T(x0)`, the 199-draw null), the one-row-per-cluster selection, the balance moments and their sandwich; pure functions on arrays so the study and the tests call them directly |
| `src/cleverly/validation/_learner_assessment.py` | the `density` and `ratio_balance` checks; the route pin in `_shared_estimator`, `_overfit_gap_check` and `_swapped_estimator` (F3); the preflight refusal and the cluster fold cap in `_overfit_gap_check` (`:640-667`); dose and observation-process entries in `_predictions` (`:544-559`); the categorical factor's slopes in `_calibration_check` |
| `src/cleverly/validation/nuisance.py` | the vector categorical factor's per-cell `_binary_report`, so the calibration family holds it |
| `src/cleverly/assessment.py` | `DiagnosticsFacade.learners` gains the three keywords; the `learners` row needs no change beyond `learner_tools_refusal` |
| `src/cleverly/_summary/vocabulary.py` | labels for `density` and `ratio_balance` |
| `tests/docs_map.py:620-623` | add `validation/_density_checks.py` to the learner-assessment area |
| `tests/tiers.py` | the new design test and study modules |

## 4. Tests

Fast tier. Each test that checks a term which vanishes at the truth carries a nonzero witness or
a deliberate-mutation control that fails when the term is wrong.

T1. **Refusal lifted.** `test_a_continuous_dose_is_refused_until_part_b`
(`tests/unit/test_learner_assessment.py:567-586`) is replaced: on `KINDS["shift"]`, `"band"`,
`"atoms"`, `"policy_means"` and a vector kind, `learners()` runs, the `learners` capability row is
available, and the ladder runs. R-B2 to R-B9 each raise or report their exact text, and
`planned_refits` raises R-B2.

T2. **Share-1 exactness on every dose and observation structure.** For the scalar density route,
the mixed density, the scalar classifier route, the vector density and vector classifier routes,
a screened treatment learner, a learner with `policy_steps = "omit"` and one with `bin_design`,
a clustered dose fit, an in-sample dose fit with missing outcomes, a dose fit at each intermediate
level, and arm-coded fits with missing outcomes and with a missing treatment: a refit through
`_shared_estimator(result, 1.0, s)` reproduces every estimate and SE to `1e-12`. Mutation
controls: without `FORWARDED_DECLARATIONS` the `policy_steps` and `bin_design` cases differ; with
the route pin removed, the `bin_design` case under `ratio=None` changes route and fails.

T3. **Forwarded declarations are complete.** A scan of `src/cleverly/learners/`,
`src/cleverly/interventions/` and `src/cleverly/_ratio_route.py` for `getattr(` reads of a
learner attribute; each name read is in `FORWARDED_DECLARATIONS` or in a short, commented list of
names that are not declarations (`classes_`, `diagnostics_`, `get_params`, ...). A new
declaration fails the test until it is classified.

T4. **Unit-key share draw.** On the density route at share 0.5, the refit's out-of-fold density
equals `fit_conditional_density` run directly on the kept units' rows of each training fold, with
the fit's edges, to `1e-10`; every unit's records are all kept or all dropped. Mutation control:
Part A's label-stratified record draw keeps partial units and fails both assertions. Invariance:
the same seed and unit set give the same kept units for two different expansions (20 and 40
bins). Arm-coded draws are unchanged: a pinned digest of `_rows` for Part A's three cases.

T5. **Vector against its scalar reading.** h1
(`tests/unit/test_point_vector_treatment.py:737`) compares `diagnostics.learners` on both
readings, both routes, at `checks=("drift", "density", "ratio_balance")` with drift's draws fixed
at 5: every value equal to `1e-10`. Nonzero witness: the same comparison with the vector's `F`
moved by a policy differs, so the test is not blind.

T6. **Coverage test.** (a) Level: on 2,000 seeds of i.i.d. uniform `u` independent of a 3-column
`x`, the 5% rejection count lies in its 99% binomial range, `[76, 126]` of 2,000. (b) Exactness
of the p-value grid: with `M = 199`, `p` takes values `k/200`. (c) Power witness, the Thm. 1
case: PITs from `N(mu(x), 1)` read under the reduction that drops `x_2` reject in at least 0.9
of 200 seeds at `n = 1000`, while the intercept-only basis (the global PIT test) rejects in no
more than its 99% binomial upper bound at 5% (Thm. 1). (d) Randomized PIT: under a true mixed law
with a 30% atom, the PIT is uniform (KS over `10^5` draws); mutation: `V_i = 1/2` fails it. (e)
In-sample refusal R-B3. (f) The basis fallbacks at `n / 20`.

T7. **Balance identity.** On an exact law (Gaussian dose, shift `delta = 0.5`), the true ratio
gives `phi_bar` within 4 SE of 0 for each default `h`, over `10^5` rows. Mutation controls: (a)
`h(A, W)` on the right side instead of `h(d(A, W), W)` gives `|z| > 20` for `h = A~` (a term that
vanishes only at `delta = 0`, so the test also runs at `delta = 0` and sees no difference, which
shows the witness is the shift); (b) the ratio replaced by 1 fails; (c) a ratio that omits the
confounder fails the `W~` moments. A clustered law: the cluster sandwich exceeds the row sandwich
by its design effect within 10%.

T8. **Observation processes and clusters.** The overfit gap on an in-sample dose fit with missing
outcomes and on a missing-treatment fit reports R-B9 with the estimator's own message and refits
nothing. Mutation: without the preflight it reads `failed`. The clustered in-sample fit with 3
clusters asks for 3 folds, not 5. Drift movement lists `treatment_observation` and
`intermediate` where they exist.

T9. **Plot and summary.** The PIT panel draws; `summary()` carries each check's
`cannot_show`; the plotting result matrix gains a dose kind.

T10. **Docs runtime.** The new user-guide example on a shift fit runs in the fast tier with
explicit cheap learners.

The capability sweep keeps `learners: {"checks": ("calibration",)}`
(`tests/unit/_capability_sweep_support.py:4272`), so its group stays within
`tests/ci-budget.json`.

## 5. Study: `learner-assessment-dose`

Python study, following Part A's pattern (`tests/studies/learner_assessment_point.py`, its
properties module, rules module and design test). It validates the tools, not the learners: on
pipelines whose status is known, the check must find the known failure, and its level must hold
where it is exact. Every pipeline is declared before the pilot reads any result, and a pipeline
that fails its entry rule is printed as of unestablished status (Part A's rule), not retuned
after the run.

### 5.1 Laws

- **D1** (scalar dose). `W = (W1, ..., W4, B1)`, four standard normal and a fair coin,
  independent. `mu(W) = 0.6 W1 - 0.5 W2 + 0.4 B1 + 0.5 W3 B1`, `A = mu(W) + e_A`, `e_A ~ N(0, 1)`.
  `Y = A (1 + 0.4 W1) - 0.15 A^2 + 0.5 W1^2 + 0.8 W2 W3 + B1 + e_Y`, `e_Y ~ (0.6 + 0.4 |W1|) N(0, 1)`.
  Target: `Shift(0.5, cap=None)`, `psi = E[m(A + 0.5, W)]`, in closed form:
  `E[(mu + 0.5)(1 + 0.4 W1)] = 0.2 + 0.5 + 0.24 = 0.94`;
  `E[(A + 0.5)^2] = E[mu^2] + 1 + 2(0.5)(0.2) + 0.25 = 0.815 + 1.45 = 2.265`, so `-0.15 x 2.265
  = -0.33975`; `E[0.5 W1^2 + 0.8 W2 W3 + B1] = 1.0`. **`psi = 1.60025`.** The true log ratio is
  `0.5 (A - mu(W)) - 0.125`, linear in `A` and in `mu`'s terms, so a logistic classifier on
  `[a, W1, W2, W3, W4, B1, W3 B1]` represents it exactly. The design test checks the truth
  against `10^7` draws.
- **D1-M** (missing outcome). D1 with `logit P(Delta = 1 | A, W) = 1.5 + 0.5 W1 - 0.4 A` (about
  80% observed), MAR; same `psi`.
- **D1-C** (clusters). `G = 200` clusters of 5 rows (`n = 1000`); D1 plus a cluster covariate
  `W5_g ~ N(0, 1)` entering `mu` as `+0.4 W5` and `Y` as `+0.5 W5`, a cluster dose effect
  `u_g ~ N(0, 0.5^2)` added to `A` (not in `W`), and a cluster outcome effect `v_g ~ N(0, 0.7^2)`.
  `E[mu^2] = 0.975` and `Var(A | W) = 1.25`, so `E[(A + 0.5)^2] = 0.975 + 1.25 + 0.2 + 0.25 =
  2.675` and **`psi_C = 0.94 - 0.40125 + 1.0 = 1.53875`**.

### 5.2 Pipelines

Each is a cross-fitted (5 folds) `TMLE` unless marked in sample. Status comes from its direct
simulation (`R = 2000` at `n = 1000`; the band rule of `EquivalenceBands`, Part A's entry
rules), except where the status is the density's or ratio's, which is known by construction.

| pipeline | law | outcome | treatment mechanism | known status |
| --- | --- | --- | --- | --- |
| Q-ok | D1 | Super Learner: degree-2 polynomial `GLM` of `(A, W)` and extremely randomized trees (40 trees, leaf 10) | density route, logistic hazard on `[W, bins]` with pairwise `W` terms | estimator inside its bands (entry); density close but not exact (a binned proportional-odds hazard is not the Gaussian's) |
| Q-drop | D1 | as Q-ok | density route, Q-ok's learner on `W` without `W2` (`treatment_covariates`) | density equal to the true law given the reduction that drops `W2`: L11 Thm. 1's case, misspecified by construction. Estimator status printed (double robustness predicts small bias) |
| Q-ratio-ok | D1 | as Q-ok | classifier route, logistic on `[a, W, W3 B1]`, `C = 1e4` | ratio correctly specified |
| Q-ratio-mis | D1 | as Q-ok | classifier route, the same logistic without `W2` | ratio misspecified by construction (omits a confounder) |
| Q-ratio-int | D1 | as Q-ok | classifier route, without `W3 B1` | ratio misspecified, subtle; printed only |
| Q-ins | D1 | in sample, random forest outcome | Q-ok's density | SE short (entry: its SE-ratio interval wholly below the band) |
| Q-slow | D1 | `k`-nearest-neighbour outcome, `k = round(n^0.3)` | Q-ok's density | a vanishing remainder that matters at `n = 1000` (Part A's P-slow entry (i): bias interval outside the band at `n = 1000` and a shrinking effect-scale bias to `n = 4000`); `R = 2000` at both `n` |
| Q-ok-M, Q-ins-M | D1-M | in sample: true degree-2 polynomial `GLM` (correct), or random forest | Q-ok's density; missingness logistic main terms (correct) | Q-ok-M inside its bands; Q-ins-M SE short |
| Q-ok-C, Q-ins-C | D1-C | Q-ok's, or in-sample random forest | Q-ok's density | as Q-ok and Q-ins, by direct simulation on D1-C |
| oracle | D1, D1-C | none | the true conditional CDF and ratio, fed to `_density_checks` directly | exact level |

### 5.3 Cells and rules (`n = 1000`)

**B1. Coverage tests.** 200 data sets each of Q-ok and Q-drop, through `learners(checks=("density",))`;
1,000 oracle data sets through `coverage_test`.

- Rule B1-level (gated): the oracle's 5% rejection count lies in the 99% binomial range of
  `Bin(1000, 0.05)`, `[33, 69]`. Pass probability 0.993 at exact level (0.89 at a true 0.04 or
  0.06). It reads the Monte Carlo null's implementation.
- Rule B1-sep (gated): Q-drop's rejection count is at least 172 of 200 (two-sided 95%
  Clopper-Pearson lower bound at least 0.80) and its lower bound exceeds Q-ok's upper bound.
  Pass probability 0.973 at a true Q-drop rate of 0.90, 0.837 at 0.88, 0.391 at 0.85, about 1 at
  0.95, at any Q-ok rate up to 0.5 (exact binomial, computed for this plan). The pilot predicts
  Q-drop's rate (T6(c) suggests near 1: the dropped effect is 0.45 of the dose's conditional SD);
  if the pilot's lower bound is under 0.9 the declaration reports it before the run.
- Mutation control (gated to fail): the intercept-only basis, the global PIT test of `plan.md`
  sec. 2.5.2, on Q-drop's PITs from the same runs must fail B1-sep. L11 Thm. 1 predicts its
  rejection rate near 5%.
- Printed: Q-ok's rejection rate with its interval (what a reasonable learned density reads at
  this `n`; the docs quote it), the local tests' adjusted p-values, Q-drop's PIT histogram, and
  each pipeline's direct-simulation readings.

**B2. Ratio balance.** 200 data sets each of Q-ratio-ok, Q-ratio-mis and Q-ratio-int, and the
balance readings of B1's Q-ok and Q-drop (density route, no new fits); 1,000 oracle data sets.

- Rule B2-level (gated): the oracle's rejection count is at most 69 of 1,000 (one-sided:
  Bonferroni is conservative, so a low count is expected). Pass probability at least 0.995.
- Rule B2-sep (gated): Q-ratio-mis against Q-ratio-ok, as B1-sep (172 of 200, disjoint
  intervals). Pass probabilities as B1-sep.
- Mutation controls (gated to fail): (a) the right side read at `h(A, W)`, which must push the
  oracle above 69 (it rejects in every data set at `delta = 0.5`); (b) the row sandwich in place
  of the cluster sandwich is cell B4's.
- Printed: Q-ratio-ok's and Q-ratio-int's rates, Q-ok's and Q-drop's density-route balance rates.

**B3. Dose ladder and drift.** 200 data sets each of Q-ok and Q-ins for the ladder
(`subset_fraction=(0.7, 0.2005)`, 120 refits per rung); 200 each of Q-ok and Q-slow for drift.

- Rule B3-ladder (gated, Part A's form): Q-ins's rejection rate at the 0.7 rung is at least 0.80
  and its 95% interval lies above Q-ok's. Part A's P-ins rejected in every data set and P-ok in
  0.40 (`progress.md`, 2026-12-01); at Q-ok 0.40 the bound needs Q-ins above 0.47, so the pass
  probability is about 1 if Q-ins rejects in 0.95 or more.
- Drift: readings only, as in Part A (drift ships as a reading, rev 31). Printed per pipeline:
  mean signed `Delta(1/2)` with its interval, between-set SD, the share beyond `tau = 0.1`, and
  the direct-simulation status. The unit-key share itself is checked exactly by T4, not here:
  an independent study-code computation would need the same `units` plumbing, so it would not
  be independent.

**B4. Clusters.** D1-C, `G = 200`.

- 200 data sets each of Q-ok-C and Q-ins-C, ladder top rung only (`G < 800`). Rule B4-ladder
  (gated): as B3-ladder.
- 1,000 oracle data sets. Rule B4-level (gated): the one-row-per-cluster coverage test's
  rejection count in `[33, 69]`; the balance test with the cluster sandwich at most 69.
- Controls (printed, then read): the all-rows i.i.d. null and the row sandwich on the same 1,000
  data sets. The derivation predicts both rates above the upper bound; if either is not, the
  docs say the one-row rule and the cluster sandwich are justified by the derivation alone on
  this law, and nothing gates on it.

**B5. Missing outcome.** D1-M, in sample. 200 data sets each of Q-ok-M and Q-ins-M, ladder
`(0.7, 0.2005)`. Rule B5-ladder (gated): as B3-ladder. Printed: drift readings of Q-ok-M and the
overfit gap's R-B9 reading (a declaration check: every data set must print it; a unit test pins
it, so it is not a rule).

**Primary rows.** Q-ok's shift on 1,000 draws of D1, a sanity row no verdict reads (Part A's
pattern).

**Seeds.** `seed` and `resampling_seed` declared in the record; every family draws from its own
labelled stream (`tests/studies/evidence/seeds.py`, `stream_seed`), so a smoke never fits a
declared data set.

**Policy and failure accounting.** `publication_policy="reporting"`, as Part A, with the gated
rules read by the properties module (`PROPERTY_RULES`), failures not accountable
(`FAILURE_BOUND = 0`). See Q3.

**Family pass probability.** Under the design's assumptions (exact oracle levels; Q-drop,
Q-ratio-mis and the in-sample pipelines detected at 0.95 or more), the seven gated rules pass
together with probability about `0.993^2 x 0.995^2 x 1^3`, about 0.98; at detection rates of 0.90
for Q-drop and Q-ratio-mis, about `0.98 x 0.973^2`, about 0.93. The design test recomputes it from
the pilot.

### 5.4 Budget and placement

Per-fit times from the pilot timing of 2.1, with a Super Learner outcome taken at four times the
single learner (Part A's P-ok ran 0.8 s at `n = 1000`; assume 2 s on the density route, 1.5 s on
the classifier route, 0.4 s for the in-sample and nearest-neighbour pipelines, 4 s at
`n = 4000`):

| part | fits | CPU-h |
| --- | --- | --- |
| direct simulations, `R = 2000` at `n = 1000`: Q-ok, Q-drop, Q-ratio-ok, Q-ratio-mis, Q-ins, Q-slow, Q-ok-M, Q-ins-M, Q-ok-C, Q-ins-C; Q-slow at `n = 4000` | 22,000 | about 9 |
| primary: Q-ok, 1,000 draws | 1,000 | about 0.6 |
| B1 and B2 fits (200 x 5 pipelines) and the oracle tests (3,000 tests, no fits) | 1,000 | under 1 |
| B3 ladder: 200 x (Q-ok, Q-ins) x 240 refits | 96,000 | about 18 |
| B3 drift: 200 x (Q-ok, Q-slow) x up to 80 refits | 32,000 | about 8 |
| B4 ladder: 200 x (Q-ok-C, Q-ins-C) x 120 refits | 48,000 | about 13 |
| B5 ladder: 200 x (Q-ok-M, Q-ins-M) x 240 refits | 96,000 | about 11 |
| smoke (scale 0.01, two replicates per group) | | about 1 |
| total | about 296,000 | **about 61**, plus or minus half until the pilot times it |

Pilot first (Part A's order): one data set per pipeline with timing, the predicted Q-drop and
Q-ratio-mis rates from 50 data sets each (cheap: no refits), and Q-slow's direct simulation, before
the design review.

Placement (`guide/studies.md`, "Where a study runs"): no R phase, so either machine. Cloud
estimate: the driver shards by cell group into four shards of about 15 CPU-h; on 4-core runners
(`nproc` 4 in this container) that is about 4 h each plus 1 h to set up and push, about 5 h to a
pushed result, no shard near the 24-hour limit. Local estimate: the Study queue's wait plus about
61 CPU-h at the laptop's latest comparable rate. Recommendation: cloud, four runners, unless the
local queue is empty and can start within an hour without Eric, in which case the 20% rule of the
guide decides. The brief states both estimates from the smoke's measured rates.

## 6. Plots and assessment

No estimator, target, estimand or support key is added, so `KINDS` and the plot result matrix
gain only the dose kind for `LearnerAssessment.plot()`'s PIT panel. Capability answers change for
the point family only:

| point fit | `learners` | subset ladder |
| --- | --- | --- |
| `TMLE` and presets, continuous dose or vector with a dose | supported (Part B; T1, T2) | supported |
| any point fit with a two-phase or case-control design | refused `IMPLEMENTATION_GAP` X130 (R-B2) | refused, same; scalar `subset` as today |
| every other point row | as Part A | as Part A |

## 7. Docs

- `docs/user-guide/methods-learners.md`: replace "a continuous dose refuses it until a later
  release" (`:486-488`) with the dose checks in plain words: the coverage test (does the fitted
  dose model describe how the dose varies given the covariates), the balance check (does the
  weight the estimate uses reproduce the shifted dose), what each cannot show, and Q-ok's
  measured rejection rate once B1 registers. Add the swaps sentence from `progress.md`: "The
  library ships no recalibrator. To see whether calibrating your weights would move the
  estimate, wrap a calibrated learner (for example scikit-learn's `CalibratedClassifierCV`) and
  pass it as an alternative to the swaps." Lead with the call; the theory goes in a Details
  dropdown.
- `docs/technical-reference/nuisance-learners.md`: lift the Part B sentence (`:343`); add the
  density and balance checks to "Checks of one fit's learners" with their statistics, nulls and
  limits; X129 owns the section's framing.
- `docs/technical-reference/validation-methods.md`: the PIT and randomized PIT, the coverage
  statistic and its exact Monte Carlo null, the basis and its fallbacks, the one-row-per-cluster
  rule, the balance identity and its default functions, each with the derivation and its
  conditions; the unit-key share draw under drift.
- `docs/technical-reference/scope-and-refusals.md`: row `:188` loses the dose case; R-B2 to R-B9
  join it.
- `docs/technical-reference/method-evidence/learner-assessment-dose.md` (new), `index.md` (grid
  rows), `evidence.md` (the instrument), the Nuisance learners row of `index.md:62`.
- `docs/user-guide/refutation.md`: the ladder on dose and clustered fits.
- `docs/user-guide/run-time-and-memory.md`: the density checks refit nothing; drift and the
  ladder cost on a density-route fit (section 2.1's timing).
- `docs/api/results-assessment.md`: the three keywords.
- `docs/references.md`: Zhao et al. (L11) and Gneiting et al. [10], once Zhao's `sources.md`
  entry exists (section 0).
- `docs/roadmap.md`: the X130 entry (`:1557`) moves Part B to shipped and records R-B2's owner and
  R-B7 as X130 (B2).
- The handoff runs `python -m tests.docs_impact --worktree --body-file <body>`, `python -m
  tests.prose`, and `nox -s docs`.

## 8. Order of work

1. This plan: Opus review, remediation until clean. Zhao's `sources.md` entry from the local
   research thread before the review closes (Unread 1).
2. Implementation on a branch from main: F1 to F3 and T2 to T5 first, since every later check
   refits through them; then the density module and its tests; then the observation-process and
   cluster fixes; then the refusals and docs.
3. Pilot, study declaration and design review (`guide/studies.md` step 2), smoke, brief, run,
   registration, PR, merge on green.

Part B depends on nothing in A3, C or D. X131 to X133 touch different reports; X132's tested
balance of arm weights is a different identity and shares no code with 2.3.

## 9. Open questions

- **Q1. Zhao's source record.** Zhao et al. is recorded read in `survey.md` and checked in
  `split-review.md`, but not in `sources.md` or `sources-local.md`. Is that record enough to cite
  it in the docs, or must the entry exist first? Recommended: add the entry first (cheap, cloud).
- **Q2. Sampling designs.** Part B refuses `learners()` and the ladder on two-phase and
  case-control fits, which Part A runs on silently. Which part owns them: Part D, or a new X130
  item? Recommended: Part D, with the refusal in Part B so no unvalidated reading ships meanwhile.
- **Q3. Study policy.** `reporting` with gated rules, as Part A, or `gated`? The level rules are
  claims the docs will state ("level 5% for the true density"). Recommended: `reporting`, for
  consistency with Part A and because the readings (Q-ok's rejection rates, drift) are most of
  the evidence.
- **Q4. `nuisance_models()`.** Should the PIT and balance appear there too (the X129 table lists
  "no density or ratio check" as its gap)? Recommended: not in Part B; `learners()` holds them,
  and a later change can surface the same functions.
- **Q5. Separate families.** Part B gives the coverage test and the balance check their own
  5% families instead of joining the calibration slopes' Bonferroni family, so a dose fit with
  three checks has a higher chance of some finding than one. Recommended as planned, since each
  check reads a different object and none gives a verdict; the docs say so.

## Thread decisions on the open questions (2026-12-02)

- Q1: yes. Zhao et al. gets a `sources.md` entry before the review closes; the plan review reads arXiv 2102.10473v6 first-hand if the cloud reaches it, else the read goes to the local research thread. Czado et al. (2009) goes to the local research thread.
- Q2: Part D owns two-phase and case-control fits; Part B ships refusal R-B2.
- Q3: `reporting` with gated rules, as Part A.
- Q4: the density checks stay out of `nuisance_models()` in Part B.
- Q5: the coverage and balance tests each keep their own 5% family, stated as such in the report.
