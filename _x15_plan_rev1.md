# X15 plan: Known treatment mechanism

Row X15, priority 1.10, readiness "source audit". Worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15`,
branch `agent/beta-x15`, base origin/main `f71548ce`. Planner: opus. Status: plan rev1, awaiting review.

In flight before X15 (stacked or queued): X8, X24, X25, X27, F1, X12, X13. Start X15 only after X13 merges.

---

## 0. What exists today (audit of `f71548ce`)

| surface | known mechanism today | evidence in code |
| --- | --- | --- |
| `TMLE.fit` | none. Always fits `treatment_learner`. A user can fake a known `g` with a learner whose `predict_proba` returns the design (the `KnownTreatment` pattern of `tests/unit/test_stratified_influence_exact.py`) | `estimators/tmle.py:1060`, `_fit_nuisances` 2844 |
| `DRTMLE.fit(treatment_probabilities=)` | `(n,)` (binary, P(A = levels[1])), `(n, K)` level order, or mapping level -> column. Validated: shape, finite, strictly in (0,1), rows sum to 1 at atol 1e-12, every arm named | `estimators/drtmle.py:547-575`, `_known_treatment_probabilities` 902-1000 |
| DRTMLE refusals | complete data refused (`"treatment_probabilities= is currently only used with delta=..."`, drtmle.py:1226-1233); `n_bootstrap=` refused at every guard (1234-1242); missing treatment refused (composite.py:432-437) | |
| DRTMLE known path mechanics | `fit_treatment=known is None`, then `replace(base, propensity=known)`. The resolved `g_bounds` still apply at targeting. `reduced_crossfit="nested"` would refit a treatment learner in `fit_inner_designs` (drtmle.py:813-829) | |
| `randomized=True` (DRTMLE) | estimates `g` and selects Díaz & van der Laan (2017) on `delta=` only | drtmle.py:398-408 |
| `PointTreatment(randomized=True)` | only licenses an empty adjustment set; `g` is estimated (intercept column) | `study.py:445-490`, `data/validate.py:41-48` |
| study API | `DRTMLEMethod.treatment_probabilities` forwarded to `fit` | `methods.py:927-928`, `study.py:2899-2900` |
| `CTMLE` | `fit_treatment=False` staging, then selects `g` | `ctmle.py:877` |
| `LTMLE` | `fit_mechanism` always fits every node's treatment and censoring model | `longitudinal/sequential.py:659` |
| `NuisanceEstimates.fits_treatment` | six readers (positivity warning, support report, truncation curve axis/refusal, two diagnostics rows) | `_nuisance.py:582-598` |

Comparators available in the pinned containers:

| comparator | known-`g` argument | container | X15 use |
| --- | --- | --- | --- |
| R `tmle` 2.1.1 | `g1W=` (binary). Implementer confirms whether `gbound` truncates `g1W` in the 2.1.1 source | `tests/canonical/tmle_mar/Dockerfile` | binary TMLE pairing incl. ATT/ATC |
| `tmle3` 0.2.0 at `ed72f8a` | `LF_known` for node `A` (likelihood override in the spec). Implementer confirms the constructor at that commit | `tests/canonical/tmle3/Dockerfile` | multi-arm TMLE pairing |
| `drtmle` 1.1.2 at `538a3a2` | `gn=` list in `a_0` order. Truncates at `tolg`; fluctuates `gnStar` when `"Q" %in% guard` (verified in `_x18_drtmle.R` 364-417, 600-620) | `tests/canonical/drtmle/Dockerfile` | complete-data DRTMLE pairing at each guard |
| `ctmle` 0.1.2, `ctmle3` 0.1.0 | none (C-TMLE selects `g`) | | no parity gap; refuse |
| `lmtp` 1.5.4 | none (learners only) | | no parity gap |
| `ltmle` 1.3.0 (not a pinned parity target) | `gform` as a numeric array | `tests/canonical/ltmle/Dockerfile` | future row only |

---

## 1. Scope, contract, DoD, parity

### 1.1 Scope (in)

A declared known treatment mechanism, `treatment_probabilities=`, on every point-treatment discrete
path that reads `g` only through the propensity array:

| path | in scope | note |
| --- | --- | --- |
| `TMLE` in sample | yes | arm means, ATE, RR, OR, contrasts, PAR/PAF (`NaturalCourseMean` does not read `g`), ATT, ATC, arm MSM (`msm=`), `interventions=` (Static, Rule, Stochastic known), `strata=`, `id=` clusters, `delta=` missing outcome, `intermediate=` (CDE) |
| `TMLE(cross_fit=True)` | yes | all three CV shapes: pooled, `targeting_scheme="fold"`, `cv_evaluation=True`. The array is row-aligned, so fold slicing is exact; only `Q` (and Δ mechanism) are cross-fitted |
| `DRTMLE` complete data | yes (lifts the shipped refusal) | every guard and reduction, in sample and `cross_fit=True` (pinned `cvFolds` path) |
| `DRTMLE` `delta=` | already shipped | unchanged, except the shared parser and the bounds rule (1.5) |
| study API | yes | move `treatment_probabilities` from `DRTMLEMethod` to `TMLEMethod`; `CollaborativeTMLEMethod` refuses it in `__post_init__` |
| multiplier bands (`simultaneous=True`), `retarget`, truncation curve, MNAR tilt | yes | read cached arrays |

Out of scope (refused, section 2.5): `CTMLE`, continuous treatment / `policies=` (X12's rename of
`shifts=`), `incremental=`, `learned_rule=` (pending the audit in step 3; default refuse),
`n_bootstrap=`, `treatment_delta=`, `weights=`, `screen_treatment=True`, `evaluation=` companion,
`reduced_crossfit="nested"`, `LTMLE`.

LTMLE known per-node treatment (sequential randomized trials) and known censoring: NOT X15. No pinned
comparator accepts it (`lmtp` has no argument), node mechanisms are evaluated at counterfactual
histories (`Mechanism.treatment[t][label]`, and `treatment_by_fold` slabs for X27's cross-fitted MSM),
and F1, X12, X25 and X27 all edit `longitudinal/sequential.py`. Add roadmap row **X29 "Known
mechanisms at longitudinal nodes"** (main grid after the beta, priority 3.8, readiness "published
support; known-weight extension", dependency X15 and X27) with its contract sketch. ID check: X28
is taken by X8, F28 by X24, X29 is free in every plan and the tracker.

### 1.2 Contract (base results, locators, steps, inherited conditions)

The implementer reads each source first-hand, records the exact locator in
`docs/references.md`, and uses the published (DOI) version's numbering, not a preprint's.

| claim | base result (locator to confirm on read) | step | inherited conditions |
| --- | --- | --- | --- |
| C1. With `g = g_0` known, the TMLE remainder `R_2 = P_0 (g - g_0)/g · (Q̄ - Q̄_0)` is identically zero, so the TMLE is consistent for any limit `Q̄_∞` of the outcome regression, and its influence curve is exactly `D*(Q̄_∞, g_0)` | Moore & van der Laan (2009), *Stat Med* 28(1):39-64, doi:10.1002/sim.3445 (TMLE in RCTs, binary outcome); van der Laan & Rose (2011), *Targeted Learning*, the TMLE asymptotic-linearity theorem and its RCT remark; Rosenblum & van der Laan (2010), *Int J Biostat* 6(1) Art. 13 | published directly; known `g` is the degenerate estimator `g_n ≡ g_0` | `Q̄_n` converges in L2 to some `Q̄_∞`; Donsker class in sample, or cross-fitting (cv-tmle.md conditions); `g_0` bounded away from 0 on the declared arms (positivity by design) |
| C2. Reported curve with known `g` = the ordinary curve formula evaluated at `g_0`. It is the estimator's exact IC, so the Wald SE is consistent, not conservative. Its variance is ≥ the efficiency bound, with equality iff `Q̄_∞ = Q̄_0` | same as C1; the bound is unchanged by knowing `g` for the ATE family: Hahn (1998), *Econometrica* 66(2):315-331, Theorem 1 | linearity / delta method for contrasts, RR, OR, PAR/PAF (already shipped transforms) | as C1 |
| C3. Estimating a known `g` in a model that contains `g_0` makes the estimator's true variance ≤ the known-`g` variance, and the reported `D*` SE is then conservative when `Q̄` is misspecified | van der Laan & Robins (2003), *Unified Methods*, Theorem 2.3 / Section 1.6 (IC is `D - Π(D | T_g)`); Hirano, Imbens & Ridder (2003), *Econometrica* 71(4):1161-1189; Tsiatis, Davidian, Zhang & Lu (2008), *Stat Med* 27(23):4658-4677; Benkeser et al. (2021), *Biometrics* 77(4):1467-1481 | documentation claim only; X15 ships no new curve for it. The estimated route is the shipped one | the `g` model contains `g_0` (true in a trial with a fixed design) |
| C4. ATT/ATC with known `g`: the shipped plug-in over the empirical arm population keeps its shipped curve, which stays the estimator's IC (remainder zero by C1's argument). It is valid but is not the known-propensity efficient curve, because knowing `g` changes the ATT bound | Hahn (1998), Theorems 1-3 (ATT bound with known p-score); shipped ATT contract (`point-treatment-tmle.md` "Conditional-population effects") | none new; the contract states the inefficiency | as C1, plus positivity at the reference arm within the conditioning population |
| C5. Complete-data DRTMLE with `gn` supplied is Theorem 1 at `g_n ≡ g_0`: the `I(g = g_0)` branch holds by declaration. Guard `"Q"` still fluctuates `g*` along `Q_r/g` (eq. 9), so the curve is `D* - D_A - D_Y` exactly as shipped | Benkeser, Carone, van der Laan & Gilbert (2017), *Biometrika* 104(4):863-880, Theorem 1 (already cited in `dr-tmle/theorem.md`); pinned `drtmle` `gn=` control flow | published directly | Theorem 1's `B_n`, `B_{A,n}`, `B_{Y,n}` and `R_{Q,n}`, `R_{g,n}` conditions; `R_{g,n}` is trivial at `g_0` |
| C6. Incremental with known `g`: the target becomes a known stochastic regime `q_δ(g_0)`, whose curve omits the mechanism term. The package already ships that target as `Stochastic(density_kind="known")` | Kennedy (2019) JASA, the IPSI EIF (mechanism term); shipped `Stochastic` docstring | refusal that routes to the shipped workflow, not a second path | n/a |

No step needs a new limit theorem, and no source records one as open, so every in-scope cell
qualifies under Eligibility. Record the X15 verdict in `natural-extension-verdicts.md` only if the
reviewer judges any row to be an extension rather than published (C4 is the candidate).

### 1.3 Definition of done

- `TMLE.fit` and `DRTMLE.fit` share one parser (`KnownPropensity.from_supplied`), one bounds rule,
  one record field, and one refusal set. Complete-data DRTMLE refusal removed.
- Each refusal in 2.5 has a pre-fit test pinning its exact message, raised before any learner runs
  (spy learner asserts zero `fit` calls).
- Exact-law, witness and mutation tests in 3.1-3.3 pass; the R pairing and the registered study in
  3.4 pass, or each red cell is routed by the declared policy.
- Evidence row in `docs/technical-reference/evidence.md`, validation-grid row, new method-evidence
  page, `scope-and-refusals.md` drops the `DRTMLE` complete-data refusal and adds the new rows,
  `dr-tmle/supported-estimands.md` rows 181-182 rewritten, roadmap X15 row and section deleted, X29
  added, cross-references updated.
- Fast suite, ruff (whole tree), mypy, `python -m tests.prose` (+ `--update`, judged), `nox -s docs` green.

### 1.4 Parity table (target state)

| capability | tmle (R) | tmle3 | drtmle | ctmle | lmtp | cleverly after X15 |
| --- | --- | --- | --- | --- | --- | --- |
| known `g`, binary TMLE, ATE/RR/OR | `g1W=` | `LF_known` | `gn=`, `guard=NULL` | no | no | `TMLE.fit(treatment_probabilities=)` |
| known `g`, ATT/ATC | `g1W=` | (ATT param + `LF_known`) | no | no | no | yes (C4) |
| known `g`, multi-arm | no | `LF_known` | `gn=` per `a_0` | no | no | yes, `(n, K)` or mapping |
| known `g`, CV | no | CV-TMLE spec with `LF_known` | `cvFolds` + `gn=` | no | no | yes (all CV shapes) |
| known `g`, DR-TMLE complete data | n/a | n/a | `gn=` + guard | n/a | n/a | yes (C5) |
| known `g`, missing outcome | `g1W=` + `Delta` | yes | `gn=` (joint) | no | no | TMLE yes (new), DRTMLE shipped |
| known `g`, bootstrap | no | no | no | no | no | refused (kept) |
| known node `g`, longitudinal | n/a | n/a | n/a | n/a | no | refused; X29 |

---

## 2. Design

### 2.1 Public surface

- `TMLE.fit(..., treatment_probabilities=None)`. Keyword-only, row-aligned data, same three forms
  as the shipped DRTMLE parser. `DRTMLE.fit` loses its override and inherits it (its docstring keeps
  the `randomized=` cross-reference). `CTMLE.fit` refuses it.
- `TMLEMethod.treatment_probabilities: Any = None` (moved from `DRTMLEMethod`). `study.py:2899`
  forwards it for every `TMLEMethod`. `CollaborativeTMLEMethod.__post_init__` refuses a non-None
  value with the CTMLE message below. `LTMLE` route in `study.py` refuses with the LTMLE message.
- No new estimator keyword. No column-name form in X15 (open question Q3).

### 2.2 Internal representation

- New `KnownPropensity(Propensity)` frozen dataclass in `_nuisance.py`, with
  `from_supplied(supplied, data)` holding the moved parser (`_known_treatment_probabilities` +
  `_probabilities_from_levels`, messages unchanged). `fits_treatment` stays True (a mechanism exists);
  a new `NuisanceEstimates.treatment_mechanism -> Literal["estimated", "known"]` property, and
  `TMLEConfig.treatment_mechanism` recorded at fit time (a saved result has the config without
  nuisances). Serialization: register the class in `estimators/serialize.py`.
- `TMLE._fit_nuisances` gains the DRTMLE logic: `fit_treatment=known is None`, then
  `replace(base, propensity=known)`. `fit_nuisances`' `fit_treatment=False` guard
  (`_nuisance.py:1112`) already refuses continuous, incremental and companion, which matches the
  refusal set; the public refusals fire earlier with the messages below.
- Summary and `to_frame`: one line "treatment mechanism: known (declared)". Positivity warning text
  says "known" instead of "estimated" for a known mechanism.
- Replayability (`assessment.replayability`, `refit_nuisances` slot): the replay recipe carries the
  known array (it is data, not a fitted object). Implementer audits `tmle.py:1753-1760` and adds a
  test that a replay of a known-`g` fit reproduces the estimate bit for bit.

### 2.3 Influence curve choice

| fit | reported curve | status | source |
| --- | --- | --- | --- |
| TMLE, known `g` | ordinary curve at `g_0` (exact IC) | ordinary | C1, C2 |
| TMLE, estimated `g` (shipped) | ordinary curve at `ĝ` (conservative when `Q̄` wrong and the `g` model contains `g_0`) | ordinary | C3 |
| TMLE ATT/ATC, known `g` | shipped ATT/ATC curve | ordinary | C4 |
| DRTMLE complete, known `g` | `D* - D_A - D_Y` at the targeted collection | ordinary | C5 |
| DRTMLE `delta=`, known `g` | shipped Díaz & van der Laan curve | ordinary | shipped |

"Option to still fit `g` for efficiency": that is the shipped estimated route (omit the array).
X15 adds no stacked parametric-`g` curve (open question Q2). Docs give the two-row choice table
(exact IC vs smaller true variance with a conservative SE) with C3's sources.

### 2.4 Validation and bounds

- Parser checks (shipped, unchanged messages): shape, rows, finite and strictly in (0, 1), row sums
  to 1 at atol 1e-12, mapping names every arm and only arms.
- Bounds rule (new, shared): the fit resolves `g_bounds` as today (parity with R `tmle` `gbound` and
  `drtmle` `tolg`). If any known value lies outside the resolved pair, the fit refuses before any
  learner:
  `"treatment_probabilities has {k} values outside the truncation bounds [{lo:.4g}, {hi:.4g}] (smallest {min:.4g}, largest {max:.4g}). Truncating a known design mechanism moves the estimate with no variance reason. Pass g_bounds=(lower, upper) that contains every known probability."`
  Diagnostics that retarget at tighter bounds (truncation curve) stay allowed; they report the
  moved fraction. Step 2 confirms the shipped `drtmle_mar` study never binds (replay its committed
  inputs); if it binds, the defect rule applies (fix and regenerate in this PR).
- Positivity: `g_0 > 0` is the parser's strict check; no extra warning.

### 2.5 Refusals (CapabilityError, pre-fit, exact text pinned)

| composition | message |
| --- | --- |
| `CTMLE` (estimator or `CollaborativeTMLEMethod`) | `"CTMLE selects the treatment mechanism, and treatment_probabilities= declares it known, so there is nothing to select. Fit TMLE or DRTMLE with treatment_probabilities=."` |
| continuous treatment / `policies=` | `"treatment_probabilities= gives arm probabilities, and a continuous treatment has a conditional density, not arms. A known density is not supported; fit without treatment_probabilities=."` |
| `incremental=` | `"incremental= with a known mechanism is a known stochastic regime. Pass interventions=Stochastic(density_fn, name, density_kind=\"known\") with q = delta*g/(delta*g + 1 - g) built from the known probabilities; its curve omits the mechanism term, as a known mechanism requires."` |
| `learned_rule=` (default; lift if the step-3 audit shows the rule reads only `nuisance.propensity`) | `"learned_rule= and treatment_probabilities= are not combined. The rule learner's fold-trained mechanism has no audited known-mechanism form; fit the learned rule without treatment_probabilities=."` |
| `n_bootstrap=` (TMLE and DRTMLE) | shipped text, generalized from DRTMLE: `"treatment_probabilities= and n_bootstrap= are not combined. The array is row-aligned to the data as passed, and a replicate refits on resampled rows it cannot be reindexed to; an n-out-of-n resample even passes the length check, so the misalignment would be silent. Omit treatment_probabilities= so each replicate estimates the mechanism from its own rows."` |
| `treatment_delta=` | shipped composite text, extended to TMLE |
| `weights=` | `"treatment_probabilities= and weights= are not combined. The weighted target needs the treatment mechanism of the weight-tilted law, which equals the design mechanism only when the weights do not depend on treatment or outcome, and the fit cannot check that."` |
| `screen_treatment=True` | `"screen_treatment= selects covariates for the treatment learner, and treatment_probabilities= replaces that learner. Drop one of the two."` |
| DRTMLE `evaluation=` | `"evaluation= evaluates every nuisance on an independent draw, and treatment_probabilities= covers only the rows passed to fit. Drop evaluation= or the known array."` |
| DRTMLE `reduced_crossfit="nested"` | `"reduced_crossfit='nested' refits the treatment learner inside each fold, and treatment_probabilities= replaces that learner. Use reduced_crossfit='pooled'."` |
| `LTMLE` / longitudinal study route | `"LTMLE does not take a known treatment mechanism. Per-node known mechanisms are roadmap item X29."` (the code comment may name X29; reader-facing docs link the roadmap) |

The shipped "only used with delta=" refusal is deleted, with its test and its doc rows.

---

## 3. Evidence

### 3.1 Exact-law tests (`tests/unit/test_known_treatment_mechanism.py`)

Pattern: `tests/unit/test_stratified_influence_exact.py` (finite discrete `W`, population weights
so `P_n = P_0`, a deliberately wrong outcome learner).

- E1. Wrong `Q̄` (logit shift 0.35 plus an arm term), known `g` true: arm means, ATE, RR, OR equal
  the truth at rtol 1e-10 (local bit-exact optional; CI uses rtol 1e-12 or looser per the CI-ULP trap).
  Binary and three-arm (mapping form and `(n, 3)` form give bit-identical results).
- E2. Same law, `cross_fit=True` pooled, fold, `cv_evaluation=True`: estimates equal truth.
- E3. Same law, `DRTMLE` complete data at guards `()`, `("Q",)`, `("g",)`, `("Q","g")`, both
  reductions: estimate equals truth; for `("Q",...)` `P_n D_A` closes to the solver tolerance.
- E4. Known equals fitted: the `KnownTreatment` learner returning `g_0` and `treatment_probabilities=g_0`
  give identical point, curve and SE (rtol 1e-12) for TMLE, CV-TMLE, DRTMLE.
- E5. Reported curve equals the analytic `D*(Q̄*, g_0)` written in the test from the targeted
  predictions, for arm means, ATE, ATT, ATC.
- E6. `delta=` on TMLE with known `g`: the ordinary missing-outcome curve with `g_0` and the fitted
  Δ mechanism.

### 3.2 Nonzero witnesses

- W1. Known vs estimated `g` differ: same draw (not exact law), intercept-only treatment learner on a
  law whose `g_0` depends on `W`, wrong `Q̄`. The estimated-`g` estimate differs from the known-`g`
  one by more than 10 SE; the known-`g` estimate lies within its interval of the truth.
- W2. The curve depends on the known array: replacing `g_0` with `g_0 + 0.05` (renormalized) moves
  every curve row on the treated units (max abs diff > 1e-3).
- W3. DRTMLE `D_A` nonzero: wrong `Q̄`, known `g`, guard `("Q",)`: `max |D_A| > 1e-3` and the
  reported SE differs from the `guard=()` SE.
- W4. Bounds rule fires: one value at 0.01 with `g_bounds="auto"` at n=500 raises the pinned message;
  the same array with `g_bounds=(0.005, 0.995)` fits.

### 3.3 Mutation controls (hash-verified backup first; one mutation process at a time)

| mutation | must fail |
| --- | --- |
| M1. Parser swaps arm columns (reads `(n,)` as `P(A = levels[0])`) | E1 (binary, unequal allocation) |
| M2. `_fit_nuisances` ignores the known array (fits the learner) | E1, W1 |
| M3. Known array truncated at auto bounds without refusal | W4 |
| M4. Curve uses the learner `ĝ` while the point uses `g_0` | E5 |
| M5. DRTMLE drops the `g` fluctuation when the mechanism is known | E3 score check, R pairing at guard `("Q",)` |
| M6. Mapping form maps by position instead of level | E1 three-arm mapping case |

Record each mutation's failing test in the PR body.

### 3.4 Registered study `known-treatment-mechanism`

Law (declared in `tests/studies/known_mechanism_law.py` before any run): `W1 ~ N(0,1)`,
`W2 ~ Bernoulli(0.5)` (randomization stratum), `W3 ~ U(-1,1)`. Binary arm: `g_0 = 0.3` if `W2 = 0`,
`0.6` if `W2 = 1` (stratified randomization). Three-arm cell: `(0.2, 0.3, 0.5)` / `(0.4, 0.4, 0.2)` by
`W2`. Binary `Y` with `logit Q̄_0 = -0.5 + 0.8 a + 0.9 W1 - 0.6 W1^2 + 0.5 W2 + 0.7 a W3`.
Truth: exact by numeric integration over `W1` (Gauss-Hermite, 200 nodes) and `W3` (Gauss-Legendre),
summed over `W2`; record to 1e-10. Every `g_0` lies in [0.2, 0.6], inside every auto bound at n ≥ 500,
so no truncation binds in any implementation.

Learners: `Q̄` correct = GLM with the true terms; `Q̄` wrong = main-terms GLM without `W1^2`, `a W3`;
estimated `g` correct = logistic on `W2`; estimated `g` wrong = intercept only.

| cell | role | implementation | n | reps | pass rule |
| --- | --- | --- | --- | --- | --- |
| `known_g__q_correct` | positive | TMLE known | 2000 | 1000 | standard accuracy rule (bias margin, coverage floor, SE-ratio band) |
| `known_g__q_wrong` | positive | TMLE known | 2000 | 1000 | same; the robustness claim C1 |
| `estimated_g_wrong__q_wrong` | control | TMLE intercept-only `g` | 2000 | 1000 | bias interval outside the margin (mechanism necessity) |
| `known_g__q_wrong__cv` | positive | CV-TMLE pooled, known | 2000 | 1000 | standard |
| `known_g__multi_arm__q_wrong` | positive | TMLE known, mapping form | 2000 | 1000 | standard, every arm and `ate[a vs b]` |
| `known_g__att` | positive | TMLE ATT/ATC known | 2000 | 1000 | standard |
| `drtmle_known__{guard}` (4 guards, univariate) | positive | DRTMLE complete known, `Q̄` wrong | 2000 | 1000 | standard |
| `interval_calibration/known_g__q_wrong` | positive | TMLE known | 2000 | 2000 | SE-ratio and coverage inside calibration bands (exact IC claim C2) |
| `interval_calibration/shrunken_se_control` | control | same, SE x 0.7 | | | SE-ratio interval below the band |
| `variance_direction` | reporting (not gated) | TMLE known vs correct-estimated `g`, `Q̄` wrong, same draws | 2000 | 2000 | report empirical-SD ratio (estimated/known) with a 99% bootstrap interval, and the estimated-`g` SE ratio. Expected < 1 and > 1 respectively (C3). Reporting only, because the gain size depends on the law |
| `root_n_rate` | positive | TMLE known, `Q̄` wrong | 500, 2000, 8000 | 1000 each | slope interval inside the root-n band |

R pairing (`tests/canonical/known_mechanism/`, `run_study.R` per container, `study_harness.R`):

| pairing | comparator call | cleverly call | rows |
| --- | --- | --- | --- |
| binary TMLE | `tmle::tmle(Y, A, W, Q = <same initial>, g1W = g0, family = "binomial")` | `TMLE(...).fit(treatment_probabilities=g0)` with the same initial `Q̄` passed through a fixed-prediction learner | ey0, ey1, ate, rr, or, att, atc |
| multi-arm TMLE | `tmle3` spec with `LF_known` on `A` | mapping form | each arm, contrasts |
| DRTMLE complete | `drtmle::drtmle(..., gn = list(1 - g0, g0), guard = ...)` | `DRTMLE(guard=...).fit(treatment_probabilities=g0)` | ey0, ey1, ate per guard |

Equivalence rule: the existing paired-difference margin and RMSE-ratio bound of the canonical
studies. Shared initial `Q̄` predictions passed to both sides, as `drtmle_mar` does.

MC error: coverage SE at 1000 reps is 0.0069 (99% interval ±0.018); at 2000 reps ±0.013.

Budget (declare before the run; GLM learners): cleverly TMLE ~0.2 s/fit, CV ~1 s, DRTMLE ~2 s;
R `tmle` ~0.3 s, `tmle3` ~3 s, `drtmle` ~2 s. About 30,000 cleverly fits and 9,000 R fits:
estimate 6 CPU-h; cap 12 CPU-h. One run, last, all cores, nothing else heavy on the machine.

Red-cell policy (declared now, before any run): every gated cell keeps its registered budget,
margin and law. A red gated cell first gets a defect search (exact-law tests, a replay of the cell's
draws, R comparison on the same draws). If a defect is found, fix and re-run that study once. If none
is found, the cell stays published red under `reporting` with a new owner `X15-known-mechanism`
added to the red-cell owners table in the same PR, with its reading. `variance_direction` is
`reporting` by declaration and cannot be red. No budget or margin change after a verdict.

---

## 4. Ordered checklist

1. `git fetch && git merge origin/main` after X13 merges (X12's `shifts=` -> `policies=` rename and
   X8's strata changes touch `tmle.py`, `_nuisance.py`, `methods.py`). Fresh venv per the brief;
   assert `cleverly.__file__` under the worktree.
2. Source read: C1-C6 sources first-hand; record locators in `docs/references.md`; confirm R `tmle`
   2.1.1 `g1W`/`gbound` handling and `tmle3` `LF_known` at `ed72f8a` from the container sources.
   Replay `drtmle_mar` committed inputs to confirm the bounds rule never binds there.
3. Audit every `nuisance.propensity` / `fits_treatment` reader (positivity, support report,
   truncation curve, sensitivity readers, OVB, `learned.py:_blip`, replay recipe) and record each
   decision in the progress file.
4. Code: `KnownPropensity` + parser move; `TMLE.fit` keyword; `_fit_nuisances` known branch;
   `TMLEConfig.treatment_mechanism`; bounds rule; refusals (2.5); DRTMLE complete-data lift and
   nested/evaluation refusals; `TMLEMethod` field move, CTMLE/LTMLE refusals; summary line;
   serialize registration; numpydoc for every changed signature (Examples on task-spine targets
   only, per `EXAMPLE_TARGETS`; a `TMLE.fit` example with a randomized frame and explicit GLM learners).
5. Tests 3.1-3.3, refusal tests (spy learner, exact text), study-API tests; update the shipped tests
   that pin the deleted refusal.
6. Mutation proofs M1-M6 (backup with sha256; one at a time).
7. Study harness + R scripts + Dockerfile reuse (no new container unless `tmle3` needs one);
   declaration (law, cells, budgets, red-cell policy) committed BEFORE the run; smoke at 20 reps.
8. Docs: `point-treatment-tmle.md` (new "Known treatment mechanism" section with the 2.3 table),
   `inference.md`, `cv-tmle.md` (one row), `dr-tmle/supported-estimands.md`, `dr-tmle/theorem.md`
   (`g_n ≡ g_0` paragraph), `dr-tmle/index.md:155`, `scope-and-refusals.md`, `evidence.md`,
   `validation-grid.md`, new `method-evidence/known-treatment-mechanism.md`, `user-guide/data-design.md`
   (randomized-trial example using the known array, a working workflow), `workflow.md:64`
   (`randomized=True` vs known array). STE rules; run `python -m tests.prose`, judge, `--update`.
9. Roadmap: delete the X15 row and section; add X29 row + section; update every link to
   `#x15-known-treatment-mechanism` (grep docs, src comments, tests).
