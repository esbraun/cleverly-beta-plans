# P1 plan review, PR 2 (plan `rows/P1/plan-pr2.md` rev 1, code at `origin/main` `1c64e423`)

**Verdict: REVISE.** Four blockers. Two change what PR 2 can ship: a cell runs into a shipped refusal,
and a control measures a mutation that cannot move the estimate. The other two are a silent
wrong-estimand path and a false primary pass probability. The theory of (a) and (e) is right, and
most of the figures in 5.1 and 5.4 reproduce exactly.

Counts: blocking 4, should-fix 12, nit 11.

The `calibration_replicates` NaN defect (plan 3.4) is known and goes to its own Fix row. This review
assumes that fix lands first and does not re-report it (see N7).

Scratch scripts are in `/tmp/claude-0/-home-user/f9635f3d-2d15-5643-88e8-7d8ff09fe129/scratchpad/pr2review/`.
Run them with `/home/user/cleverly-tmle/.venv/bin/python`. Run the sizing scripts from a worktree of
`origin/main` (`.../scratchpad/wt-pr2`) with `-I`.

## Verified plan claims

| claim | verdict | evidence |
| --- | --- | --- |
| Difference-scale IC `M^{-1}[phi(tau_z - phi'b) + phi sum s(a) H_a (Y - Qbar)]` | right | the delta method through `M^{-1}`, using `b = M beta` |
| Log-ratio IC `-J^{-1}[phi{(Qt+Qr)expit - Qt} + sum c_a H_a (Y - Qbar)]` with `c_t = phi(expit-1)`, `c_r = phi expit` | right | `dU/dQ_t = phi(expit-1)`, `dU/dQ_r = phi expit`, `dU/dbeta = J` |
| Log-ratio remainder | right. At correct mechanisms it is exactly 0 | adding the solved score to the plug-in equation gives `U_0(beta_n) = 0`. So the "full one-step = truth" rows hold on both scales |
| Doubled-data identity `w T l(p,m) = (w Q_t)(-log m) + (w Q_r)(-log(1-m))` | right in 2.2 and 3.2; **wrong in 1.2** (S1) | algebra; `ep.py:414-416` fits `logistic_newton(design, share, w * total)` |
| Not the linear-remainder form | agree | no regression on an estimated index; the shipped CDE R2 (`direct_effect.py:176-186`) |
| Discrete variant: `beta_z`, `Z`-stratified `beta`, total-effect `beta` | reproduced | `discrete.py`: z=0 `(0.0455,-0.2273)`, strat `(0.0882,-0.2647)`; z=1 `(0.4091,-0.2955)`, strat `(0.4474,-0.3816)`; total `(0.3864,-0.3693)`; cell counts stay integral |
| `cde_obs` truths, SDs, `Z`-stratified, total, `q_z`-omitted one-step, plug-in, min `g q_z` | reproduced | `cde_obs.py 1.2`: min 0.0355; z=0 `beta (0.0715,0.1101)` SD `(0.0253,0.0433)`, strat `-0.71/0.05`, total `-4.34/0.30`, plug-in `-0.07/-1.06`, no-`q` one-step `1.47/-0.61`; z=1 matches the table. `cde_obs.py 0.9` gives strat 0.56 / 0.52 (the two intercepts) |
| `proj_obs` truth, SD, 9-point joint coverage 0.778, critical 2.63 | reproduced | `band.py`: 0.7787, 2.629 (T50 grid 0.7796, 2.623) |
| CDE band 0.871 / 2.377 | reproduced on `linspace(-0.8, 0.8, 5)` | `cdeband.py` (N4) |
| `joint_band_pass_probability` table; `bias_equivalent_probability(0.10, 1000) = 0.985`; shrunken-SE control | reproduced | inline call of `tests/studies/repeated_sizing.py` |
| Sizing table rows (5,200 / 20,400 / none / none tau 0.083 / 4,800) | reproduced as single-arm runs at family pass 0.99606 | `sizing.py`. They do not describe the rule the plan runs (S2) |
| Primary "pass probability at coverage 0.93 is at least 0.98" | **false** (B4) | `coverage_floor_pass_probability(M, 1000, 0.93) = 0.755` |
| `tmle.py:1898-1919` shares nuisances; `submodel.py:795-882` divides by `g pi pz` and multiplies by selection | right | `msm_submodel`, `_effect_modification` at `:1204-1211` |
| The difference path needs no threading; the log-ratio path does (`targeting.py:932-945`, `:547-582`, `tmle.py:6126-6136`) | right | `tmle.py:6512-6533` `_submodel` passes `intermediate_value`; the three sites do not |
| Refusal anchors of 1.3 to 1.5 | right except N1 | opened each |

