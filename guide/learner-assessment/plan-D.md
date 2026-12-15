# X130 Learner-assessment tools: Part D plan (the remaining families)

Rev D3, 2026-12-03, with the edit required by the check of rev D3 (`plan-review-D2.md`, plans commit
`f6399f0a`: floor rounding and a share preflight). It remediates plan review D2 (`plan-review-D2.md`, plans commit `4ef78338`:
2 major, 7 minor; table "Remediation of plan review D2" at the end). Rev D2 remediated plan review D1 (`plan-review-D1.md`, plans commit `d3196a30`:
8 major, 11 minor, 5 nits, "amend then implement") and records the coordinator's decisions on
Q0 to Q8 (2026-12-03, "merit over cost"). Q1 and Q8 also go to Eric, and work proceeds on the
coordinator's answers. It also folds in the local source read `sources-D.md` (plans #1306, main
`6d181029`); its derivations are tagged **[derivation, sources-D]** for the plan review to check.
The remediation table is at the end. Nothing here is implemented.

Code is cited at cleverly-tmle main `628f4134` (the merge of #986), and at the Part C branch
`claude/project-thread-vt4nh2-c` `1fa0486e` for the longitudinal design Part D reuses. The other
parts' plans govern their own parts:

- Part A: `plan.md` rev 32;
- Part A3: `plan-A3.md` (branch `claude/project-thread-vt4nh2-a3`);
- Part B: `plan-B.md` rev B4;
- Part C: `plan-C.md` rev C4 with its declaration addendum (the model this plan follows).

Where this file and `plan.md` sections 1 and 3 to 8 disagree about Part D, this file governs.
`plan.md` sec. 1 says that each Part D family needs "its own law builder for the learned
plasmode". Rev 27 superseded that: no learned-law piece ships before A3 lands, and section 1.6
places the reassignment plasmode of these families.

**Framing (Eric, 2026-11-30 and 2026-12-02; `guide/decisions.md`).**

- Users bring their own nuisance estimators, own their validation, and use the library's tools to
  validate them. The library certifies no learner.
- A learner check shows a confident fail or nothing. `passed` is `False` or `None`, never `True`.
  A flag is a finding; no flag is not a pass.
- The tools cover TMLE estimators only. Part D adds no estimator and recalibrates no learner. The
  storage, refit adapters and frozen-selection refit options it adds (section 3) are refit
  devices on the fit's own rows, like frozen folds and seeds; none is offered as an estimator,
  and none changes a reported estimate.

**Sources read.** The local read (`rows/X130/sources-D.md`, plans PR #1306, main 6d181029; check
scripts in `rows/X130/part-d-checks/`) is folded into this revision. Statements tagged
**[derivation, sources-D]** are the reading thread's own reasoning, not a source's statement; the
plan review must check each one. Statements tagged **[derivation]** alone are this plan's.

## What Part D is

`_LATER_PARTS` (`validation/_learner_refusals.py:43-52`) sends seven families to Part D:
`augmented_trial`, `effect_modification`, `continuous_survival`, `continuous_longitudinal`,
`dose_response`, `mediation` and `blip`. Part B's R-B2 and Part C's R-C2 send it the sampling
designs: two-phase and case-control point fits, and replicate-weight longitudinal fits. Replicate
weight point fits ran the tools unrefused on main (F-D1); a separate main PR is fixing that now
by refusing them with R-B2's text, and Part D lifts that refusal. Part D also adds the history
test to point fits (Q8).

| family or design | what Part D ships | section |
| --- | --- | --- |
| `mediation` (`MediationTMLE`) | calibration (with the pseudo-regression slopes), the history test of the binary mechanisms, drift, the overfit gap, the swaps and the ladder; a stored estimator and a refit adapter | 1.2.1 |
| `continuous_survival` (`ContinuousSurvivalTMLE`) | propensity calibration and history test; X131's hazard calibration read where it ships; drift, gap and swaps with unit thinning through the hazard selections; the ladder, `flagged=None`, measured by a study cell | 1.2.2 |
| `blip` (`BlipProjection`) | Part C's per-node checks on each stage-A fit; drift, gap, swaps and the ladder on a projection coefficient | 1.2.3 |
| `effect_modification` | a projection curve routes to its producing fit; an EP curve routes to `EPFit.nuisance_fit` | 1.2.4 |
| `augmented_trial` (ATMLE) | calibration and the history test of `g`, `Pi`, `pi` and the missingness mechanism; drift, gap, swaps and the ladder with the fit's working models frozen | 1.2.5 |
| `dose_response` | storage of the data, the estimator and the out-of-fold density; calibration, density coverage, drift, gap, swaps, and the ladder at a declared pair | 1.2.6 (PR D2) |
| sampling designs | design-stratified unit thinning with the two-phase roles; drift, gap, swaps and calibration in units of the linearized design SE; the ladder on two-phase and case-control design I (per-stratum references) and design II (clustered over matched sets); refused on replicate weights | 1.2.7 |
| `continuous_longitudinal` | calibration and a per-visit history test of the treatment mechanism (new out-of-fold storage); intensities wait for X131 Part C, refits for X105 (d) | 1.2.8 |
| point fits (`TMLE`, `CTMLE`, `DRTMLE`) | the history test of the propensity, missingness and intermediate mechanisms; CTMLE's collaboratively selected propensity read with numbers only | 1.2.9 |

**One study, `learner-assessment-families`,** measures the places where Part D claims a flag rate
or a separation: the mediation mechanisms and the mediation ladder (law S), the continuous-survival
propensity and ladder (law CS), and the point propensity (Part A's law L1). Every other row runs
with exact wiring tests and **no rate claimed**, Part C's rule for its unmeasured fits
(`plan-C.md` 6.1). Budget: about 105 CPU-h, plus a 20.5 CPU-h pilot (sections 5.4, 5.5).

**The A4 item (Q7, decided).** The reassignment law for a continuous dose, an observation process
and a cluster is roadmap X130 (A4) on the A3 branch. It stays in the A-series: it extends A3's
point-treatment plasmode to Part B's point structures and needs A3's frozen-error design and a
separating pilot of its own. Part D ships no reassignment law (1.6).

**What Part D is not.** No learned law, no plasmode, no recalibrator, no positivity flag, no
verdict that a nuisance is adequate, and no check on an EP curve itself (it has no limit law).

**Two PRs (Q0, decided).** D1 carries every row except `dose_response`, plus the study. D2 carries
the `dose_response` storage and its checks, and needs no study. They are **not file-disjoint**
(m10): both touch `validation/_learner_refusals.py`, `validation/_learner_assessment.py` (the
family dispatch), `validation/refute.py` (the ladder adapters), `assessment.py` and the docs
pages. Whichever merges second rebases onto the other; D2 is small, so it should merge second.
D2 owns the dose-response storage that X82 part K will reuse.

## 0. Sources

### Read first-hand for this plan

| ref | source | locator | what Part D takes |
| --- | --- | --- | --- |
| DHRvdL | Díaz, Hejazi, Rudolph and van der Laan, *Biometrika* 108(3), 627-641 (2021), DOI 10.1093/biomet/asaa085, with its **Correction**, *Biometrika* 111(2), 723-726 (2024), DOI 10.1093/biomet/asae009 (`sources-D.md` sec. 2) | corrected Theorem 2, Lemma 2 and Theorem 5, correction pp. 723-724 | the corrected rate `||ĝ - g|| {||v̂ - v|| + ||q̂ - q||} + ||b̂ - b|| {||q̂ - q|| + ||ĥ - h|| + ||r̂ - r||} + ||û - u|| ||q̂ - q|| = o_P(n^-1/2)` (the product `||ĝ - g|| ||q̂ - q||` is new in the correction), and positivity of the true **and estimated** `g(a* \| W)`, `r(Z \| a', M, W)`, `h(a' \| M, W)`. The supplement's Theorem 5 as printed is typeset wrong and is not cited; the corrected form matches exact enumeration on cleverly's discrete law (max error 1.4e-16, `part-d-checks/diaz_correction.py`) |
| RvdL | Rytgaard and van der Laan, arXiv 2107.01537v2 | conditions (i)-(iii), p. 8; Remark 5, pp. 8-9 | the continuous-survival estimate needs the second-order remainder `o_P(n^-1/2)` uniformly over target times (condition (iii)); Remark 5 refers it to Rytgaard et al. (2021b) |
| REvdL | Rytgaard, Eriksson and van der Laan, *Biometrics* 79(4), 3038-3049, DOI 10.1111/biom.13856, and its Supporting Information (`sources-D.md` sec. 1) | remainder: main eq. (15), p. 3044; survival form, supplement Part IV, p. 14; competing risks, supplement Part V, p. 21 (and main pp. 3044-3045); double robustness, p. 3045; Lemma 1, p. 3045; bound (VI.16), supplement VI.4, p. 31; assumptions A1-A2, p. 3041 | `R = 0` if `pi` and `S^c` are correct on `(0, tau)` or every `lambda_j` is; Lemma 1: `R = o_P(n^-1/2)` when `G = S^c(t-) pi` and every `lambda_j` converge faster than `n^-1/4` in `L2(pi^int x mu_0 x rho)`, through `\|R\| <= eta'^-1 eta^-1 sum_l \|\|G_0 - G\|\| \|\|lambda_0,l - lambda_l\|\|`. The printed TMLE stopping rule (p. 3042) has `n^-1/2` where `n^1/2` is meant **[derivation, sources-D]**; Part D does not copy it |
| HRvdLD | Hejazi, Rudolph, van der Laan and Díaz, *Biostatistics* 24(3), 686-707 (2023), DOI 10.1093/biostatistics/kxac002 (`sources-D.md` sec. 3) | Theorems 4.1-4.2, pp. 698-700; Table 1, p. 697; supplement Lemmas S1-S2, pp. 7-9 | incremental and stochastic mediation rates. As printed, C2 omits `||ĝ - g|| ||q̂ - q||` (cleverly's letters), C4 is identically zero, and Lemma S2 has two sign/term errors, all **[derivation, sources-D]**, checked by enumeration (`part-d-checks/hejazi_lemma_s2.py`) and for the plan review to check |
| two-phase and case-control | Hejazi, van der Laan, Janes, Gilbert and Benkeser, *Biometrics* 77(4) (2021) (author manuscript); van der Laan (2008), *Int J Biostat* 4(1) Art. 17; Rose and van der Laan (2008, 2011) (`sources-D.md` sec. 4) | sec. 4.1 of `sources-D.md` | the sampling models only. **No source studies subsampling**; the thinning and ladder rules of 1.2.7, 2.5 and 2.7 are derived from these models (`sources-D.md` sec. 4.2, **[derivation, sources-D]**) |
| vdLQTvdL | van der Laan, Qiu, Tarp and van der Laan, arXiv 2405.07186v2 | Section 6 and Theorem 1, pp. 13-14 | ATMLE targets the working-model projection `Psi_{M_w}`; its distance from `Psi` is second order under an approximation condition on the working model. With the working model held at the fit's selection, a refit targets the same `Psi_{M_w}` (2.1, R-D7) |

### Carried from earlier parts

| ref | where recorded | what Part D takes |
| --- | --- | --- |
| L11, Zhao et al. (UAI 2021) | `sources.md` [L11] | the coverage test and Thm. 1's reduction argument for the history basis |
| [7] Politis and Romano (1994) | `sources-local.md` sec. 1 | the ladder's regimes with an independent unit |
| [10] Gneiting, Balabdaoui and Raftery (2007) | `sources-local.md` sec. 4 | calibration is necessary, not sufficient, and tested out of fold |
| Besag (2004 notes); Fischer and Ramdas (arXiv 2401.07365v5) | `sources-C.md` sec. 8 | the sequential stop of the redraw p-value, unchanged |
| LSvdLC, DWHS, K19 | `sources-C.md` | the per-node remainders of the stage-A LTMLE fits in a blip projection |

### Registered evidence cited

| study | what Part D takes |
| --- | --- |
| `refuter-calibration-continuous-survival` (`validation/_interpretation.py:1430-1478`) | the continuous-survival scalar subset `rho` verdict's false-alarm rate, **0.080 to 0.095** at nominal 0.05, for the default libraries and the four risk differences at `t = 1.12` and `2.32` (M3) |
| `mediation-static` | law S, its quadrature truths, and P-ok-M's learners (the registered truth cell) |
| `learner-assessment-point` | law L1, its propensity, and P-ok's learners |
| `continuous-survival` | law CS and its quadrature risks |

### Not read

- **Rytgaard, Gerds and van der Laan (2022)**, which the continuous-longitudinal engine cites
  (`survival/longitudinal.py:9-12`). REvdL covers a single time-point intervention, so the
  continuous-longitudinal readings still name the nuisances and claim no product form.
- The published main article of DHRvdL (not open); its theorem numbers are cited from the
  correction notice, which restates Theorem 2, Lemma 2 and Theorem 5.

## 1. Scope

### 1.1 Which fits exist (from the code)

| family | result keeps | refit today | nuisances (roles) | `nuisance_models()` today |
| --- | --- | --- | --- | --- |
| `mediation` | `data`, `nuisance` (out-of-fold `oof` of `g, q, h, r, b`, folds), `targeting`; no estimator (`mediation.py:277-345`) | none | `b`, `g`, `q`, `h`, `r` and the pseudo-regressions (`u`, `v`; incremental: `ubar`, `dv`, `ds`, `q2`, `_mediation_nuisance.py:14-20`) | tested binary reports of `g`, `h`, `q`, `r`, binary `b` (`_mediation_assessment.py:278-345`) |
| `continuous_survival` | estimator, data, `record` with out-of-fold, pre-bound `p1` (`engine.py:293-341`) | `refit` (`engine.py:809`); `refute` placebo, common cause, subset | hazard libraries per cause (selected by CV), censoring library, `treatment_learner` | candidate CV losses; X131 Part A adds the censored PIT (not merged) |
| `continuous_longitudinal` | estimator, data, first-fold selections | refused (X105 (d), `longitudinal.py:727-748`) | hazard, visit and censoring libraries; `treatment_learner` (one pooled model over decision visits, `_longitudinal_nuisance.fit_treatment`, called at `longitudinal.py:1054-1067`); `continuation_learner` | selections only; the per-visit `p1` is computed and discarded |
| `blip` | data, `node_fits` (`blip.py:2180-2196`) | `refit(..., frozen_folds=, frozen_seeds=)` (`blip.py:1517`) | as `LTMLE` per node panel; pre-node retention and stage-B regressions; a weight learner under `weights_kind="estimated"` | per-node stage-A reports and the pre-node record (`:2306`) |
| `effect_modification` | `fit`: the producing `TMLEResult`, or an `EPFit` whose `nuisance_fit` is the projection `TMLEResult` it read (`ep.py:1391-1440`) | through the producing fit | the producing fit's | the curve's diagnostics |
| `augmented_trial` | data, `AdaptiveTMLEFit`: cross-fitted raw `g` (`treatment_probability`) and raw `pi(W)` (`source_probability`, `atmle.py:2727-2728`), per-fold `working_models` | refute refused | `outcome_learner`, `treatment_learner`, `source_learner` (`Pi(W, a)` and `pi(W)`), `missingness_learner` | learners and working models; no calibration |
| `dose_response` | `nuisance_record`: out-of-fold outcome prediction, outcome, weights, folds (`:366-404`); no data, estimator or density | none | outcome learner, conditional density | the outcome report |
| point | estimator, data, folds, the out-of-fold propensity and missingness and intermediate mechanisms | `refit` | Part A's roles | Part A's tested slopes |

Sampling designs: `CausalData.two_phase`, `CausalData.case_control` (`data/causal_data.py:446-456`)
and `replicates` (`data/replicates.py`, PSU groups as `data.cluster`). Two-phase roles:
`sampling_learner` (`pi(V)` on the cohort) and `phase_one_learner` (`G(V)` on phase-two rows),
`two_phase.py:9-22`.

### 1.2 What ships

#### 1.2.1 `mediation`

| check | what it reads | form |
| --- | --- | --- |
| calibration | the tested reports of `g`, `h`, `q`, `r`, `b` (one-vs-rest per arm), plus a tested slope of each static `u` and `v` regression against its stored target (2.3) | Bonferroni over every tested report |
| history | `g` on `W`; `h` on `(M, W)`; `q` on `(A, W)`; `r` on `(A, M, W)`, read pre-bound (n5) | flag or nothing (2.2) |
| drift, gap, swaps | refits through the new adapter (3.2), one global unit set over the roles | readings |
| ladder | rows subsampled with their fold labels, every block and effect | `flagged=None`; separation measured by C-M2 |

- The default `estimand` is the first effect (`ide`, `nde` or the first `de_ipsi`).
- The incremental functional's four pseudo-regressions (`ubar`, `dv`, `ds`, `q2`) get untested
  `regression_slope` readings with the omission "no tested slope: the pairing of these targets is
  not derived in X130" (m1). Its rate sentence follows HRvdLD as amended in 2.1
  **[derivation, sources-D]**.
- **In-sample fits** (m5): no history test and no tested slope, with Part C's omission ("an
  in-sample fit's residuals are fitted on the rows they are read on, so neither test has a
  null"); drift, the gap, the swaps and the ladder run.
- **Weighted fits**: the history test refuses (R-D10).

#### 1.2.2 `continuous_survival`

| check | what it reads | form |
| --- | --- | --- |
| calibration | the propensity's tested slope on `record.p1` with fold intercepts | flag or nothing |
| history | the propensity on the baseline covariates, a family of one (`M + 1 = 400`) | flag or nothing |
| hazard calibration | X131's censored PIT readings, copied with X131's text and family; before X131 Part A merges, an omission naming X131 | X131's form |
| drift, gap, swaps | share refits through `refit`, with unit thinning at every nuisance fit and the selections' inner CV folds drawn on the kept units (2.4) | readings, in SE units of the estimand |
| ladder | the existing subset machinery (units keep their outer folds) at Part A's rungs | **`flagged=None` at every rung** (M3) |

- **The ladder's reading** quotes the registered evidence: "Inside the scope that
  refuter-calibration-continuous-survival measured, the scalar subset's verdict rejected 8.0% to
  9.5% of fits with nothing wrong (nominal 5%), so no rung here gives a verdict." After
  registration it also quotes C-S3's measured rates.
- The default `estimand` is the first risk difference at the first horizon; restricted means are
  accepted. With `n_bootstrap > 0`, refits run with `n_bootstrap=0` and the reading says the unit
  is the Wald SE.
- The remainder sentence (2.1) cites REvdL's product bound: the propensity and censoring
  mechanism enter only multiplied by the hazards' errors.

#### 1.2.3 `blip`

- **Per-node single-fit checks**: Part C's calibration and history checks on each `node_fit(t)`,
  and the pre-node retention fit by Part C's censoring rules; Bonferroni over every node's tested
  models, printed per node.
- **Refit checks** on one coefficient `beta_{t,a}[feature]` (default: the first reported), through
  `BlipProjection.refit` with the fit's frozen folds and seeds and Part C's unit thinning (one
  global set over every node panel and the pre-node stage).
- **Ladder**: whole panel units, `flagged=None`, "not measured".
- **Estimated weights** (m5): `weights_kind="estimated"` fits a projection weight `w_t(H_t)`, a
  weight of the target's projection, not an observation weight on the data. Such a fit is **not**
  "weighted" under R-D10: its mechanisms describe the observed law, and the history test runs. The
  weight learner is a role the share wraps, and the reading names it. T1 tests both.
- Part C's R-C3 and R-C4 apply to a node panel that uses the joint learner or a direct
  representer.

#### 1.2.4 `effect_modification`

- **Projection curves** (`TMLE`, per-arm `CTMLE`, `DRTMLE`, CDE): `curve.diagnostics.learners(...)`
  returns `curve.fit.diagnostics.learners(estimand=<coefficient>)` with the first line (m7): "These
  checks read coefficient `<name>` of the fit this curve came from; the curve at a modifier value
  is a combination of coefficients, and its reading is not this one." Default: the first
  non-intercept coefficient. A per-arm CTMLE inherits 1.2.9's numbers-only rule for its selected
  propensity.
- **EP curves** (Q1, decided; Eric asked to confirm): `curve.diagnostics.learners(...)` returns
  `curve.fit.nuisance_fit.diagnostics.learners(estimand=<coefficient>)`, every check included.
  First line: "These checks read the projection TMLE whose cross-fitted nuisances the EP curve
  read; the refit checks read its coefficients, not the EP curve, which reports no standard error
  and has no limit law." EP counts as TMLE-related under `guide/science.md` ("TMLE estimators and
  the related EP learner"), and every check reads a TMLE result whose nuisances are the curve's own,
  fold for fold. No check reads the curve itself.

#### 1.2.5 `augmented_trial` (Q6, decided: frozen working models)

- **Calibration** (m2): `g(W)` (stored raw, out of fold); `Pi(W, a)` from **new** raw out-of-fold
  storage; `pi(W)` (stored raw `source_probability`); the missingness mechanism where fitted; the
  outcome regressions `theta` and `Qt` (stored out of fold if not kept).
- **History test** (m2):
  - external controls only: `Pi(W, 0)` on the control rows with window `W` (`Pi(W, 1) = 1` is
    fixed, `atmle.py:1720-1725`);
  - otherwise: `Pi` on `(W, A)` over the pooled rows;
  - `g` on `W`; `pi` on `W`; missingness on `(S, W, A)`.
  - The reading says: "The null treats trial membership as a Bernoulli draw given the covariates
    and the arm; trial and external samples of fixed sizes break that, so this test reads
    conservatively even for a correct mechanism."
- **Refit checks with the working models frozen** (M8): drift, the gap, the swaps and the ladder
  refit through an internal option that takes the fit's per-fold `working_models` and skips
  `select_working_model` (3.5). A frozen refit is the TMLE of the fixed projection `Psi_{M_w}`,
  the parameter whose influence curve the reported SE already uses (`atmle.py:1589-1593`).
  Share-1 exactness holds by construction. Each reading says: "The working model is held at the
  fit's selection; the selection's own variability belongs to the estimator, not to a learner, and
  no check reads it."
- R-D7 now refuses only an artifact without stored working models.

#### 1.2.6 `dose_response` (Q2, decided; PR D2)

- **Storage (3.4)**: `data`, `estimator`, and the out-of-fold `log ghat(A_i | W_i)` and PIT `U_i`.
- **Checks**: outcome calibration (exists); Part B's density coverage test on the stored PIT, with
  R-B3, R-B6, R-B7 and R-B10; drift, gap and swaps through a `refit` adapter on one declared pair
  `(bandwidth, dose)` named by `estimand` (default: the first pair).
- **Ladder** (M6): runs on a declared pair as a reading, `flagged=None`. At a declared bandwidth
  the smoothed mean is a root-n parameter, so a subsample of size `m` targets the same parameter.
  A subsample whose kernel-support guard (`dose_response.py:1017`) refuses is a failed refit, which
  Part A's ladder already counts and reports.
- No balance check: a dose-response curve declares no policy.

#### 1.2.7 Sampling designs (Q5, decided)

| design | thinning strata (M4) | thinning unit | roles thinned | ladder |
| --- | --- | --- | --- | --- |
| replicate weights, point and longitudinal | declared survey strata (`ReplicateWeights.strata`); BRR and Fay half-sample pairs where derivable; otherwise unstratified, said in the reading | the PSU | the fit's roles | refused (R-D9) |
| two-phase | the phase-two sampling strata (the discrete columns of `V` the declared or fitted `pi(V)` stratifies on, else none) | the phase-one unit, phase-two status kept | the fit's roles plus `sampling_learner` and `phase_one_learner` (m4) | runs, reading, phase-one units subsampled within the phase-two strata against the per-stratum reference of 2.5 (M2 of review D2) |
| case-control design I | the outcome stratum | the row | the fit's roles | runs, reading, within-outcome-stratum subsampling with the per-stratum reference of 2.5 (M5) **[derivation, sources-D]** |
| case-control design II (matched) | none | the whole matched set | the fit's roles | runs, clustered reading with matched sets as units (m2 of review D2) |

- **Thinning, reconciled with `sources-D.md` sec. 4.2** **[derivation, sources-D]**. Two-phase
  thins cohort members, including those with `C = 0`; thinning only phase-two rows, or only the
  others, would change the sampling law. Design I thins rows within each outcome stratum and
  recomputes `J` from the kept counts. Design II keeps or drops whole matched sets, so `J` and the
  external `q_0(1 | m)` are unchanged. A clustered fit thins whole clusters inside these units.
- **Stratified versus independent thinning** **[derivation]** (M2 of review D2). The read derives
  the two-phase rule for keeping each unit independently of the data. Part D keeps a fixed share
  within each phase-two sampling stratum (proportional stratified sampling of cohort members),
  which keeps the law of the stratifying `V` up to rounding. Its variance about the full fit is
  the **within-stratum** part only, `(1/f - 1)/n * sum_h W_h S_h^2`, while the pooled
  `sigma^2 (1/m - 1/n)` adds the between-stratum variance of `E[D | V] = G(V)`. The pooled
  reference is therefore too large for stratified subsampling, and a valid fit would read
  `rho < 1` (false "SE too long" readings). Rev D2 called it conservative; that was wrong. Every
  stratified draw (the two-phase ladder, design I's ladder, and any stratified share) is read
  against the per-stratum reference of 2.5, which is exact for the counts kept. Drift, the gap and
  the swaps read in SE units and need no subsample reference.
- **Too-small strata** (m7 of review D2; check of rev D3). A share keeps
  `m_s = floor(share * n_s)` units of stratum `s`: **floor rounding**, declared. Not half-up, which
  would give unequal realized shares across strata (on 2-PSU strata, share 1/4 would keep one PSU
  of two, an effective share of 1/2), and not Python's banker's `round`. No stratum is kept above
  its proportional count, so no tiny stratum is over-weighted. The reading reports the largest
  `|m_s / n_s - share|` over strata.
- **Preflight.** The kept counts are a deterministic function of the share and the stratum sizes
  (and, for two-phase, the phase-two counts), so before any refit each share is checked: a share
  at which some stratum with `n_s > 0` keeps `m_s = 0`, or keeps too few phase-two units for the
  positivity of `pi(V)`, is **omitted** and runs no refit. The omission names the share and the
  strata, for example "share 1/4 keeps no PSU of a 2-PSU stratum (strata 1-12); drift reads share
  1/2 only". The same preflight applies to the ladder's rung. A positivity failure that depends on
  the kept keys, not only on the counts, is still a failed refit, counted as for the dose-response
  guard.

- **The unit of every refit reading is the fit's linearized design SE** (m3). On a replicate fit
  with `replicate_variance="refit"`, share refits run with `replicate_variance="linearized"`: the
  point estimate is identical, and drift, the gap and the swaps read only refit point estimates
  against the original `plugin_std_error` (`_learner_assessment.py:845`, `:952`, `:1258`), which is
  the linearized design SE (`_inference_status.py:1450`). Share-1 exactness asserts the estimate
  and the plug-in SE. No replicate-refit multiplier and no warning are needed.
- Calibration is weighted with the cluster sandwich (exists). The redraw tests refuse on weighted
  fits (R-D10).

#### 1.2.8 `continuous_longitudinal` (Q3, decided: narrowed (b))

- **Storage (3.6)**: the out-of-fold `p1` of every decision-visit row, which `fit_treatment`
  already computes per cap and fold (`longitudinal.py:1052-1067`) and the fit discards, plus each
  row's visit index and treatment design `TX`.
- **Calibration**: the treatment mechanism's tested slope over decision-visit rows, with fold
  intercepts and the unit as the cluster.
- **Per-visit history test** (m8): node = decision visit `k`; rows = the units with a decision at
  visit `k` (one row per unit); window = that row's `TX` (baseline covariates, the visit's
  time-varying covariates, and whatever earlier treatment the design carries); Part C's statistic,
  null and family rule over the tested visits. Visits with fewer than 20 rows are skipped with an
  omission.
- **Refused, per check (R-D2, rewritten)**: drift, the gap, the swaps and the ladder need X105 (d);
  calibration of the visit, death and censoring intensities waits for X131 Part C (a
  time-rescaling test).
- No rate claimed; wiring tests only.

#### 1.2.9 Point fits: the history test (Q8, decided; Eric asked to confirm)

- `checks=None` adds `"history"` on `TMLE`, `CTMLE` and `DRTMLE` point fits with an estimated
  propensity, missingness or intermediate mechanism: Part C's statistic at one node per mechanism,
  window = the mechanism's own covariate set as the fit declares it, a family over the mechanisms.
- A categorical treatment uses the categorical form. A continuous dose has no binary mechanism and
  keeps Part B's coverage test.
- **CTMLE** (m11): its collaboratively selected propensity reads every row's outcome, so no test
  level holds (decision 2026-12-03, X132). The history test prints `S`, `S*` and the p-value with
  `flagged=None` and the line "the collaboratively selected propensity reads the outcome, so no
  level holds for this test". Declared `treatment_candidates` fitted by user learners are tested
  normally.
- Measured on law L1 by C-P1. This changes what merged Parts A and B report on point fits; the
  release notes say so.

### 1.3 What is refused, with exact text

Every refusal is a `Refusal` from `_learner_refusals.py`, or a `LearnerCheck` with
`status="refused"` when the declaration is legitimate and the check has nothing to read.
`planned_refits` raises the same record.

**R-D1. Removed.** `_LATER_PARTS` loses every Part D family (`dose_response` in D2), and the point
replicate-weight refusal of the F-D1 fix PR is lifted. `continuous_longitudinal` leaves the map
and resolves per check (R-D2).

**R-D2. `continuous_longitudinal` refit checks and intensities** (check statuses):

- drift, gap, swaps: "Refused: the checks that refit need a replay of the node passes, which
  ContinuousLongitudinalTMLE.refit refuses (roadmap X105 (d))."
- the tuple `subset_fraction`: `IMPLEMENTATION_GAP`, X105, the same sentence.
- intensities: "No intensity calibration: a test of the visit, death and censoring intensities
  given a time-varying history needs a time-rescaling statistic, which roadmap X131 Part C plans."

**R-D3. A result without its stored estimator** (a mediation, dose-response or ATMLE artifact
written before Part D): check status "Refused: this result keeps no estimator (or no working
models) to refit; refit it with this version." Version-mismatch case of `CLAUDE.md`; no
compatibility code.

**R-D4. Withdrawn** (M7): EP curves route to their nuisance fit.

**R-D5. A curve with no producing fit**: `IMPLEMENTATION_GAP`, X130. "`<what>` refuses this curve:
it keeps no producing fit, and the learner tools read the fit's nuisances."

**R-D6. The continuous-survival overfit gap on a cross-fitted fit with a user learner**: "Refused
before any refit: `<the estimator's message>`" (the in-sample refit is refused, `engine.py:461`);
Part B's R-B9 pattern, with a refusal-only preflight.

**R-D7. ATMLE refits without stored working models**: R-D3's text with "working models".

**R-D8. Withdrawn** (M6): the dose-response ladder runs.

**R-D9. The ladder on a replicate-weight design**: `IMPLEMENTATION_GAP`, X130. "the subsample
ladder refuses a fit with replicate weights: its reference would treat PSUs within design strata
as independent draws, which X130 has not shown for replicate designs." The scalar `subset` keeps
running where it runs today. Matched case-control (design II) is no longer refused (m2 of review
D2): its matched sets are the source's i.i.d. units (van der Laan 2008, pp. 3-4), and the fit's
variance is already the cluster variance over sets (`two_phase.py:29-33`), so its ladder is Part
A's clustered ladder with sets as units.

**R-D10. Redraw tests on a weighted fit** (Part B R-B7, Part C R-C5, carried), every sampling
design included. A blip fit with estimated projection weights is not weighted (1.2.3).

**R-D11. The continuous-survival default propensity selection** (not a refusal): the in-house
choice between a main-terms and an L1 logistic model is a learner choice left to the default,
so the history test runs and the reading names the selected model.

**R-D12. In-sample fits** (m5): the history test and the tested slopes are omitted with Part C's
text (1.2.1); the refit checks run.

Unchanged: the `API_REDIRECTION` of every non-TMLE fit and of the SNMM; Part B's and Part C's
per-node refusals where Part D reuses their checks.

### 1.4 F-D1 (being fixed on main)

On main `628f4134` replicate-weight point fits ran `learners()` with no refusal
(`d-probe/results.json`), while Part C refuses the longitudinal twin. A separate main PR adds them
to `_sampling_design` with R-B2's text and also fixes `SAMPLING_DESIGN_CONDITION`'s wording (n4).
Part D lifts that refusal under 1.2.7. With m3's linearized refits, the `plan_only` count needs no
change.

### 1.5 The X132 note

The shared-null note is a plans-file change, not an implementation-commit change (m10): this
revision's commit adds it to `rows/X132/scope.md` (closed row; at plans ae1962b0f5) ("Shared null with X130 Part D"), pending Eric's
answers to plan-C Q1 and plan-D Q8. X132 Parts A and C reuse Part D's basis and family for the
same mechanisms and state their sandwich reference inside it.

### 1.6 Out of scope, and where it goes

- **A4**: the A-series (Q7).
- **A reassignment plasmode for a Part D family**: a later part D-R after A4, one family per
  pilot (mediation would have to keep the `A -> Z -> M` path the truth reads).
- **`continuous_longitudinal` refits and intensities**: after X105 (d) and X131 Part C.
- **Hazard calibration** for continuous survival: X131.
- **Inverse-weight calibration** of these mechanisms: X132 Part C (1.5).
- Any cut-off that turns a check into "adequate", and any recalibration.

## 2. Theory and design

None of these tools is an estimator. No influence curve changes. Each check states its null,
what a flag means and what it cannot show.

### 2.1 Where nuisance errors enter each family's estimate

- **Mediation (DHRvdL, corrected Theorem 2, correction p. 724).** `h` and `r` enter only
  multiplied by `b`'s error; `g` with `v` and with `q`; `q` also with `b` and `u`. Positivity of
  the true and estimated `g(a* | W)`, `r(Z | a', M, W)` and `h(a' | M, W)` is assumed. Robustness
  cases are the corrected Lemma 2 (p. 724), which withdraws the original claim of consistency
  whenever `v`, `b` and `u` are consistent. The X5 robustness table (`mediation.py:42-46`) is
  checked against the corrected Lemma 2 in the code step and amended where it differs.
- **Incremental and stochastic mediation (HRvdLD Theorems 4.1-4.2, as amended)**
  **[derivation, sources-D]**. Theorem 4.1's C2 products plus `||ĝ - g|| ||q̂ - q||` (cleverly's
  `q`, the paper's `b`), and `||ĝ - g||^2 = o_P(n^-1/2)` as **a sufficient condition in place of
  C4** (m6 of review D2), which as printed is identically zero. It is not necessary: the paper
  evidently meant the weaker `P{int e^{delta a}(ĝ - g) dkappa}^2 = o_P(n^-1/2)`. The enumeration
  that checks the amended Lemma S2 is against cleverly's own `ipsi_eif`
  (`tests/discrete_law_mediation.py:904-919`), so it is strong evidence for both, not an
  independent derivation of either. Lemma S2 is not relied on as typeset. Under a modified treatment policy the
  paper's Condition 6 (`g` and `q` both wrong) is not a robustness case (derived, not enumerated).
  These amendments must pass the plan review before any reading quotes them.
- **Continuous survival (REvdL; RvdL condition (iii)).** The remainder (supplement Part IV, p. 14;
  Part V, p. 21) is zero if the propensity and censoring survival are correct on `(0, tau)` or if
  every cause-specific hazard is (p. 3045). By Lemma 1 (p. 3045) and bound (VI.16) (supplement
  p. 31), it is `o_P(n^-1/2)` when `G = S^c(t-) pi` and each `lambda_j` converge faster than
  `n^-1/4`: the propensity enters only multiplied by the hazards' errors. Uniformity over target
  times `t <= tau` follows from the same bound with integrals over `[0, t]`
  **[derivation, sources-D]**. The readings say so.
- **Continuous longitudinal.** The same condition for the visit TMLE; the treatment mechanism's
  place in the remainder is not read (Rytgaard, Gerds and van der Laan 2022), so the readings name
  the nuisances and claim no product form.
- **Blip.** Part C 2.1's LTMLE remainder per node panel (LSvdLC Lemma 1), through the pre-node
  retention weight `1 / pi_bar_{t-1}` (`blip.py:42-49`).
- **ATMLE (vdLQTvdL Theorem 1, p. 14).** The target is `Psi_{M_w}`; its distance from `Psi` is
  second order under the working model's approximation condition. With `M_w` held, the refit is
  the TMLE of the fixed `Psi_{M_w}`, so the refit checks read the nuisances' response for one
  parameter.
- **Dose response.** Each pair is a TMLE of a kernel-smoothed mean at a declared bandwidth; the
  readings name the outcome regression and the density.
- **Point.** Parts A and B's statement (the propensity's error times the outcome regression's).

**What follows for the tools** (Part C's four points): a check of one nuisance can show a problem
in that nuisance, never that the estimate is biased; per-nuisance readings follow the terms; the
refit checks read the whole sum's response; nothing shows a product is small.

### 2.2 The history test on Part D's binary mechanisms [derivation]

The statistic, the plug-in redraw null from the fitted mechanism (no refit), `M + 1 =
max(200, ceil(20 k / 0.05))`, the sequential stop at 20 strict exceedances, the tie-broken
p-value, the one-row-per-cluster rule and the 100-cluster floor are Part C 2.4's
(`validation/_density_checks.history_test`). What Part D adds is which stored array, which level
column, which rows and which window each mechanism reads, and that is what the study's level
gates now see (M1):

| family | mechanism | rows | window | family `k` |
| --- | --- | --- | --- | --- |
| mediation | `g(a \| W)` | all | `W` | 4 with `Z` (2 without) |
| | `h(a \| M, W)` | all | `(M, W)` | |
| | `q(1 \| a, W)` | all | `(A, W)` | |
| | `r(1 \| a, M, W)` | all | `(A, M, W)` | |
| continuous survival | `pi(1 \| L)` | all | `L` | 1 |
| continuous longitudinal | `P(A_k = 1 \| TX_k)` per decision visit | units deciding at `k` | `TX_k` | tested visits |
| ATMLE | `g(W)`; `pi(W)`; `Pi(W, 0)` (controls only) or `Pi(W, A)`; missingness | 1.2.5 | 1.2.5 | 4 or fewer |
| blip | each node's mechanisms | at risk | Part C's window | Part C's rule |
| point | propensity; missingness; intermediate | as fitted | the mechanism's declared covariates | mechanisms present |

- **Pre-bound probabilities (n5).** Every mechanism is read before `g_bounds`: mediation's `oof`
  `g`, `h`, `r` are bounded only inside the targeting (`_mediation_targeting.py:213-214`), CS's
  `p1` is "before any bound" (`engine.py:293-300`), ATMLE stores raw `g` and `pi`
  (`atmle.py:2727-2728`). T4 pins each with a mutation that reads the bounded value.
- **What the null means.** Exact only for a fixed true mechanism (a conditional randomization test
  given the window); on a fitted one a plug-in redraw p-value with no level claim; a cross-fitted
  parametric mechanism reads conservatively (probe: correct mediation `g` 0.63, CS propensity 0.26
  in mean `S / S*`, against 1.02 and 0.94 for the oracles); an adaptive mechanism's flag rate is
  measured and reported **with its measured nuisance error** (M2, 5.2).
- **Why it is needed.** On law S, `h` without `M1` read a slope of 0.991 and was flagged by the
  shipped slope in 0 of 40, by the history test in 40 of 40; the correct `h` 0 of 40; the fixed true
  `h` 3 of 40 unadjusted. On law CS, the registered wrong propensity was flagged in 30 of 30, the
  correct GLM in 0 of 30 (`cs_history.py` used `M + 1 = 200`, not 400; at p-values this far from
  the threshold the counts do not depend on `M`, n1).
- **Mediation reading**: "A flag on h or r says that mechanism misses structure in the mediators
  given the covariates. Its error enters the remainder only multiplied by the outcome regression's
  error (Díaz et al. 2021, Theorem 2 as corrected in 2024); drift and the swaps read the estimate's
  response."
- **`cannot_show`**: Part C's text with "node" replaced by "mechanism" ("can go unflagged", never
  "pass").

### 2.3 Calibration of the static mediation pseudo-regressions [derivation] (m1)

- `u_j` regresses `b_j(a', 1, M, W) - b_j(a', 0, M, W)` on `(A, W)`
  (`_mediation_nuisance.py:296-301`); `v` regresses block `k`'s pseudo-outcome on `(A, W)`.
- **`u`'s pairing** is out of sample: on a cross-fitted fit row `i` of fold `j` holds the
  out-of-fold prediction and a target built from fold `j`'s `b`, not fitted on row `i`.
- **`v`'s pairing** is out of sample except through block `k`'s two pooled tilt coefficients of
  `q` and `b`, which are fitted on every row. That is an `O(1/n)` per-row leakage, negligible to
  first order; stated as a derivation note in `validation-methods.md`.
- Part C 2.3's caveats carry: a flag can come from an overfit `b` (the target's model), and a
  correct parametric regression reads conservatively. Whether by Part C's factor is a pilot reading
  (m6), not a fast-tier assertion.
- The code step stores each static `u` and `v` target per row if the nuisance object does not.

### 2.4 Share refits on the new families: unit thinning

Part C 2.2's rule applies: one global set of kept units, every learner fit in every role and fold
trains on it intersected with its rows, clusters first, Part B's padding counted, and each refit
reuses the fit's folds, seeds and `random_state`. Part D adds design strata (M4):

- **The stratified rule.** Each unit carries a key `keys[u]` from the check's seed stream. In each
  design stratum `s` (2.7; a single stratum when the fit has no design), keep the
  `floor(share * n_s)` units with the smallest keys; the preflight of 1.2.7 omits, before any
  refit, a share at which a non-empty stratum would keep none (m7 of review D2; check of rev D3).
  Shares are nested (the share-1/4 set is inside the share-1/2 set), as Part C's rule is. Without
  design strata this keeps `floor(share * n)` units, a fixed-size version of Part C's Bernoulli rule; Part C's code path is
  unchanged for longitudinal fits.
- **Mediation.** Six roles; an unset `mediated_*` learner's fallback is resolved and wrapped once
  (`mediation.py:910-919`). The unit is the row.
- **Continuous survival.** The share applies at the fit sites (`units` on every hazard and
  propensity fit), and the selections' inner CV folds are drawn on the kept units, so the
  selection reruns on thinned data and drift includes its response, which the reading says. The
  default propensity selection is thinned too.
- **Blip.** Part C's sites plus the pre-node retention, stage-B regressions and an estimated
  projection weight's learner; one `K` across node panels (panel units keep their identifiers).
- **ATMLE.** The four roles (outcome, treatment, source, missingness); the working models frozen
  (1.2.5). The unit is the row; trial and external rows are strata of the rule, so neither sample
  can vanish.
- **Dose response.** The outcome learner and the conditional density.
- **Point (unchanged).** Part A's and Part B's paths.

**Share-1 exactness** (T2) on every variant of section 4.

**Costs** (one core, `d-probe/results.json`): mediation 0.32 s at `n = 2000` (3.3 s with an
adaptive `b`, 8.9 s with an adaptive `h`); continuous survival 3.6 to 3.9 s at `n = 1000` with one
Cox per hazard, 5.2 to 7.8 s with the default libraries; blip 0.5 s at `n = 1000`; a point L1 fit
1.0 s. Drift's 80 refits on a default-library continuous-survival fit take 7 to 10 minutes;
`methods-learners.md` says to run `plan_only=True` first.

### 2.5 The ladder on the new families

- **Mediation.** Rows without replacement with their fold labels; Part A's reference per block and
  effect. Measured by C-M2.
- **Continuous survival** (M3). The existing subset machinery keeps each unit's outer fold and
  checks the event and follow-up guards on every draw (`_continuous_survival_refute.py:14-17`).
  `flagged=None` at every rung, with the registered 0.080 to 0.095 quoted. Measured by C-S3.
- **ATMLE.** Rows with fold labels, working models frozen; reading, not measured.
- **Dose response.** A declared pair; guard-refused draws counted as failures; reading, not
  measured.
- **The per-stratum reference** (M2, m3 of review D2). For a draw that keeps `m_h` of the `n_h`
  units of each stratum `h` without replacement, the reference variance of
  `psi_subsample - psi_full` is `sum_h W_h^2 S_h^2 (1/m_h - 1/n_h)`, at the **realized** `m_h`, with
  `W_h` the stratum's weight in the estimate and `S_h^2 = sum_{i in h} (D_i - Dbar_h)^2 / (n_h - 1)`
  the within-stratum variance of the influence contributions, with the `n_h - 1` denominator (Part
  A's `n/(n - 1)` factor). For a linear statistic this is exact given the sample for the counts
  actually kept. **Design I** is exact whatever the rounding, because its stratum weights are
  fixed at `q_0` and `1 - q_0`. **Two-phase** is exact to first order, up to an `O(1/m)` rounding
  shift: the subsample weights its strata by `m_h / m`, not `n_h / n`, which adds
  `sum_h (m_h / m - n_h / n) Dbar_h`, negligible against the `O(m^-1/2)` spread.
- **Two-phase** (M5; M2 of review D2). Phase-one units (cohort members, including `C = 0`) with
  their phase-two data are independent draws of one law under the estimator's Bernoulli
  phase-two model (`two_phase.py:24-25`; Hejazi et al. 2021, sec. 2.3). The ladder subsamples
  them **within the phase-two sampling strata** (the same stratified rule as drift, kept), with
  their fold labels, and reads against the per-stratum reference with `W_h = n_h / n` and `D` the
  fit's influence curve. A fitted `pi(V)` is refitted on the subsample, a declared one kept
  **[derivation, sources-D]**. Without phase-two strata the reference reduces to
  `sigma^2 (1/m - 1/n)`. Reading, not measured.
- **Case-control design I** (M5). Subsample uniformly within each outcome stratum at the rung's
  fraction, recompute `J` from the kept counts, and read against the per-stratum reference with
  the strata the outcome strata: `q_0^2 V_1 (1/m_1 - 1/n_1) + (1 - q_0)^2 V_0 (1/m_0 - 1/n_0)`, with
  `V_1`, `V_0` the `n_s - 1`-denominator variances of the unweighted influence contributions among
  cases and controls **[derivation, sources-D]** (sec. 4.2 item 2). When `q_0` is estimated from an independent sample, its variance term
  `sigma^2 a_0 a_0'` (van der Laan 2008, Appendix pp. 39-40) is left out of the reference: both
  estimates share the same `q_0` estimate, so it cancels to first order in their difference
  (sec. 4.2 item 4). Reading, not measured. An exactness witness (T-series, 4.x) asserts the
  reference on a fixed-`q_0` fit.
- **Case-control design II** (m2 of review D2). Whole matched sets, kept or dropped (sec. 4.2
  item 3), are Part A's clustered ladder with sets as units, read against `sigma^2 (1/m - 1/n)`
  with `sigma^2` the fit's cluster variance over sets and `m`, `n` counted in sets; `J` and
  `q_0(1 | m)` are unchanged. Reading, not measured. Drift's share refits use whole matched sets.
- **Blip.** Whole panel units; reading, not measured.

### 2.6 Overfit gap and swaps

- **Gap.** One refit with the other evaluation; the estimator's refusals of the switched
  configuration are reported before any refit (R-D6).
- **Swaps.** `alternatives=` takes the family's roles: mediation `outcome`, `treatment`,
  `intermediate`, `mediated_treatment`, `mediated_intermediate`, `pseudo`; continuous survival
  `hazard` (a one-member library), `censoring`, `treatment`; ATMLE `outcome`, `treatment`,
  `source`, `missingness`; two-phase adds `sampling` and `phase_one`; blip Part C's roles plus
  `weight`; dose response `outcome`, `density`. Defaults: a main-terms GLM per binary or continuous
  role, a main-terms Cox per hazard role, Part B's default for a density. Three seeds per set plus
  the baseline.

### 2.7 Sampling designs: what thinning keeps [derivation]

The share refits thin only the nuisances' training data; the estimate and its variance are
computed on every row with the fit's design (M4's closing note).

No source studies subsampling of these designs (`sources-D.md` sec. 4). Every rule here is
derived from the sampling models of Hejazi et al. (2021), Rose and van der Laan (2008, 2011) and
van der Laan (2008), and is labelled derived in the docs.

- **The one-line derivation** **[derivation]**. Uniform thinning within each design stratum keeps
  each stratum's conditional law of the training units, and the units keep their weights, so the
  weighted training law keeps the weights' target.
- **Two-phase** **[derivation, sources-D]**. The unit is the cohort member, including `C = 0`; the
  strata are the phase-two sampling strata; thinning keeps each unit's inclusion probability, and
  the estimator's variance models Bernoulli phase-two sampling (m4). A second phase of fixed size
  drawn without replacement is outside the read's model; the reading says so when `pi(V)` is
  declared as a fixed-size design.
- **Case-control design I** **[derivation, sources-D]**. The outcome stratum is the design
  stratum: thinning within it keeps `J` up to rounding, and the weights are recomputed from the
  kept counts. Thinning rows regardless of outcome would be valid only conditionally on the
  realized counts and is not used.
- **Case-control design II** **[derivation, sources-D]**. Whole matched sets; thinning within sets
  would change `J` and could leave a set with no control.
- **Replicate weights** **[derivation]**. The PSU within its survey stratum (or half-sample pair).
  With no stratum information the reading says the thinning of PSUs is unstratified. The read does
  not cover replicate designs.
- **Drift's share refits** draw their keys over the same design units (sec. 4.2 item 5), and over
  whole clusters on a clustered fit.

## 3. Code

### 3.1 Files

| file | change |
| --- | --- |
| `validation/_learner_refusals.py` | drop Part D's families from `_LATER_PARTS` (D2: `dose_response`); lift the F-D1 refusal; R-D2, R-D5, R-D9; the design rules |
| `validation/_learner_assessment.py` | family dispatch; history on point fits (CTMLE numbers-only); R-D3, R-D6, R-D7, R-D12 as check statuses |
| new `validation/_learner_families.py` | per-family adapters: roles, default estimand, history designs, refit calls |
| `learners/_training_share.py` | the stratified nested rule (2.4) |
| `estimators/mediation.py`, `_mediation_nuisance.py`, `_mediation_assessment.py` | stored estimator; `refit`; `units` at every fit; per-row `u`, `v` targets; the tested pseudo slopes |
| `survival/engine.py` | `units` at every fit and the selections' CV folds on kept units; refusal-only preflight (R-D6) |
| `survival/longitudinal.py`, `_longitudinal_nuisance.py` | store the out-of-fold decision-visit `p1`, visit index and `TX` (3.6) |
| `longitudinal/blip.py`, `longitudinal/_prefix.py` | `units` at the pre-node and weight fits |
| `effect_curves.py`, `_curve_assessment.py` | the routes to `curve.fit` and `curve.fit.nuisance_fit`; R-D5 |
| `estimators/atmle.py`, `atmle_result.py` | raw out-of-fold `Pi(W, a)`, `theta`, `Qt`, `g_delta`; the frozen working-model refit option (3.5); calibration reports |
| `estimators/two_phase.py` | the design strata and the phase-two roles exposed to the share |
| `estimators/dose_response.py` (D2) | storage; `refit` |
| `validation/refute.py` | the tuple `subset_fraction` on mediation (a new subset adapter), continuous survival, ATMLE, dose response, two-phase, design I and blip; R-D9 |
| `assessment.py`, `_summary/vocabulary.py` | the `learners` rows; labels |
| `tests/docs_map.py`, `tests/tiers.py`, `tests/ci-budget.json` | the design test and study modules |

### 3.2 The mediation refit adapter

`MediationTMLE.refit(data, *, random_state=None, frozen_folds=None)`; `MediationResult` stores the
estimator copy. X82 part L reuses it.

### 3.3 Replicate designs

Share refits set `replicate_variance="linearized"` (m3); T2 asserts estimate and plug-in SE
exactness at share 1.

### 3.4 Dose-response storage (D2)

`DoseNuisanceRecord` gains `density_log` and `pit` (out of fold, `(n,)` each); `DoseResponseResult`
gains `data` and `estimator` (`compare=False`, out of `repr`); `save()` carries them.

### 3.5 ATMLE's frozen working-model refit

`_fit_kept(..., working_models=<per-fold WorkingModel tuple>)`, private, used only by the learner
tools: it skips `select_working_model` and runs the least-squares refit, the targeting and the
inference with the given models. A fold whose kept-row design loses a selected column (padding)
fails the refit with a reason, which the readings count.

### 3.6 Continuous-longitudinal storage

The record keeps, per decision-visit row, the out-of-fold `p1` from the largest regime cap's fits
(`p1s` at `longitudinal.py:1066`), its visit index and its `TX` row reference. T1 checks that the
stored `p1` equals the value the targeting used.

## 4. Tests (fast tier; every term that can vanish at the truth has a nonzero witness or a mutation control)

**T1. Refusals and routing, on real fits.** `learners()`, the capability row and the tuple ladder
on every supported variant below; R-D2 to R-D12 exact texts; `planned_refits` raises the same
records. Mutation: removing a family from the dispatch makes its case raise.

- mediation: interventional, natural, incremental, three arms, bounded continuous outcome,
  in-sample (R-D12), weighted (R-D10);
- continuous survival: one cause, two causes, restricted horizons, default libraries (R-D11), a
  user treatment learner (R-D6), `n_bootstrap > 0`;
- continuous longitudinal: calibration and the per-visit history run; R-D2 from every refit
  surface;
- blip: end of study, survival, `weights_kind="estimated"` (history runs, weight role wrapped),
  censoring before a node, a clustered panel;
- effect modification: `TMLE`, per-arm `CTMLE` (numbers-only propensity), `DRTMLE` and CDE
  projection curves, an EP curve (routes to `nuisance_fit`), a curve with no fit (R-D5);
- ATMLE: pooled and trial populations, `form="cv"` and `"pooled"`, external controls only and
  external both arms, missing outcomes; an artifact without working models (R-D7);
- point: `TMLE`, `CTMLE` (numbers-only), `DRTMLE`, with missingness and an intermediate;
- designs: BRR, Fay, JK1, JKn, bootstrap replicates (point and longitudinal; ladder R-D9),
  two-phase with declared and fitted `pi` (ladder runs), design I (ladder runs), design II
  (clustered ladder runs over matched sets).

**T2. Share-1 exactness** (`1e-12`) on every refitting variant of T1, including ATMLE's frozen
refit and the linearized replicate refit (estimate and plug-in SE). Mutations: an unwrapped
`mediated_treatment_learner` fallback; selection CV folds drawn on all units.

**T3. Unit thinning.** Every learner fit trains on `K` intersected with its rows, at the sites of
2.4 and the two-phase roles. Per design: whole PSUs within strata, phase-one units within
phase-two strata, rows within outcome strata (design I), whole matched sets. Nestedness across
shares. **2-PSU BRR witness (M4; check of rev D3):** under floor rounding, share 1/4 keeps
`floor(0.5) = 0` PSUs per stratum, so the preflight omits it before any refit (no refit is run)
and the reading names share 1/4 and the strata; share 1/2 runs and keeps exactly one PSU of each
stratum. **Mutations:** global Bernoulli keys at share 1/2 empty some stratum and fail; half-up
rounding (share 1/4 runs at an effective share of 1/2) fails; running the share-1/4 refits and
counting them as failures fails. Two-phase thinning keeps `C = 0` cohort members (a
mutation dropping them changes the kept `V` law and fails); design I recomputes `J` from the kept
counts; design II never splits a matched set.

**T4. History test wiring.**

- (a) Each mechanism of 2.2 reads its declared window, level column and rows; mutations: the
  learner's own design, the other level column (`[:, 0]`), the bounded probability, `h` read on
  `(Z, M, W)`.
- (b) A small deterministic wiring test (m6): an oracle learner whose `predict_proba` returns the
  true mechanism makes `learners()` hand `history_test` exactly the true probabilities (checked
  array for array on one law-S and one law-CS data set), so the exact null holds through the
  extraction. The level itself is G1, G5 and G8 (study).
- (c) Witness: law S's `h2` flagged in at least 0.9 of 60 seeds through `learners()`; the
  own-input and intercept-only bases at most the 99% upper bound for 5%.
- (d) The same on law CS (propensity without `X3`) and on law L1 (P-gdrop-L1).
- (e) A categorical mediation treatment sums its levels; a two-model family uses `M + 1 = 800`.
- (f) CTMLE's selected propensity has `flagged=None` with its line; a mutation that flags it fails.
- (g) Continuous longitudinal: one row per unit per visit; a mutation pooling visits fails.

**T5. Pseudo-regression slopes.** The slope reads the stored target (a mutation reading the
untargeted prediction differs by more than `1e-3`); `u` regresses on `(A, W)`; the incremental
pseudo-regressions carry the untested omission. The conservative direction is a pilot reading
(m6), not a fast-tier factor.

**T6. Effect-modification routing.** Each routed report equals the producing (or nuisance) fit's
report cell for cell, with the first line of 1.2.4.

**T7. ATMLE frozen refit.** With the stored working models, the refit reproduces the fit exactly;
a mutation that reruns the selection at share 1/2 changes the selected columns on a witness seed.

**T8. Readings.** Every new reading carries its `cannot_show`, its family's remainder sentence and
no pass vocabulary; the CS ladder reading quotes 0.080 to 0.095.

**T9. Ladder.** Runs on mediation, continuous survival, ATMLE, dose response, two-phase, design
I, design II and blip; a dose-response guard refusal counts as a failed refit.

- **Scaling witness, unstratified readings** (mediation, continuous survival, ATMLE, dose
  response, design II, blip): an SE scaled by 0.8 moves `rho` by exactly 1.25.
- **Scaling witness, per-stratum readings** (two-phase, design I; m3 of review D2): the reference
  is built from the stratum-centred influence contributions, not the reported SE (which on design
  I with an estimated `q_0` also carries the `a_0` term), so the witness scales those
  contributions by 0.8 and asserts `rho` moves by exactly 1.25.
- **Two-phase reference witness** (M2 of review D2): a two-stratum design with unequal
  influence-curve means (stratum means `+1` and `-1`, within-stratum variance 1) and unequal
  stratum sizes; the reference equals `sum_h W_h^2 S_h^2 (1/m_h - 1/n_h)` at the realized `m_h`
  to `1e-12`, with `n_h - 1` denominators. **Mutation:** the pooled `sigma^2 (1/m - 1/n)` reads
  `rho` near 0.71 on this design and fails.
- **Design I reference witness** (m3 of review D2): on a fixed-`q_0` fit with unequal case and
  control counts, the reference equals `q_0^2 V_1 (1/m_1 - 1/n_1) + (1 - q_0)^2 V_0 (1/m_0 - 1/n_0)`
  to `1e-12`, with `n_s - 1` denominators. **Mutations:** the pooled reference fails; adding the
  independent-sample `q_0` variance term fails; `n_s` denominators fail.
- **Rounding witness** (m7 of review D2; check of rev D3): at a share where `share * n_s` is not
  an integer, `m_h = floor(share * n_h)` and the reference uses the realized `m_h`; mutations using
  `share * n_h`, half-up rounding, or a floor of 1 fail. A share at which a non-empty stratum would
  keep no unit is omitted by the preflight and named.

**T10. Storage.** Dose-response and continuous-longitudinal records round-trip `save()` and
`load()`; the stored PIT's coverage test equals the recomputed one.

**T11. Docs runtime.** The mediation user-guide example (`n = 500`, GLMs) runs with
`checks=("calibration", "history")`; notebook refit cells follow the `slow` rule.

## 5. Study: `learner-assessment-families`

On the standard harness from the start: a `StudyRecord` with `runner_module` and
`properties_module`, `tests/canonical/learner_assessment_families/regenerate.py` through
`ShardedRun` (shards, jsonl checkpoints keyed by stream, pipeline and index, `combine` refusing
missing or duplicate keys), a primary phase, a rules module and a design test. Never a custom
driver.

- It validates the tools, not the learners. `reporting`, with gated rules read by the properties
  module; failures not accountable (`FAILURE_BOUND = 0`) on the property phase.
- The A3, B and C lessons: a pilot with stop rules declared before any result is read; every
  gate's pass probability at the nominal rate of a correct tool and each level gate's power
  stated; a family of at least 0.95; level gates never demoted on a pilot reading (raise counts
  instead); every printed reading a declared properties column; scope rows capped at the laws,
  `n` and covariate counts studied; every control able to show its failure; **level gates fed
  through `learners()`** (M1); **adaptive witnesses labelled by their measured nuisance error**
  (M2).

### 5.1 Laws

- **Law S** (`tests/studies/_mediation_static_law.py`, `mediation-static`): `W1, W2 ~ U(-1, 1)`,
  `W3 ~ Bernoulli(0.5)`, binary `A`, `Z`, `M1`, normal `M2`, binary `Y`; every nuisance in closed
  form (`Oracle`), every truth by quadrature. `n = 2000`, ten folds, bound `5 / (sqrt(n) log n)`.
- **Law CS** (`tests/studies/continuous_survival_law.py`, `continuous-survival`): `X1, X2` from a
  three-level factor, `X3 ~ N(0, 1)`, `X4 = 1{X3 < 1}`, `logit P(Z = 1) = X1 - X2 + X3`, cause
  hazards `exp(-1.5 + X1 - X2 + 0.5 X3 - Z + Z X4)` and `exp(-2 - X1 + X2 - 0.5 X3 - 0.5 Z)`,
  censoring rate 0.15; risks by quadrature; target times `(0.46, 1.12, 2.32)`. `n = 1000`, five
  folds.
- **Law L1** (`tests/studies/_learner_assessment_laws.py`, `learner-assessment-point`): six
  covariates, `g(W) = expit(-0.3 + 1.1 (1.2 W1 - W2 + 0.8 B1 + 1.2 W3 B2 - 0.6 W3))`, ATE 1.25
  exactly. `n = 1000`, Part A's folds.

**Scope caps.** Rates are quoted at law S (`n = 2000`, three covariates, two mediators), law CS
(`n = 1000`, four baseline covariates) and law L1 (`n = 1000`, six covariates), and nowhere else.

### 5.2 Pipelines and how their status is set

Declared before the pilot reads results. **Status (M2):** the estimate's direct simulation
(`R = 1000`) **and**, for every mechanism or outcome learner whose validity a label asserts, its
measured nuisance error against the closed-form truth: `||f̂ - f||_{2,P}` (out of fold, averaged
over the `R` draws) and the calibration slope of `f̂` against the true `f`, printed beside the
correctly specified pipeline's figures.

**Declared now (M2):** an adaptive pipeline is called "valid adaptive" only if its mean
`||f̂ - f||_{2,P}` is at most **twice** the correctly specified pipeline's at the same `n`. Otherwise
it is reported as "an adaptive mechanism (or regression) with measured error `e`", its flag rate is
printed with `e`, it is **never** called a false-flag rate, and the separation gate that uses it as
the comparison is read against the correctly specified pipeline instead (whose count is about 0 by
the conservative direction, so the gate stays able to fail only through the detection side).

| pipeline | law | learners | status |
| --- | --- | --- | --- |
| P-ok-M | S | the registered `mediation-static` truth cell | valid (registered at `n = 2000`); entry |
| P-hdrop | S | as P-ok-M with `h = h2` (wrong GLM dropping `M1`) | reduced `h`; estimate consistent through `b` |
| P-hSL | S | as P-ok-M with `h` an SL (degree-2 logistic, shallow regularized booster) on `(M, W)` | adaptive mechanism; label by M2's rule |
| P-bSL | S | as P-ok-M with `b` an SL (degree-2 logistic, 40 extra trees, 3 inner folds), cross-fitted | adaptive outcome regression; label by M2's rule; entry |
| P-ins-M | S | as P-ok-M with `b` an in-sample 50-tree random forest | SE short expected (probe: SE 0.025 against 0.029) |
| P-bslow | S | as P-ok-M with `b` a `k`-NN classifier, `k = round(n^0.3)` | drift readings |
| oracle-M | S | the true `g`, `h`, `q`, `r` as learners (`Oracle` wrapped), fitted through `MediationTMLE` | exact level through `learners()` (M1) |
| P-ok-CS | CS | `CoxHazard("interaction")` per cause, `CoxHazard("main")` for censoring, main-terms logistic propensity | valid; entry |
| P-gdrop-CS | CS | as P-ok-CS, propensity on `X1, X2` (registered wrong propensity) | reduced propensity |
| P-gSL-CS | CS | as P-ok-CS, propensity P-hSL's SL on `X1..X4` | adaptive mechanism; label by M2's rule |
| P-se-CS (candidates) | CS | the SE-short side of C-S3, chosen in the pilot from: (i) in-sample fit with the shipped libraries plus `StratifiedNelsonAalen(by=(0, 1))`; (ii) cross-fitted, propensity a 1-NN classifier; (iii) cross-fitted, hazards `CoxHazard("interaction")` with the propensity a 3-NN classifier | the candidate with the smallest pilot SE ratio below 0.90 at `R = 200`; none below 0.90 makes C-S3's separation gate printed (5.3) |
| oracle-CS | CS | the true propensity as the treatment learner | exact level through `learners()` |
| P-ok-L1 | L1 | Part A's P-ok (SL outcome, pairwise-interaction logistic propensity) | valid (registered); propensity error printed |
| P-gdrop-L1 | L1 | as P-ok-L1, propensity without `W1` | reduced propensity |
| P-gSL-L1 | L1 | as P-ok-L1, propensity P-hSL's SL on `W` | adaptive mechanism; label by M2's rule |
| oracle-L1 | L1 | the true propensity as the treatment learner | exact level through `learners()` |

P-hSL, P-gSL-CS and P-gSL-L1 follow `guide/studies.md`'s booster rule. The oracle learners return
the closed-form mechanism at the rows they predict, so the stored out-of-fold arrays equal the
truth and the null is exact through Part D's extraction.

### 5.3 Cells, rules and their probabilities (200 data sets per pipeline unless stated)

**C-M1. History test on mediation (law S).** P-ok-M, P-hSL, P-hdrop and oracle-M through
`learners(checks=("history", "calibration"))`; 1,000 oracle-M data sets. Family of four,
`M + 1 = 1600`.

- **G1 level (wiring gate).** oracle-M's unadjusted 5% count at `h` lies in `[31, 71]` of 1,000
  (M1 of review D2): pass probability 0.9972 at 0.05; power 0.201 at 0.065 and 0.222 at 0.035. It is a gate on
  Part D's wiring, with power about 1 against gross wiring errors (wrong column, bounded values,
  wrong window), not an instrument for a 1.5-point level shift. The family count is printed
  against the exact family rate.
