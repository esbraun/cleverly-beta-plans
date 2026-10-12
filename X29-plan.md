# X29 plan: per-arm outcome-adaptive C-TMLE with baseline strata and missing data (rev 3.1, points only)

Rev 3.1 adopts every finding of `X29-plan-review-rev3.md` (1 HIGH, 7 MEDIUM, 3 LOW, 2 DECISION
items taken as recommended). Section 7 gives the disposition. Rev 3 is saved as `_x29_plan_rev3.md`.

Rev 3 re-scopes X29 to point estimates. X17 applied its declared revert
(`OAT_PER_ARM_INFERENTIAL = False`, `X17-plan.md`, "Orchestrator decision (study red, 2026-10-08)";
`X17-red-diagnosis.md`), so no per-arm `oat` fit publishes an interval, and X29 has no interval
to extend. HANDOFF.md section 2 records the binding decision: "X29 is points only". Rev 2 is saved
as `_x29_plan_rev2.md` and rev 1 as `_x29_plan_rev1.md`. The rev 2 review (`X29-plan-review.md`,
15 findings) stays adopted where its subject survives; section 6 gives the disposition.

Row: X29 in `docs/roadmap.md` at main `287a1fb5` (grid priority 1.11, section "X29. Per-arm
outcome-adaptive C-TMLE with baseline strata and missing data"). The roadmap row already reads
"This row builds the point estimate. F19 holds the interval." Verdict row (o) of
`natural-extension-verdicts.md` already reads "qualifies for implementation of the point
estimate". Branch: the cloud harness pins this session to `claude/project-thread-wgkluv` in
cleverly-tmle, branched from main when implementation starts.

Sources: `_x17_bcvdl.txt` (Benkeser, Cai and van der Laan 2020, arXiv:1901.05056v1; local only,
not re-read in this revision: every locator below is carried from the reviewed rev 2 and from the
shipped X17 contract), the X17 plan, review and red diagnosis, `_x18_estimate.R`,
`_x18_drtmle.R` and `_x18_fluctuate.R` (drtmle 1.1.2, tracked under `_x21_src/` at `538a3a2`), and
main at `287a1fb5`. Every code locator below was re-read at `287a1fb5`.

---

## 0. Keep or defer: recommendation KEEP, as a points-only row

| question | finding | evidence |
| --- | --- | --- |
| Is the point estimate sound without the interval? | Yes, for the base design: on complete data without strata the X17 run found bias equivalent to zero in every cell, and `drtmle` agrees with `cleverly` to 1e-8 in every point. Only the standard error is short. For steps (g) to (j) the claim is argued (1.3) and measured by this row's bias cells and ladder (3.4) | `X17-red-diagnosis.md`, "The red rows" and "Recommendation" |
| What do users get today? | `strata=` runs, but the design ignores `S`. In-sample `delta=` runs, with the non-projection product `g_a(q_a) pi(a, W)`. Cross-fitted `delta=`, `treatment_delta=`, and `ey_obs`, `par`, `paf` with `delta=` raise `CapabilityError` | probe `_x29_rev3_probe.py` and its log, at `287a1fb5` (1.1) |
| What does X29 add? | The shipped in-sample `strata=` and `delta=` points are also consistent when `Qbar_n` is (1.3 holds for any bounded design), so X29 does not repair an inconsistent point. It buys: source fidelity (stratum-local design; observation factors on the design), point parity with `drtmle` `adapt_g` on `DeltaY`, `DeltaA` and `stratify = TRUE`, and three lifted refusal sites: the cross-fitted `delta=` arm-indexed contract, the natural-course method clause, and the missing-treatment collaborative clause. The study reports the RMSE ratio of the new design to the shipped construction, the one measured statement of what the change buys (3.4) | 1.2, 1.5, 2.6 |
| Does it fit the user's policy? | Yes. AGENT-BRIEF.md: "Prioritize parity with the pinned comparators and limiting refusals." Each step is a standard step (finite partition, indicator reduction, chain rule). No interval ships, so the linear-remainder rule has nothing to withhold (1.6) | AGENT-BRIEF.md "User policy"; section 1.6 |
| Is it still a beta row? | Yes. Main's roadmap lists X29 in the main grid as points only. Deferring it would be a roadmap change for the user to make | `docs/roadmap.md:184`, `:401-445` |
| Cost after the re-scope | Smaller than rev 2. No revert flags, no status change, no calibration, band, type I or power cells. The study is points-only: four paired primaries, bias cells with one outcome-wrong control, and a three-rung ladder, about 4 to 6 Python CPU-hours and 0.6 to 1.8 R CPU-hours (3.4) | 3.4 budget |

**Recommendation: keep X29 in beta, as points only.** The alternative is deferring X29 into F19, so
that one row builds the design together with its interval. That saves the implementation and the
study and leaves the shipped values unchanged, but it loses the parity and the three lifted refusals
for beta. F19 needs a new derivation (`X17-red-diagnosis.md`, option (c)), and the point
construction below is what F19 would build on. If the user prefers to defer,
the edit is one roadmap move (the X29 section into Future investigations under F19), and this plan
stays as F19's point construction.

---

## 1. Scope, contract, definition of done

### 1.1 What main ships today (probe at `287a1fb5`)

`_x29_rev3_probe.py` fits `CTMLE(strategy="oat")` (per-arm design, `LinearRegression` outcome,
X17's cubic-in-logit treatment learner, logistic missingness) on `make_missing_outcome(n=600)`
with a random three-level `S`. Log: `_x29_rev3_probe.log`.

| configuration | today | source of the behaviour |
| --- | --- | --- |
| per-arm, complete, no strata | runs; `generated_design_plugin` | X17 revert (`ctmle.py:335-344`) |
| per-arm with `strata=`, in sample or cross-fitted | runs, stratum keys `ate[S=s]` and so on; the design ignores `S` | `_outcome_adaptive_nuisances` (`ctmle.py:1166-1268`) fits `1{A = a}` on `Qbar(a, W)` over all rows |
| per-arm with `delta=`, in sample | runs; the observation factor is the base fit's full-`W` `pi(a, W)` | `_outcome_adaptive_nuisances` replaces only `propensity` and keeps `base.missingness` |
| per-arm with `delta=`, cross-fitted | refused: "C-TMLE (CTMLE, or CollaborativeTMLEMethod) has no audited selection and inference result with cross-fitted arm-indexed missing outcomes" | `_resolve_arm_indexed_missing_contract` (`tmle.py:2035`) |
| `ey_obs`, `par`, `paf` with `delta=` | refused: "currently support ordinary TMLE under their audited implementation contracts" | `_resolve_natural_course_contract` (`tmle.py:2134`, the `_assessment_method != "tmle"` clause at `:2161`) |
| any `CTMLE` with `treatment_delta=` | refused by the collaborative clause | `missing_treatment_refusal` (`composite.py:433`) |
| `missingness_tilt` on a per-arm `delta=` fit | runs on the full-`W` `pi(a, W)` | `missingness.py:463`; shipped test `test_the_missingness_tilt_runs_on_a_withheld_per_arm_fit` |

Every `oat` fit takes `generated_design_plugin`: `ci`, `pvalue` and `std_error` raise, and
`plugin_std_error` and `plugin_interval` carry the diagnostic. X29 does not change that.

### 1.2 What this row changes

X29 makes the per-arm design stratum-local and adds per-arm observation factors on the same scalar
design. **Product form, not one composite regression** (Q1, kept from rev 2). For arm `a`, with
`q_a = Qbar_n(a, W)`:

| factor | regression | rows it is fitted on |
| --- | --- | --- |
| treatment observation (only with `treatment_delta=`) | `Delta_A` on `q_a`: `P(Delta_A = 1 \| q_a)` | every row |
| treatment (X17) | `1{A = a}` on `q_a`: `P(A = a \| Delta_A = 1, q_a)` | rows with a recorded treatment (every row without `treatment_delta=`) |
| outcome observation (new) | `Delta` on `q_a`: `P(Delta = 1 \| A = a, Delta_A = 1, q_a)` | rows with a recorded `A = a` |

With `strata=`, each factor is fitted inside each stratum, on that stratum's rows of each training
complement, and each conditional gains `S = s`. By the chain rule on the design sigma-field, the
product is `P(C_a = 1 | q_a)` (or `P(C_a = 1 | q_a, S)`), with `C_a = Delta_A Delta 1{A = a}`. This
holds for every law. It is the X23 composite mechanism, regressed on the design instead of on `W`.

- **Missing outcome only.** The fit stays on the shipped `"missing_outcome"` route
  (`missing_data_route`, `composite.py:84`). `nuisance.propensity` is the treatment factor and
  `nuisance.missingness` is the `(n, K)` observation factor. The arm covariate
  `1{A=a} / (g_a pi_a)` on the observed rows is `C_a / P(C_a = 1 | q_a)`, the X23 composite
  covariate bit for bit.
- **Missing treatment.** The fit takes the X23 `"composite"` route. `composite_state`
  (`composite.py:324`) builds the view and the product. `treatment_observation` is `(n, K)` for
  this fit, one column per arm. The `(n,)` form stays for TMLE and DRTMLE.
- **Natural course with `delta=`.** `natural_course_submodel` reads `pi` at the realised arm, which
  is `P(Delta = 1 | A, Qbar(A, W))`, the design of step (j). No new nuisance.
- **The tilt keeps the full-`W` model** (Q5, kept). The base fit keeps fitting
  `P(Delta = 1 | A = a, W)` (on the composite route, `P(Delta = 1 | A = a, Delta_A = 1, W)`). It is
  stored in a new `NuisanceEstimates.tilt_missingness` field that no targeting code reads.
  `missingness_tilt` and `tipping_gamma` read it through one accessor (2.2). The full-`W`
  treatment-observation learner is skipped, because nothing reads it.
- **No new targeting code.** The stratified submodel, the mean and natural-course fluctuations,
  `_stratum_natural_course`, `embed_stratum_curve` and the stacked plug-in curve are shipped.
- **No status change.** `per_arm_design_admits` (`ctmle.py:405-441`) and
  `OAT_PER_ARM_INFERENTIAL` are untouched. Rev 2's two revert flags are dropped (section 6).

### 1.3 Contract (new subsection of `collaborative-tmle.md`, after the per-arm design: "Baseline strata and missing data in the per-arm design")

The contract states what the point estimate is and when it is consistent. It claims no limit
distribution, no rate and no interval.

| item | content |
| --- | --- |
| base construction | Benkeser, Cai and van der Laan (2020), Section 3 steps 1-7 (preprint arXiv:1901.05056v1 locators, as F19 labels them), as the shipped per-arm contract states it, for each arm |
| what the point claims | consistency for the arm mean when `Qbar_n(a, .)` is consistent for `Qbar_0(a, .)` in `L2(P_0)`. The exact expansion, with `D(Q, G) = C_a/G (Y - Q) + Q - Psi(Q)` and the targeting step solving `P_n D(Q*_n, G_n) = 0`: `psi_n - psi_0 = (P_n - P_0) D(Q*_n, G_n) + R_2`, `R_2 = P_0[(P(C_a = 1 \| W) - G_n)/G_n (Qbar_0 - Q*_n)]`. (1) `R_2 -> 0` by Cauchy-Schwarz when `\|Q*_n - Qbar_0\| -> 0`, because the clipping (`g_bounds`, `nuisance_bound`) bounds every realised factor, and so `G_n`, below. `R_2` is linear in the error, which is harmless for consistency (1.6). (2) `(P_n - P_0) D(Q*_n, G_n) -> 0` needs a Glivenko-Cantelli class for the fitted functions in sample; cross-fitted, it holds with bounded functions and no class condition. (3) `Q*_n -> Qbar_0` needs `eps_n -> 0`, which holds for the logistic fluctuation with `G_n` bounded below. The admitted one-step and linear variants (2.5b) do not solve `P_n D = 0` exactly; they are consistent by their plug-in form, `Psi(Q*_n)` with `Q*_n -> Qbar_0`. `rr`, `or`, `par` and `paf` follow by the continuous mapping, strata by a finite partition, and `repeats > 1` as the median of finitely many consistent points. No step needs a new limit theorem. This is the shipped per-arm claim ("the point estimate stands"), carried to each step below. With `Qbar_n` inconsistent, the estimator has neither leg, as the shipped module docstring states (`ctmle.py:84-93`), and the outcome-wrong control of 3.4 shows it |
| what the point does not claim | asymptotic linearity, a rate, or an interval. Theorem 1's condition (v) fails for an estimated outcome regression (`X17-red-diagnosis.md`), and the X29 steps inherit that failure. F19 holds the term. The plug-in standard error stays a diagnostic under `plugin_std_error` |
| step (g): baseline strata | a finite partition into a fixed number of strata with `P(S = s) > 0`. A stratum parameter is the parameter of the law given `S = s`. The per-arm construction runs inside each stratum, with each factor fitted inside the stratum. The stratified update `Q*(a, W) = expit(logit q_a + sum_s eps_{a,s} 1{S=s} / (P_n(S=s) G_{a,s}(q_a)))` is a function of `(q_a, S)`. The marginal estimate is the `P_n(S = s)` mixture. The marginal design conditions on `(q_a, S)`, finer than `q_a`, so the marginal differs from an unstratified fit. Stratified DR-TMLE states the same convention (`dr-tmle/supported-estimands.md`, "Baseline strata") |
| step (h): missing outcome, arm means | an indicator reduction. On `O'_a = (W, C_a, C_a Y)`, the per-arm construction applies as stated, with `Qbar_0(W) = E[Y \| C_a = 1, W]` and the design target `P(C_a = 1 \| q_a)`. Double robustness in the consistency argument: `E[C_a (Y - Qbar_0(W)) \| W] = 0` by the definition of `Qbar_0`, so `P_0 D(Qbar_0, G*) = 0` for every design `G*`, with no MAR assumption on the design. **MAR enters through `Qbar` only**: `E[Y(a)] = E_W Qbar_0(W)` under the identification conditions below |
| step (i): missing treatment | the same reduction with `C_a = Delta_A Delta 1{A = a}` and three factors. In sample only. The identification conditions are the X23 composite conditions |
| step (j): natural course with a missing outcome | the per-arm construction with `Delta` as the treatment, `X = (A, W)` as the covariates, `Qbar(X) = E[Y \| A, Delta = 1, W]`, and the design `(A, Qbar_n(A, W))`, the scalar design refined by the arm. The update `expit(logit Qbar_n(A, W) + eps / pi_A(q_A))` is measurable in `(A, q_A)`. The shipped coefficient solves the single pooled natural-course equation. `par` by linearity and `paf` by the delta method on the stack with the arm means. With strata, step (g) applies on top |
| Appendix C | p. 24 ends: "We leave to future work the identification of general strategies for selecting adaptive censoring mechanism target parameters." Steps (h)-(j) are not such a general strategy. Each data structure has the per-arm construction's form, and the target is the same projection, refined by a finite partition |
| one estimator, two routes | the missing-outcome route and the X23 composite route give the same arm covariate without a missing treatment (3.1 #6) |
| identification conditions | (X23) `Y(a) ⊥ A \| W`; `Y(a) ⊥ Delta_A \| A, W`; `Y ⊥ Delta \| A, Delta_A = 1, W`; `W` complete on every row; positivity `P(C_a = 1 \| W) > 0` almost surely (per stratum with strata). Positivity is also what transfers `L2(P(. \| C_a = 1))` consistency of `Qbar_n` to `L2(P_0)`. The design bounds do not imply it, and an instrument can push it toward 0. With strata: a fixed number of strata, each with positive mass, and the conditions inside each stratum |
| parity and design-gap conditions | each factor's projection lies inside its bound (`g_bounds` for the treatment factor, `nuisance_bound` for each observation factor). Consistency does not need this, because the clipping bounds the realised factors. It serves the `drtmle` parity (the product floor `tolg`) and the design-gap witnesses (3.4 condition d) |
| admitted (points; status `generated_design_plugin`) | every per-arm configuration with `strata=`, `delta=` or both, in sample and cross-fitted; and `treatment_delta=` in sample, with or without `strata=`. Estimands: `ey, ey1, ey0, ate, rr, or`; and `ey_obs, par, paf` without a missing treatment, marginal and per stratum. Outputs: points, the plug-in diagnostics, X20 contrast points, `describe()` and `summary()` |
| still refused | 2.6 |
| bootstrap | diagnostic framing on every `oat` fit (shipped) |

### 1.4 Definition of done

- The per-arm design fits per stratum and fits the observation factors (1.2), in both builders. The
  tilt reads the full-`W` model.
- The X17 complete, unstratified per-arm arrays are byte-identical to the X17 baseline (3.5). So are
  the shared-design arrays, the X23 composite arrays and the stratified DR-TMLE arrays.
- Every `oat` fit keeps `generated_design_plugin`. The 2.6 refusals raise their exact messages
  before any learner. The three lifted refusal sites of 1.1 run.
- The fast tests, witnesses and mutation controls of 3.1 and 3.2 pass.
- The registered study `ctmle-oat-per-arm-strata-missing` (3.4) runs once, last, through the
  TRACKER.md study queue, and publishes under its declared policy and reading rule.
- Docs (step 9), verdict row (o) "shipped (point estimate)", the prose ledger judged, and the
  roadmap edits (step 10).
- `ruff format`, `ruff check`, `mypy`, the fast suite, `python -m tests.prose` and `nox -s docs` pass.
  CI is green on the PR head, and the PR is mergeable.

### 1.5 Parity table (points)

Line numbers are of `_x18_estimate.R` (drtmle 1.1.2), as the rev 1 review verified them. Step 2
re-confirms them against `_x21_src/` at `538a3a2`.

| comparator | construction | `cleverly` after X29 |
| --- | --- | --- |
| `drtmle` binary recode per arm (the X17 recode), with `DeltaY`, `DeltaA` and `stratify = TRUE` | under `adapt_g` the design is the `Qn` columns (lines 70-95). `gn_DeltaA`: `DeltaA` on every row (116-169). `gn_A[[1]]`: `P(A_rec = 1 \| DeltaA = 1, Qn)`, two-level GLM branch (316-331). `gn_DeltaY[[1]]`: the glm `stratify` branch on rows with `DeltaA == 1 & A == a` (521-548). `gn[[1]] = gn_A * gn_DeltaY * gn_DeltaA` (585-591); `tolg` floors the product only (593-596) | the product form of 1.2, in sample: the paired primaries `missing_outcome`, `three_arm_missing` and `missing_treatment`. The shipped pairing reads `estimate`, `covered`, `inference_estimate` and `std_error` of both implementations (`comparison.py:31`), so the R runner supplies an SE for every paired estimand (3.3). On both sides that SE is the Theorem 1 plug-in curve, so its coverage reading is the X17 term on both sides (3.4 reading rule). The claim this row makes from the pairing is point agreement |
| the same call on each stratum's rows | the stratum parameter is the parameter of the subset law | the stratum points of the `strata` primary. The marginal point is paired too (3.3) |
| `drtmle` with `stratify = FALSE` | the `DeltaY` formula has no `A`, so it fits `P(Delta = 1 \| q)` on all recorded rows | the "observation factor on every row" mutation (3.2), not a parity target |
| `drtmle` with `cvFolds > 1` | stitched out-of-fold `Qn` | no parity claim |
| natural course | `drtmle` has none with `adapt_g` (a one-level `a_0` fails, X17 3.3) | truth only, in property cells, never in a paired primary (the pairing raises on an estimand one side lacks, `pairing.py:54-62`) |

`drtmle`'s `stratify` stratifies the `DeltaY` regression by arm. It is not a baseline stratum, and
`references.md` keeps the two words apart.

### 1.6 Linear-remainder statement (AGENT-BRIEF.md, 2026-10-08 rule)

X29 ships no interval, p-value or standard error. The per-arm design does have the pattern: the
mechanism is fitted on the estimated index `Qbar_n(a, W)`, and the remainder `R24` is linear in
`Qbar_n - Qbar_0` (`X17-red-diagnosis.md`; `LINEAR-REMAINDER-AUDIT.md`, the C-TMLE OAT row). The
rule's response is to withhold, which every `oat` fit already does. The plug-in diagnostic keeps
its shipped name and wording. The point claim (1.3) needs only consistency and does not rest on
the remainder being second order. No detecting cell is needed, because no interval ships.

---

## 2. Design

### 2.1 Nuisance code (`ctmle.py`)

- **One helper per arm and factor.** `_per_arm_factor(learner, design_column, target, fit_mask,
  folds, data, seed)` wraps `cross_fit_predictions(..., task="classification", classes=(0.0, 1.0),
  clip=(0, 1), fit_mask=...)` and returns the class-1 column. With strata it loops over the strata
  and stitches by stratum, the `_stratified_column` pattern (`reduced.py:898`). The helper sits in
  `ctmle.py`, so `reduced.py` and the DR-TMLE arrays stay untouched.
- **Fit masks.** Treatment observation: `S == s`. Treatment: recorded treatment and `S == s`.
  Outcome observation: recorded `A == a` and `S == s`.
- **Constant targets.** A factor whose training target is constant at 1 inside a mask (for example
  no missing outcome among arm `a`'s rows in stratum `s`) predicts 1 there and fits no learner. Step
  5 checks how `predict_probabilities` handles one class. A target that cannot be fitted is refused
  before any learner (2.6 R3).
- **Cross-fitted.** `_cross_fit_outcome_adaptive.run_fold` (`ctmle.py:1270`, `:1312`) builds the
  design from the fold's outcome model as now. It fits each factor on `train` rows under the masks,
  per stratum, and predicts the `test` rows. The X17 nesting holds: no validation outcome and no
  validation `Delta` reaches its own row's factors.
- **Base fit.** `_fit_nuisances` gains `fit_treatment_observation: bool = True`. A per-arm fit
  passes `False`. The full-`W` outcome-observation model is still fitted and moves to
  `tilt_missingness` (1.2). The shared design and the selector strategies keep the current call and
  stay byte-identical.
- **Seeds.** One seed for every arm, factor and stratum, as X17.
- **`CTMLEOutcomeAdaptiveFit`** (`ctmle.py:626`) gains `strata: tuple[str, ...]`,
  `factors: tuple[str, ...]` (for example
  `("P(A=a|Delta_A=1,Qbar(a,W),S)", "P(Delta=1|A=a,Delta_A=1,Qbar(a,W),S)")`) and
  `risk_by_factor: Mapping[str, float]`. `describe()` and `summary()` name the factors and strata.
  The diagnostics list has one entry per arm, factor and stratum.

### 2.2 Shared machinery edits

| file | edit |
| --- | --- |
| `estimators/_nuisance.py` | `NuisanceEstimates.tilt_missingness: FloatArray \| None = None` (class at `:453`). A module accessor `tilt_missingness(nuisance, lower)` returns the bounded `tilt_missingness` when set, else `nuisance.bounded_missingness(lower)` (`:672`) |
| `estimators/_strata.py` | generalize `refuse_untrainable_stratum_folds` (`:189`) with a `family` argument (`"reduced regression"`, `"treatment design"`, `"observation design"`) and a no-strata mode. No sibling function (2.6 R3) |
| `estimators/composite.py` | `composite_mechanism` (`:216`) and `composite_clipping_mask` (`:263`) accept `treatment_observation` of shape `(n,)` or `(n, K)`; `(n,)` keeps its arithmetic bit for bit. `missing_treatment_refusal` (`:433`): a per-arm `oat` `CTMLE` skips the collaborative clause **and** passes the method gate (`method not in ("tmle", "drtmle") and not per_arm_oat`). `per_arm_oat` is one shared predicate, `is_per_arm_oat(estimator)` in `ctmle.py`. `per_arm_design_admits` reads the same predicate, so the two cannot disagree. `_message` names per-arm outcome-adaptive `CTMLE` with "for point estimates". Module docstring: name per-arm `CTMLE` and Benkeser, Cai and van der Laan (2020) beside the 2017 Theorem 1, and the `(n, K)` carrier. `missing_data_route` docstring: the per-arm rows |
| `estimators/tmle.py` | (1) a hook `_admits_natural_course_with_missing(self) -> bool` (TMLE `True`; DRTMLE and CTMLE `False`; per-arm `oat` CTMLE `True`), read by `_resolve_natural_course_contract` (`:2134`) in place of `self._assessment_method != "tmle"` (`:2161`). Every other natural-course clause stays. Its refusal prefix changes (2.6 R2). (2) a new `CTMLE` override of `TMLE._on_arm_indexed_stacked_surface` (`:2021`) returns `False` for a per-arm `oat` fit. Its three call sites (`:2045`, `:2223`, `:2532`) are refusal or preflight sites, so no estimate moves. 2.5b lists each clause it drops. The general scale rule still applies |
| `sensitivity/missingness.py` | `missingness_tilt` (`:267`, the read at `:463`) and `tipping_gamma` (`:506`) read the accessor, not `bounded_missingness` |
| `sensitivity/positivity.py`, `validation/nuisance.py`, the `tmle.py` factor labels | the factor labels read the fit's design (`P(A=a\|Delta_A=1,Qbar(a,W))` and so on) for a per-arm `oat` fit. `truncation_curve(mechanism=True)` and the positivity report read the design factor. Audit in step 4 |

### 2.3 Status

No change. Every `oat` fit takes `generated_design_plugin` through `CTMLE._inference_status`
(`ctmle.py:810-854`). `per_arm_design_admits` keeps its exclusions of strata and missing data, so a
later F19 row that sets `OAT_PER_ARM_INFERENTIAL` cannot admit an X29 configuration without its own
evidence. Its docstring gains one sentence that says so. A test pins that every X29 configuration
withholds (3.1 #9).

### 2.4 Interactions (points)

| setting | decision | argument |
| --- | --- | --- |
| fixed weights | admitted with strata and with missing data | the chain rule for a known weight under the reduction. The stratum mass is `P_n(S = s)` under the weights. Evidence: 3.1 #10 and the `robustness_contract/weighted_strata_missing` cell |
| estimated weights | admitted; status as every `oat` fit | no interval is claimed |
| repeats | admitted, complete and missing data, for arm targets. The report is the coordinatewise median of the repeat points | a point claim only. The natural-course "set repeats=1" refusal stays (shipped) |
| cross-fitting with strata | admitted | fold-local factors per stratum; one pooled coefficient per arm and stratum block |
| cross-fitting with missing outcome | admitted: arm targets; `ey_obs`, `par`, `paf` under the natural-course contract's cross-fitted clauses (binary outcome, unweighted, no clusters) | step (h) on `O'_a` |
| cross-fitting with missing treatment | refused (2.6 R1) | X23 ships the composite in sample only; F21 holds every cross-fitted fit with a missing treatment |
| natural course with strata | admitted, marginal and per stratum | step (g) on step (j). Evidence: 3.1 #7b and the natural-course estimands of `robustness_contract/strata_missing` |
| bands | none: no interval | as every `oat` fit |
| bootstrap | diagnostic framing | shipped |
| `id=` | refused (F22) | unchanged |
| `ey_obs`, `par`, `paf` with a missing treatment | refused (X23 `_UNIDENTIFIED_TARGETS`, `composite.py:419`) | unidentified |

### 2.5b The arm-indexed stacked-contract clauses a per-arm fit leaves

`_resolve_arm_indexed_missing_contract` (`tmle.py:2035`) no longer runs on a per-arm fit. Its
clauses protect the stacked CV-TMLE interval; a per-arm fit claims a point only.

| clause | disposition for a per-arm cross-fitted `delta=` fit | pinned by |
| --- | --- | --- |
| C-TMLE | reached by the selector and shared designs only | 3.1 #12 |
| linear fluctuation | admitted (points) | 3.1 #9 |
| one-step update | admitted (points) | 3.1 #9 |
| target weights | admitted (points) | 3.1 #9 |
| `cv_evaluation=True` | refused earlier by `CTMLE.__init__` | shipped test |
| `att`, `atc` | refused earlier by `CTMLE._check_estimands` | shipped test |
| continuous outcome, `q_bounds=None` | refused by the general scale rule, which still runs (the probe hit it) | 3.1 #12 |
| supplied `split_plan` | the general fold-policy rule refuses a plan with no generator record; a plan with a record is admitted, as for X17 | 3.1 #12 |
| `repeats != 1` | admitted for arm targets (2.4) | 3.1 #9 |
| `targeting_scheme="fold"` | refused earlier by `CTMLE._validate_ctmle_settings` | shipped test |
| weights | admitted (2.4) | 3.1 #9, #10 |
| `id=` | refused earlier (F22) | shipped test |
| strata | admitted (2.4) | 3.1 #1, #7b |
| bootstrap | admitted with diagnostic framing | 3.1 #9 |

Step 3 re-reads the clause list at `tmle.py:2035-2133` and adds any clause this table misses.

**Preflight.** `_preflight_missing_outcome_folds` (`tmle.py:2209`) runs the arm-indexed content
preflight for `tmle` only. A per-arm `CTMLE` fit gets the general `_check_training_support`
(`tmle.py:2545`) and R3, which checks every arm, factor and stratum. 3.1 #12 has a fold with no
respondent in arm `a`.

### 2.6 Remaining refusals, exact messages

R1. `missing_treatment_refusal`, collaborative clause, now reached only by the selector strategies
and the shared design:

> reason: "The C-TMLE selector strategies have no collaborative score for the composite indicator
> (roadmap F5), and the shared outcome-adaptive design (oat_design='shared') has no composite
> construction (roadmap F19)." remedy: "Fit TMLE or DRTMLE, or fit
> CTMLE(strategy='oat', oat_design='per_arm') for point estimates."

A per-arm `oat` fit passes the collaborative clause and the method gate (2.2). Cross-fitted, it
meets the shipped F21 sentence unchanged. In sample with `ey_obs`, it meets the shipped
`_UNIDENTIFIED_TARGETS` sentence. The `_message` lead sentence gains "and, for point estimates,
per-arm outcome-adaptive CTMLE" after "on in-sample TMLE and DRTMLE".

R2. The C-TMLE clause of the arm-indexed stacked contract:

> "C-TMLE selector strategies and the shared outcome-adaptive design (oat_design='shared') have no
> audited selection and inference result with cross-fitted arm-indexed missing outcomes. Use the
> ordinary TMLE (TMLE, or TMLEMethod), or CTMLE(strategy='oat', oat_design='per_arm') for point
> estimates"

The natural-course contract. Prefix:

> "NaturalCourseMean, PAR and PAF with missing outcomes currently support ordinary TMLE and, for
> point estimates, the per-arm outcome-adaptive CTMLE under their audited implementation
> contracts; {reason}"

Method clause:

> "use ordinary TMLE, or CTMLE(strategy='oat', oat_design='per_arm') for point estimates; the
> C-TMLE selector strategies, the shared outcome-adaptive design and DR-TMLE need separate
> targeting and inference results"

Step 3 reads the shipped sentences and keeps every word this plan does not change.

R3. The generalized `refuse_untrainable_stratum_folds(data, folds, family=...)`, after the fold
draw and before any learner. It runs in `CTMLE._nuisances` **before `self._fit_nuisances`**, where
`_preflight_selection_folds` runs (`ctmle.py:1017-1018`), or in a CTMLE fold-preflight override.
The top of `_outcome_adaptive_nuisances` is too late: by then the outcome and missingness learners
have been fitted (`ctmle.py:1001-1031`). R3 also checks, per training complement (and per stratum):
a nonrespondent for the full-`W` tilt model `P(Delta = 1 | A, W)`, which the lifted arm-indexed
preflight used to require; the two-per-class rule of `_super_learner_inner_split_roles`
(`tmle.py:2352`) for every factor target when the resolved learner is a package Super Learner; and
the scalar `ey_obs` request, for which `_preflight_training_support` returns early
(`tmle.py:2532`). The exception type stays `ValueError`, as `_strata.py:189-232` raises. Messages:

> cross-fitted: f"inside {where}: a cross-fitting fold has no trainable rows for the
> outcome-adaptive {family} of arm {arm!r}. " + `_POST_DRAW_REMEDY.format(remedy="declare fewer
> baseline strata, or fit with cross_fit=False")`
>
> in sample: f"inside {where}: no row of arm {arm!r} has {what}, so the outcome-adaptive {family}
> of that arm cannot be fitted. Declare fewer baseline strata."

`where` is "baseline stratum {label}", or "the sample" without strata (then the cross-fitted remedy
is "fit with cross_fit=False", and the in-sample sentence ends at "cannot be fitted."). The tilt
check uses `family` "missingness model" and `what` "a missing outcome". The shipped function already
checks the in-sample complement (`complements = [every]`) with its cross-fitting wording. The
DR-TMLE call keeps that wording bit for bit; the new in-sample sentence applies to the new families
only. `family` is
"treatment design" (needs a recorded row with `A = a` and one with `A != a`) or "observation design"
(needs a recorded row with `A = a` and an observed outcome). The DR-TMLE call keeps
`family="reduced regression"` and its message bit for bit.

### 2.7 The `generated_design_plugin` reason after X29

The shipped reason (`_inference_status.py:202-219`) stays, with one change. "The per-arm design,
oat_design='per_arm', applies Benkeser, Cai and van der Laan (2020), Theorem 1, to each arm." becomes
"The per-arm design, oat_design='per_arm', applies the construction of Benkeser, Cai and van der
Laan (2020), Theorem 1, to each arm, inside each baseline stratum, and to the composite indicator of
a missing outcome or treatment." Every other field stays.

---

## 3. Evidence

### 3.1 Fast tier (new `tests/unit/test_outcome_adaptive_per_arm_extensions.py`, xdist group `outcome_adaptive_per_arm`)

Shared support: the X17 `_SaturatedCategorical` learner, `tests/discrete_law_oat.py`, and a fixed
outcome learner that returns a declared function of `W` (the `WOnlyTreatment` pattern of
`test_stratified_drtmle_exact.py`). Each check reads points and, where a check needs the curve,
`plugin_std_error`, the shipped diagnostic.

1. **Exact subset (strata).** A finite law with three unequal strata, where `g` depends on `S` given
   `q_a`. Each stratum point equals an unstratified per-arm fit on the stratum subset with the same
   fixed outcome function, to 1e-9; the plug-in curves to 1e-6. In sample and cross-fitted (same
   fold labels), complete, with `delta=`, and with `treatment_delta=` (in sample), at K=2 and K=3.
   **Witness:** the design fitted on all rows moves a stratum point by more than 1e-3.
2. **Marginal = mixture.** The marginal point equals `sum_s P_n(S=s) psi_s` to 1e-12. Its plug-in
   curve equals the linearity curve with the mass term. Witness: the mass term has norm above 1e-3.
3. **Composite design (exact law).** A discrete law where `pi(a, W)` varies inside a tie cell of
   `q_a`. With the saturated learner, the factor product equals the cell share of `C_a = 1` to
   1e-12. It differs from the shipped `g_a(q_a) pi(a, W)` by more than 0.05 on the tie cell.
4. **Longhand construction on `O'_a`.** A numpy/scipy longhand of steps 1-7 on `(W, C_a, C_a Y)`
   with the product design gives `psi` and the plug-in SE. They agree with the fit to 1e-8. Binary
   and three-arm with `delta=`; binary with `treatment_delta=`, with and without `strata=`. The
   outcome learner is estimated, so `eps` is nonzero: witness `|eps_a| > 1e-3` for every arm.
   **4b (cross-fitted).** The same longhand with the fit's fold labels: each fold's outcome model and
   factors refitted on that fold's training rows, then the pooled fluctuation. Binary with `delta=`:
   `psi` and the plug-in SE to 1e-8. This checks the curve the cross-fitted cells read.
5. **Consistency witness, exact law.** With an oracle `Qbar` and the saturated learner, the point
   equals the truth to 1e-12 under `delta=`, for the arm means and the natural course, for any
   design (the double-robustness identity of 1.3 (h)). Contrast: a misspecified outcome function
   with the same design misses the truth by more than 1e-3. Also with an oracle `Qbar`, the plug-in
   curve equals `D(Q_0, G_0(. | Q_0))` on `O'_a` row by row to 1e-12, and the natural-course curve
   equals its counterpart with the design `(A, Qbar_0(A, W))` row by row, so the diagnostic is the
   paper's curve. #5 is blind to the design in the point (`eps = 0`); #4 and #7 carry it.
6. **Route identity.** Without a missing treatment, the per-arm arm covariate on the missing-outcome
   route equals `composite_state(...)`'s covariate bit for bit (local); `rtol=1e-12` in CI.
7. **Natural course and PAR/PAF.** With an estimated outcome, on a law where `pi` differs across arms
   given `q`, the `ey_obs` point equals a longhand with the design `(A, Qbar_n(A, W))` to 1e-8.
   Witness: `|eps_nc| > 1e-3`. The `par` and `paf` points equal `ey_obs - ey0` and
   `1 - ey0 / ey_obs` to 1e-12.
   **7b (strata).** Each stratum `ey_obs` equals an unstratified per-arm fit on the stratum subset,
   to 1e-9. The marginal `ey_obs` equals the `P_n(S=s)` mixture. In sample and cross-fitted.
8. **Scores.** Every arm-by-stratum block and every natural-course score are below 1e-8. Witness: the
   initial scores are nonzero and differ in sign across strata.
9. **Status matrix.** Each 1.3 admitted configuration runs, reports points and the plug-in
   diagnostics, and takes `generated_design_plugin`: `ci`, `pvalue` and `std_error` raise. This
   includes the 2.5b admitted clauses (linear, one-step, target weights, weights, repeats, bootstrap
   with diagnostic framing). With `OAT_PER_ARM_INFERENTIAL` monkeypatched to `True`, every X29
   configuration still withholds (2.3). **9b (admitted variants).** Iterative and linear fluctuation:
   every score below 1e-8 (#8). One-step update: the point equals a longhand to 1e-8. Target weights:
   the point equals a longhand with weights `C_a / G` to 1e-8.
10. **Fixed weights = duplication.** In sample (cross-fitted folds change with duplicated rows),
    integer weights in {1, 2, 3} give the duplicated-row `psi`, with strata and with `delta=`, to
    solver tolerance. The cross-fitted weighted claim rests on the weighted bias cell (3.4).
11. **Fold-local nesting.** Change every validation-fold outcome and every validation-fold `Delta`.
    Each row's own factors and its initial `Qbar` stay the same.
12. **Refusals.** R1 (selector and shared: new text; per-arm cross-fitted: the F21 sentence; per-arm
    in-sample `ey_obs` with `treatment_delta=`: the `_UNIDENTIFIED_TARGETS` sentence), R2 and R3
    raise their exact messages before any learner (`never_fit_learners`). R3 at K=2 and K=3, in
    sample and cross-fitted, with and without strata, including a fold with no respondent in arm
    `a`. The DR-TMLE R3 message is unchanged. The scale rule and the generator-record rule still
    refuse a per-arm cross-fitted `delta=` fit.
13. **Save and load.** Status, `oat_design`, strata, factors and `tilt_missingness` survive.
14. **Capability rows.** RM23 predicates and the kind sweep: points available and inference
    unavailable for the admitted requests; `missingness_tilt` available on a per-arm `delta=` fit.
15. **No "efficien".** The new summary and describe strings do not contain it.
16. **Byte identity.** The 3.5 baselines.
17. **Tilt witness.** A law where `pi(a, W)` varies inside a `q_a` tie cell and `A` depends on `W`
    given `q_a`. On a per-arm `delta=` fit, the tilt at `gamma = ±1` equals a longhand with
    `pi(a, W)` to 1e-10. It differs from the design-factor version by more than 1e-3. A per-arm fit
    with missing data and `repeats=3` reaches the multi-draw branch (F21 asks for its own witness,
    `roadmap.md:1402-1404`): at `gamma = 0` the tilt equals the reported point, and at `gamma = ±1`
    it equals the median over draws of a per-draw longhand, to 1e-10.
18. **Constant targets.** A stratum where every arm-`a` row responds: the observation factor is 1
    there and no learner is called for it (a counting learner records zero calls).
19. **Shipped tests X29 inverts** (edited in step 5). `test_natural_course_boundary.py:151-160` pins
    `CTMLE(strategy="oat")` (per-arm by default) to the variant refusal: re-target it to
    `oat_design="shared"` and a selector strategy, and keep the per-arm case as an admitted run.
    The `ctmle` row of `test_arm_indexed_stacked_mar.py:129` uses the default `greedy` strategy and
    stays. Step 5 greps the tests for every other `strategy="oat"` refusal pin
    (`test_refusals_before_the_nuisance_fit.py` included).

### 3.2 Mutation controls (monkeypatch or `tests.unit._source_mutation.mutate`; one probe process; hash-verified backup if a source file is touched)

| mutation | must fail |
| --- | --- |
| fit each factor on all rows, pooled across strata | #1, #7b |
| drop the mass term from the marginal plug-in curve | #2 |
| drop `Delta` from the design (observation factor = 1) | #3, #4 |
| use the full-`W` `pi(a, W)` as the observation factor (the shipped behaviour) | #3, #4 |
| fit the observation factor on every row (`P(Delta=1 \| q_a)`, not given `A = a`) | #3, #4 |
| fit the treatment factor on every row, an unrecorded treatment counted as not `a` | #4 (missing treatment) |
| read the natural-course `pi` at arm 0, not the realised arm | #7 (#5 is blind: `eps = 0`) |
| the constant-target rule fits the learner anyway | #18 |
| `is_per_arm_oat` admits `oat_design="shared"` | #12 |
| broadcast arm 0's treatment-observation column to every arm | #4 (missing treatment) |
| fit a factor on stitched global out-of-fold `Qbar` | #11, #4b |
| `per_arm_design_admits` stops excluding strata or missing data | #9 |
| drop the weights from the factor fits | #10 |
| the tilt reads `nuisance.missingness` (the design factor) | #17 |

### 3.3 Comparator pairing (`drtmle` 1.1.2 by binary recode, in sample, points)

- New runner `tests/canonical/drtmle_oat_per_arm_strata_missing/run_drtmle_oat_per_arm_strata_missing.R`
  on the pinned `tests/canonical/drtmle/Dockerfile`. A new runner keeps the X17 runner hash, which
  is gated, unchanged. It runs under the RM39a1 isolated, resumable R phase (and RM39a2's adapters
  if RM39a2 has merged by step 7).
- Call per replicate and arm `a` (and per stratum subset for `strata`):

  ```r
  A_a <- as.numeric(!is.na(A) & dA == 1 & A == a)   # 0, never NA, on unrecorded rows
  drtmle(W, A = A_a, Y = ifelse(dY == 1, Y, NA), DeltaY = dY,
         DeltaA = dA,                                # always passed; all ones without treatment_delta
         a_0 = c(1, 0), adapt_g = TRUE, stratify = TRUE,
         Qn = list(q_a, q_a),
         glm_g = list(A = B, DeltaY = B, DeltaA = B), # B: the X17 cubic-in-logit(Q1W) basis
         cvFolds = 1, guard = NULL, targeted_se = TRUE, tolg = 1e-4, returnNuisance = TRUE)
  ```

  Why `A` is never `NA`: the two-level branch tests `length(a_0) == length(unique(A))` (lines 179 and
  318), and `unique` keeps `NA`, so an `NA` sends the call into the multi-level branch, whose
  `colnames(thisDat)` line (351) fails on the `Qn` design. `drtmle`'s default `DeltaA =
  as.numeric(!is.na(A))` (`_x18_drtmle.R:207`) would then be all ones, so `DeltaA` is passed
  explicitly. `Y = NA` on `DeltaY = 0` rows is safe, as the X23 composite pairing showed.
  `stratify = TRUE` is required (1.5). Read `tmle$est[1]` and `tmle$cov[1, 1]`.
- **A standard error for every paired estimand** (the harness reads `std_error` and `covered` of
  both implementations, `comparison.py:31`, `:153-200`; `performance.py:236-261` writes the
  reference's own truth rows). Arm means: `tmle$cov[1, 1]`. Contrasts (`ate`, `rr`, `or`): the R
  runner rebuilds each arm's curve with the composite design and checks it against `tmle$cov` to
  1e-8, as the X17 runner does, then applies the delta method on the stack.
- **Marginal of the `strata` primary.** Paired. The R runner computes the `P_n(S=s)` mixture of the
  subset points and its SE from the embedded subset curves plus the mass term. No harness hook
  builds reference rows in Python, so this stays in R.
- **Bounds.** `drtmle` floors the product at `tolg`; `cleverly` bounds each factor. The laws keep
  every factor projection inside its bound (3.4 condition d), and `tolg = 1e-4` is below every
  product. Each replicate records the rows at any bound. A nonzero count is reported, not dropped.
- **Smoke** (1 replicate per law, local thread through the queue): `length(tmle$est) == 2`;
  `gn[[1]]` equals the `cleverly` product to 1e-6; points agree to 1e-6; `cleverly`'s
  `plugin_std_error` equals `drtmle`'s SE to 1e-6 for every paired estimand. If it fails after the
  alignments, record the reason in `X29-progress.md` before the declaration commit, drop that
  pairing, and keep 3.1 #4.

### 3.4 Registered study `ctmle-oat-per-arm-strata-missing` (points)

**Laws** (new `tests/studies/oat_per_arm_extension_laws.py`; numbers from a new
`_x29_law_design.py`, saved with its log beside this plan; the repo test recomputes them). They
extend the X17 active laws (`tests/studies/oat_per_arm_laws.py`): `W = (W1, W2, W3)` iid N(0, 1),
`W3` an instrument, an `A x W` interaction per arm, binary `Y`.

| law | added piece (candidate; step 7 may move a coefficient only to meet a condition below, before the declaration commit, and records the move) |
| --- | --- |
| `strata_missing` | `S` in {0, 1, 2}, P = (0.5, 0.3, 0.2), independent of `W`. `logit Qbar_0` = X17 `binary_active` index + `0.3 S` (a=0), + `(0.6 - 0.4 S)` (a=1). `logit g_0(1)` = `0.5 W1 + (1.6 - 0.6 S) W3 + 0.3 S`. `logit pi_0(a, W, S)` = `1.4 + 0.4 a - 0.5 W1 + 0.7 W3 - 0.3 S` |
| `strata_complete` | `strata_missing` with `pi_0 = 1` |
| `missing_outcome` | `strata_missing` without `S` in any piece (`S = 0`), fitted without `strata=` |
| `three_arm_missing` | X17 `three_arm_active` with `logit pi_0(a, W)` = `1.4 + 0.3 1{a=1} - 0.3 1{a=2} - 0.5 W1 + 0.6 W3` |
| `missing_treatment` | `missing_outcome` with `logit pi_A(A, W)` = `1.6 - 0.6 A + 0.5 W3` |

**Conditions computed from the law** (10^6 Monte Carlo and 40-node Gauss-Hermite projections; no
estimator fit), each declared before any fit:

| # | condition | target |
| --- | --- | --- |
| a | strata design gap: `L2(P(A=a \| q_a, S), P(A=a \| q_a))` per arm | >= 0.02 |
| b | missing design gaps: `L2(P(C_a=1 \| q_a), P(A=a \| q_a) pi_0(a, W))` per arm; `L2(P(Delta=1 \| A, Qbar(A, W)), pi_0(A, W))`; on `missing_treatment`, the three-factor `P(C_a=1 \| q_a)` against the two-factor product that ignores `Delta_A` | >= 0.02 each |
| d | factor projections inside bounds: the treatment factor in (0.02, 0.98) against `G_BOUNDS = (0.01, 0.99)`; each observation factor, `P(Delta_A = 1 \| q_a)` included, >= 0.05 against `nuisance_bound` | no row outside |
| e | learner-limit distance to each factor projection (cubic in `logit q`; per stratum) | <= 0.01, else knots before declaration |
| f | stratum ATEs at least 0.03 apart; every arm mean in [0.1, 0.9] | |
| g | the smallest stratum's realised count at the cell's `n`: the `strata` primary runs at n=2,250 (mean 450, SD 19), so the count is >= 400 with probability > 0.99 | >= 400 |
| r | **replicate count**: the pass probability of the shipped bias rule (`standardized_bias_verdict`, `inference.py:168-194`: the Student interval inside ±0.25 empirical SDs at 99%) for a cell with true standardized bias d = 0.10, declared now, above X17's largest reading (0.083 on the n = 500 rung). By the noncentral t, `P(\|T\| <= 0.25 sqrt(R) - t_{0.995,R-1})` with `T ~ nct(R - 1, d sqrt(R))` | >= 0.90; R = 800 gives 0.95 (review finding 3). Computed in the design test |
| s | the outcome-wrong control's population standardized bias on cross-fitted `strata_missing` `ate`, at n and R | clears the margin in the `bias_discriminated` direction with probability >= 0.90, computed in the design test |

Rev 2's conditions c (efficiency ratio) and h (power) are dropped: both serve interval cells.
Condition g now holds at the single primary n = 2,250 for every primary.

**Learners.** X17's treatment pipeline (cubic in `logit q`, `LogisticRegression(C=np.inf)`) for
every factor, and an unpenalized logistic GLM on `(A, W)` for the tilt's full-`W` model. Outcome: an
unpenalized logistic GLM on `(A one-hot, W, S one-hot, A x W, A x S)`, which is correctly specified.
`G_BOUNDS = (0.01, 0.99)`, `nuisance_bound = 0.01`, `q_bounds=(0, 1)`, `stratify_folds="none"`,
`random_state=0`.

The harness holds one `n` and one `replicates` per study (`registry.py:131-132`), so every primary
runs at **n = 2,250** (condition g sets the floor) and **R = 800** (condition r). Every primary
estimand is paired, so the primaries hold only estimands `drtmle` reports. Property cells use the
shipped `robustness_contract` family with `robustness_verdicts` (`property_verdicts.py:136-229`):
a positive cell passes on `bias_equivalent` and an SE ratio inside `UNION_MODEL_SE_BAND`; a control
passes on `bias_discriminated`. A `PropertyCell` measures one estimand (`properties.py:186-208`), so
the study adds a multi-estimand runner in the X17 `joint_rows` pattern: one fit per replicate, one
row per estimand, the `stream_seed(STUDY, "property_sample", family, cell, r)` streams, and the
`requested_replicates` and `failed_replicates` accounting.

| cell | law, fit, n, R | estimands | verdicts |
| --- | --- | --- | --- |
| primary `strata` (paired per stratum and marginal) | `strata_complete`, in sample, `strata=S`, 2,250, 800 | marginal and stratum `ey0, ey1, ate` | truth rows; paired rows |
| primary `missing_outcome` (paired) | `missing_outcome`, in sample, 2,250, 800 | `ey0, ey1, ate, rr, or` | truth rows; paired rows |
| primary `three_arm_missing` (paired) | `three_arm_missing`, in sample, 2,250, 800 | three means; `ate`, `rr`, `or` with `reference=0` | truth rows; paired rows |
| primary `missing_treatment` (paired) | `missing_treatment`, in sample, 2,250, 800 | `ey0, ey1, ate, rr, or` | truth rows; paired rows |
| `robustness_contract/natural_course_insample` (positive) | `missing_outcome`, in sample, 2,250, 800 | `ey_obs`, `par`, `paf` | bias |
| `robustness_contract/missing_outcome_crossfit` (positive) | `missing_outcome`, cross-fitted (`n_folds=5`), 2,000, 800 | arm means, `ate`, `rr`, `or`, `ey_obs`, `par`, `paf` | bias |
| `robustness_contract/strata_missing` (positive) | `strata_missing`, cross-fitted, `strata=S`, 3,000, 800 | marginal and stratum `ate`, `ey_obs`, `par`, `paf` | bias |
| `robustness_contract/weighted_strata_missing` (positive) | `strata_missing`, cross-fitted, `strata=S`, `delta=`, known weight `w(W) = 0.5 + 1{W1 > 0}` (X17's), 3,000, 800 | marginal and stratum `ate`. Truth under the weight-tilted law; `S ⊥ W`, so the stratum masses do not move | bias |
| `robustness_contract/strata_missing_outcome_wrong` (control) | as `strata_missing`, with X17's "wrong" outcome learner, 3,000, 800 | marginal `ate` | `bias_discriminated` (condition s) |
| `root_n_and_efficiency` ladder (diagnostic rate row) | `strata_missing`, cross-fitted, `strata=S`, n = 500, 2,000, 8,000, R = 500 per rung | marginal `ate` | the `empirical_sd` `root_n_rate` row as published evidence of consistency, not a rate claim; each rung's bias published; each rung's coverage reading falls under the reading rule |

| item | declaration |
| --- | --- |
| record | name "outcome-adaptive per-arm C-TMLE with strata and missing data (point estimates)"; slug `ctmle-oat-per-arm-strata-missing`; artifacts `tests/canonical/drtmle_oat_per_arm_strata_missing/`; document: a new level-2 or level-3 section `#baseline-strata-and-missing-data` of `method-evidence/outcome-adaptive-per-arm-c-tmle.md` (`myst_heading_anchors = 3`); `implementation="cleverly-ctmle-oat-per-arm"`; `reference="drtmle adapt_g per-arm binary recode with DeltaY and DeltaA"`; `Margins()`; `n=2_250`; `replicates=800`; `publication_policy="reporting"`; runner `tests.studies.canonical_ctmle_oat_per_arm_strata_missing`; properties `tests.studies.ctmle_oat_per_arm_strata_missing_properties` |
| why `reporting` | the shared harness reads `plugin_std_error` in every truth row (`schema.reported_inference`), and the comparator's truth rows read `drtmle`'s SE, which is the same Theorem 1 curve. X17 measured that curve 8 to 24 percent short, and its 30 red truth rows include 15 `drtmle-r-oat-per-arm` rows (`red_cells.py`, `CLAIMS["F19"]`). Those readings are expected to be red in some rows and are not claims of this row |
| reading rule (declared now) | **Defect suspects** (diagnose, fix, re-run under a fresh declaration; the red-cell rule): a truth row whose bias component fails; any red paired row; any red property or control row; a failed replicate; and a truth row red on coverage or the SE ratio whose SE ratio is not short. **Routed to F19** in `red_cells.py` `OWNERS`, as X17's rows are: a truth row of `cleverly-ctmle-oat-per-arm` or of `drtmle-r-oat-per-arm-strata-missing` that is red only on its coverage or SE-ratio reading, with `bias_equivalent` True, a point SE ratio below 1, and the upper end of its 99% SE-ratio interval below 1.07 (the X17 term makes the SE short, not long). The declaration commit writes the rule into the study module beside the record |
| post-run gate | a design-test assertion that runs once the artifacts exist: every red truth row meets the F19 routing condition above, and no paired, property or control row is red. It fails the fast tier otherwise, so the `reporting` policy cannot publish a defect suspect |
| truths | arm and stratum means by Gauss-Hermite over each normal index, per stratum; `ey_obs = E[sum_a g_0a Qbar_0a]` (the observed-data mean under the law); contrasts from those; the weighted cell under the tilted law. A unit test checks each truth against a 10^6 Monte Carlo, to 3 MC SEs. A near-zero truth is compared with a named absolute floor, never `atol=0` |
| reported quantities (no verdict) | `design_gap_strata`: on the `strata` primary draws, `mean \|psi_strat_design - psi_pooled_design\| / SD` per stratum `ate`. `design_gap_missing`: on the `missing_outcome` primary draws, against the shipped product `g_a(q_a) pi(a, W)`, built locally in the study from `tilt_missingness` and the treatment factor. `rmse_ratio`: on the same refits, the RMSE of the new design over the RMSE of the shipped construction, per estimand (review finding 6). None is a code path. Quoted through `claims.py`; conditions a and b are the population values |
| design test | asserts the record's single `n` and `replicates`; that every primary estimand has reference coverage in the R runner; the runner's row count per property cell; conditions a-g, r and s; the reading rule's split reads the shipped verdict columns; and the post-run gate |
| seeds | a new `SEED`, checked unused. Primary draws through `draw_replicate`; property draws through `stream_seed(STUDY, "property_sample", family, cell, r)` |
| failure rule | a replicate that raises is not redrawn. Before declaration, a failure-only probe runs 2,000 draws per cell, the weighted cell and the n = 500 rung included. A cell with any failure is dropped and stated as a limit. In the run, a failure makes its cell red, and the count is published |
| smoke | 20 replicates per cell (disposable), the R smoke, and the time per fit, the multi-estimand runner timed. Probes stay at n <= 8k and < 4 GB while another study runs |
| budget (estimate; the declaration commit replaces it with a measured table) | Python: 4 x 800 primary fits plus 1,600 design-gap refits at n = 2,250 (in sample), and about 4,800 cross-fitted fits (four bias cells and the control at 800, the ladder at 3 x 500, n up to 8,000). About 4 to 6 CPU-hours. R: 3 strata x 2 arms + 2 + 3 + 2 = 13 `drtmle` calls per replicate, 10,400 calls at 0.2 to 0.5 s, 0.6 to 1.5 CPU-hours. Python first, then R, never together |
| executor | the local thread, through the TRACKER.md study queue (HANDOFF.md section 1): branch, declaration commit, command with `--jobs`, `--reference-jobs 3` and `--cache`, budget, and the reading rule above |
| red-cell rule | as the reading rule. Never move a margin, R, n, a law, a learner or the fold count after a result |

### 3.5 Studies that must not move (baselines before any source edit)

One replicate of each subject of: `ctmle-oat-per-arm` (X17), `canonical-ctmle-oat`,
`canonical-multi-arm-ctmle-oat` and their property studies, `canonical-composite-drtmle`,
`canonical-stratified-drtmle`, `canonical-mar-tmle`, and the stacked MAR studies that run through
the two changed `tmle.py` hooks and `_fit_nuisances`: `canonical-mar-arm-indexed-cvtmle`,
`canonical-mar-natural-course`, `canonical-mar-natural-course-cvtmle` and
`canonical-mar-attributable`. Record estimates, curves, propensity and
missingness arrays from the Python subjects only (no R needed). Read CSVs with
`float_precision="round_trip"`. After the edits, assert `np.array_equal` on the same machine. Any
difference is a defect to fix, not a regeneration. The cloud session records and checks these.

---

## 4. Ordered checklist

0. **Start.** Branch from main. Read the X17 code at main and confirm the 1.1 table with
   `_x29_rev3_probe.py`. Check that the study slug is free and that the X29 roadmap row and verdict
   (o) still read as at `287a1fb5`. Run a baseline fast suite in the background.
1. Record the 3.5 baselines.
2. Re-read `drtmle` at `538a3a2` (`_x21_src/`). Confirm the 1.5 and 3.3 line numbers. Queue the
   one-replicate R probe of the `A`/`DeltaA` coding for the local thread, with the smoke of step 7
   if Docker is not available in the cloud.
3. Code: 2.1, 2.2, 2.3 (docstring only), 2.6, 2.7. Numpydoc docstrings (`name : type`). Update the
   `ctmle.py` module docstring, the `composite.py` module docstring and the `missing_data_route`
   docstring.
4. Audit every reader of `nuisance.missingness`, `tilt_missingness` and `treatment_observation` for a
   per-arm fit: positivity report, truncation curve, factor labels, nuisance validation labels, the
   tilt and `tipping_gamma`, the assessment battery, `variable_importance` (refuses non-inferential
   statuses), simulated confounding, retarget, save and load. Smoke each at K=2 and K=3.
5. Write 3.1, and edit the shipped tests of 3.1 #19. Run 3.2 one mutation at a time.
6. Assert 3.5.
7. Study: `_x29_law_design.py` and its log; the laws module; runner, properties, descriptions, R
   runner, registry, modules list. Recompute conditions a-g and r in the repo test. Learner
   distances, 20-replicate smokes, failure probe, measured budget. Declaration commit (R, n, seeds,
   budget, reading rule). Push. File the study queue row (R smoke first, then the run).
8. Merge `origin/main` again if it moved.
9. Docs (STE): `collaborative-tmle.md` (1.3; the variations row; the "withheld" row at `:306`, which
   names X29); `natural-extension-verdicts.md` (verdict (o) "shipped (point estimate)", its steps
   g-j, the Appendix C quote in the objection-search cell, and its conditions row; verdict (e)'s
   "`DRTMLE` and `CTMLE` keep theirs" narrowed to the selector and shared designs);
   `inference.md` (status table: no change of status, one line for the new configurations);
   `scope-and-refusals.md` (R1-R3); `cv-tmle.md` (the arm-indexed contract's C-TMLE clause);
   `point-treatment-tmle.md` (the `CTMLE` natural-course row); `dr-tmle/theorem.md` (the route
   table and the `(n, K)` carrier); `user-guide/results-assessment.md` (the tilt on a per-arm fit
   reads the full-`W` model); `user-guide/methods-learners.md`; `references.md` (the `drtmle`
   `stratify`/`DeltaA` provenance, with `stratify` kept apart from baseline strata); `evidence.md`,
   the validation grid, the evidence page section (`outcome-adaptive-per-arm-c-tmle.md:244` names
   X29; the new section says its coverage and SE columns read `plugin_std_error`, as X17's page
   does), `red-cells.md`; `dr-tmle/supported-estimands.md:211` ("a missing treatment with `CTMLE`
   | no collaborative score ..."), narrowed to the selector and shared designs;
   `technical-reference/index.md:34` (the collaborative TMLE evidence cell names the per-arm
   studies). Then `python -m tests.prose`, `--update`, and judge each finding in
   `tests/prose-report.md`.
10. Roadmap: delete the X29 grid row (`roadmap.md:184`) and section (`:401-445`), and fix the grid
    order. F19: name the X29 configurations among the fits whose interval it holds. F21: the
    in-sample C-TMLE status sentence (`roadmap.md:1386`; selector `working_mechanism_plugin`, every
    `oat` fit `generated_design_plugin`, per-arm points with strata and missing data shipped). F5:
    narrow "a missing treatment on `CTMLE`", "C-TMLE with cross-fitted arm-indexed missing
    outcomes", PAR/PAF, and "Each C-TMLE extension needs its target-specific collaborative score and
    selection-risk contract" to the selector strategies and the shared design; update the F5 row of
    the Future-investigations table. F21 also: the opening sentence (`roadmap.md:1363-1365`,
    "Keep fold-targeted and repeated-split missing-outcome fits refused"), which a per-arm
    cross-fitted `delta=` fit with `repeats > 1` now contradicts for points; the paragraph "No
    admitted fit reaches the multi-draw branch of `missingness_tilt`" (`:1402-1404`), now false, with
    the 3.1 #17 witness named; and the follow-up table's strata row (`:1400`), one sentence that
    per-arm `CTMLE` ships stacked arm targets, PAR and PAF with strata for points. `grep -rn "x29-\|X29" docs src tests` and fix each link.
11. The study runs once, last, on the local thread. On its return, apply the reading rule, route the
    SE-short plug-in reds to F19, run the post-run gate of the design test, and write the evidence
    section from the artifacts.
12. Checks: `ruff format .`, `ruff check .`, `mypy`, `pytest -q -n auto --dist loadgroup`, the prose
    ledger, `nox -s docs`. Merge `origin/main`, confirm the PR is mergeable. Literal pins use
    `rtol=1e-12` in CI; bit-exact checks stay local.

---

## 5. Risks and open questions

| # | item | decision |
| --- | --- | --- |
| Q1 | product form or one composite regression `C_a ~ q_a` | **product** (kept). Both target `P(C_a = 1 \| q_a)`. The product matches `drtmle` `stratify = TRUE`, keeps the shipped missing-outcome route and the X23 composite route, keeps per-factor bounds, and gives the natural-course design for free |
| Q2 | `ey_obs`, `par`, `paf` with `delta=` | include (step j), marginal and per stratum. Truth-only bias evidence |
| Q3 | `treatment_delta=` | include, in sample. Cross-fitted stays refused (F21) |
| Q4 | `repeats > 1` with missing data | **changed in rev 3: admit for arm targets.** Rev 2 withheld it because F21 records the median-with-dispersion *interval* as open. A points-only fit reports the median point and claims no interval |
| Q5 | `missingness_tilt` on a per-arm `delta=` fit | keep it (decided). The full-`W` model stays in `tilt_missingness`; witness #17 and the tilt mutation |
| Q6 | the marginal estimate with strata differs from the unstratified fit | stated in the contract, as stratified DR-TMLE states it |
| Q8 | X17's flag is `False` | resolved: this revision is the points-only re-scope |
| Q9 | weights with missing data or strata | keep the cell, as `robustness_contract/weighted_strata_missing` |
| Q10 | ordinary TMLE refuses the cross-fitted linear fluctuation, one-step, target weights, weights and strata with missing outcomes | out of X29 scope. TRACKER.md lists it for end-of-beta triage. Rev 3 note: a per-arm `CTMLE` admits these for points only, so the asymmetry no longer compares two interval contracts, and `cv-tmle.md` gets no sentence about it |
| Q11 (new) | keep or defer | **keep** (section 0). The user can move the row into F19 with one roadmap edit |
| R1 | single-class factor targets inside a small stratum | the constant-1 rule and R3; tested at K=3 |
| R2 | `drtmle` product floor against per-factor bounds | condition d, `tolg = 1e-4`, per-replicate bound counts |
| R3 | learner limit not the factor projection | condition e, per stratum and factor; knots before declaration. It affects the design-gap witnesses and the parity, not the consistency claim |
| R4 | the plug-in diagnostic is short | the reading rule routes those readings to F19; the status reason names it |
| R5 | readers that assume `treatment_observation` is `(n,)`, that `pi` reads `W`, or that the tilt reads `missingness` | step 4 audit; the broadcast and tilt mutations |
| R6 | touching `composite.py` or `_strata.py` moves X23 or stratified DR-TMLE | the `(n,)` path and the DR-TMLE R3 message stay bit for bit; 3.5 asserts it |
| R7 | merge collisions with X16 (also edits `ctmle.py`) | X16 waits for X29 (TRACKER.md); merge `origin/main` at steps 0, 8 and 12 |
| R8 | the study harness reads `plugin_std_error` in truth rows, so routine truth-row reds appear | declared `reporting` policy, the direction-banded reading rule and the post-run gate (3.4) |
| Q12 (new) | what the new design buys a points-only user | report `rmse_ratio` on the primary refits, no verdict (review finding 6, DECISION taken) |
| Q13 (new) | consistency is a limit claim | a three-rung ladder on cross-fitted `strata_missing` `ate` (review finding 14, DECISION taken) |

---

## 6. Rev 3 disposition (rev 2 to rev 3)

| rev 2 item | rev 3 | why |
| --- | --- | --- |
| 1.3 "admitted (status `influence_curve`)" | admitted for points, status `generated_design_plugin` | X17 revert |
| 2.3 status key extension and 2.4 revert flags `OAT_PER_ARM_STRATA_INFERENTIAL`, `OAT_PER_ARM_MISSING_DATA_INFERENTIAL` | dropped; the key keeps its exclusions (2.3) | no interval to revert |
| 1.3 "inherited conditions" (the X17 conditions (i)-(vi), the `L2` transfer of each factor's rate) | replaced by the consistency claim and the bound conditions | the rate conditions served the interval. Review finding 1's transfer argument is no longer needed |
| 3.1 #4 `std_error` and `ci` against a longhand; #5 crux on the EIF; #7 SE formulas; #9 inferential status matrix; #15 status strings | points and the plug-in diagnostic; #5 becomes a consistency witness; #9 pins withholding | points only |
| 3.4 cells `interval_calibration/*`, `weighted/strata_missing` calibration, `generated_design`, `type_i_error`, `power`, `simultaneous_coverage/band`, the `missing_null` law, conditions c and h | dropped; three cross-fitted **bias** cells replace the calibration and weighted cells; condition r added | interval cells measure nothing a points-only row claims |
| 3.4 `publication_policy="gated"` | `reporting` with a declared reading rule that gates bias, pairing and failures | 3.4 "why `reporting`" |
| Q4 repeats with missing data withheld | admitted for arm targets | points only |
| 2.6 refusal remedies | name the per-arm fit "for point estimates" | a remedy must not promise an interval |
| 2.7 reason rewrite | one sentence added to the shipped reason | the shipped reason already covers every `oat` fit |
| new | section 0 (keep or defer), 1.1 probe table, 1.6 linear-remainder statement | HANDOFF.md asked for the recommendation; AGENT-BRIEF.md requires the statement |
| review findings 2, 4, 5, 7, 9, 12, 13, 14, 15 | kept as adopted in rev 2, with locators re-read at `287a1fb5` | their subjects are unchanged |
| review findings 3, 6, 8, 10, 11 | 3: the natural-course x strata composition keeps #7b and gains the `bias/strata_missing` cell. 6: superseded (Q4). 8: kept as a bias cell. 10: moot (no flags). 11: conditions a, b, d, g kept; c, h dropped | points only |

---

## 7. Rev 3.1 disposition (`X29-plan-review-rev3.md`)

| # | sev | disposition | where |
| --- | --- | --- | --- |
| 1 | HIGH | adopted: one primary n (2,250) and R (800); natural course moved to property cells, with an in-sample natural-course cell; the R runner returns an SE for every paired estimand, contrasts and the stratum marginal computed in R; 1.5 and 3.3 corrected; `robustness_contract` cells with a multi-estimand runner; budget recomputed; design-test assertions | 1.5; 3.3; 3.4 |
| 2 | MEDIUM | adopted: outcome-wrong control on cross-fitted `strata_missing` `ate`, condition s | 3.4 |
| 3 | MEDIUM | adopted: condition r at d = 0.10 by the noncentral t; R = 800 | 3.4 |
| 4 | MEDIUM | adopted: direction band (SE short only), the `drtmle` truth rows named, the post-run gate, cross-fitted longhand 3.1 #4b | 3.1; 3.4 |
| 5 | MEDIUM | adopted: exact expansion, empirical-process condition, plug-in consistency for one-step and linear, positivity `P(C_a = 1 \| W) > 0`, factor bounds recast as parity conditions, preprint locator label | 1.3 |
| 6 | MEDIUM | adopted: section 0 states that the shipped in-sample construction is also consistent, names the three lifted refusal sites, corrects "gains nothing"; DECISION taken: `rmse_ratio` reported | 0; 3.4 |
| 7 | MEDIUM | adopted: R3 before `_fit_nuisances`; nonrespondent per complement; the Super Learner two-per-class rule; the scalar natural course; `ValueError` and the DR-TMLE wording kept | 2.6 |
| 8 | MEDIUM | adopted: #7 estimated outcome with `eps_nc` witness; #5 natural-course curve; #9b variants; #10 in sample; #17 multi-draw longhand; #18 constant target and its mutation; the predicate mutation; #19 shipped tests to invert | 3.1; 3.2 |
| 9 | CONFIRM | noted; the `CTMLE` override locator corrected | 2.2 |
| 10 | LOW | adopted: R1 reason; 2.7 "the construction of" | 2.6; 2.7 |
| 11 | LOW | adopted: F21 opening, multi-draw paragraph and strata row; `dr-tmle/supported-estimands.md:211`; `index.md:34`; diagnostic labels and heading level | steps 9, 10; 3.4 record |
| 12 | CONFIRM | noted | 1.6 |
| 13 | LOW | adopted: four stacked MAR studies added to 3.5; R budget 0.6 to 1.5 CPU-hours at R = 800 | 3.4; 3.5 |
| 14 | DECISION | adopted as recommended: three-rung ladder | 3.4 |

No finding was rejected.