## Blocking

### B1. The "selection" witness and the `z_stratified_control` measure a mutation that cannot move the estimate

**Evidence.** In the shipped fit the observed prediction is `Qbar(A, Z_i, W)` at the observed `Z`:
`by_level[level] = InitialFit(outcome_out["observed"], ...)` (`_nuisance.py:2858-2864`). The
selection `1{Z = z}` multiplies only the observed covariate (`submodel.py:876`). Dropping it adds
rows with `Z != z` whose residual `Y - Qbar(A, 1-z, W)` has mean zero whenever `Qbar` is right.

- With oracle nuisances on the exact law every cell residual sums to zero, so `epsilon = 0` for any
  covariate. The 4.1 test "replacing `1{Z = z}` by 1 moves `beta` to the `Z`-stratified value"
  will see no movement.
- On `cde_4k` (consistent per-arm spline GLM) the 5.3 control "covariate without `1{Z = z}`" has
  an asymptotic displacement near 0, not 0.71 SD. It cannot show its failure.

The figures the plan quotes (4.1 column, 5.1 row "`Z`-stratified displacement") belong to a
different mutation: averaging the plug-in over `P_n(W | Z = z)`. That is the shipped
`z_stratified_functional` (`tests/discrete_law_cde.py:254-276`), and
`test_averaging_the_plug_in_over_the_stratum_would_be_caught`
(`tests/unit/test_influence_gateaux_cde.py:376-387`) uses it as a *plug-in* mutation. Section 2.1
item 1 mixes the two: "dropping it (fitting the `Z`-stratified projection)". At a wrong `Qbar` the
covariate mutation is large. `cde_obs.py` gives the one-step without selection at the declared wrong
`Qbar` at -13.2 / 4.6 SD (z=0) and 7.1 / 2.5 SD (z=1).

**Fix.** Split it into two components, each with its own control:
(i) **plug-in stratum** (vanishes when `tau_z` is in the span): the control averages the targeted
contrast over the `Z = z` rows, `M_z^{-1} P_n[1{Z=z} phi (Q*_t - Q*_r)]`. It is read on `cde_4k`
intercepts at the computed -0.71 / 0.65 SD, and the 4.1 test uses the discrete variant's
`(0.0882, -0.2647)`.
(ii) **covariate selection** (vanishes at a consistent `Qbar`): read it on `cde_dr_4k`, and in 4.1
at the declared wrong `Qbar`, with the displacement of the estimator actually run (see S5).
Rewrite 2.1 item 1 to match.

### B2. `cde_missing_4k` is a cross-fitted CDE with missing outcomes, which a shipped refusal stops

**Evidence.** `TMLE._refuse_cross_fitted_missing_off_contract` (`tmle.py:3818-3857`) raises X53
when `cross_fit and data.has_missing_outcome` and `data.has_intermediate`. The message is "No
audited result covers controlled-direct-effect targets under cross-fitting with missing outcomes".
`_is_stacked_arm_indexed` (`tmle.py:505-525`) also keeps intermediates out of the stacked
missing-outcome contract. 5.2 declares every cell cross-fitted. 1.1 promises "cross-fitted and in
sample, with or without a missing outcome", and 8 registers `T49.intermediate.missing` as measured.
1.4 does not list X53. Lifting it needs the stacked CV-TMLE derivation for the CDE with `Delta`,
which X53 owns. That is not a natural-extension step of this PR.

**Fix.** Add X53 (`tmle.py:3838-3857`) to 1.4 as a refusal that stays. Then choose one:
(a) drop `cde_missing_4k` and `T49.intermediate.missing`, and leave the in-sample
missing-outcome CDE projection experimental with owner P1; or
(b) make the cell in sample (`cde_missing_insample_4k`). Declare the pilot-diagnosis in-sample
reading for it (`rows/P1/pilot-diagnosis.md`) and key the row `.in_sample`.
Either way, fix 1.1, 5.2, 8, the K count and the cost.