- **G2 detection.** P-hdrop's count at `h` (Bonferroni) at least 172 of 200 and its CP lower bound
  above the comparison's upper bound (P-hSL if labelled valid adaptive, else P-ok-M, by M2's
  rule). Predictive pass probability from the pilot with the floor.
- **G3a reproducibility guard.** P-hSL's family count at most `c1` (0.999 predictive from the
  pilot's 40; M1 of review D2), printed if `c1 > 100`. A guard, not a bound.
- **G3** (printed). P-ok-M's count.
- **K1, K2, gated to fail G2.** The own-input basis (`(M2, W)`) and the intercept-only basis on
  P-hdrop (review probe: 0 of 20 each at Bonferroni).
- **Printed:** the slope's flag rate at `h` on P-hdrop; per-model `S / S*`; P-hSL's and P-ok-M's
  `||ĥ - h||` and calibration against the true `h`; the static pseudo-regression slopes' rates and
  their SE against their spread on P-ok-M (m6).

**C-M2. Ladder on mediation (law S), 0.7 rung, 120 refits.** P-ins-M against P-ok-M on `ide`.

- **G4 separation.** Part B's rule; gated if the pilot's predictive pass probability at 200 each is
  at least 0.99, else printed.
- **G4' (exact).** SE scaled by 0.8 moves `rho` by 1.25.
- **Printed:** P-bSL's ladder on 200 data sets (Q4: an adaptive cross-fitted outcome regression,
  the pipeline users most often fit), with its direct simulation and `||b̂ - b||`; rates in both
  directions; `log rho`; each pipeline's direct-simulation SE ratio. The docs never call P-bSL's
  rate a false-reading rate unless its entry and M2's rule hold.