10. Checks: ruff format + check (whole tree), mypy, fast suite, `nox -s docs`.
11. Push `agent/beta-x15` (run guard), run the registered study once (last), regenerate artifacts
    (LF), refresh generated tables, re-run the fast suite.

---

## 5. Risks and open questions (proposed decisions)

| # | question | proposed decision |
| --- | --- | --- |
| Q1 | Apply `g_bounds` to a known mechanism? | Yes, for parity, but refuse when the resolved bounds would move a known value (2.4). No silent truncation |
| Q2 | Ship a "known `g`, still estimated" curve (stacked parametric `g` with the `-Π(D | T_g)` term)? | No. The shipped estimated route already gives the efficiency (C3) with a conservative SE; a stacked curve has no comparator. Not added to the roadmap unless the reviewer asks |
| Q3 | Column-name form (`{"active": "p_active", ...}`) to lift the bootstrap refusal? | Not in X15. It would need its own bootstrap evidence; keep the roadmap's stated refusal |
| Q4 | ATT/ATC with known `g` report the inefficient shipped curve | Support (parity with R `tmle` `g1W`), state the inefficiency (C4) in the contract |
| Q5 | LTMLE known node mechanisms | Refuse; new row X29 (1.1). Revisit priority if a reviewer counts `ltmle` `gform` as parity |
| Q6 | `learned_rule=` | Refuse by default; lift in step 3 only if the rule reads `nuisance.propensity` alone and E1 passes for the learned-rule value |
| Q7 | Merge conflicts with X12 (rename) and X8 (strata), X13 (time-to-event input in `fit`) | Start after X13 merges; use X12's names in every message |
| Q8 | The "only used with delta=" message is referenced by RM37's refusal-text registry | grep `tests/` for the text; update the registry entry in the same commit |
| Q9 | Does `tmle3` 0.2.0 at `ed72f8a` expose `LF_known` for a categorical `A` in a spec | If not, the multi-arm pairing is cleverly-only with the exact-law test, and the evidence page says so |

## Orchestrator decisions (2026-10-03)
- LTMLE known node mechanisms: do NOT open X29. R `ltmle` accepts known probabilities through `gform` as a numeric array, so this is comparator parity. X15's implementation starts only after F1, X12 and X13 have merged, so the `sequential.py` conflicts are gone. Include LTMLE known treatment and censoring node mechanisms in X15, paired with R `ltmle` `gform=` (array).
- The reviewer must challenge each refusal under the generous rule (weights=, bootstrap, CTMLE, screen_treatment, learned_rule, treatment_delta, evaluation=, nested). Lift any refusal that needs only the known-g plug-in through existing code paths.