### B3. Consumers that rebuild the clever covariate or pseudo-outcomes without the intermediate are not covered

**Evidence.** Once R7-int is deleted, a CDE projection reaches these code paths, and the plan names
none of them.

- `effect_curves.py:1286-1329` `_pseudo_outcomes` builds `Delta 1{A=a}/(g pi) (Y - Q_a) + Q_a`,
  with no `1{Z=z}` and no `q_z`. `CurveDiagnostics._pieces` (`_curve_assessment.py:390-402`)
  uses it for the held-out curve checks of `curve.diagnostics`. So does the targeting curve
  (`_pooled_targeting.py:273`), and `effect_curves.py:1495` reads its initial regressions. On a CDE
  projection, `curve.diagnostics` would report checks of a pseudo-outcome for another estimand.
  That is the silent approximation `CLAUDE.md` forbids.
- `study.py:6185` and `:6699` `assert isinstance(estimand, ConditionalContrast)`. The CDE wrapper
  fails them: `available_methods` reaches `:6061` because the axis is `effect_modification`.
  `assess_score` (`:5686`) and `targeting_curve` (`:5859`) refuse the wrapper with text that tells
  the user to identify a `ConditionalContrast`. The plan's 3.1 step 2 ("so
  `_effect_modification_methods` lists EP as unavailable") cannot work until the estimand is
  unwrapped there.

**Fix.** Add a 3.1 step that lists every `isinstance(..., ConditionalContrast)` site in `study.py`
(`:3540`, `:4305`, `:4894`, `:5686`, `:5859`, `:6185`, `:6699`) with its decision: unwrap, or
refuse. Do the same for every caller of `_pseudo_outcomes`.
- For `curve.diagnostics`, `assess_score` and `targeting_curve` on a CDE projection, add pre-fit
  refusals: `IMPLEMENTATION_GAP`, P1, naming the missing `1{Z=z}/q_z` term. Or thread the density
  and selection into `_pseudo_outcomes`, with an exact-law test and a wrong-`Qbar` witness.
- Add a test per site, and the answers to section 7.

### B4. The primary is sized at R = 1,000, where its pass probability at coverage 0.93 is 0.755, not "at least 0.98"

**Evidence.** Inline call:
`coverage_floor_pass_probability(Margins(), R, 0.93)` gives 0.755 at 1,000, 0.954 at 1,600, 0.986 at
2,000 and 0.996 at 2,400. At 0.94 and R = 1,000 it is 0.978, the plan's number at the wrong coverage.
`primary_replicates` (`repeated_sizing.py:592-672`) needs at least 0.99 at
`PRIMARY_DESIGN_COVERAGE = 0.93` and at least 0.90 at bias 0.15 (0.92 at 1,600). So its smallest
budget is 2,400.

**Fix.** Size the primary with `primary_replicates` on the pilot's covered counts (2,400 at the
design point). Put the computed figure in the design test and the cost.

## Should-fix

**S1. 1.2 (e) gives the doubled weights as `w p` and `w (1 - p)`.** That is the "weight total"
mutation of 4.2. Write `w Q*_t` and `w Q*_r` (that is, `w T p` and `w T (1 - p)`), as 2.2 and 3.2
already do. Parent `plan.md` 1.4 (e) has the same slip.

**S2. The sizing text misdescribes the rule it will run, and the score arms break 5.0 rule 1.**
- `heterogeneity_bound` (`repeated_sizing.py:469-514`) sums squared deviations over *all*
  groups, and `calibration_replicates` (`:725-760`) applies one `tau` to every arm. The plan's
  table runs each arm alone. On the 13-arm family it gives other numbers (`sizing.py`,
  `sizing2.py`, 3,200-draw pilots, rho 0.5, family pass 0.95):
  - all ratios 1.00: R = 4,800;
  - one CDE arm at `[1.00, 0.97]`: `tau = 0`, R = 5,600, where the table says "none";
  - five score arms at the shipped `paired_2k` pilot ratios: R = 7,200.

  Heterogeneity is diluted across arms, not confined to one.