**C-M3. Drift on mediation.** P-ok-M and P-bslow, up to 80 refits, 50 data sets each; printed.

**C-S1. History test on the continuous-survival propensity (law CS).** P-ok-CS, P-gSL-CS,
P-gdrop-CS and oracle-CS through `learners()`; 1,000 oracle-CS data sets (oracle fits cost a full
fit, 3.9 s each). Family of one, `M + 1 = 400`.

- **G5 level (wiring gate)**: `[31, 71]` of 1,000, as G1.
- **G6 detection**: P-gdrop-CS as G2, comparison by M2's rule.
- **G7a guard**: P-gSL-CS at most `c2` (0.999 predictive).
- **G7** (printed): P-ok-CS.
- **K3, K4, gated to fail G6**: the own-input basis (`X1, X2`); the intercept-only basis.
- **Printed:** the slope's rate on P-gdrop-CS; `S / S*`; propensity errors; X131's readings on
  P-ok-CS if X131 Part A has merged (never gated here).

**C-S2. Drift on continuous survival.** P-ok-CS, 50 data sets, up to 80 refits; printed, with the
hazard selections' changes across shares.

**C-S3. Ladder on continuous survival (law CS), 0.7 rung, 120 refits** (Q4, decided; M3).
P-ok-CS and the pilot-chosen P-se-CS, 200 each, on the risk difference of cause 1 at `t = 1.12`.

