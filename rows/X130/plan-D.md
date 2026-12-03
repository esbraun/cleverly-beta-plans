# X130 Learner-assessment tools: Part D plan (the remaining families)

Rev D1, 2026-12-03, **draft for plan review D1**. Nothing here is implemented.

Code is cited at cleverly-tmle main `628f4134` (the merge of #986), and at the Part C branch
`claude/project-thread-vt4nh2-c` `1fa0486e` for the longitudinal design Part D reuses. The other
parts' plans govern their own parts:

- Part A: `plan.md` rev 32;
- Part A3: `plan-A3.md` (branch `claude/project-thread-vt4nh2-a3`);
- Part B: `plan-B.md` rev B4;
- Part C: `plan-C.md` rev C4 with its declaration addendum (the model this plan follows).

Where this file and `plan.md` sections 1 and 3 to 8 disagree about Part D, this file governs.
`plan.md` sec. 1 says that each Part D family needs "its own law builder for the learned
plasmode". Rev 27 superseded that: no learned-law piece ships before A3 lands, and section 1.5
places the reassignment plasmode of these families.

**Framing (Eric, 2026-11-30 and 2026-12-02; `guide/decisions.md`).**

- Users bring their own nuisance estimators, own their validation, and use the library's tools to
  validate them. The library certifies no learner.
- A learner check shows a confident fail or nothing. `passed` is `False` or `None`, never `True`.
  A flag is a finding; no flag is not a pass.
- The tools cover TMLE estimators only. Part D adds no estimator and recalibrates no learner. The
  storage and refit adapters it adds to results (sections 3.2 and 3.4) change no estimate.

## What Part D is

`_LATER_PARTS` (`validation/_learner_refusals.py:43-52`) sends seven families to Part D:
`augmented_trial`, `effect_modification`, `continuous_survival`, `continuous_longitudinal`,
`dose_response`, `mediation` and `blip`. Part B's R-B2 and Part C's R-C2 send it the sampling
designs: two-phase and case-control point fits, and replicate-weight longitudinal fits. One more
case belongs here and is not refused today (finding F-D1, section 1.4): replicate-weight **point**
fits.

| family or design | what Part D ships | section |
| --- | --- | --- |
| `mediation` (`MediationTMLE`) | the full tool set: calibration, a history test of the four binary mechanisms, drift, the overfit gap, the swaps and the ladder; a stored estimator and a refit adapter | 1.2.1, 2.2 to 2.5 |
| `continuous_survival` (`ContinuousSurvivalTMLE`) | calibration and the history test of the propensity; X131's hazard calibration read where it ships; drift, gap and swaps with unit thinning through the hazard selections; the ladder as a reading | 1.2.2 |
| `blip` (`BlipProjection`) | Part C's per-node checks on each node's stage-A fit; drift, gap, swaps and ladder on a projection coefficient through `BlipProjection.refit` | 1.2.3 |
| `effect_modification` | a projection curve routes to its producing fit, with a coefficient as the estimand; an EP curve is refused (Q1) | 1.2.4 |
| `augmented_trial` (ATMLE) | calibration and the history test of `g`, `Pi` and the missingness mechanism; every refit check refused (Q6) | 1.2.5 |
| `dose_response` | storage of the data, the estimator and the out-of-fold density, then calibration, density coverage, drift, gap and swaps; ladder refused (Q2) | 1.2.6 |
| sampling designs | drift, gap, swaps and calibration with design-unit thinning; the ladder and the redraw tests refused (Q5) | 1.2.7 |
| `continuous_longitudinal` | refused whole until X105 (d) and a storage change (Q3) | 1.3 |

One study, `learner-assessment-families`, measures the two new places where a flag or a
separation is claimed: the mediation mechanisms and the ladder on mediation fits (law S), and
the continuous-time propensity (the base continuous-survival law). Every other row runs with
exact wiring tests and **no rate claimed**, which is Part C's rule for its unmeasured fits
(`plan-C.md` 6.1, "Not measured"). Budget: about 17 CPU-h, plus a 3 CPU-h pilot (section 5.5).

**The A4 item.** The reassignment law for a continuous dose, an observation process and a cluster
is roadmap X130 (A4) on the A3 branch (`docs/roadmap.md`, X130 table, at
`claude/project-thread-vt4nh2-a3`). Neither `plan.md` nor the roadmap puts it in Part D, and it
does not belong there: it extends A3's point-treatment plasmode to Part B's point structures, it
needs A3's frozen-error design and a separating pilot of its own, and no Part D family reaches it.
Part D ships no reassignment law. Section 1.5 says where the reassignment law of each Part D family
would go (Q7).

**What Part D is not.** It adds no learned law, no plasmode, no recalibrator, no positivity flag
and no verdict that a nuisance is adequate.

**Proposed split (Q0).** Two cleverly-tmle PRs. D1 carries mediation, continuous survival, blip,
the effect-modification routing, ATMLE's single-fit checks, the sampling designs and the study.
D2 carries the `dose_response` storage and its checks. `continuous_longitudinal` stays refused,
and becomes D3 when X105 (d) lands. D1 and D2 touch disjoint files except
`_learner_refusals.py`, so they can be implemented in parallel, and D2 needs no study.

## 0. Sources

### Read first-hand for this plan

| ref | source | locator | what Part D takes |
| --- | --- | --- | --- |
| DHRvdL | Díaz, Hejazi, Rudolph and van der Laan, "Non-parametric efficient causal mediation with intermediate confounders", arXiv 1912.09936v2 (29 May 2020); published *Biometrika* 108(3), 627-641 (2021) | Theorem 2 (i)-(ii), arXiv pp. 8-9; Theorem 3, p. 10-11 | the mediation rate condition: `||v̂ - v|| ||ĝ - g|| + ||b̂ - b|| {||q̂ - q|| + ||ĥ - h|| + ||r̂ - r||} + ||û - u|| ||q̂ - q|| = o_P(n^-1/2)`, and positivity of `g(a* | W)`, `r(Z | a', M, W)` and `h(a' | M, W)`. The TMLE (Theorem 3) needs the same conditions on the targeted nuisances. Cited at the arXiv locators; the published pages were not read here. X5's `sources.md` read the same version, with the supplement's Theorem 4 |
| RvdL | Rytgaard and van der Laan, "One-step targeted maximum likelihood estimation for targeting cause-specific absolute risks and survival curves", arXiv 2107.01537v2; published *Biometrika* 111(1), 129-145 (2024) | Section 4.1, conditions (i)-(iii) and Remark 5, arXiv pp. 7-8 | the continuous-survival estimate is asymptotically linear when the second-order remainder `R_2` is `o_P(n^-1/2)` uniformly over the target times (condition (iii)), and "the double robustness structure of the second-order remainder" is in Rytgaard et al. (2021b, supplement), which this plan did not read. So Part D cites RvdL only for the condition, never for the remainder's terms |
| vdLQTvdL | van der Laan, Qiu, Tarp and van der Laan, "Adaptive-TMLE for the average treatment effect based on randomized controlled trial augmented with real-world data", arXiv 2405.07186v2 | Section 6 and Theorem 1, arXiv pp. 13-14 | the ATMLE estimate targets the data-adaptive working-model projection `Psi_{M_w}`; its bias against `Psi` is second order under an approximation condition on the working model. So a refit that selects another working model estimates another projection (R-D7) |

### Carried from earlier parts (recorded in their sources files)

| ref | where recorded | what Part D takes |
| --- | --- | --- |
| L11, Zhao et al. (UAI 2021) | `sources.md` [L11] | Part B's coverage test and Thm. 1's reduction argument, for the history test's basis |
| [7] Politis and Romano (1994) | `sources-local.md` sec. 1 | the ladder's regimes with an independent unit |
| [10] Gneiting, Balabdaoui and Raftery (2007) | `sources-local.md` sec. 4 | calibration is necessary, not sufficient, and tested out of fold |
| Besag (2004 notes); Fischer and Ramdas (arXiv 2401.07365v5) | `sources-C.md` sec. 8 | the sequential stop of the redraw p-value (Part C 2.4), unchanged |
| LSvdLC, DWHS, K19 | `sources-C.md` | the per-node remainders of the stage-A LTMLE fits inside a blip projection |

### Sources to read locally (nothing below is cited; the plan states where it designs around them)

1. **Rytgaard et al. (2021b)**, the supplement RvdL cites for the remainder's double robustness.
   It may be the paper the continuous-longitudinal engine cites as Rytgaard, Gerds and van der
   Laan (2022) (`survival/longitudinal.py:9-12`); the local read settles which. Needed for the continuous-survival
   reading's sentence on which products enter the remainder. Until it is read, that reading says
   only that the interval needs the remainder small (RvdL condition (iii)) and names the three
   nuisances, with no product structure.
2. **The published supplement of DHRvdL**, to settle the typesetting question X5's `sources.md`
   records about Theorem 4's second term (`g(a')/g1(a*)` against `g(a'|w)/g(a*|w)`). Part D cites
   Theorem 2 (ii) only, so nothing rests on it.
3. **Hejazi, Rudolph, van der Laan and Díaz (2023)** first-hand, for the incremental mediation
   readings (X5's `sources.md` read arXiv 2009.06203v4; this plan did not reopen it). Until then
   the incremental functional's readings cite DHRvdL's static condition only as the analogy and say
   so.
4. **Hejazi, van der Laan, Janes, Gilbert and Benkeser (2021)**, the augmented two-phase TMLE, and
   **van der Laan (2008)**, the case-control weighting (both cited by roadmap X7). Needed for the
   sampling-design [derivation] of 2.7 (thinning keeps a design of the same kind); the derivation
   below stands on the design definitions in the code, and the docs mark it as this plan's own.
5. **Brown, Barbieri, Ventura, Kass and Frank (2002)**, the time-rescaling theorem (X131 Part C's
   candidate for intensities), if Q3 chooses to plan `continuous_longitudinal` now.

Steps that come from no source are marked **[derivation]** where used, and each is restated in
`validation-methods.md` with its conditions.

## 1. Scope

### 1.1 Which fits exist (from the code)

| family | estimator | result keeps | refit today | nuisances (roles) | `nuisance_models()` today |
| --- | --- | --- | --- | --- | --- |
| `mediation` | `MediationTMLE` (`estimators/mediation.py:672`): interventional, natural, incremental | `data`, `nuisance` (out-of-fold view `oof` of `g, q, h, r, b`, folds), `targeting`; **no estimator** (`MediationResult`, `:277-345`) | none | `outcome_learner` (`b`), `treatment_learner` (`g`), `intermediate_learner` (`q`), `mediated_treatment_learner` (`h`), `mediated_intermediate_learner` (`r`), `pseudo_learner` (`u`, `v`) | tested binary reports of `g`, `h`, `q`, `r` and a binary `b` (`_mediation_assessment.py:278-345`), unclustered |
| `continuous_survival` | `ContinuousSurvivalTMLE` (`survival/engine.py:426`) | estimator, data, `record` with out-of-fold `p1` and retention (`engine.py:293-341`) | `refit` (`engine.py:809`); `refute` placebo, common cause and subset (`validation/_continuous_survival_refute.py`) | `hazard_library` (per cause, selected by CV), `censoring_library`, `treatment_learner` | candidate CV losses; X131 Part A adds the censored PIT (not merged) |
| `continuous_longitudinal` | `ContinuousLongitudinalTMLE` (`survival/longitudinal.py`) | estimator, data, a record of selections (first fold) | **refused**: `refit` raises the X105 (d) gap (`longitudinal.py:727-748`) | hazard, visit and censoring libraries, `treatment_learner`, `continuation_learner` | selections only; no per-row probability is stored |
| `blip` | `BlipProjection` (`longitudinal/blip.py`) | data, `node_fits` (one `LongitudinalResult` per node, `:2180-2196`) | `refit(data, random_state=, frozen_folds=, frozen_seeds=, g_bounds=)` (`:1517`) | as `LTMLE`, per node panel; the pre-node stage's retention and regressions | stage-A reports per node and the pre-node record (`:2306`) |
| `effect_modification` | a projection curve of a `ConditionalContrast` from `TMLE`, per-arm `CTMLE` or `DRTMLE`, or an EP curve (`estimators/ep.py`) | `fit`: the producing `TMLEResult` or `EPFit` (`effect_curves.py:707-753`) | through the producing fit | the producing fit's | through the curve's diagnostics |
| `augmented_trial` | ATMLE (`estimators/atmle.py`, `atmle_result.py`) | data, the engine's `AdaptiveTMLEFit` with `treatment_probability`, `source_probability`, `working_models`, folds | refute refused: "each perturbed refit selects its own working model" (capability row) | `outcome_learner`, `treatment_learner`, `source_learner` (`Pi`), `missingness_learner` | learners and the selected working models; no calibration (`atmle_result.py:604-633`) |
| `dose_response` | `DoseResponseTMLE` (`estimators/dose_response.py`) | `nuisance_record`: the out-of-fold outcome prediction at each observed dose, outcome, weights, folds (`:366-404`); **no data, no estimator, no density** | none ("the result keeps no estimator to refit", capability row) | outcome learner, conditional density | the outcome report only (`:907`) |

Sampling designs live on `point` and `longitudinal` data: `CausalData.two_phase`,
`CausalData.case_control` (`data/causal_data.py:446-456`) and `CausalData.replicates` /
`LongitudinalData.replicates` (`data/replicates.py`). Replicate PSU groups become `data.cluster`
(`causal_data.py:36-39`).

### 1.2 What ships

#### 1.2.1 `mediation`

| check | what it reads | form |
| --- | --- | --- |
| calibration | the existing tested reports of `g`, `h`, `q`, `r`, `b` (one-vs-rest per arm), plus a tested slope of each `u` and `v` regression against its out-of-fold target (2.3) | Bonferroni over every tested report |
| history | `g` on `W`; `h` on `(M, W)`; `q` on `(A, W)`; `r` on `(A, M, W)`; Part C's statistic and plug-in redraw null, family of four (two without `Z`) | flag or nothing (2.2) |
| drift, overfit gap, swaps | refits through the new adapter (3.2) with one global unit set across the six roles (Part C 2.2's rule) | readings |
| ladder | rows subsampled with their fold labels; every reported block and effect | reading; the study measures separation (C-M2) |

The default `estimand` of `learners()` is the fit's first effect (`ide`, `nde` or the first
incremental `de_ipsi`). Every functional runs: interventional, natural and incremental. The
incremental functional's readings say that their rate condition is that of Hejazi et al. (2023),
which this plan cites only through X5's reading (sources item 3).

#### 1.2.2 `continuous_survival`

| check | what it reads | form |
| --- | --- | --- |
| calibration | the propensity's tested slope on `record.p1` against the treatment, with fold intercepts (Part A's `_binary_report`) | flag or nothing |
| history | the propensity on the baseline covariates, a family of one (`M + 1 = 400`) | flag or nothing |
| hazard calibration | X131's censored PIT readings from `nuisance_models()`, copied into the report with X131's own text and family; before X131 Part A merges, an omission line naming X131 | X131's form |
| drift, gap, swaps | share refits through `refit` with unit thinning at every nuisance fit, the hazard selections' inner CV included (2.4) | readings, in SE units of the risk or risk difference named by `estimand` |
| ladder | the existing subset machinery (each unit keeps its outer fold), at Part A's rungs | reading; no separation claim, not studied (Q4) |

The default `estimand` is the first risk difference at the first horizon. A restricted-mean
estimand is accepted. On a fit with `n_bootstrap > 0`, every refit runs with `n_bootstrap=0`
(the Wald SE is the unit), and the reading says so.

#### 1.2.3 `blip`

- **Per-node single-fit checks.** `learners()` on a blip result runs Part C's calibration and
  history checks on each node's stage-A fit (`node_fit(t)`), and reads the pre-node stage's
  retention fit with Part C's censoring rules. The family is Bonferroni over every node's tested
  models, printed per node.
- **Refit checks** (drift, gap, swaps, ladder) read one coefficient `beta_{t,a}[feature]` of the
  projection, named by `estimand` (default: the first reported coefficient). They run through
  `BlipProjection.refit` with the frozen folds and seeds of the fit, and Part C's unit thinning
  (whole panel units, one global set across every node panel and the pre-node stage).
- The joint learner and the direct representer refusals of Part C (R-C3, R-C4) apply to a node
  panel that uses them. A blip result with `weights_kind="estimated"` has a weight learner; it is a
  role the share wraps, and the reading names it.

#### 1.2.4 `effect_modification`

- **Projection curves** (`TMLE`, per-arm `CTMLE`, `DRTMLE`, and the controlled direct effect
  projection). `curve.diagnostics.learners(...)` calls `curve.fit.diagnostics.learners(estimand=<coefficient>)`
  on the producing fit, whose coefficients are its estimands, and returns that report with a
  first line: "These checks read the fit this curve came from; the curve is linear in its
  coefficients, so a coefficient's reading is the curve's at the features." The point tools of
  Parts A and B then apply unchanged. The default coefficient is the first non-intercept one.
- **EP curves** (`fitted_method == "ep"`). Recommended (Q1): refused with `API_REDIRECTION`. The
  EP curve carries no standard error and no interval (`ep.py:37-40`), so drift, the gap and the
  ladder have no unit, and the EP learner is not among the TMLE estimators of the 2026-11-30
  decision. Text in 1.3, R-D4. Its alternative names a point `TMLE` fit with the same learners,
  whose nuisances are the EP fit's own (`ep.py:5-10`: "They come from the shipped point-treatment
  nuisance fit").

#### 1.2.5 `augmented_trial` (recommended answer of Q6)

- **Calibration** of the pooled treatment mechanism `g(W)`, the trial-membership mechanism
  `Pi(W, a)` at the row's own arm, the missingness mechanism where fitted, and the outcome
  regressions `theta` and `Qt`, out of fold, with Part A's tested reports. The code step first
  confirms that `AdaptiveTMLEFit.treatment_probability` and `source_probability` are out-of-fold
  (`atmle.py:1622-1631`), and stores out-of-fold `theta`, `Qt` and `g_delta` if they are not kept.
- **History test** of `g` on `W`, `Pi` on `(W, A)`, and the missingness mechanism on `(S, W, A)`.
- **Every refit check is refused** (R-D7): a refit reruns the working-model selection, so a share
  refit's estimate is a different projection (vdLQTvdL, Theorem 1, p. 14), and drift, the gap, the
  swaps and the ladder would mix the learners' response with the selection's.

#### 1.2.6 `dose_response` (recommended answer of Q2; PR D2)

- **Storage (3.4).** `DoseResponseResult` gains `data` (the `CausalData` the fit read), `estimator`
  (a copy of the `DoseResponseTMLE`) and, in `DoseNuisanceRecord`, the out-of-fold density at the
  observed dose, `log ghat(A_i | W_i)`, and its PIT `U_i` from the same density object. The memory
  grows by the data, `O(n p)`, and by `2n` floats; `save()` and `load()` carry them. X82 part K
  needs the same storage ("the result keeps no estimator to refit").
- **Checks.** Calibration of the outcome regression (exists); Part B's density coverage test on
  the stored PIT, with Part B's refusals (R-B3 in-sample, R-B6 few clusters, R-B7 weighted, R-B10
  atoms); drift, gap and swaps through a `refit` adapter, in SE units of one declared pair
  `(bandwidth, dose)` named by `estimand` (default: the first pair).