- The "per-arm fallback at 0.95^(1/13)" is not the guide's fallback. `guide/studies.md` sizes
  each arm *at target* and only when pilots of a few hundred draws leave the predictive SD near
  half the band. At 3,200 draws that SD is 0.0125, so a no-budget there is a departure to diagnose.
  It is not a reason to change rules. Read per arm, the shipped `paired_trial_2k` ratios give no
  budget up to 50,000.
- 5.0 rule 1 asks for one parameter kind per arm. A score arm holds risk differences, calibration
  intercepts and slopes, and the paired row. The shipped `score_assessment_pilot.csv` reads 0.995
  to 1.006 on the risk-difference rows and 1.017 to 1.030 on the calibration rows.

**Fix.** Recompute the expected-R table with the study-wide rule over the declared arms, using the
shipped score pilots as a prior. Delete the per-arm-at-0.99606 fallback, or justify it against the
guide. Either split each score arm into `risk` (S, SB, paired) and `calibration` (four rows) arms
(K = 18), or state that rule 1 is waived for them and why.

**S3. Declare the reading for pilot ratios above the band (the drafter's flag).** `Margins`
(`registry.py:46-55`) makes the band two-sided because "a departure is a defect rather than a
regime".

- Single arm at family pass 0.99606: two cells at 1.03 need 36,400, and at 1.04 no budget is
  found.
- Under the family rule at 0.95: 12,000 at 1.03 and 33,600 at 1.04 (`sizing.py`).

Grounded reading to declare before the pilot:
- an arm whose pilot 99% interval lies wholly above 1 gets the same targeted diagnosis as one
  below. Candidate defects: a cluster sum plus row terms, weights entering squared, the variance of
  an in-sample spline fit.
- the point-reading fallback may absorb a point within [0.97, 1.03] only after that diagnosis
  finds no defect.
- a confirmed departure beyond that goes to `reporting` with an owner before the run, as the
  red-cell rule says. Buying replications is not the remedy.

The shipped calibration rows at 1.02 to 1.03 mean this case is expected for the score arms.

**S4. The point-reading fallback (5.0 rule 3) does not give its family target.** "0.99 for the
affected arm" over 13 arms is a family pass of 0.88 if several arms fall back. The EP study read
0.989 for its whole family (`learned_rule_ep_declared.py:102-105`, PR 1 branch). State the family
target, for example per arm `0.95^(1/K)` at the pilot ratio. Get Eric's OK for this study before the
pilot (answer to 11.1).

**S5. Two declared displacements are computed for an estimator other than the one the control runs,
and one witness has the wrong expected value.**
- The `q_z`-omitted control reads TMLE fits. The plan quotes the one-step displacement
  (1.47 / 1.39 SD). The population TMLE with the mutant covariate at the declared wrong `Qbar` is
  displaced by +3.14 / -0.59 SD (z=0) and -3.06 / -0.39 SD (z=1) (`tmle_limit.py`). The control
  still fails, but the design test must compute the estimator it runs.
- 4.1 "predicting the outcome at the observed `Z` gives the total-effect `beta`" is wrong. At
  oracle nuisances the plug-in then averages `Qbar(a, Z_i, W_i)` with `Z` from its observed law,
  which gives `(0.3523, -0.3864)` at both levels, not `(0.3864, -0.3693)` (`discrete.py`). Assert
  the computed value. A fit that ignores `Z` in `Qbar` is corrected back to the CDE truth by
  targeting with exact mechanisms, so it is no witness on the exact law.

**S6. One zero-at-truth component of (a) has no witness.** The `1/pi` factor of the CDE covariate
vanishes at a consistent `Qbar`, like `q_z`. If B2 keeps a missing-outcome cell, add a mutation with
`pi` omitted at the declared wrong `Qbar`, with `pi` loading on the error direction.
`conditional_projection.py:143-150` gives `observation` and the `missing` error both a `W3` load.
Give its computed displacement in 5.1.

**S7. List the compositions R7-int's deletion makes reachable.** These are repeats, the full-refit
bootstrap, weights, clusters, a pair of a multi-arm treatment, strata, in sample and pooled. Give
each a test and a label (experimental via key mismatch), or a refusal. Roadmap P1's acceptance
asks for "a registered study for each composition that ships" (`docs/roadmap.md:1674-1676`).
Either record each experimental composition with an owner, as PR 1 did for the cross-fitted
bootstrap (F2), or refuse it. Answers 11.2 and 11.5.

**S8. The log-ratio seam needs four more statements.**
(i) The doubled rows are pairs. Pass `groups = arange(n)` repeated twice to `fit_learner`, which
routes `groups` to any learner whose `fit` names it (`learners/_fitting.py:221-265`), so
SuperLearner inner folds keep pairs together. Also state that `HistGradientBoostingClassifier`
turns on early stopping by default above 10,000 rows, which is above n = 5,000 once doubled, and
then validates on a random split of the rows.
(ii) The bridge at 1e-8 needs a tight solver (`tol`, `max_iter`). Bridge on a `Linear` sieve,
because the learner reads the modifier columns (`ep.py:329-330`, `_learner_input`), not `phi`.
(iii) Read the probability of class 1 through `classes_`.
(iv) R-ep-learner-api cannot sit in `EPMethod.__post_init__`, which does not know the scale. Put it
where the ratio branch was (`study.py:6708-6715`), which runs before any learner.

**S9. Clusters: reuse the shipped threshold, scope the claim, and drop the 5.5 reading.**
`FEW_CLUSTER_THRESHOLD = 40` exists (`_inference_status.py:84-94`, Nugent et al. 2024), and score
assessment already takes the `t(J-2)` reference below it (`test_score_assessment_tmle.py:874-898`).
`few_clusters` should reuse that constant and say "fewer than 40 clusters, where the interval
takes a `t(J-2)` reference that no score-assessment study measures". Name the measured 800 clusters
of 5 in `SCORE_LIMITS`. At 800 clusters the sandwich's small-sample bias is negligible (`G/(G-1)`
is about 1.001), so the 5.5 reading would excuse a defect. Remove it: a red clustered row is a
defect suspect (answer to 11.6).