- **Printed, always:** P-ok-CS's rejection rates at each direction (the valid pipeline's ladder
  rate the docs quote beside the registered 0.080 to 0.095), `log rho`, the direct-simulation SE
  ratio.
- **G9 separation:** P-se-CS against P-ok-CS by Part B's rule, gated only if all three hold:
  a candidate qualified in the pilot; **its `R = 1000` direct-simulation entry confirms the
  SE-short pick**, i.e. the upper 99% bound of its SE ratio is below 1 (m5 of review D2: the
  smallest of three `R = 200` ratios is biased down, and at `R = 200` an SD-ratio estimate has an
  SD of about 5%); and the predictive pass probability is at least 0.99. Otherwise G9 is printed.
  The entry is read from the direct-simulation rows before any C-S3 row is read, and the decision
  is recorded in the run's manifest.
- **G9' (exact)**: SE scaled by 0.8 moves `rho` by 1.25.

**C-P1. History test on the point propensity (law L1)** (Q8). P-ok-L1, P-gSL-L1, P-gdrop-L1 and
oracle-L1 through `learners(checks=("history", "calibration"))`; 1,000 oracle-L1 data sets.
Family of one (no missingness or intermediate), `M + 1 = 400`.

- **G8 level (wiring gate)**: `[31, 71]` of 1,000.
- **G10 detection**: P-gdrop-L1 as G2, comparison by M2's rule.
- **G11a guard**: P-gSL-L1 at most `c3` (0.999 predictive).
- **K5, K6, gated to fail G10**: the own-input window (`W` without `W1`); the intercept-only basis.
  Probe `d-probe/l1_history.py` (40 data sets): K5 flagged P-gdrop-L1 in 0 of 40.