- **Ladder refused** (R-D8), and no balance check (a dose-response curve declares no policy, so it
  has no ratio).

#### 1.2.7 Sampling designs (recommended answer of Q5)

| design | thinning unit (2.7) | calibration | redraw tests | drift, gap, swaps | ladder |
| --- | --- | --- | --- | --- | --- |
| replicate weights, point and longitudinal | the PSU (already `data.cluster`) | weighted, cluster sandwich (exists) | refused (weighted: R-B7, R-C5) | readings, in units of the replicate SE | refused (R-D9) |
| two-phase, Bernoulli or Poisson phase-two sampling | the phase-one unit, its phase-two status kept | weighted (exists) | refused (weighted) | readings | refused (R-D9) |
| two-phase, fixed-size stratified phase two | as above | as above | refused | readings, with the line of 2.7 that thinning keeps the stratum fractions only in expectation | refused |
| case-control, unmatched | the row, keeping the fit's weights | weighted (exists) | refused | readings | refused |
| case-control, matched | the matched set | as above | refused | readings | refused |

On a replicate design fitted with `replicate_variance="refit"`, each refit runs its own `R`
replicate refits. `plan_only` and `planned_refits` count them (`(R + 1)` fits per refit), and
`learners()` warns before running when the count exceeds 1,000 learner fits (3.3).