**S10. Key of `SCORE_COMPOSITIONS_MEASURED`.** The codes are computed under the key
`(scale, outcome, mechanism)` (`effect_curves.py:1065-1083`), not a support key. All five cells are
`("difference", "binary", "estimated")`. Key the new table `((scale, outcome, mechanism), code)`.
State that a weighted, clustered or missing-outcome log-ratio assessment stays experimental.

**S11. The docs plan misses pages.**
- New: `docs/technical-reference/method-evidence/projection-evidence.md`, plus its row in
  `method-evidence/validation-grid.md`.
- `docs/technical-reference/scope-and-refusals.md:340-345` says the pooled regression is
  unmeasured.
- `docs/user-guide/conditional-effects.md:38` (band experimental) and `:321` (intermediate
  unsupported).
- `method-evidence/controlled-direct-effect-tmle.md` (pointer).
- `conditional-effects.md:175` (log-ratio learner sentence) and `:599`.

Name the user-guide page by path. The tests that pin the deleted texts are
`tests/unit/test_conditional_contrast.py`, `test_projection_compositions.py` and
`test_ep_contract.py:708-711` (found with `grep -rln "does not yet compose with an
intermediate|no seam passes that loss"`).

**S12. Cost: the per-fit figures are partly grounded.**
- Projection 0.21 to 0.31 s: the declared `seconds` of `conditional_projection.py:469-472`, at
  1k and 4k. Use 0.31 at n = 4,000.
- Score assessment: 0.10 to 0.14 s per replicate at 2k (`score_assessment_pilot.csv`, `seconds`)
  and 0.30 for `assess_score_2k`. Expect 0.3 to 0.6 at 4k.
- Missing-outcome projection: 0.54 to 0.69 s (`:493-494`).
- "CDE fit both levels 0.6 to 0.8": no committed source.

With these, a replicate of the 10 calibration groups costs about 3.7 s, about 12 CPU-h at
R = 12,000, so the plan's 25 is conservative. Smoke 20 replicates of each new group (`cde_4k`,
`cde_crr_4k`, pooled, one score group) and replace the figures before the brief.

## Nits

- **N1.** Anchors: `EP_FINAL_LEARNER_PROJECTION_REFUSAL` is `study.py:3118-3125` (1.4 says
  3110-3135); `submodel.py:1334-1337` makes no refusal claim, only "Accepted for the common
  signature"; `_stratified_ratio_submodel` starts at `targeting.py:547`, `_projection_submodel` at
  `:932`; `effect_curve` at `base.py:1629`; plot `FAMILIES` at `:393`, `EXPECTED` at `:462`.