- **K5's pilot-failure response (declared now; m4 of review D2).** Marginalizing `W1` out of L1's
  `g` leaves a non-logistic shape in the remaining covariates, which the own-input window's
  additive-spline basis might detect at `n = 1000` for a reason unrelated to the tool. If the
  pilot flags K5 above 5 of 40 (its stop), K5 is replaced by **K5'**: the own-input window with
  the basis set to the reduced propensity's own design (the pairwise interactions of `W` without
  `W1`), which a cross-fitted logistic fit on that design nearly saturates (as K3's dummies are
  saturated). The replacement and the pilot's K5 count are recorded as a finding, and K5 is
  printed. If K5' also flags above 5 of 40, the pilot stops under the red-cell procedure.
- **Printed:** the slope's rate on P-gdrop-L1 (the blind spot on point fits); propensity errors;
  P-ok-L1's count (the conservative corner).

**Primary (n3).** P-ok-M's `ide` read against the quadrature truth. Its rows **are** P-ok-M's
`R = 1000` direct simulation: the primary phase writes them, and the entry reads the same rows,
so no draw is duplicated.

**Seeds.** Labelled streams per family (pilot, primary, cells, direct simulations, smoke), none
reusing a probe seed (9,100,000 + i to 9,700,000 + i, the review's 9,400,000 + i) or a seed of
the source studies.

**Family pass probability** (correct tools, nominal rates; the design test recomputes it from the
pilot):

| item | pass probability | power | basis |
| --- | --- | --- | --- |
| G1, G5, G8 | 0.9972 each (`[31, 71]` of 1,000) | 0.201 at 0.065, 0.222 at 0.035 (wiring gates) | exact null through `learners()` |
| G3a, G7a, G11a | 0.999 each | not level gates | guards |
| G2, G6, G10 | 0.999 each, used as a conservative figure (M1 of review D2). Backed by probes: uniform-prior predictive of at least 172 of 200 is 0.997 for G2 (P-hdrop 40 of 40, `med_history.py`), 0.989 for G6 (P-gdrop-CS 30 of 30, `cs_history.py`) and **0.997 for G10 (P-gdrop-L1 40 of 40, `l1_history.py`, new in rev D3)**; with the pilot's 40 more each all detecting, at least 0.9999 each. Separation side: the comparisons read 0 of 40 (P-ok-M), 0 of 30 (P-ok-CS) and 0 of 40 (P-ok-L1) | | probes, then pilot |
| G4, G9 | at least 0.99 each, else printed | | pilot |
| G4', G9', K1 to K6 | 1, about 1 | | |
| **product** | **about 0.966** with every gate in (0.9972³ × 0.999³ × 0.999³ × 0.99²); 0.976 with G9 printed, 0.986 with G4 and G9 printed. From the probe-only predictives for G2, G6 and G10 it is 0.952, still at least 0.95 | | |

**Rule (declared now).** No level gate is demoted on a pilot reading; a pilot reading outside its
range is a finding, and the gate runs as declared. Only G4 and G9 can be demoted, by their own
rules. If the product computed from the pilot falls below 0.95, the pilot is a stop under the
red-cell procedure; the response is larger counts for the separation and guard gates (raising the
floor's margin), never a moved cap or threshold.

### 5.4 Pilot (before the declaration; about 20.5 CPU-h)

| item | data sets | stop rule (declared before any result is read) |
| --- | --- | --- |
| C-M1 | P-ok-M, P-hSL, P-hdrop 40 each; oracle-M 400 | P-hdrop below 32 of 40, or oracle-M's `h` count outside `[7, 36]` of 400: stop. K1 or K2 flagged above the 99% upper bound for 5% (5 of 40): stop (n2). P-hSL sets `c1` |
| C-M2 | P-ok-M, P-ins-M 40 each at the 0.7 rung; P-bSL 40 | G4's gating rule |
| C-S1 | P-ok-CS, P-gSL-CS, P-gdrop-CS 40 each; oracle-CS 400 | as C-M1 (K3, K4 included); P-gSL-CS sets `c2` |
| C-S3 screen | each P-se-CS candidate, direct simulation `R = 200`; P-ok-CS and the chosen candidate 40 each at the rung | the candidate rule of 5.2; G9's gating rule |
| C-P1 | P-ok-L1, P-gSL-L1, P-gdrop-L1 40 each; oracle-L1 400 | as C-M1 (K5, K6 included), with K5's declared response (5.3); P-gSL-L1 sets `c3` |
| direct simulations `R = 200` of every entry pipeline, with nuisance errors | | an entry failure is a finding; M2's labels set here and recomputed at `R = 1000` |
| pseudo-regression slope SE against spread (m6) | 40 | printed; sets the docs' wording |
| timing of every pipeline | | sets 5.5's rates |

### 5.5 Budget and placement

Rates measured on one core (`d-probe/results.json`): P-ok-M 0.32 s, P-hSL 8.9 s, P-bSL 3.3 s,
P-ins-M 0.18 s at `n = 2000`; continuous survival 3.9 s at `n = 1000` (P-ok-CS's interaction Cox
assumed the same until the pilot times it); P-gSL-CS and the P-se-CS candidates assumed 5 s;
P-ok-L1 1.0 s; P-gSL-L1 assumed 2 s; P-bslow assumed 0.5 s.

| part | CPU-h |
| --- | --- |
| direct simulations `R = 1000` with nuisance errors: law S (P-ok-M shared with the primary, P-hdrop, P-ins-M, P-bslow 0.4; P-hSL 2.5; P-bSL 0.9), law CS (P-ok-CS, P-gdrop-CS, P-gSL-CS, P-se-CS 5.4), law L1 (three pipelines, 1.1) | about 10.3 |
| C-M1 fits and redraws (oracle-M fits 1,000 x 0.3 s) | about 0.8 |
| C-M2 ladder: 200 x 121 x (0.32 + 0.18) s | about 3.4 |
| C-M2 printed P-bSL ladder: 200 x 121 x 3.3 s | about 22.2 |
| C-M3 drift | about 0.9 |
| C-S1 fits, oracle-CS fits included (1,000 x 3.9 s) | about 1.8 |
| C-S2 drift | about 4.3 |
| C-S3 ladder: 200 x 121 x (3.9 + 5) s | about 59.8 |
| C-P1 fits, oracle-L1 included | about 0.6 |
| smoke | 1 |
| **total** | **about 105, plus or minus half** (if P-se-CS candidate (i) wins, C-S3 alone is about 79 CPU-h, inside the band) |

**Pilot, about 20.5 CPU-h** (m1 of review D2): the C-S3 rung, 40 x 121 x (3.9 + 5) s, 12.0; the
C-M2 rung with P-bSL, 40 x 121 x (0.32 + 0.18 + 3.3) s, 5.1; direct simulations at `R = 200`,
2.5; C-M1, C-S1 and C-P1, 0.9.

Placement: cloud, five shards of about 21 CPU-h (C-S3 split across two), about 7 h to a pushed
result; local: the queue's wait plus about 105 CPU-h. The brief states both from the smoke.

### 5.6 Runner and design test

As Part C 5.6, on the harness. The design test asserts every declared count, the budget, the
seeds, the truths (law S's quadrature, law CS's `risk()`, law L1's ATE), each rule with a failing
witness, the family product with the floor, M2's labelling rule on synthetic rows, the P-se-CS
selection rule, and that each "Printed:" item has a properties column the declared run writes.

## 6. Docs claims that wait for the study

Nothing below is written before the run's artifacts land. Each figure comes from registered
properties, labelled with its law, `n` and covariate count, and capped at what was studied.

### 6.1 `methods-learners.md`, "Run the learner checks"

- **Point fits.** The history test of the propensity: P-gdrop-L1's detection beside the slope's
  rate; P-gSL-L1's rate with its nuisance error; CTMLE's selected propensity is read with numbers
  only.
- **Mediation.** P-hdrop's detection beside the slope's; P-hSL's rate with its error (called a
  false-flag rate only under M2's rule); conservative parametric mechanisms; `h` and `r` matter
  only with an outcome-regression error. The ladder: P-ins-M against P-ok-M, and P-bSL's rate as
  the reading of an adaptive outcome regression.
- **Continuous survival.** The propensity's history test; hazard calibration is X131's; drift
  reruns the selections; the ladder gives no verdict, with the registered 0.080 to 0.095 and
  C-S3's rates; `plan_only=True` first.
- **Blip, effect modification (including EP's route), ATMLE (frozen working models), dose
  response, continuous longitudinal and sampling designs.** The tools run, wiring checked by exact
  unit tests, no rate claimed.
- **Not measured:** everything outside laws S, CS and L1 at their `n` and covariate counts;
  natural and incremental mediation; multiple causes; restricted horizons.

### 6.2 `validation-methods.md`

"Learner checks on the remaining families": the remainders of 2.1 with locators (REvdL pages,
the DHRvdL correction, HRvdLD as amended only after the plan review checks the derivation); the
history windows; stratified unit thinning per family and design, labelled derived (no published
subsampling theory for these designs); the ATMLE frozen refit; the ladder per design; the refusal
table.

### 6.3 Other pages

- `refutation.md`: the ladder on the new families and designs; R-D9.
- `nuisance-learners.md`: the families and the point history test in the tool list.
- `mediation.md`, `continuous-time-survival.md`, `continuous-time-longitudinal.md`,
  `blip-projections.md`, `conditional-effects.md`, `adaptive-tmle.md`, `dose-response.md`,
  `point-treatment-tmle.md`: a pointer each.
- `scope-and-refusals.md`: R-D2 to R-D12.
- **`docs/references.md`**: it says the Biometrika correction to Díaz et al. (2021) "was not read".
  It has now been read (`sources-D.md` sec. 2) and agrees with cleverly's corrected remainder;
  replace the sentence and cite the correction (DOI 10.1093/biomet/asae009).
- **`docs/technical-reference/mediation.md`**, the incremental "Robustness and rate conditions":
  add `||ĝ - g|| ||q̂ - q||` (already listed for the static effects), and revise its C4 sentence,
  which does not match the printed condition (C4 as printed is identically zero). The docs say
  "`||ĝ - g||^2 = o_P(n^-1/2)` is a sufficient condition in place of C4", not "the condition"
  (m6 of review D2). Both rest on HRvdLD as amended **[derivation, sources-D]** and
  land only after the plan review checks it.
- Add REvdL, the DHRvdL correction and HRvdLD to `docs/references.md` where missing.
- `evidence.md` and `method-evidence/learner-assessment-families.md`.
- `roadmap.md`: the X130 entry with Part D's PRs; the follow-ups of 1.6.
- Release notes: point fits gain the history test; mediation's calibration family grows.
- The handoff: `python -m tests.docs_impact --worktree --body-file <draft>` and `nox -s docs`.

## 7. Order of work and dependencies

1. Plans PR: this revision; a short check of the touched sections.
2. The F-D1 fix PR on main (in progress elsewhere).
3. **Part C merges first** (`units`, `history_test`, per-node dispatch).
4. D1 implementation, implementation review, pilot, pilot review, declaration and design review,
   smoke, run, registration, docs review, PR, merge on green.
5. D2 in parallel after Part C merges; merges second.
6. `sources-D.md` has landed (#1306) and is folded in; its derivations are checked by the plan
   review before any docs claim quotes them.
7. X131 Part A is not a dependency.

## 8. Decisions and open questions

**Decided by the coordinator (2026-12-03):** Q0 two PRs, not file-disjoint; Q1 EP routes to
`EPFit.nuisance_fit` (Eric asked to confirm); Q2 storage, checks, the ladder at a declared pair;
Q3 narrowed (b); Q4 amended (b): the CS ladder cell and P-bSL's printed line, the blip ladder a
reading; Q5 stratified design-unit thinning, the two-phase roles, the linearized unit, the ladder
on two-phase and design I, F-D1 fixed on main separately (rev D3 also runs the design II ladder as
a clustered reading over matched sets, per the coordinator's instruction on review D2 m2); Q6 frozen working models; Q7 A4 in the
A-series; Q8 (b), the point history test now, CTMLE numbers-only (Eric asked to confirm).

**Open, for Eric:** confirm Q1 and Q8. If Eric declines Q8, C-P1 and 1.2.9 leave Part D and the
budget drops by about 1.7 CPU-h; if he declines Q1, EP curves refuse with `API_REDIRECTION` and the
alternative names `curve.fit.nuisance_fit`.

**For the plan review (from `sources-D.md`):** check the derivations tagged
**[derivation, sources-D]**: HRvdLD's amended C2 and C4 and the Lemma S2 corrections (2.1), the
uniformity step for REvdL's bound (2.1), the two-phase and case-control thinning rules and the
design I reference (1.2.7, 2.5, 2.7). Review D2 checked these; rev D3 replaces the two-phase
pooled reference with the per-stratum one (M2 of review D2).

## 9. Probes (`rows/X130/d-probe/`, results in `results.json`)

| probe | result |
| --- | --- |
| `med_history.py 40` (law S, `n = 2000`, `M + 1 = 1600`) | `h2` 40/40, `h1` 40/40, correct `h` 0/40, oracle `h` 3/40 unadjusted; mean `S / S*`: correct `g` 0.63, correct `h` 0.90, oracle 1.02 |
| `med_slope.py 40` | shipped slope of `h`: 0/40 on `h2` (0.991) and on the correct `h` (1.003) |
| `cs_history.py 30` (law CS, `n = 1000`, `M + 1 = 200`) | wrong propensity 30/30, correct 0/30 (0.26), oracle 0/30 (0.94); 3.9 s per fit |
| `med_timing.py` | P-ok-M 0.32 s, P-hSL 8.9 s, P-ins-M 0.18 s at `n = 2000` |
| `timing_d2.py` | P-bSL 3.3 s at `n = 2000`; P-ok-L1 1.0 s at `n = 1000` |
| review D1's `k1.py` | K1 0/20, K2 0/20 at Bonferroni |
| `l1_history.py 40` (law L1, `n = 1000`, `M + 1 = 400`, Part C branch `1fa0486e`, fits through `CausalStudy`, stored out-of-fold propensity) | P-gdrop-L1 full window 40/40; own-input window (K5) 0/40; P-ok-L1 0/40 on both windows; 1.1 s per fit |

## Remediation of plan review D1

| finding | where it went |
| --- | --- |
| M1, level gates bypass the wiring | oracle learners fitted through the estimators and read through `learners()` (5.2, C-M1, C-S1, C-P1); T4(a), T4(b); power stated (m9) |
| M2, adaptive labels rest on an entry blind to the mechanism | status from measured nuisance error against the closed-form truth, with a declared twice-the-parametric-error rule and its consequence for G2, G6, G10 and the docs (5.2, 5.3, 6.1) |
| M3, the CS ladder is studied and over-rejects | registered study cited (0, 1.2.2, 2.5); `flagged=None` with 0.080 to 0.095 quoted; C-S3 added (Q4) |
| M4, thinning ignores design strata | stratified nested rule (2.4); strata per design (1.2.7, 2.7); T3 mutation on a 2-PSU BRR witness |
| M5, R-D9's reason false for two-phase | the ladder runs on two-phase and design I (1.2.7, 2.5); R-D9 narrowed to replicate weights and design II with a true text |
| M6, R-D8's reason false | R-D8 withdrawn; the ladder runs at a declared pair, guard refusals counted as failures (1.2.6, 2.5, T9) |
| M7, EP refusal and alternative false | EP routes to `EPFit.nuisance_fit` (1.2.4, Q1); R-D4 withdrawn |
| M8, ATMLE premises wrong | frozen working-model refit (1.2.5, 3.5, T7, Q6); R-D7 narrowed |
| m1, pseudo-regressions misstated | `u` on `(A, W)`; `v`'s pooled-coefficient leakage as a derivation note; incremental pseudo-regressions untested with an omission (1.2.1, 2.3, T5) |
| m2, ATMLE rows and windows | raw `Pi(W, a)` stored; `Pi(W, 0)` on controls; `pi(W)` added; the fixed-size caveat in the reading (1.2.5, 2.2) |
| m3, replicate refits read nothing | linearized share refits, unit named, multiplier and warning dropped (1.2.7, 3.3) |
| m4, two-phase roles | `sampling_learner` and `phase_one_learner` thinned and swappable; the fixed-size line replaced (1.2.7, 2.6, 2.7, T3) |
| m5, in-sample and estimated weights | R-D12; estimated projection weights not "weighted" (1.2.1, 1.2.3, T1) |
| m6, mis-tiered tests | T4(b) is a deterministic wiring test; T5's factor becomes a pilot reading (C-M1 printed, 5.4) |
| m7, effect-modification first line | replaced (1.2.4) |
| m8, Q3 | per-visit treatment calibration and history test with new storage; R-D2 per check (1.2.8, 3.6) |
| m9, level-gate power | 0.278 at 0.065, 0.342 at 0.035, wiring-gate framing (5.3) |
| m10, process facts | not file-disjoint (opening); the X132 note is a plans change in this commit (1.5) |
| m11, CTMLE selected propensity | numbers only, `flagged=None` (1.2.9, T4(f)) |
| n1, `M + 1` of `cs_history.py` | noted in 2.2 |
| n2, controls in the pilot | K1 to K6 in the pilot with a stop (5.4) |
| n3, primary duplicates the direct simulation | the primary's rows are P-ok-M's direct simulation (5.3) |
| n4, `SAMPLING_DESIGN_CONDITION` | belongs to the F-D1 fix PR on main (1.4) |
| n5, pre-bound mechanisms | stated with code locators; T4(a) mutation (2.2) |

### Folded from `sources-D.md` (#1306)

| source finding | where applied |
| --- | --- |
| Rytgaard et al. 2021b remainder, survival (supp. IV p. 14) and competing risks (supp. V p. 21), Lemma 1 and bound (VI.16) | REvdL in 0; continuous-survival remainder in 2.1 and 1.2.2; stopping rule not copied |
| Díaz et al. is Biometrika 108(3); supplement Theorem 5 typeset wrong; 2024 correction matches enumeration | DHRvdL in 0 cites the correction; 2.1 uses corrected Theorem 2 and Lemma 2; X5 table checked in the code step |
| Hejazi et al. 2023: C2 omits `\|\|g-g\|\| \|\|q-q\|\|`, C4 empty, Lemma S2 typos | HRvdLD in 0; 2.1 and 1.2.1 tagged derivation; plan-review item in 8 |
| no published subsampling theory for two-phase or case-control | 1.2.7, 2.5, 2.7 relabelled derived; `C = 0` kept; design I per-stratum reference without the prevalence term; design II whole sets (rev D3: clustered ladder over sets); T3 and T9 witnesses |
| docs follow-ups | `docs/references.md` and `mediation.md` in 6.3 |

## Remediation of plan review D2

| finding | change | sections |
| --- | --- | --- |
| M1, family product 0.9425 < 0.95 | G1, G5, G8 widened to `[31, 71]` of 1,000 (0.9972 each; power 0.201 at 0.065, 0.222 at 0.035); guards G3a, G7a, G11a at 0.999 predictive; product about 0.966 with every gate in (0.976 G9 printed; 0.952 from probe-only predictives); G10 backed by the new probe `l1_history.py` (40/40, predictive 0.997) | 5.3, 9 |
| M2, two-phase pooled reference wrong under stratified subsampling | stratified thinning kept; the two-phase ladder reads against `sum_h W_h^2 S_h^2 (1/m_h - 1/n_h)` at the realized `m_h`; "conservative" withdrawn; T9 two-stratum witness with unequal IF means and a pooled-reference mutation | 1.2.7, 2.5, 4 (T9) |
| m1, pilot cost | about 20.5 CPU-h, itemized | header, 5.4, 5.5 |
| m2, R-D9's design II text untrue | design II ladder runs as Part A's clustered ladder over matched sets; R-D9 refuses replicate weights only | 1.2.7, 1.3 (R-D9), 2.5, 4 (T1, T9), 8 |
| m3, design I reference definitions | `n_s - 1` denominators pinned; design I's own T9 witness scales the stratum-centred components, with pooled, `a_0`-term and `n_s`-denominator mutations | 2.5, 4 (T9) |
| m4, K5's pilot response | declared: K5' with the reduced propensity's own design as basis; K5 printed; stop if K5' also flags. Probe: K5 0/40 | 5.3, 5.4 |
| m5, G9 winner's curse | G9 gates only if the chosen P-se-CS's `R = 1000` SE-ratio upper 99% bound is below 1, read before any C-S3 row | 5.3 |
| m6, C4 wording | "a sufficient condition in place of C4" in 2.1 and the `mediation.md` follow-up; the enumeration checks against cleverly's own `ipsi_eif` | 2.1, 6.3 |
| m7, `max(1, ...)` floor | floor removed: `floor(share * n_s)` per stratum (check of rev D3); a preflight omits, before any refit, a share that leaves a non-empty stratum empty or short for positivity, and names it; the reference uses the realized `m_h` (design I exact, two-phase up to an `O(1/m)` rounding shift); T3's 2-PSU witness: share 1/4 omitted and named, share 1/2 runs; rounding witness with half-up and floor-of-1 mutations | 1.2.7, 2.4, 2.5, 4 (T3, T9) |