### 1.3 What is refused, with exact text

Every refusal is a `Refusal` from `_learner_refusals.py`, or a `LearnerCheck` with
`status="refused"` when the declaration is legitimate and the check has nothing to read (Part C's
m-new-4 form). `planned_refits` raises the same record.

**R-D1. Removed.** `_LATER_PARTS` loses `mediation`, `continuous_survival`, `blip`,
`effect_modification` and `augmented_trial` in D1, and `dose_response` in D2. `family_refusal`
then returns `None` for each, and `learner_tools_refusal` resolves the fit.

**R-D2. `continuous_longitudinal` (whole family, until X105 (d)).** `IMPLEMENTATION_GAP`, roadmap
X130. Text: "`<what>` refuses a continuous-time longitudinal fit: the checks that refit need a
replay of the node passes, which `ContinuousLongitudinalTMLE.refit` refuses (roadmap X105 (d)),
and the fit keeps no per-row treatment, visit or censoring probability for a check that does not
refit. The learner tools for this family are a later part of X130." Alternative: "Read the
selections with diagnostics.nuisance_models()." This replaces the current "Part D" text.

**R-D3. A mediation fit without a stored estimator.** None after D1: every fit stores it (3.2).
A result loaded from an artifact written before D1 carries no estimator; that is the
version-mismatch case of `CLAUDE.md` (no compatibility code), and the refit checks then refuse as
a check status: "Refused: this result keeps no estimator to refit; refit it with this version."

**R-D4. An EP curve** (Q1, recommended). `API_REDIRECTION`. Text: "`<what>` refuses an EP curve:
the learner tools cover TMLE estimators only, and the EP curve reports no standard error, so the
checks that refit have no unit." Alternative: "Fit a point TMLE with the same learners and run
learners() there; its nuisances are the EP fit's own."

**R-D5. A curve whose producing fit is not kept** (an `EffectCurveResult` built without `fit`):
`IMPLEMENTATION_GAP`, X130. Text: "`<what>` refuses this curve: it keeps no producing fit, and the
learner tools read the fit's nuisances."