- **N2.** 1.5 says EP with an intermediate "would otherwise fit the total effect curve silently".
  It would hit `study.py:6185` or, past it, `TMLEResultSet.single` (`base.py:1923-1930`). R-ep-int
  is still needed as the explicit pre-fit refusal. Adding it to `effect_modification_ep_refusal`
  already covers `EPEstimator.check` (`ep.py:1361`).
- **N3.** 4.1 table: the largest residual at z = 1 is 0.364.
- **N4.** State the CDE band grid: `linspace(-0.8, 0.8, 5)` reproduces 0.871 / 2.377.
- **N5.** Total-effect control: slopes are displaced only 0.30 / 0.58 SD, so read intercepts only.
- **N6.** 2.1 remainder: the shipped R2 is (mechanism-product ratio - 1) times the outcome error
  (`direct_effect.py:176-186`). Its expansion into per-factor errors has cross terms.
- **N7.** Drop 3.4, step 1 of section 10 and 11.11 from PR 2. The sizing fix is its own Fix row, and
  PR 2's design test depends on it.
- **N8.** `test_study_provenance.py:261` checks the test-side modules a study imports. List the new
  law, pilot and properties modules and `conditional_projection.py`. Add `estimators/tmle.py` and
  `estimators/_nuisance.py` to the source list.
- **N9.** 4.1 `q_z` mutation: `Qbar + 0.1 W` in both arms leaves `tau_z` unchanged, and the mutant
  differs only through `w = 1`. Use an arm-specific error so the witness is not marginal.
- **N10.** The scalar CDE row `T30` is in sample (`_support_rows.py:1719-1726`). Name the stacked
  CV-TMLE base for the cross-fitted projection in 2.1.
- **N11.** Add a test that a modifier equal to the intermediate column refuses
  (`effect_modification.py:348-353`).

## Answers to the open questions

1. **Fallback.** Each study needs Eric's decision. His 2026-11-20 choice fixed R for cells already
   piloted. Declaring the fallback before a pilot is a different decision. Ask with the family
   target stated (S4).
2. **Strata with an intermediate.** Ship it threaded and experimental only with an exact-law strata
   test that has a nonzero witness (V given S varies) and an owner row (S7). Otherwise keep a refusal.
3. **Owner of R-ep-int.** P1 now, moved with the other EP compositions at PR 4. No new row.
4. **Clipping.** Clip to `[min_i p_i, max_i p_i]`, the hull of the fractional labels, not a fixed
   1e-6. The weighted log-loss minimizer at each `v` averages the `p_i`, so a correct fit is never
   clipped, and the log ratio stays within the targeted outcome range. Record the share. No warning
   level without evidence.
5. **In-sample CDE and pooled projections.** Leave them experimental with an owner (S7). Adding them
   costs about R = 20,400 under the pilot-diagnosis shortfall.
6. **Clusters.** See S9. Reuse `FEW_CLUSTER_THRESHOLD`. The projection's clustered rows are
   registered already and out of scope here.
7. **CDE base.** The shipped CDE derivation (`direct_effect.py`), with its R `tmle` 2.1.1 row
   (`index.md:24`), is enough for a natural extension. Cite a paper only if someone reads it
   first-hand.
8. **`not_cross_fitted`.** The code settles it. The reason text is "the ATE fit is not
   cross-fitted", and the flag is "Whether the ATE fit cross-fitted its nuisances"
   (`effect_curves.py:980`, `:1058`). So `assess_insample_2k` lifts it. Fix 2.3, which says it
   names a DR-learner pseudo-outcome.
9. **Split the study.** Yes. The score cells are another estimator with their own tables, mixed
   parameter kinds and shipped calibration rows above 1 (S2, S3). The study-wide `tau` couples their
   pilots to the CDE and band arms.
10. **Pooled EP.** Keep the evidence with the projection. `pooled_4k` measures the projection TMLE's
    coefficient calibration. The EP curve has no interval, and `EP_MEASURED` is keyed by the EP
    studies' configurations.
11. **Sizing audit.** Moot here (N7).

## Review 2 (plan rev 2, code at `origin/main` `1c64e423`)

**Verdict: APPROVE WITH CHANGES.** All four blockers are resolved. Every new number I checked
reproduces. Five should-fix items remain. None blocks implementation of (e) or the fast tier of (a).
R1 and R2 must land before the CDE projection code merges. R3 and R4 must be settled before the
score study's declaration.

Counts: blocking 0, should-fix 5, nit 3.

New scratch scripts sit beside the review 1 scripts in `.../scratchpad/pr2review/`: `nosel.py`,
`disc_mut.py` and `rev2size.py`. I wrote each one independently of the drafter's `p1pr2/` scripts.

### Changed numbers

| claim | verdict | evidence |
| --- | --- | --- |
| `cde_dr_4k` covariate-selection TMLE limit -3.70 / +2.99 SD (slopes -0.28 / -0.18) | reproduced | `nosel.py`: population logistic TMLE, observed rows at both `Z`, wrong `Qbar` at both levels: z=0 `(-3.703, -0.281)`, z=1 `(2.987, -0.178)` |
| `q_z` control +3.14 / -3.06 SD | reproduced | `tmle_limit.py` (review 1): `(3.144, -0.586)`, `(-3.058, -0.393)` |
| fast witnesses at `QBAR + 0.125 W` on arm 1, oracle mechanisms | reproduced to 4 decimals | `disc_mut.py`: no selection `(0.0128, 0.0271)` / `(-0.0352, 0.0111)`; no `q_z` `(-0.0375, 0.0174)` / `(0.0086, 0.0088)`; no `1/pi` `(0.0060, 0.0136)` / `(-0.0007, 0.0131)`; full covariate 0. Each largest component is at least 0.0131, so the 0.005 floor holds |
| `projection-evidence` sizing (6 arms, 14 rows): 4,400 / 5,600 / 9,200 / 5,200 / 5,200 / 7,600 / 12,000 / 33,600 | all eight rows reproduced | `rev2size.py` |
| `score-assessment-compositions` sizing (10 arms of 3 + 4 rows): 4,800 / 9,200 / 13,200 (`tau` 0.0096) / 9,200 (0.0034) | reproduced, using the shipped `paired_2k` and `paired_trial_2k` rows split into risk and calibration arms | `rev2size.py` |
| primary 2,400 by `primary_replicates(..., implementations=1)` | reproduced at pilot coverage 0.94, 0.945 and 0.95 | inline call |
| plug-in stratum control: power about 1 | yes: `bias_discriminated_probability(0.65, 500)` = 1 - 1e-10 | inline call |
| cost arithmetic (2.3 s x 9,200 = 5.9 CPU-h; 2.1 s x 13,200 = 7.7 CPU-h; caps 32 and 29) | consistent; still unsmoked, as labelled | |

### Review 1 findings

| finding | verdict |
| --- | --- |
| B1 | resolved. There are two components and two controls, and the numbers are verified |
| B2 | resolved. X53 stays, and the missing-outcome cell is dropped |
| B3 | resolved in substance. All seven `isinstance` sites and all four `_pseudo_outcomes` callers are listed, and each is tabled. One gap remains: the guards must be refusals (R2) |
| B4 | resolved |
| S1 to S12 | resolved, except as R1 to R5 below |
| N1 to N11 | resolved |

### Departures from review 1

- **The three pseudo-outcome tools are refused, not threaded.** Accepted. Review 1 offered refusal
  as one of the two fixes. One part needs a change (R2).
- **Projection coefficients share an arm.** Accepted. This follows the registered
  `projection-compositions` arms. The coefficients come from one fit, and `rev2size.py` shows one
  odd arm is diluted (5,200).
- **The clustered row-SE control is a reading.** Not accepted as justified (R4).
- **The score study has no primary.** It needs verification (R3).
- **The fallback target is 0.95.** Acceptable, and Eric decides. It reads the pilot ratios as truth
  (`tau = 0`, no pilot noise), so it is weaker than X32a at the same 0.95. It is also weaker than the
  EP declaration's 0.989. R5 adds the precondition that makes it safe.

### Section 1.6 and the B3 site table

Each site table is complete. `grep` finds no further `isinstance(..., ConditionalContrast)` site in
`study.py`, and no further caller of `_pseudo_outcomes`. Section 1.6 covers every axis the deleted
data refusal used to stop. Two rows need changes (R1 and N1).