**R-D6. The continuous-survival overfit gap on a cross-fitted fit with a user learner.** The
in-sample refit is refused by the estimator ("A user learner needs `cross_fit=True`",
`engine.py:461`). Part B's R-B9 pattern: "Refused before any refit: `<the estimator's message>`".
The code step finds or adds a refusal-only preflight for the switched configuration.

**R-D7. ATMLE refit checks** (check status). "Refused: an adaptive TMLE refit selects its own
working model, so its estimate targets a different projection (van der Laan et al., arXiv
2405.07186v2, Theorem 1), and a change in it would mix the learners' response with the
selection's." Calibration and the history test run.

**R-D8. The dose-response ladder.** `IMPLEMENTATION_GAP`, X130. Text: "the subsample ladder
refuses a dose-response curve: each pair is a kernel-smoothed mean at a bandwidth chosen for the
full sample, and no derivation in X130 says what a subsample's scatter reads at that bandwidth."

**R-D9. The ladder on a sampling design.** `IMPLEMENTATION_GAP`, X130. Text: "the subsample ladder
refuses a fit with a sampling design (`<two-phase | case-control | replicate weights>`): its
reference treats the units as independent draws from one law, and a subsample of a design that
fixed which units were measured, sampled or grouped into replicates is not such a draw." The scalar
`subset` keeps running where it runs today.

**R-D10. Redraw tests on a weighted fit** (Part B R-B7 and Part C R-C5, carried): every history
and coverage test of a Part D family on a weighted fit, including every sampling design.

**R-D11. The history test on a mechanism the estimator fits in house** (an omission): the
continuous-survival default `treatment_learner=None` selects between a main-terms and an L1
logistic model inside the estimator (`engine.py:459-461`). That selection is a learner choice the
user left to the default, not an estimator part, so the test **runs**, and the reading names the
selected model. No refusal; listed here so the review can check the decision.

Unchanged: the `API_REDIRECTION` of every non-TMLE fit and of the SNMM; Part B's and Part C's
per-node refusals where a Part D family reuses their checks.

### 1.4 Finding F-D1: point replicate-weight fits run the learner tools unrefused today

On main `628f4134`, `learner_tools_refusal` refuses two-phase and case-control point fits
(R-B2) but not replicate-weight point fits. Probe (`d-probe/results.json`):
`fit_replicate_fay_crossfit()` runs `learners(checks=("calibration", "drift"))` with no refusal,
and on `fit_replicate_brr_refit()` (`replicate_variance="refit"`) `plan_only` prints "Plans 10 to
80 refits", which does not count the replicate refits inside each one. Part C refuses the
longitudinal case (R-C2) and names Part D. So the point case is unvalidated and inconsistent with
its longitudinal twin.

Recommended (Q5 part b): a one-line fix PR now that adds replicate weights to `_sampling_design`
with R-B2's text, so the point case refuses like the others until D1 lifts it with the design of
2.7. The fix moves no study.

### 1.5 Out of scope, and where it goes

- **A4** (the reassignment law for a dose, an observation process and a cluster): the A-series,
  after A3 registers, as the A3 branch's roadmap says (Q7).
- **A reassignment plasmode for a Part D family** (mediation, continuous survival, blip, ATMLE):
  a later part D-R after A4, one family per pilot. Each needs first-order theory for its own
  functional and a separating pilot. Mediation would reassign `A` with every downstream
  variable kept, which breaks the `A -> Z -> M` path the truth reads; that is a design question for
  that part, not a reuse of A3.
- **`continuous_longitudinal`** (R-D2): a later part after X105 (d), and after X131 Part C for its
  intensities (Q3).
- **Hazard calibration** for continuous survival is X131's (global PIT in Part A, local test in
  Part B). Part D reads X131's result; it adds no hazard test.
- **Inverse-weight calibration** of the mediation, continuous-survival and continuous-longitudinal
  mechanisms is X132 Part C's. Following the shared-null note of Part C (`rows/X132/scope.md`),
  X132 Part C reuses Part D's history basis and family for the same mechanisms, and states its
  sandwich reference inside that family. This plan adds that sentence to the X132 note in the
  implementation commit, pending Eric's Part C Q1.
- **A history test of a point fit's propensity.** Part C's statistic at one node is the point
  propensity's test, and Part D uses it on continuous survival and ATMLE. Point fits (Parts A and B)
  do not get it here; it is a follow-up for the point family, noted in the roadmap entry (Q8).
- Any cut-off that turns a check into "adequate", and any recalibration.

## 2. Theory and design

None of these tools is an estimator. No influence curve changes. Each check states its null,
what a flag means and what it cannot show.

### 2.1 Where nuisance errors enter each family's estimate

- **Mediation (DHRvdL Theorem 2 (ii), pp. 8-9).** The rate condition is
  `||v̂ - v|| ||ĝ - g|| + ||b̂ - b|| {||q̂ - q|| + ||ĥ - h|| + ||r̂ - r||} + ||û - u|| ||q̂ - q||`.
  So:
  - `h` and `r` enter only multiplied by the outcome regression's error. A flagged `h` with a
    correct `b` leaves the estimate's remainder small; the reading says so.
  - `g` enters with the pseudo-regression `v`, and `q` with `b` and `u`.
  - Positivity of `g(a* | W)`, `r(Z | a', M, W)` and `h(a' | M, W)` is assumed (Theorem 2 (i)).
  - The robustness table of X5 (`estimators/mediation.py:42-46`, pinned on a finite law) lists
    the single and paired failures; the readings cite it, not a new claim.
- **Continuous survival (RvdL Section 4.1).** The interval needs the second-order remainder
  `o_P(n^-1/2)` uniformly in the target times (condition (iii)). Its product structure is in a
  source not read here (sources item 1), so the readings name the three nuisances (cause-specific
  hazards, censoring hazard, propensity) and claim no product form.
- **Blip.** Each node panel's stage-A fit is an LTMLE working-model fit (`blip.py:17-28`), so
  Part C 2.1's LTMLE remainder (LSvdLC Lemma 1) applies per node panel, through the pre-node
  stage's retention weight `1 / pi_bar_{t-1}` (`blip.py:42-49`).
- **ATMLE.** The target is the projection `Psi_{M_w}`; its distance from `Psi` is second order
  under the approximation condition of vdLQTvdL Theorem 1 (p. 14). The nuisances `g`, `Pi`, `theta`
  and `Qt` enter that projection's TMLE. The readings name them and claim no product form beyond
  "second order".
- **Dose response.** Each pair is a TMLE of a kernel-smoothed mean at a fixed bandwidth. The
  readings name the outcome regression and the density as the nuisances whose product the
  remainder needs small; the module docstring's source is cited as it stands, with no new claim.

**What follows for the tools** (Part C's four points, unchanged): a check of one nuisance can show
a problem in that nuisance, never that the estimate is biased; per-nuisance readings are per
nuisance because the terms are; the refit checks read the whole sum's response; nothing shows a
product is small.

### 2.2 The history test on Part D's binary mechanisms [derivation]

The statistic, the plug-in redraw null from the fitted mechanism (no refit), `M + 1 =
max(200, ceil(20 k / 0.05))`, the sequential stop at 20 strict exceedances, the tie-broken p-value,
the one-row-per-cluster rule and the 100-cluster floor are Part C 2.4's, unchanged
(`validation/_density_checks.history_test` on the Part C branch). What Part D adds is which rows
and which regressors each mechanism reads:

| family | mechanism | rows | history window `x` | `k` in the family |
| --- | --- | --- | --- | --- |
| mediation | `g(a \| W)` | all | `W` | 4 with `Z` (2 without) |
| | `h(a \| M, W)` | all | `(M, W)` | |
| | `q(1 \| a, W)` | all | `(A, W)` | |
| | `r(1 \| a, M, W)` | all | `(A, M, W)` | |
| continuous survival | `pi(1 \| L)` | all | baseline `L` | 1 |
| ATMLE | `g(W)` | pooled | `W` | 3 with missingness (2 without) |
| | `Pi(W, a)` | pooled | `(W, A)` | |
| | `P(Delta = 1 \| S, W, A)` | pooled | `(S, W, A)` | |
| blip | each node's mechanisms | at risk | Part C's window on the node panel | Part C's rule over every node |

- A categorical treatment (mediation allows more than two arms) uses Part C's categorical form,
  levels summed.
- **What the null means.** As in Part C: exact only when the redraws come from the true mechanism
  held fixed (the study's oracle); on a fitted mechanism a plug-in redraw p-value with no level
  claim; a cross-fitted parametric mechanism reads conservatively; an adaptive one's false-flag
  rate is what the study measures. The probe confirms the conservative direction on both new
  families: the correct cross-fitted `g` of mediation read a mean `S / S*` of 0.63, and the
  correct cross-fitted continuous-survival propensity 0.26, against 1.02 and 0.94 for the oracles
  (`d-probe/results.json`).
- **Why it is needed.** The shipped slope cannot see a reduced mechanism. On law S, `h` without
  `M1` (the declared wrong GLM `h2` of `mediation-static`) read a calibration slope of 0.991 and
  was flagged by it in 0 of 40 data sets, and by the history test in 40 of 40 (Bonferroni over
  four models, `M + 1 = 1600`). The correct `h` was flagged in 0 of 40, and the fixed true `h` read
  3 of 40 unadjusted at 5%. On the continuous-survival law, the registered wrong propensity
  (logistic on `X1, X2`, dropping `X3`) was flagged in 30 of 30, the correct GLM in 0 of 30.
- **Reading on mediation:** "A flag on h or r says that mechanism misses structure in the
  mediators given the covariates. Its error enters the remainder only multiplied by the outcome
  regression's error (Díaz et al. 2021, Theorem 2); drift and the swaps read the estimate's
  response."
- **`cannot_show`**: Part C's text, with "node" replaced by "mechanism".

### 2.3 Calibration of the mediation pseudo-regressions [derivation]

`u` and `v` regress generated outcomes on fixed covariates (`(Z, A, W)` and `(A, W)`; X5
`sources.md` on DHRvdL), fold by fold (`_mediation_nuisance.py`). Part C 2.3's pairing argument
carries: on a cross-fitted fit, row `i` of fold `j` holds the out-of-fold prediction and the
fold's own target built from fold `j`'s `b` and `q`, neither fitted on row `i`. So the tested
slope `_continuous_report(..., folds=)` against the stored target pairs out-of-sample values, and
it inherits Part C's two caveats: a flag can come from an overfit `b` (the target's own model),
and a correct parametric regression reads conservatively (M1). The reading says both. The code
step stores each `u` and `v` target per row if the nuisance object does not keep it.

### 2.4 Share refits on the new families: unit thinning

Part C 2.2's rule applies whole: one global set of kept units `K = {u : keys[u] < share}`, every
learner fit in every role and fold trains on `K` intersected with its rows, clusters first,
Part B's padding counted, and each refit reuses the fit's folds, seeds and `random_state`.
What is new per family:

- **Mediation.** Six roles (`b`, `g`, `q`, `h`, `r`, pseudo). An unset `mediated_*` learner falls
  back to the treatment or intermediate learner (`mediation.py:913-919`); the fallback is resolved
  first and wrapped once, so `h` and `g` see one wrapped learner each. The unit is the row.
- **Continuous survival.** The hazard libraries are lists of hazard learners, not sklearn
  estimators, and the selection's inner CV is part of the nuisance fit. The share applies at the
  fit sites (`units` on every hazard and propensity fit, the CV folds of the selection drawn on
  the kept units), so the selection reruns on thinned data and drift includes its response,
  which the reading says. The unit is the subject. The default propensity selection (R-D11) is
  thinned too.
- **Blip.** Part C's sites, plus the pre-node stage's retention and stage-B regressions
  (`longitudinal/_prefix.py`). The unit is the panel unit; a node panel built by `from_node`
  keeps the unit identifiers, so one `K` holds across nodes.
- **Dose response.** The outcome learner and the conditional density (Part B's `units` path for
  the binned density).
- **Sampling designs.** 2.7.

**Share-1 exactness** (T2) is the guard: at share 1 every refit reproduces the fit's estimate and
SE to `1e-12`, on every variant listed in section 4.

**Costs.** Measured on one core (`d-probe/results.json`): a mediation fit with the registered
learners takes 0.32 s at `n = 2000`; continuous survival with one Cox per hazard 3.6 to 3.9 s at
`n = 1000` (5.2 to 7.8 s with the default libraries); a blip fit 0.5 s at `n = 1000`. Drift's 80
refits on a default-library continuous-survival fit take about 7 to 10 minutes, so
`methods-learners.md` says to run `plan_only=True` first, as Part C does.

### 2.5 The ladder on mediation and continuous survival

- **Mediation.** Rows are drawn without replacement and keep their fold labels; the reference is
  Part A's `SE sqrt((n/m - 1) n/(n - 1))` per block and effect. The unit is the row: the
  mediation data have no clusters. The study measures separation (C-M2).
- **Continuous survival.** The existing subset machinery already keeps each unit's outer fold and
  checks the engine's event and follow-up guards on every draw
  (`_continuous_survival_refute.py:14-17`). The tuple `subset_fraction` adds rungs. A reading, with
  no separation claim (Q4): a study cell would cost about 54 CPU-h (121 refits at about 4 s, 200
  data sets per side).
- **Blip.** Whole panel units, with the frozen folds; a reading, no claim.

### 2.6 Overfit gap and swaps

- **Gap.** One refit with the other evaluation (`n_folds = 1` for a cross-fitted fit; for an
  in-sample one `resolve_n_folds(5, n)` with the cluster cap). The estimator's refusals of the
  switched configuration are reported before any refit (R-D6, Part B's R-B9 pattern).
- **Swaps.** `alternatives=` takes the family's roles: mediation `outcome`, `treatment`,
  `intermediate`, `mediated_treatment`, `mediated_intermediate`, `pseudo`; continuous survival
  `hazard` (a one-member library), `censoring`, `treatment`; blip Part C's roles; dose response
  `outcome`, `density`. Defaults: a main-terms GLM per binary or continuous role, a main-terms Cox
  per hazard role, and Part B's default for the density. Three seeds per set plus the baseline.

### 2.7 Sampling designs: what thinning keeps [derivation]

The share refits shrink the nuisances' training data only; the estimate is still computed on every
row with the fit's design, weights and variance. So the question is only whether the thinned
training set is a design of the same kind, which is what drift's definition needs ("the
nuisances lose a share of their training units").

- **Replicate weights.** The PSU is the sampling unit, and the share thins whole PSUs (they are
  `data.cluster`). The training set is then a subset of whole PSUs with their full-sample weights.
  The reading is in units of the reported (replicate) SE. Not derived: whether a thinned
  stratified design is the same design at a smaller size; the reading says the thinning is of
  whole PSUs and makes no design claim.
- **Two-phase.** With Bernoulli or Poisson phase-two sampling given strata, the phase-two
  indicators are independent across phase-one units given their strata. A uniform thinning of
  phase-one units therefore keeps a two-phase sample with the same sampling probabilities. With a
  fixed-size stratified phase two this holds only in expectation, and the reading says so.
- **Case-control.** An unmatched case-control sample draws cases and controls independently from
  their conditional laws; a uniform thinning of rows keeps one, with a random case fraction. The
  learners keep the fit's weights (from the known prevalence), so the thinned training set is
  weighted to the same target population in expectation. Matched sets are thinned whole.
- **The ladder** reads a subsample against an independent-draw reference, and a subsample of a
  design is not an independent draw from one law (R-D9). Refused.

No study measures these readings (they are readings), and the docs say so. The wiring tests (T3)
check the thinning unit per design.

## 3. Code

### 3.1 Files

| file | change |
| --- | --- |
| `validation/_learner_refusals.py` | drop the D1 families from `_LATER_PARTS` (D2 drops `dose_response`); R-D2 text for `continuous_longitudinal`; R-D4, R-D5, R-D9; the sampling-design rule that runs the tools on a design (Q5) |
| `validation/_learner_assessment.py` | family dispatch for the role tables, estimands and refits; the mediation, continuous-survival, blip and ATMLE check builders; the replicate-refit count in `plan_only` and the warning above 1,000 learner fits; R-D3, R-D6, R-D7 as check statuses |
| new `validation/_learner_families.py` | per-family adapters (roles, default estimand, history designs, refit calls), so `_learner_assessment.py` keeps the shared logic |
| `validation/_density_checks.py` | none beyond Part C's (the history test is reused as it is) |
| `estimators/mediation.py`, `_mediation_nuisance.py` | `MediationResult.estimator` (a copy of the `MediationTMLE`); `MediationTMLE.refit(data, *, random_state=None, frozen_folds=None)`; `units` at every learner fit; the `u`, `v` targets per row if not kept |
| `estimators/_mediation_assessment.py` | the tested `u` and `v` slopes in the calibration family |
| `survival/engine.py` | `units` at every hazard, censoring and propensity fit, and the selection's CV folds drawn on the kept units; a refusal-only preflight for the switched configuration (R-D6) |
| `longitudinal/blip.py`, `longitudinal/_prefix.py` | `units` at the pre-node fits (Part C's sites cover the stage-A fits) |
| `effect_curves.py` / `_curve_assessment.py` | the `learners` route to `curve.fit`, R-D4, R-D5 |
| `estimators/atmle_result.py`, `atmle.py` | out-of-fold `theta`, `Qt`, `g_delta` if not kept; the calibration reports; R-D7 |
| `estimators/dose_response.py` (D2) | `data`, `estimator`, the density record; `refit` |
| `validation/refute.py` | the tuple `subset_fraction` on mediation (new subset adapter), continuous survival and blip; R-D8 and R-D9 |
| `assessment.py`, `_summary/vocabulary.py` | the `learners` rows per family; labels for the new mechanisms |
| `tests/docs_map.py`, `tests/tiers.py`, `tests/ci-budget.json` | the design test and study modules |

### 3.2 The mediation refit adapter

`MediationTMLE.refit(data, *, random_state=None, frozen_folds=None)` copies the estimator, draws no
new split when `frozen_folds` is given, and calls `fit`. `MediationResult` stores the estimator
copy and the folds (already in `nuisance.folds`). T2 checks share-1 exactness on every functional.
This is the adapter X82 part L also needs ("the result keeps no estimator to refit"); Part D adds
it for refits on the fit's own rows and leaves X82 L's references to that row.

### 3.3 Planned refits on replicate designs

`planned_refits` multiplies a refit's count by `R + 1` when the fit's `replicate_variance` is
`"refit"`, and `plan_only` prints both numbers. Witness: on `fit_replicate_brr_refit()`, drift's
plan reads `17 x` the linearized fit's.

### 3.4 Dose-response storage (D2)

`DoseNuisanceRecord` gains `density_log` and `pit` (out of fold, `(n,)` each);
`DoseResponseResult` gains `data` and `estimator` (`compare=False`, excluded from `repr`). The
save format records them; per `CLAUDE.md`, an older artifact loads with `VersionMismatchWarning`
and refuses the refit checks as R-D3 does for mediation.

## 4. Tests (fast tier; every term that can vanish at the truth has a nonzero witness or a mutation control)

**T1. Refusals and routing.**

- `learners()`, the `learners` capability row and the tuple ladder run on every supported variant
  below, on **real fits** (Part C's I-M2 lesson; no monkeypatched strategies where a real fit
  reaches the branch). R-D2 to R-D11 report their exact text, and `planned_refits` raises the
  same records.
- Real-fit variants, each through `learners()` with the default checks:
  - mediation: interventional with `Z`, natural (no `Z`), incremental, a three-arm treatment, a
    continuous bounded outcome, an in-sample fit, a weighted fit (history refused, R-D10);
  - continuous survival: one cause, two causes, restricted horizons, default libraries (R-D11
    reading), a user treatment learner with `cross_fit=True` (R-D6 on the gap), `n_bootstrap > 0`;
  - blip: end of study, survival, `weights_kind="estimated"`, censoring before a node, a
    clustered panel;
  - effect modification: a `TMLE`, a per-arm `CTMLE`, a `DRTMLE` and a CDE projection curve
    (each routes, and the report's estimand is the coefficient), an EP curve (R-D4), a curve with
    no fit (R-D5);
  - ATMLE: pooled and trial populations, `form="cv"` and `"pooled"`, with and without missing
    outcomes (R-D7 on every refit check);
  - sampling designs: BRR, Fay, JK1, JKn and bootstrap replicate designs on point and
    longitudinal fits, Bernoulli two-phase, stratified two-phase, unmatched and matched
    case-control (R-D9 on the ladder, R-D10 on the redraw tests);
  - `continuous_longitudinal`: R-D2 from every surface.
- Mutation: removing a family from the dispatch makes its real-fit case raise instead of report.

**T2. Share-1 exactness.** Every estimate and SE reproduced to `1e-12` at share 1, on every
supported variant of T1 that refits. Mutations: an unwrapped `mediated_treatment_learner` fallback
fails T3; drawing the continuous-survival selection's CV folds on all units fails T3's
consistency check.

**T3. Unit thinning.** At share 0.5 every learner fit trains on `K` intersected with its rows:
the six mediation roles; every hazard, censoring and propensity fit of continuous survival and the
selection's CV folds; the blip pre-node fits; the dose density. Per design: whole PSUs, phase-one
units with their phase-two status, rows for unmatched and whole sets for matched case-control.
Mutations: per-fit draws (Part A's) fail cross-role consistency; record thinning keeps partial
PSUs or partial matched sets.

**T4. History test wiring.**

- (a) Each mechanism of 2.2 reads the window of its table: the regressor matrix equals the
  declared columns (a mutation that passes the learner's own design fails).
- (b) An oracle mediation fit (law S's `Oracle` for `g`, `h`, `q`, `r`) over 2,000 seeds gives
  the 5% count at `h` in `[76, 126]`.
- (c) Witness: law S's `h2` is flagged in at least 0.9 of 60 seeds through `learners()`; the
  own-input basis and the intercept-only basis are flagged at most at the 99% upper bound for 5%.
- (d) The same on the continuous-survival law with the propensity dropping `X3`.
- (e) A categorical mediation treatment sums its levels; a two-model family without `Z` uses
  `M + 1 = max(200, 800)`.

**T5. Pseudo-regression slopes.** The slope reads the stored target (a mutation reading the
untargeted prediction differs by more than `1e-3`); a cross-fitted correct pseudo-regression reads
an SE at least twice its empirical SD over 200 seeds (Part C's direction witness, marked so).

**T6. Effect-modification routing.** The routed report equals
`curve.fit.diagnostics.learners(estimand=<coefficient>)` cell for cell; the first line is present.

**T7. Planned refits.** The replicate-refit multiplier (3.3) with its witness; the warning above
1,000 learner fits.

**T8. Readings.** Every new reading carries its `cannot_show`, the remainder sentence of 2.1 for
its family, and no pass vocabulary ("unflagged", never "passes"; Part C n1).

**T9. Ladder.** It runs on mediation, continuous survival and blip; an SE scaled by 0.8 moves
`rho` by exactly 1.25 on each.

**T10. Storage (D2).** `save()` and `load()` round-trip the dose-response data, estimator and
density record; the density coverage test on a stored PIT equals the test on a recomputed one.

**T11. Docs runtime.** The user-guide example (mediation, GLMs, `n = 500`) runs with
`checks=("calibration", "history")`, and the notebook refit cells follow the `slow` rule.

## 5. Study: `learner-assessment-families`

Built on the standard harness from the start (Part C's I-M3 lesson): a `StudyRecord` with
`runner_module` and `properties_module`, `tests/canonical/learner_assessment_families/regenerate.py`
through `ShardedRun` (shards, jsonl checkpoints keyed by stream, pipeline and index, `combine`
refusing missing or duplicate keys), a primary phase, a rules module and a design test. Never a
custom driver.

- It validates the tools, not the learners. It is `reporting`, with gated rules read by the
  properties module. Failures are not accountable (`FAILURE_BOUND = 0`) on the property phase.
- The A3, B and C lessons are built in: a pilot with stop rules declared before any result is
  read; every gate's pass probability at the nominal rate of a correct tool, and each level gate's
  power at 0.065; a family of at least 0.95; level gates never demoted on a pilot reading (raise
  counts instead); every printed reading a declared properties column, asserted by the design
  test; scope rows capped at the laws, `n` and covariate counts studied; every control able to show
  its failure.

### 5.1 Laws

- **Law S** (`tests/studies/_mediation_static_law.py`, registered by `mediation-static`): `W1, W2
  ~ U(-1, 1)`, `W3 ~ Bernoulli(0.5)`, binary `A`, binary `Z`, binary `M1`, normal `M2`, binary
  `Y`, with every nuisance in closed form (`Oracle`) and every truth by quadrature (`truth()`),
  which the `mediation-static` design test already recomputes. `n = 2000`, ten folds, the bound
  `5 / (sqrt(n) log n)`, as registered.
- **Law CS** (`tests/studies/continuous_survival_law.py`, registered by `continuous-survival`):
  `X1, X2` from a three-level factor, `X3 ~ N(0, 1)`, `X4 = 1{X3 < 1}`, `logit P(Z = 1) = X1 -
  X2 + X3` (`OMEGA`), two exponential causes, independent exponential censoring at rate 0.15;
  risks exact by quadrature (`risk()`), target times `(0.46, 1.12, 2.32)`. `n = 1000`, five folds.

**Scope caps.** Rates are quoted at law S, `n = 2000`, three covariates and two mediators, and at
law CS, `n = 1000`, four baseline covariates, and nowhere else.

### 5.2 Pipelines

Declared before the pilot reads results. Status from direct simulation (`R = 1000`); a failed
entry is printed as of unestablished status, never retuned.

| pipeline | law | learners | known status |
| --- | --- | --- | --- |
| P-ok-M | S | the registered `mediation-static` truth cell (correct GLMs for `g`, `q`, `b`; true-logit `h`, `r`; true pseudo-regressions) | valid; registered rows of `mediation-static` at `n = 2000`, plus this entry |
| P-hdrop | S | as P-ok-M, with `h = h2` (the registered wrong GLM dropping `M1`) | reduced `h`; estimate consistent through the correct `b` (2.1); status printed |
| P-hSL | S | as P-ok-M, with `h` a Super Learner of a degree-2 logistic and a shallow regularized booster (`max_depth=2, learning_rate=0.05, max_iter=200, l2_regularization=1.0`) on `(M, W)`, 3 inner folds | valid adaptive mechanism witness; entry. 8.9 s per fit |
| P-ins-M | S | as P-ok-M, with `b` an in-sample 50-tree random forest (`min_samples_leaf=5`), `cross_fit=False` | SE short expected (probe: SE 0.025 against P-ok-M's 0.029); direct simulation |
| P-bslow | S | as P-ok-M, with `b` a `k`-NN classifier, `k = round(n^0.3)` | Part A's slow pipeline, for the drift readings; status printed |
| oracle-M | S | the true `g`, `h`, `q`, `r` fed to `history_test` | exact level (fixed mechanisms) |
| P-ok-CS | CS | `CoxHazard("interaction")` per cause (it holds cause 1's `Z X4` term and cause 2's main terms, `continuous_survival_law.rates`), `CoxHazard("main")` for the constant censoring rate, main-terms logistic propensity on `X1..X4` | valid (every nuisance correctly specified on law CS); entry |
| P-gdrop-CS | CS | as P-ok-CS, with the registered wrong propensity (logistic on `X1, X2`) | reduced propensity; status printed |
| P-gSL-CS | CS | as P-ok-CS, with the propensity P-hSL's Super Learner on `X1..X4` | valid adaptive mechanism witness; entry |
| oracle-CS | CS | the true propensity fed to `history_test` | exact level |

P-hSL and P-gSL-CS follow `guide/studies.md`'s booster rule (shallow, regularized, beside a
degree-2 logistic). The valid ladder comparator is P-ok-M, whose calibration is registered (Part
C's pilot review P1: the valid side must be a clean valid pipeline). If P-ok-M's entry failed, the
red-cell procedure would apply; it is the registered truth cell, so that is not expected.

### 5.3 Cells, rules and their probabilities (200 data sets per pipeline unless stated)

**C-M1. History test on mediation (law S).** P-ok-M, P-hSL and P-hdrop through
`learners(checks=("history", "calibration"))`, plus 1,000 oracle-M data sets through
`history_test`. Family of four, `M + 1 = 1600`.

- **G1 level.** oracle-M's unadjusted 5% count at `h` lies in `[33, 69]` of 1,000 (two-sided,
  exact null for fixed mechanisms, `P = 0.993`). The family count is printed against the exact
  family rate the design test computes.
- **G2 detection.** P-hdrop's count at `h` (Bonferroni) is at least 172 of 200 and its CP lower
  bound lies above P-hSL's upper bound. Probe: 40 of 40 against the correct `h`'s 0 of 40.
  Pass probability: predictive from the pilot's Jeffreys posteriors, with the 172 floor passed to
  `jeffreys_pass_probability` (Part C's P2).
- **G3a reproducibility guard.** P-hSL's family count is at most `c1`, the smallest count with
  predictive `P(X <= c1) >= 0.995` at 200 from the pilot's 40; printed instead if `c1 > 100`. A
  guard, not a bound; the docs quote P-hSL's measured rate with its interval.
- **G3 conservative corner** (printed). P-ok-M's count (probe 0 of 40).
- **K1, gated to fail G2.** The own-input basis (`(M2, W)`, the inputs of `h2`) on P-hdrop.
- **K2, gated to fail G2.** The intercept-only basis on P-hdrop.
- **Printed:** the calibration slope's flag rate at `h` on P-hdrop (the blind spot; probe 0 of
  40), the per-model `S / S*` for P-ok-M, P-hSL and oracle-M, and the pseudo-regression slopes'
  rates on P-ok-M (2.3).

**C-M2. Ladder on mediation (law S), 0.7 rung, 120 refits.** P-ins-M against P-ok-M, on `ide`.

- **G4 separation.** P-ins-M's upward rejections against P-ok-M's, by Part B's separation rule.
  Gated only if the pilot's predictive pass probability at 200 each is at least 0.99; otherwise
  printed, and the docs then say the valid pipeline reads `rho > 1` at its rate. No learner changes
  after the pilot.
- **G4' (exact).** An SE scaled by 0.8 moves `rho` by 1.25. Probability 1.
- **Printed:** rates in both directions, `log rho`, and the direct-simulation SE ratio of each
  pipeline. P-hSL's ladder on 100 data sets (an adaptive mechanism's reading) is printed only if
  Q4 (b) is chosen.

**C-M3. Drift on mediation (law S).** P-ok-M and P-bslow, up to 80 refits, 50 data sets each.
Printed: `Delta(1/2)`, `Delta(1/4)`, the share beyond `DRIFT_TAU`, padding counts, movement
entries per role.

**C-S1. History test on the continuous-survival propensity (law CS).** P-ok-CS, P-gSL-CS and
P-gdrop-CS through `learners(checks=("history", "calibration"))`, plus 1,000 oracle-CS data sets.
Family of one, `M + 1 = 400`.

- **G5 level.** oracle-CS's 5% count in `[33, 69]` of 1,000 (`P = 0.993`).
- **G6 detection.** P-gdrop-CS at least 172 of 200 and above P-gSL-CS, as G2. Probe: 30 of 30.
- **G7a reproducibility guard.** P-gSL-CS's count at most `c2`, G3a's rule.
- **G7 conservative corner** (printed). P-ok-CS (probe 0 of 30).
- **K3, gated to fail G6.** The own-input basis (`X1, X2`).
- **K4, gated to fail G6.** The intercept-only basis.
- **Printed:** the propensity slope's flag rate on P-gdrop-CS; `S / S*` per pipeline; X131's
  censored PIT readings on P-ok-CS if X131 Part A has merged (printed with X131's own family,
  never gated here).

**C-S2. Drift on continuous survival (law CS).** P-ok-CS on 50 data sets, up to 80 refits.
Printed as C-M3, plus the hazard selections' changes across shares.

**Primary.** P-ok-M's `ide` on 1,000 draws of law S at `n = 2000`, a sanity row read against the
quadrature truth, as Part C's primary is.

**Seeds.** Each family its own labelled stream (pilot, primary, cells, direct simulations,
smoke); none reuses a probe seed (the probes used 9,100,000 + i, 9,200,000 + i and
9,300,000 + i) or a seed of `mediation-static` or `continuous-survival`.

**Family pass probability** (correct tools, nominal rates; the design test recomputes it from the
pilot):

| item | pass probability | power at 0.065 | basis |
| --- | --- | --- | --- |
| G1, G5 | 0.993 each | printed (two-sided) | exact null at one model |
| G3a, G7a | 0.995 each | not a level gate | reproducibility guards |
| G2, G6 | predictive from the pilot with the 172 floor; about 0.999 each expected from the probes | | pilot |
| G4 | at least 0.99, else printed | | pilot |
| G4', K1 to K4 | 1, about 1 | | |
| **product** | **about 0.965** (0.974 with G4 printed) | | |

**Rule (declared now).** No level gate (G1, G5) is demoted on a pilot reading; a pilot reading
outside a level gate's range is a finding, and the gate runs as declared, with a larger oracle
count if the design test shows the gate's power is the issue. Only G4 can be demoted, by its own
rule. If the separation gates' predictive figures bring the product below 0.95, the pilot is a
stop under the red-cell procedure. No cap or threshold moves.

### 5.4 Pilot (before the declaration; about 3 CPU-h)

| item | data sets | stop rule (declared before any result is read) |
| --- | --- | --- |
| C-M1: P-ok-M, P-hSL, P-hdrop, oracle-M | 40, 40, 40, 400 | P-hdrop below 32 of 40, or oracle-M's `h` count outside `[7, 36]` of 400: stop. P-hSL sets `c1` |
| C-M2: P-ok-M, P-ins-M at the 0.7 rung | 40 each | G4's gating rule |
| C-S1: P-ok-CS, P-gSL-CS, P-gdrop-CS, oracle-CS | 40, 40, 40, 400 | as C-M1; P-gSL-CS sets `c2` |
| direct simulations of every entry pipeline at `R = 200` | | an entry failure is a finding; no witness swap without a new pilot reading |
| timing of every pipeline | | sets 5.5's rates |

### 5.5 Budget and placement

Rates measured on one core (`d-probe/results.json`): P-ok-M 0.32 s, P-hSL 8.9 s, P-ins-M 0.18 s
per fit at `n = 2000`; 3.6 to 3.9 s at `n = 1000` for continuous survival with one Cox model per
hazard (measured with `CoxHazard("main")`; P-ok-CS's interaction model is assumed the same until
the pilot times it); P-gSL-CS assumed 5 s; P-bslow assumed 0.5 s.

| part | CPU-h |
| --- | --- |
| direct simulations, `R = 1000`: P-ok-M, P-hdrop, P-ins-M, P-bslow (about 0.4), P-hSL (2.5), P-ok-CS, P-gdrop-CS, P-gSL-CS (3.6) | about 6.5 |
| primary, 1,000 draws | 0.1 |
| C-M1 fits (P-hSL dominates, 0.5) and redraws | about 0.7 |
| C-M2 ladder: 200 x 121 x (0.32 + 0.18) s | about 3.4 (P-hSL's printed line, if kept: about 30 more; see the note) |
| C-M3 drift: 50 x 80 x (0.32 + 0.5) s | about 0.9 |
| C-S1 fits: 200 x (3.9 + 3.9 + 5) s | about 0.7 |
| C-S2 drift: 50 x 80 x 3.9 s | about 4.3 |
| smoke | 0.5 |
| **total** | **about 17** (about 47 with P-hSL's ladder line) |

Note: P-hSL's printed ladder line costs `100 x 121 x 8.9 s`, about 30 CPU-h, more than the rest of
the study. **Recommendation: drop that printed line** (it is printed, not gated, and the docs can
state that no adaptive-mechanism ladder rate was measured), giving **about 17 CPU-h, plus or minus
half**, and a pilot of about 3 CPU-h. Q4 asks it together with the continuous-survival ladder.

Placement: cloud, three shards of about 6 CPU-h, about 4 h to a pushed result; local: the queue's
wait plus about 17 CPU-h. The brief states both from the smoke.

### 5.6 Runner and design test

As Part C 5.6, on the harness: `regenerate.py --shard i/k` with a declared assignment, jsonl
checkpoints, `combine`, the brief's keepalive, checkpoint pushes to `<run branch>-ckpt`, the
relaunch trap and the push fallback. The design test asserts every declared count, the budget,
the seeds, the truths (law S's quadrature, law CS's `risk()`), each rule with a failing witness,
the family product with the floor, and that each "Printed:" item has a properties column the
declared run writes.

## 6. Docs claims that wait for the study

Nothing below is written before the run's artifacts land. Each figure comes from registered
properties, labelled with its law, `n` and covariate count, and capped at what was studied.

### 6.1 `methods-learners.md`, "Run the learner checks"

A subsection per family:

- **Mediation.** The history test of `g`, `h`, `q`, `r`: P-hdrop's detection beside the
  calibration slope's rate on the same fits; P-hSL's false-flag rate with its interval; a correct
  cross-fitted parametric mechanism reads conservatively; `h` and `r` errors matter only with an
  outcome-regression error (DHRvdL Theorem 2). The ladder: P-ins-M against P-ok-M, a reading about
  the SE. Drift: per-role movement, and the cost.
- **Continuous survival.** The propensity's history test with P-gdrop-CS's detection and
  P-gSL-CS's rate; hazard calibration is X131's; drift reruns the hazard selections; the ladder is
  a reading the study did not measure; `plan_only=True` first.
- **Blip, effect modification, ATMLE, dose response and sampling designs.** The tools run, with
  wiring checked by exact unit tests, and **no rate is claimed**. Effect modification reads the
  producing fit. ATMLE runs no refit check, and says why. The sampling-design readings thin whole
  design units, and the ladder is refused.
- **Not measured:** every family and design above other than law S and law CS, other `n`, other
  covariate counts, natural and incremental mediation, multiple causes and restricted horizons.

### 6.2 `validation-methods.md`

A section "Learner checks on the remaining families": the per-family remainders of 2.1 with their
locators (DHRvdL Theorem 2, arXiv pp. 8-9; RvdL Section 4.1; vdLQTvdL Theorem 1, p. 14); the
history windows of 2.2; unit thinning per family and per design (2.4, 2.7, marked as this plan's
derivation); the refusal table.

### 6.3 Other pages

- `refutation.md`: the ladder on mediation, continuous survival and blip; R-D8, R-D9.
- `nuisance-learners.md`: the families in the tool list.
- `mediation.md`, `continuous-time-survival.md`, `blip-projections.md`, `conditional-effects.md`,
  `adaptive-tmle.md`, `dose-response.md`: a pointer each.
- `scope-and-refusals.md`: R-D2 to R-D11.
- `evidence.md` and `method-evidence/learner-assessment-families.md`.
- `roadmap.md`: the X130 entry with Part D's PRs; the follow-ups of 1.5 (D-R, the
  continuous-longitudinal part, the point history test); A4 stays in the A-series.
- Release notes: `nuisance_models()` on mediation fits gains the pseudo-regression slopes, so its
  calibration family grows.
- The handoff: `python -m tests.docs_impact --worktree --body-file <draft>` and `nox -s docs`.

## 7. Order of work and dependencies

1. Plans PR: this revision; plan review D1, remediation until clean.
2. **F-D1 fix PR** (if Q5 b): replicate-weight point fits refuse with R-B2's text.
3. **Part C merges first.** Part D reuses its unit thinning (`units` at every fit), its history
   test and its per-node dispatch.
4. D1 implementation (`claude/project-thread-vt4nh2-d`), implementation review, pilot, pilot
   review, declaration and design review, smoke, run, registration, docs review, PR, merge on green.
5. D2 (dose response) in parallel with step 4 after Part C merges; no study.
6. X131 Part A is not a dependency: until it merges, the continuous-survival report prints the
   omission line of 1.2.2.

## 8. Open questions for Eric (decision options; recommendation first)

**Q0. One PR or two.** (a) **D1 and D2 as above** (recommended: D2 changes a result's storage and
needs no study, so it should not wait on D1's run). (b) One PR for everything.

**Q1. The EP learner's curves.** (a) **Refused with `API_REDIRECTION` to a point TMLE fit with the
same learners** (recommended: the 2026-11-30 decision lists the TMLE estimators and EP is not
among them, and the curve has no SE, so the refit checks have no unit; the redirect gives the
user every single-fit check on the same nuisances). (b) Treat EP as TMLE-related (`guide/science.md`
calls it "the related EP learner") and run calibration and the history test on its nuisance fit,
refusing the refit checks.

**Q2. `dose_response`.** (a) **Store the data, the estimator and the out-of-fold density on the
result (D2), then run calibration, density coverage, drift, gap and swaps** (recommended: X82 K
needs the same storage, and the checks read nothing new). (b) Refuse, with an alternative that
points to a point modified-treatment-policy TMLE fit with the same learners.

**Q3. `continuous_longitudinal`.** (a) **Refuse the whole family until X105 (d) gives a refit
adapter, and plan it as a later part after X131 Part C** (recommended). (b) Add out-of-fold storage
of the visit propensities now and ship a per-visit history test as the only check.

**Q4. Ladder studies on the costly families.** (a) **The continuous-survival and blip ladders run
as readings with no separation claim, and P-hSL's printed ladder line is dropped** (recommended:
about 17 CPU-h in all). (b) Add a continuous-survival ladder cell at 200 data sets per side (about
54 CPU-h more) and keep P-hSL's line (about 30 more).

**Q5. Sampling designs.** (a) **Run drift, gap, swaps and calibration with design-unit thinning,
refuse the ladder and the redraw tests, claim no rate; and (b) fix F-D1 now with a refusal of
replicate-weight point fits until D1** (recommended, both). (c) Keep every sampling design refused
until a design-based derivation is read (sources item 4), and fix F-D1 the same way.

**Q6. ATMLE.** (a) **Calibration and the history test only; every refit check refused (R-D7)**
(recommended). (b) Refuse the whole family. (c) Add a refit with the stored working models frozen:
that estimates a fixed projection, but it is a different estimator from ATMLE, which the TMLE-only
rule and "no new estimator" exclude.

**Q7. A4.** (a) **A4 stays the A-series follow-up of A3 for point structures, not Part D**
(recommended; nothing in `plan.md` or the roadmap puts it in D). (b) Fold A4 into Part D.

**Q8. The history test on point fits.** (a) **A follow-up row item after Part D**, named in the
roadmap (recommended: Part D already uses the one-node form on continuous survival and ATMLE).
(b) Add it to Part D for `TMLE`, `CTMLE` and `DRTMLE` point fits now, with a C-S1-like cell on
Part A's law L1 (about 1 CPU-h more).

## 9. Probes (`rows/X130/d-probe/`, results in `results.json`)

Run on one core against cleverly-tmle main `628f4134`, with Part C's `history_test` from
`1fa0486e`:

| probe | result |
| --- | --- |
| `med_history.py 40` (law S, `n = 2000`, `M + 1 = 1600`) | `h2` flagged 40/40, `h1` 40/40, correct `h` 0/40, oracle `h` 3/40 unadjusted at 5%; mean `S / S*`: correct `g` 0.63, correct `h` 0.90, oracle 1.02, `h2` 5.0, `h1` 17.9 |
| `med_slope.py 40` | the shipped slope of `h`: 0/40 flags on `h2` (mean slope 0.991) and on the correct `h` (1.003) |
| `cs_history.py 30` (law CS, `n = 1000`, `M + 1 = 200`) | wrong propensity 30/30, correct 0/30 (`S / S*` 0.26), oracle 0/30 (0.94); 3.9 s per fit |
| `med_timing.py` | P-ok-M 0.32 s, P-hSL 8.9 s, P-ins-M 0.18 s per fit at `n = 2000` |
| replicate weights | F-D1 (1.4) |