### Should-fix

- **R1. Strata with an intermediate is now a refusal (coordinator answer 2), and the plan still ships it.**
  1.6 and 3.1 step 9 say "experimental, P1". Today R7-int's data branch
  (`effect_modification.py:123-124`) is what stops strata with an intermediate, so deleting it opens
  the path. Fix: add a pre-fit refusal in `_refuse_conditional_contrast` (`study.py:4494-4518`) when
  `data.has_strata and data.has_intermediate`. Use `IMPLEMENTATION_GAP`, roadmap P1, with text
  naming the missing cell. Add its row to 1.5 and 1.6, a refusal test, and the docs refusal row.
  Drop the strata threading of 3.1 step 9.
- **R2. The engine guards must be refusals, and they must sit at the public entry.** 3.1 step 5
  guards `_pooled_targeting.py:273` and `effect_curves.py:1495` with "an assertion". An assertion is
  stripped under `-O` and is not a `CapabilityError`. `score_assessment` is public
  (`effect_curves.py:61`, `:1668`) and takes a fit directly. It has no intermediate check today:
  `grep has_intermediate` finds nothing in `effect_curves.py`, `_pooled_targeting.py` or
  `_curve_assessment.py`. So on main, `score_assessment(result[0.0], data, ...)` already builds the
  total-effect pseudo-outcome on a CDE fit. That path predates PR 2, but PR 2's refusal should close
  it. Fix: raise `CDE_CURVE_TOOLS_REFUSAL` at the top of `score_assessment` and of the
  targeting-curve engine when `data.has_intermediate`. Keep the `study.py` refusals for their clear
  text, and test the direct call.
- **R3. The score study without a primary must be shown to work in the harness.** All 165
  registered studies declare primary scenarios (`[r.name for r in registered() if not r.scenarios]`
  is empty), and `StudyRecord.scenarios` has no default (`registry.py:38-39`). Before the
  declaration, show that the registry, `declared_run` and the validation-grid readers accept an
  empty mapping. If they do not, give the study a cheap primary: the paired row of
  `assess_weighted_2k`, sized by `primary_replicates`, which costs under 0.2 CPU-h.
- **R4. Gate the clustered row-SE control, at least on the W1 rows.** 5B.2 justifies a reading by
  "modest intra-cluster correlation". The shipped clustered law puts treatment and `W1` at the
  cluster level and adds a `N(0, 1)` logit effect per cluster
  (`conditional_projection.py:218-226`). Its row-level SE ratios are 0.785 (intercept) and 0.772
  (`W1`) (`conditional_projection_pilot.csv`, `clustered_4k`, `iid_se_ratio`). The score is
  `s(V) = 0.2 + 0.3 W1` (`:162-164`), so its risk and calibration rows load on cluster-level
  variation. Declare `row_se_control` gated on the S risk-difference and calibration-slope rows,
  with power computed by `calibration_control_probability`. Without it, the clustered cell has no
  control that shows the cluster sum matters.
- **R5. Make the fallback's precondition symmetric.** 5.5 asks for a diagnosis before the
  point-reading fallback absorbs a pilot point above 1. 5.0 rule 4 has no such condition below 1,
  and at large R a row at 0.97 read as truth passes easily. Fix: any arm whose pilot 99% interval
  excludes 1, on either side, is diagnosed before the fallback reads it. Only points within
  [0.97, 1.03] with no defect found are absorbed.

### Nits

- **N1.** 1.6, "repeats above 1": "mean over repeats equals the single fit at a deterministic
  learner" is false under cross-fitting, because the repeats draw different fold partitions. Assert
  instead that the reported point equals the repeat rule applied to the per-repeat fits, or use an
  in-sample exact law where every repeat is identical.
- **N2.** The total-effect control's 500 fits ignoring `Z` need a group in the 5.2 table, for
  example `cde_total_4k` with its own seed stream.
- **N3.** Section 11 still lists questions the coordinator has answered (2 to 7). Record the answers
  there, and change 1.6, 3.1 and 5B.4 to match (R1; refuse the tools now with a follow-up row;
  follow-ups stay under P1; no primary, subject to R3). Question 1 stays open for Eric.
