# RM36 plan: shipped inference outputs without a registered study

Revision 2. This revision adopts the review in `RM36-plan-review.md`. The review disposition is at
the end of this file.

Worktree: `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm36` (branch `agent/beta-rm36`, at
`origin/main` 8ec68865). RM37 changes text only and merges to main first. The implementer merges
main into this branch before starting. All runtime numbers come from probes run in the worktree
venv (16 logical cores, i7-13620H, 31.7 GB RAM, Docker 29.8, image
`cleverly-tmle3-reference:ed72f8a` present). The probe scripts are outside the repo:
`%TEMP%/rm36_timing.py`, `%TEMP%/rm36_timing2.py` and `%TEMP%/rm36_design.py`.

---

## 1. Scope

### The row (docs/roadmap.md, remediation priority 0.2, details `#rm36-...`)

> Two shipped outputs publish intervals that no registered study measures.
> **Default simultaneous bands.** `TMLE`, `LTMLE` and `Inference` default to `simultaneous=True`.
> ... One registered study measures joint coverage: the `simultaneous_coverage` cells of the stacked
> arm-indexed missing-outcome CV-TMLE study ... Survival, competing-risk and multi-regimen fits still
> publish the band by default.
> **Baseline strata.** `strata=` reports stratum-specific arm means and contrasts, and stratified ATT,
> ATC and PAR. ... No registered study fits `strata=`.

| family | what a registered cell must measure |
| --- | --- |
| point-treatment arm vector and its contrasts | joint coverage of the band over the means and contrasts of a multi-arm fit, and a pointwise-joint control |
| longitudinal regimen means and contrasts | the same, over two or more regimens at one horizon |
| survival curve | joint coverage over every declared horizon of one regimen |
| competing-risk cumulative incidence | joint coverage over the causes and horizons of one fit |
| baseline strata | bias, coverage and standard-error calibration of each stratum estimate, and joint coverage across strata. `tmle3` `tmle_stratified` at the pinned `ed72f8a` is the comparator |

The work items, quoted:

1. "Declare each cell before any run: the law, the size, the budget, the margins and the reading
   rule. Reuse the joint-coverage cell of the arm-indexed study as the template."
2. "Add the cells to one existing study of each family. Each added cell changes its study's
   results, so regenerate each changed study once, after every cell is in place."
3. "For a family whose cell fails, decide one of two routes before the release, and record it on
   the method page: turn the default to `simultaneous=False` for that engine and shape, or keep the
   default and publish the red cell under `reporting` with an owner in Red-cell owners."

> **Acceptance:** every family in the table has a registered cell or a recorded default change. The
> evidence manifest and the validation grid name each cell.

This plan also measures three further shapes that ship a default band: DR-TMLE, clustered
cross-fitted TMLE, and deterministic regimes (decisions D2 and D3). It opens one tier-f roadmap row
for the shapes that stay unmeasured.

### Applicable Definition-of-done items

| item | how this PR meets it |
| --- | --- |
| "the estimand is registered and covered in both directions by the oracle and evidence gates in `tests/unit/test_registry.py`, with an evidence row naming which instruments check its influence curve and which mistakes none can see" | the stratum-conditional parameters are conditional aliases (`stratum_alias`) of registered stems, so they add no registry stem. This PR adds an entry in `evidence.md` "Estimator variants over registered targets" and a new exact-law witness. Today `tests/unit/test_stratified_targets.py` checks score blocks on a sample only |
| "every well-posed composition still refused has a pre-fit test pinning the refusal and message" | the strata page lists each strata refusal with its pinning test (checklist D7). This PR adds a test for any refusal that has none |
| "signs, masks, guards, and counterfactual blocks that can vanish at truth have a nonzero witness or deliberate-mutation control" | the stratum mask `I(S=s)/P_n(S=s)` and the within-stratum arm shares for ATT/ATC. The witnesses are the exact-law unit test with a perturbed initial Q and the `stratum_targeting_necessity` study cell |
| "reader-facing behavior, methodology, references, and evidence are updated" | evidence pages, validation grid, the inference page band section, the point-treatment strata paragraph, references |
| "every relevant check has run locally and GitHub Actions is green" | section 4, phase L |

The architecture-invariants item does not apply, because no `src/` change is planned. It applies
again if a defect fix touches `src/`.

### Shipped paths that publish a band by default

| path | code | default draws | builds a band when |
| --- | --- | --- | --- |
| `TMLE.fit`, and the subclasses `DRTMLE` and `CTMLE` | `src/cleverly/estimators/tmle.py:1514-1526` | `n_multiplier=1000`, rademacher, seed `random_state`, `cluster=data.cluster` | `simultaneous` is true, the fit has more than one estimate, and the status supplies inference. A fit with `repeats>1` refuses |
| `LTMLE._bands` | `src/cleverly/longitudinal/estimator.py:2440-2468` | `n_multiplier=2000` | the same rule |
| `Inference` (method objects) | `src/cleverly/methods.py:324` | `"auto"` resolves per engine | passes through |
| `CausalStudy` narrowing | `src/cleverly/study.py:1308-1330` (`_narrow_bands`) | the fit's settings | recomputes the band over the retained subset |
| construction | `src/cleverly/inference/multiplier.py:396` `simultaneous_bands` | | max-t over the centered curves. A ratio band is exponentiated from the log scale. Cluster codes route through `cluster_sums` (`multiplier.py:303`) |

The `CTMLE` selector and OAT paths are non-inferential, so they publish no band.

---

## 2. Study designs

### 2.0 Shared machinery (the arm-indexed template)

The template is `tests/studies/mar_arm_indexed_cvtmle_properties.py`: `_joint_rows` (lines 159-208)
and `simultaneous_coverage_verdicts` (lines 374-394). Each joint row records these values:

| column | value |
| --- | --- |
| `estimate` | the max-t statistic `max_j |psi_j - truth_j| / se_j`, on each estimand's inference scale |
| `truth` | 0 |
| `std_error` | the critical value that the intervals used |
| `covered` | positive row: every truth is inside the package's own band. Control row: every truth is inside the package's own pointwise interval |
| `rejected` | `not covered` |

The plan moves both functions into the framework under `tests/studies/evidence/`. The framework is
excluded from the module-hash list (`tests/unit/test_study_provenance.py:41`).

- `joint_coverage_rows(result, truth, names, *, label, replicate, n, requested, inference_scale,
  pointwise_critical)` goes in a new `tests/studies/evidence/simultaneous.py`. It asserts that
  `result.simultaneous is not None` and that `set(bands.bands) == set(names)`.
- `simultaneous_coverage_verdicts(summary, *, margins)` goes in `tests/studies/evidence/property_verdicts.py`.
- The arm-indexed study imports both. The move must be behavior-identical. A unit test recomputes
  that study's `properties.csv` from its committed `property-replicates.csv.gz` through the moved
  function and asserts an equal frame. The fast tier also recomputes it
  (`tests/unit/test_method_evidence.py:404`).
- Add a row to "Study module edits after a run" in `tests/canonical/provenance-revisions.md` for
  the edited arm-indexed study module. The `current` hash is the sha256 of the LF blob, from
  `git show :tests/studies/mar_arm_indexed_cvtmle_properties.py | sha256sum` after staging. Do not
  hash the CRLF working-tree file. The `omitted-variable-bound-se` rows are the CRLF precedent.
  Do not regenerate the arm-indexed study.
- Cell names are `<label>__simultaneous_band` (positive) and `<label>__pointwise_joint_control`
  (control). The existing entries `("simultaneous_coverage","simultaneous_band")` and
  `("simultaneous_coverage","pointwise_joint_control")` in `descriptions.py` then apply. Add a
  label description for each new `<label>`.
- Every joint fit uses the shipped defaults: `simultaneous=True`, the engine default
  `n_multiplier` (1000 point, 2000 sequential), `multiplier_kind="rademacher"`, and the study's
  `random_state`. Record these in each `CONFIGURATION["band_cells"]`, as the arm-indexed study does.
- Reuse rule. A cell can reuse an existing fit ("piggyback") only in a study with no
  `declared_cells()`. The seed-collision gate (`test_method_evidence.py:1315-1328`) keys on
  `(dgp.name, seed)` per property family, so a reused fit in a study that declares cells would
  collide. Where a cell reuses a fit, the only change is `simultaneous=True` on that fit. The band
  draws from its own seeded generator, so every pointwise number stays the same. The replay
  witness (phase F) proves this byte for byte.
- A study that has `declared_cells()`, or that gains one here, draws a dedicated batch. Its seeds
  are `stream_seed(STUDY, "property_sample", "simultaneous_coverage", <label>, r)`, and it
  exposes a `PropertyCell` whose `seed` is the stream root
  `stream_seed(STUDY, "property_sample", "simultaneous_coverage", <label>, 0)`. This follows the
  `clustered_tmle_properties.declared_cells` pattern. The label-keyed blake2b streams are disjoint
  from the integer-root streams that `run_cells` derives through `sample_seed_streams`
  (`tests/studies/evidence/properties.py:237-251`), because the two derive from different spawn
  keys.

### 2.1 Margins, reading rules and design numbers (declared now)

Every study keeps `Margins()` defaults: `alpha = 0.05`, `confidence_level = 0.99`,
`calibration_coverage_band = (0.92, 0.98)`.

| role | pass rule (unchanged from the template) |
| --- | --- |
| `simultaneous_band` (positive) | the 99% joint-coverage interval lies inside `[0.92, 0.98]` |
| `pointwise_joint_control` (control) | the 99% upper endpoint of joint coverage is below `0.95` |

Monte Carlo error near a coverage of 0.95:

| R | SE | 99% half-width | lowest true coverage that is expected to pass |
| ---: | ---: | ---: | ---: |
| 2,400 | 0.0044 | 0.011 | about 0.933 |
| 4,000 | 0.0034 | 0.009 | about 0.930 |
| 9,600 | 0.0022 | 0.006 | about 0.927 |

The design test `tests/unit/test_simultaneous_cell_design.py` commits the design numbers. For each
cell it computes the asymptotic pointwise joint coverage p0, the oracle band critical value, and
the control power at the declared R. It draws 2,000,000 standard normals at seed 20261002 to
evaluate `max |Z|` under the correlation matrix. It asserts a control power of at least 0.99.

Covariance source:

- **Exact.** For a finite-support law, the covariance comes from the law's EIF:
  `tests/discrete_law_longitudinal.py`, `tests/discrete_law_survival.py`,
  `tests/discrete_law_competing.py`, `tests/discrete_law.py` (deterministic regimes) and the new
  strata law.
- **Monte Carlo.** For a continuous-covariate law, the covariance comes from a declared seeded
  large-sample Monte Carlo of the analytic EIF at the true nuisances: N = 2,000,000 draws from the
  law's own sampler, seed 20261003. This applies to the multi-arm law (`multi_arm_common.law()`,
  arm logits in `W1..W3`), the DR-TMLE law (`canonical_drtmle`) and the clustered law. The
  clustered EIF is summed to the cluster level before the covariance is formed. The test states
  N and the seed in its docstring. Its own Monte Carlo SE on p0 at N = 2e6 is below 0.0003.

| cell | m | source | p0 | oracle c | control power |
| --- | ---: | --- | ---: | ---: | ---: |
| LTMLE end-of-study `regimens` (3 means + 2 contrasts) | 5 | exact | 0.8221 | 2.501 | > 0.9999 at R = 2,400 |
| survival `curve_always` (t = 1, 2) | 2 | exact | 0.9040 | 2.231 | > 0.9999 at R = 9,600 |
| survival `all_reported` | 10 (8 distinct) | exact | 0.7642 | 2.619 | > 0.9999 at R = 9,600 |
| competing `all_reported` (`horizons=(2,)`) | 10 | exact | 0.7576 | 2.644 | > 0.9999 at R = 9,600 |
| competing `curve_always` (2 causes x 2 horizons) | 4 | exact | 0.8364 | 2.459 | > 0.9999 at R = 2,400 |
| deterministic regimes `regimes` (2 regime means + contrast) | 3 | exact (provisional, see the note below) | 0.8792 | 2.338 | > 0.9999 at R = 4,000 |
| multi-arm `arms` | 9 | Monte Carlo | computed in the test | | >= 0.99 asserted |
| DR-TMLE `calibration` (`ey0`, `ey1`, `ate`) | 3 | Monte Carlo | computed in the test | | >= 0.99 asserted |
| clustered `cluster_robust` (`ey0`, `ey1`, `ate`) | 3 | Monte Carlo, cluster level | computed in the test | | >= 0.99 asserted |
| strata `strata` (in sample) and `crossfit_strata` | 24 / 12 | exact | computed in the test | | >= 0.99 asserted |

Deterministic-regime note: the provisional number used `tests/discrete_law.py`
`eif("ey_regime[never]")`, `eif("ey_regime[rule]")` and `eif("ate_regime[rule vs never]")`. The
test must confirm that the law's `rule` is the study's `Rule` (`canonical_deterministic_regimes.py:48-52`)
before it pins the number.

A three-estimate family with an exact contrast (`ate = ey1 - ey0`) has a singular covariance. The
multiplier and the design test both handle the singular case through an eigendecomposition.

### 2.2 Point-treatment arm vector: `canonical-multi-arm-tmle` (gated)

Files: `tests/studies/multi_arm_tmle_properties.py`, `tests/studies/canonical_multi_arm_tmle.py`
(`property_cells`), `tests/canonical/multi_arm_tmle3/`.

- Law: `multi_arm_properties.Sampler(effect=0.6)`. The truth is `multi_arm_common.truth_for`, the
  value the existing cells already publish.
- Fit: `TMLE` in sample, with the calibration cell's learners `oracle_outcome()` and
  `correct_treatment()`, `estimands=("ey","ate","rr","or")`, `reference="high"`, the study's
  `g_bounds`, and `simultaneous=True`. The family has 9 parameters: 3 means, 2 differences, 2 risk
  ratios and 2 odds ratios. The ratio bands are exponentiated, so the cell is also a nonzero
  witness for the log-scale branch.
- n = 2,000; R = 2,400. The cells are `arms__simultaneous_band` and `arms__pointwise_joint_control`.
- The batch is dedicated, because the `run_cells` path keeps one estimand per cell.
- Add `declared_cells()` to the module. It returns `cells()` plus the joint `PropertyCell` (dgp
  `Sampler()`, seed = the stream root, property `simultaneous_coverage`). The collision gate then
  sees the batch. Phase E checks that the existing cells keep their integer roots.
- Cost: under 0.05 CPU-hours.

### 2.3 Longitudinal regimens: `canonical-ltmle` (gated, no `declared_cells`)

- The cell reuses `interval_calibration/correctly_specified`: R = 2,400, n = 2,000, `CellMeans`
  learners. Thread a `simultaneous` keyword through `fit` and set it only for that cell.
- Family: `ey_regimen[never|always|treat_if_l2]`, `ate_regimen[always vs never]`,
  `ate_regimen[treat_if_l2 vs never]` (m = 5). The cells are `regimens__simultaneous_band` and
  `regimens__pointwise_joint_control`. The truth is `law.TRUTH`.

### 2.4 Survival curve: `canonical-ltmle-survival` (gated, no `declared_cells`)

- **Cell A, the family requirement.** A dedicated fit of
  `LTMLE({"always": law.REGIMEN_SPEC["always"]})` with the calibration learners. n = 2,000;
  R = 9,600; family `risk_regimen[always @ t=1|2]`. The cells are
  `curve_always__simultaneous_band` and `curve_always__pointwise_joint_control`.
- **Cell B, the band of a default three-regimen fit.** It reuses
  `interval_calibration/correctly_specified` (R = 9,600, n = 2,000). The family is every reported
  parameter (m = 10). The `always` and `continue_if_l2` plans agree at node one
  (`tests/discrete_law_survival.py:141-145`), so the t = 1 risks and their contrasts are two exact
  duplicate pairs and the effective dimension is 8. The page states this. The cells are
  `all_reported__*`.
- Known pressure: the committed `static_t2` pointwise coverage is 0.9276 to 0.9407 at n = 2,000.
  Section 5 covers a band that inherits this. Do not raise R or move n.
- The law has two horizons only (`HORIZONS = (1, 2)`). The page states this limit. X14 part (b)
  owns a band over the whole curve.
- Cost: about 0.15 CPU-hours.

### 2.5 Competing risk: `canonical-ltmle-competing` (gated, no `declared_cells`)

The calibration fit passes `horizons=(2,)` (`ltmle_competing_properties.py:162-175`). It therefore
reports 6 incidences and 4 contrasts.

- **Cell B, `all_reported__*`.** It reuses `interval_calibration/correctly_specified`
  (R = 9,600, n = 32,000). m = 10, p0 = 0.7576, c = 2.644.
- **Cell A, `curve_always__*`, the family requirement.** A dedicated fit of
  `LTMLE({"always": law.REGIMEN_SPEC["always"]}, horizons=(1, 2))` with the calibration learners.
  n = 32,000 (the calibration size); R = 2,400; family `cif_regimen[always, relapse|death @ t=1|2]`
  (m = 4, p0 = 0.8364, c = 2.459).
- `generate_for` and `summarize_for` are shared with `canonical-ltmle-competing-crossfit`
  (`ltmle_competing_crossfit_properties.py:135`). Add the keyword `joint_cells: bool = False`, and
  only the ordinary study passes `True`. The cross-fitted study's code path stays identical, so it
  is not regenerated. A fast test asserts that its committed cell set is unchanged.
- Cost: the calibration fit takes 0.24 s, and the multiplier at n = 32,000 with 2,000 draws adds
  about 0.3 s. Cell B adds about 0.8 CPU-hours over the committed fits. Cell A takes about
  2,400 x 0.6 s = 0.4 CPU-hours. The study totals about 2.7 CPU-hours.

### 2.6 DR-TMLE: `canonical-drtmle` (reporting, no `declared_cells`, not seed-repaired)

- `ESTIMANDS = ("ey0","ey1","ate")` (`canonical_drtmle.py:59`). `guard` is non-empty, so the band
  runs over the corrected curves. That is a distinct engine path.
- The cell reuses `interval_calibration/correctly_specified` (`drtmle_properties.py`: n = 3,000,
  R = 2,400, scenario `both_correct`). Add a `simultaneous` keyword to `fit_cleverly`
  (`canonical_drtmle.py:341-365`) with default `False`. Set it only for the calibration cell and
  emit the joint rows from `_property_replicate` for that cell.
- The cells are `calibration__simultaneous_band` and `calibration__pointwise_joint_control`.
- The replay witness (phase F) is a precondition. If any committed row moves, re-read the RM18
  diagnostics that read this study in this PR: `tests/diagnostics/rm18_one_sided_bias/` (its
  `double_robustness` rows) and `tests/diagnostics/rm18_boundary/`
  (`double_robust_contraction/treatment_correct_n1500`). Re-read the red-cell ledger too.
- Cost: 1.5 s per fit. About 9 CPU-hours for the whole property study, plus the R `drtmle` phase
  for 800 replications.

### 2.7 Clustered cross-fitted TMLE: `clustered-point-treatment-cv-tmle` (gated, has `declared_cells`)

- `fit_cleverly` already requests `("ey0","ey1","ate")` (`canonical_clustered_tmle.py:39, 209-230`)
  with `simultaneous=False`. The study declares cells, so the band cell takes a dedicated batch.
  It uses the same `fit_cleverly` with a `simultaneous` keyword, the same `PRIMARY_N` = 2,000
  (200 equal clusters of 10 rows, five grouped folds), and R = 2,400. Its seeds come from the
  label `simultaneous_coverage`/`cluster_robust`.
- The cells are `cluster_robust__simultaneous_band` and `cluster_robust__pointwise_joint_control`.
- This is the first repeated-sampling witness for the `cluster=` branch of the multiplier. The only
  other witness is `tests/unit/test_inference.py:972`.
- Extend `declared_cells()` with the joint cell (distinct seed root).
- Cost: 0.04 s per fit. Under 0.1 CPU-hours, plus the `lmtp` clustered R phase.

### 2.8 Deterministic regimes: `deterministic-regimes` (gated, no `declared_cells`)

- The cell reuses `interval_calibration` (`CALIBRATION_N` = 2,000, R = 4,000). The fit reports
  `ey_regime[never]`, `ey_regime[rule]` and `ate_regime[rule vs never]` (m = 3).
- `fit_regimes` (`regime_property_helpers.py:60-84`) is shared with `stochastic_regime_properties.py`.
  Add the keyword `simultaneous: bool = False`, which only the deterministic calibration cell sets.
  The stochastic study is not regenerated.
- The cells are `regimes__simultaneous_band` and `regimes__pointwise_joint_control`.
- Cost: under 0.1 CPU-hours, plus the `lmtp` regimes R phase.

### 2.9 Baseline strata: new study `canonical-stratified-tmle` (gated)

New files:

- `tests/studies/stratified_law.py`: the law and its exact oracle.
- `tests/studies/canonical_stratified_tmle.py`: the record, the draw and the fit.
- `tests/studies/stratified_tmle_properties.py`.
- `tests/canonical/tmle3_stratified/`: `README.md`, `__init__.py`, `regenerate.py`,
  `run_tmle3_stratified.R`.
- `docs/technical-reference/method-evidence/stratified-point-treatment-tmle.md`.

**Scientific claim.** A stratum-specific parameter is the marginal point-treatment result applied
inside each of a fixed number of baseline strata (the Eligibility step "finite partition"). The fit
fluctuates in one pooled step with one disjoint score block `I(S=s) H_s / P_n(S=s)` per stratum
(`TMLE._stratified_submodel`, `tmle.py:3500`). It embeds each stratum curve as
`I(S=s) D_s / P_n(S=s)` (`_stratum_estimates`, `tmle.py:4070`).

**Law (finite support, so the truth and the EIF covariance are exact).**

| piece | definition |
| --- | --- |
| stratum `V` | values 0, 1, 2 with probabilities 0.5, 0.3, 0.2 |
| covariate `W` given `V` | values 0, 1, 2; `P(W | V=0) = (0.5, 0.3, 0.2)`, `P(W | V=1) = (0.3, 0.4, 0.3)`, `P(W | V=2) = (0.2, 0.3, 0.5)` |
| treatment | `g = expit(-0.3 + 0.5 W - 0.4 V)`. Overlap is about 0.25 to 0.75 |
| outcome | `Q = expit(-0.8 + 0.7 A + 0.6 W + 0.6 V)`, binary `Y` |

- The strata are unequal on purpose, so the `n/n_s` embedding matters. The smallest stratum holds
  about 400 rows at n = 2,000.
- `V` enters both models linearly through its numeric code. An unpenalized main-terms GLM on
  `(A, W, V)` is therefore correct for both nuisances in both implementations.
- The stratum truths come from exact enumeration. They differ across strata through the
  nonlinearity and the stratum-specific `W` law. That difference is the nonzero witness that a
  stratum mix-up moves the answer.
- The implementer may change a coefficient only before the declaration commit, and only to meet a
  stated design condition: overlap, stratum truths at least 0.03 apart, or the control
  displacement below. Record the reason in the study module.

**Estimands.** For each stratum `s` in {0, 1, 2}: `ey[1]`, `ey[0]`, `ate`, `att`, `atc` and `par`.
The names come from `stratum_alias`; confirm the exact alias in the smoke run. The fit also reports
the marginal parameters. The exact per-stratum EIF SDs feed `StudyRecord.efficiency_bounds`. The
ATT and ATC SDs use the within-stratum arm shares, and the exact-law witness asserts the same
curves, so one derivation serves both.

**Primary paired scenario `stratified_binary` (against tmle3).**

| side | setting |
| --- | --- |
| design | PRIMARY_N = 2,000; PRIMARY_REPLICATES = 1,000 |
| subject | `TMLE(cross_fit=False, estimands=("ey","ate"), simultaneous=False, ...)` with the GLM pair that `canonical-tmle` uses |
| paired estimands | `ey[1]`, `ey[0]` and `ate` per stratum (9) |
| reference, stage TSM | `tmle_stratified(tmle_TSM_all(), base_estimate = FALSE)`, which gives the six arm means. `Param_TSM$estimates` enumerates the counterfactual tasks on the task it receives, so it is safe on a subset |
| reference, stage ATE | `tmle_stratified(tmle_ATE(1, 0), base_estimate = FALSE)`, which gives the three contrasts. `tmle3_Spec_ATE$make_params` returns `Param_ATE` only |
| reference learners | `Lrnr_glm` for `A` and `Y`, `strata_variable = "V"` |
| image | `cleverly-tmle3-reference:ed72f8a`, with a mounted runner as `multi_arm_tmle3` does: `Reference(image=..., runner="tmle3_stratified/run_tmle3_stratified.R", mount_runner=True, extra_files=("study_harness.R",), build_context=tests/canonical/tmle3, runner_root=tests/canonical)` |

- The two reference stages follow `tests/canonical/tmle3/run_tmle3.R:89-94`.
- The page records a declared difference. The tmle3 ATE stage fluctuates one column per stratum.
  The `cleverly` fit with `estimands=("ey","ate")` uses the two-arm-column mean group. The
  canonical point-treatment row already pairs these two conventions.
- `base_estimate = FALSE` is required, because the marginal clever covariate is the sum of the
  stratum columns and would make a collinear design.

**Declared excluded comparisons (no pairing; each is measured against exact truth in the property
cells).**

| estimand | reason |
| --- | --- |
| ATT, ATC | (a) `Param_ATT$estimates` reads `self$cf_likelihood_treatment$cf_tasks[[1]]`, the counterfactual of the training task, and does not enumerate on the task that it receives. On a stratum subset, `EY1`, `EY0` and `pA1` are then full-length vectors against a subset-length `Y`, and `psi` is the marginal ATT. (b) `Param_ATT$update_nodes` includes the `A` node, with `CY` centered at the marginal `psi`, and `cleverly` does not fluctuate `A` |
| PAR | tmle3 `Param_PAR` has not been verified as safe on a subset at `ed72f8a` |

**Property cells (subject only, against exact truth).** The seeds are
`stream_seed(STUDY, "property_sample", <family>, <cell or pair key>, r)`. The new record takes
`seed` and `resampling_seed` constants that the collision tests accept. The module exposes
`declared_cells()` for every family.

| family | cells | n | R | learners | rule |
| --- | --- | ---: | ---: | --- | --- |
| `interval_calibration` | `<s>_<estimand>__correctly_specified` (18), with the `calibration_controls` shrunken-SE and noise controls | 2,000 | 2,400 | correct GLMs, in sample | the framework calibration rule, including the efficiency ratios |
| `simultaneous_coverage` | `strata__simultaneous_band` and `strata__pointwise_joint_control`. Same fits with `simultaneous=True`. The band covers all 24 reported parameters (6 marginal + 18 stratum) | 2,000 | 2,400 | the same | section 2.1 |
| `interval_calibration` (the default cross-fitted path) | `<s>_ate__crossfitted` (3) and their shrunken-SE controls | 2,000 | 2,400 | correct GLMs, `cross_fit=True` defaults (`n_folds=10`, pooled targeting), `estimands=("ey","ate")` | the calibration rule |
| `simultaneous_coverage` (cross-fitted) | `crossfit_strata__simultaneous_band` and `crossfit_strata__pointwise_joint_control`. Same cross-fitted fits; the band covers the 3 marginal and 9 stratum parameters of `("ey","ate")` (m = 12) | 2,000 | 2,400 | the same | section 2.1 |
| `double_robustness` | `<s>_ate__{both_correct,outcome_correct,treatment_correct}` (positive) and `<s>_ate__both_wrong` (control). A wrong model is intercept-only | 2,000 | 1,200 | GLMs | the framework double-robustness rule |
| `stratum_targeting_necessity` | `<s>_ate__stratified` (positive) and `<s>_ate__marginal_fluctuation` (control), on the same draws | 2,000 | 1,200 | `Q` on `(A, W)` only (it omits `V`), correct `g` | positive: bias inside the margin. Control: displacement of at least 0.25 empirical SD |

The marginal-fluctuation control is written longhand, as `ltmle_properties.untargeted` is. It fits
the same `Q`, solves one marginal logistic fluctuation for each arm with `A/g` and `(1-A)/(1-g)`,
and then averages the targeted predictions inside each stratum. The design test computes the
control's large-n displacement on the exact law and asserts at least 1 SD at n = 2,000 in every
stratum.

The R4 check stays in the smoke run. `second_moment` arises only for the missing-outcome
natural-course group under `cross_fit` (`tmle.py:4047`, `_is_natural_course` at line 232), so it
is not expected to fire here.

Cost: an in-sample fit takes about 0.1 to 0.3 s and a cross-fitted fit about 1 to 2 s. The Python
properties take about 2 CPU-hours. The two-stage tmle3 reference takes about 4 to 6 s per
replication, so 1,000 replications on 8 workers take about 10 to 15 minutes.

**Registration.**

| field | value |
| --- | --- |
| `name` | "ordinary point-treatment TMLE with baseline strata" |
| `slug` | `canonical-stratified-tmle` |
| `artifacts` | `tests/canonical/tmle3_stratified` |
| `scenarios` | `{"stratified_binary": (the 9 names)}` |
| `margins` | `Margins()` |
| `implementation` / `reference` | `cleverly-stratified-tmle` / `tmle3-stratified` |
| `modules` | the law, runner and properties modules, plus the framework modules that the arm-indexed record lists |
| other | `property_cells`, exact `efficiency_bounds`, `publication_policy="gated"` |

Add the record to `registry.registered()` after `CANONICAL_MULTI_ARM_TMLE`.

---

## 3. Compute budget

Per-fit CPU times were measured in the worktree venv with threads pinned to 1.

| # | study | property CPU (existing + new) | primary Python CPU | reference phase (R) |
| ---: | --- | ---: | ---: | --- |
| 1 | `canonical-multi-arm-tmle` | 0.02 + 0.05 h | 0.04 h | tmle3, 800 reps |
| 2 | `deterministic-regimes` | under 0.2 h | 0.05 h | `lmtp` regimes, 800 reps |
| 3 | `clustered-point-treatment-cv-tmle` | under 0.2 h | about 0.05 h | `lmtp` clustered, 800 reps |
| 4 | `canonical-stratified-tmle` (new) | about 2 h | under 0.02 h | tmle3 with 2 stages, 1,000 reps |
| 5 | `canonical-ltmle` | 0.21 + 0.05 h | 0.06 h | R `ltmle`, 1,600 reps |
| 6 | `canonical-ltmle-survival` | 0.20 + 0.15 h | 0.06 h | R `ltmle`, 1,600 reps |
| 7 | `canonical-ltmle-competing` | 0.90 + 1.2 h | 0.06 h | R `lmtp`, 1,600 reps |
| 8 | `canonical-drtmle` | about 9 h | about 0.35 h (800 x 1.5 s) | R `drtmle`, 800 reps |

The Python wall time assumes 16 workers at about 80% efficiency.

| study # | Python wall |
| --- | --- |
| 1 to 6 | under 15 minutes each |
| 7 | about 12 minutes |
| 8 | about 45 minutes |

The R phases are not timed. The plan budgets 10 to 40 minutes each, so the total is about 4 to 5
hours wall for one sequential pass. A red-cell re-run (section 5) repeats one study. The worst case
is DR-TMLE at about 1.3 hours, or competing at about 0.6 hours (2.7 CPU-hours plus the `lmtp`
phase).

Commands. Run one study at a time, from the worktree root, with the worktree venv and `PYTHONPATH`
unset. Do not run two studies at once, and do not run the fast suite beside a run. Order the
studies cheapest first, so a harness defect surfaces early:

```
.venv/Scripts/python.exe -c "import cleverly; print(cleverly.__file__)"   # must be under the worktree
.venv/Scripts/python.exe -m tests.canonical.multi_arm_tmle3.regenerate --jobs 16
.venv/Scripts/python.exe -m tests.canonical.lmtp_regimes.regenerate --jobs 16
.venv/Scripts/python.exe -m tests.canonical.lmtp_clustered_tmle.regenerate --jobs 16
.venv/Scripts/python.exe -m tests.canonical.tmle3_stratified.regenerate --jobs 16 --reference-jobs 8
.venv/Scripts/python.exe -m tests.canonical.ltmle.regenerate --jobs 16
.venv/Scripts/python.exe -m tests.canonical.ltmle_survival.regenerate --jobs 16
.venv/Scripts/python.exe -m tests.canonical.lmtp_ltmle_competing.regenerate --jobs 16
.venv/Scripts/python.exe -m tests.canonical.drtmle.regenerate --jobs 16
```

Confirm each module path from its README before the run. The `drtmle` README uses a script form.

- The driver runs the Python phase and then the reference phase, so one layer holds the cores at a
  time.
- tmle3 runs with `--reference-jobs 8`, because 16 forked R workers were OOM-killed before. Check
  the Docker memory limit first.
- Write each log with `Tee-Object` to a file outside the repo. Do not pipe a run into `tail`.
- Never pass `--allow-failures` to a declared run.

---

## 4. Ordered checklist

### A. Branch hygiene
- [ ] A1. Run `git merge origin/main` (RM37 merged) before any edit.
- [ ] A2. Assert that `cleverly.__file__` is under the worktree in every shell that runs studies.

### B. Shared harness
- [ ] B1. Add `joint_coverage_rows` (`tests/studies/evidence/simultaneous.py`) and
      `simultaneous_coverage_verdicts` (`property_verdicts.py`). Point the arm-indexed study at them.
- [ ] B2. Unit test: recompute the arm-indexed `properties.csv` from its committed
      `property-replicates.csv.gz` through the moved function, and assert an equal frame with
      `float_precision="round_trip"`.
- [ ] B3. Unit test of the helper on a synthetic two-estimate result: band covered and control not
      covered. Add a ratio estimand whose truth is inside the exponentiated band but outside
      `psi +- c*se` on the natural scale. This is the scale witness.
- [ ] B4. Add the row in `provenance-revisions.md` with the LF-blob sha256
      (`git show :<path> | sha256sum`).

### C. Joint cells in existing studies
- [ ] C1. Multi-arm TMLE: the dedicated batch, `declared_cells()`, `property_cells`, the label
      description, the wiring of `generate_property_rows` and `summarize_properties`, and a smoke
      function.
- [ ] C2. LTMLE end-of-study: reuse the calibration fit (2.3).
- [ ] C3. Survival: cells A and B (2.4).
- [ ] C4. Competing: cells A and B with the `joint_cells` keyword (2.5).
- [ ] C5. DR-TMLE: reuse the calibration fit through a `simultaneous` keyword (2.6).
- [ ] C6. Clustered: the dedicated batch and the `declared_cells()` extension (2.7).
- [ ] C7. Deterministic regimes: reuse the calibration fit through the `fit_regimes` keyword (2.8).
- [ ] C8. Each `CONFIGURATION["band_cells"]` text. Keep `simultaneous_intervals: False` for the
      primary fits.

### D. Strata study
- [ ] D1. `stratified_law.py`: the law, exact truths, exact EIFs with the within-stratum shares,
      efficiency SDs, and the sampler.
- [ ] D2. The runner module and `StudyRecord`; the `registry.registered()` entry.
- [ ] D3. `run_tmle3_stratified.R`, with the two stages per replication (TSM and ATE).
  - Map `strata_i` back to the `V` labels.
  - Assert that each row's nonzero weight column matches its own `V`. `get_strata_weights` merges
    with `sort = FALSE` and indexes by `.I`, so check the row order instead of assuming it.
  - Emit `ey[1]`, `ey[0]` and `ate` per stratum (9 rows per replication), with tmle3's `se` and
    Wald limits.
- [ ] D4. The properties module (2.9 tables), including the longhand marginal-fluctuation control
      and `declared_cells()`.
- [ ] D5. `descriptions.py` entries for every new scenario, estimand alias, family
      (`stratum_targeting_necessity`) and cell. Add rendering in `document.py` if the generic path
      does not cover the new family.
- [ ] D6. Exact-law witness `tests/unit/test_stratified_influence_exact.py`. At the exact law with a
      perturbed initial `Q` (a nonzero fluctuation), each stratum curve must equal the analytic
      `I(V=s) D_s / P(V=s)`, with the ATT and ATC curves on the within-stratum shares. Two mutation
      controls must each fail the test: the marginal arm share in the ATT/ATC block, and `P(V=s)`
      replaced by 1.
- [ ] D7. List the strata refusals with their pinning tests:

      | refusal | code | pinning test |
      | --- | --- | --- |
      | `cv_evaluation` or fold targeting | `tmle.py:1316` | `test_refusals_before_the_nuisance_fit.py`, `test_stratified_targets.py` |
      | DR-TMLE `guard` | `tmle.py:347` | the same two files |
      | incremental and non-identity or continuous MSM | `tmle.py:376-425` | the same two files |
      | the `PointTreatment` audited-result refusal | `tmle.py:1903` | the same two files |

      Confirm each test by grep, and cite `test_refusals_before_the_nuisance_fit.py:502` where it
      applies. Add a pre-fit test with the message for any refusal that has none.

### E. Fast-tier tests
- [ ] E1. `tests/unit/test_simultaneous_cell_design.py` (section 2.1): exact and Monte Carlo
      covariances with the stated N and seeds, the pinned p0 and critical value per cell, control
      power of at least 0.99 at the declared R, and the strata displacement of at least 1 SD.
- [ ] E2. The competing cross-fitted and stochastic-regime studies keep their declared cells, and
      neither passes `simultaneous=True`.
- [ ] E3. The multi-arm and clustered `declared_cells()` pass the collision gate. The existing
      multi-arm cells keep their integer roots.
- [ ] E4. Run `ruff format`, `ruff check`, mypy, and `pytest -q -n auto --dist loadgroup`. Record
      the artifact tests of the eight studies that fail until the run.

### F. Smoke and replay (disposable, outside the repo)
- [ ] F1. For each study, run
      `--replicates 4 --n 500 --skip-properties --allow-failures --output %TEMP%/rm36-smoke-<slug>`.
      Use the study's own minimum `n` where 500 is invalid, for example the clustered study. For
      the strata study, check 9 reference rows per replication, the row alignment, and the names.
- [ ] F2. Fit one replication of every new cell through each smoke function. Confirm that
      `result.simultaneous` exists, that the band covers exactly the reported names, and that no
      banded estimate declares `covariance_rule="second_moment"`.
- [ ] F3. Replay witness, which is mandatory. Refit the first 5 replications of every existing
      property cell of the seven existing studies with the edited code. Compare with the committed
      `property-replicates.csv.gz` (`float_precision="round_trip"`), including the calibration rows
      that a cell reuses. All four longitudinal or multi-arm manifests record
      `cleverly_worktree_clean: false`, so this replay is the only reproducibility evidence.
      - If a row differs, stop and find the cause.
      - A stale study still gets one complete regeneration here, and the PR names the moved
        artifacts.
      - For DR-TMLE, a move also triggers a re-read of the RM18 diagnostics and the ledger (2.6).
- [ ] F4. Do not read a new-cell verdict from a smoke run. The driver skips properties on a count
      that is not the declared one.

### G. Declaration commit
- [ ] G1. Commit the laws, cells, budgets, margins, seeds, learners, policies, the design test and
      section 5 of this plan. Write section 5 as text in each changed study module's docstring.
      Push the branch. This commit is the pre-registration proof.

### H. Full run (once, last)
- [ ] H1. Run the eight commands in section 3 in sequence on a clean committed tree.
- [ ] H2. If a gated run refuses, follow section 5 before any re-run.

### I. Artifacts
- [ ] I1. `git ls-files --eol tests/canonical/<dirs>` shows `lf` for every text artifact. The
      manifest sha256 values match the committed bytes (the fast tier checks this).
- [ ] I2. For each existing study, list which artifacts stayed byte-identical (expected:
      `replicates.csv.gz`, `summary.csv`, `equivalence.csv` and `performance-tests.csv`) and which
      moved (`property-replicates.csv.gz`, `properties.csv` and `manifest.json`).

### J. Documentation
- [ ] J1. Run `python -m tests.studies.evidence.document`.
- [ ] J2. Write the new page `stratified-point-treatment-tmle.md`:
  - the claim, the base result and the finite-partition step, and the law;
  - the comparator, its two stages, and the declared ATE convention difference;
  - the excluded comparisons, with reasons (a) and (b) and the PAR reason. Do not cite the
    denominator argument;
  - the measured-values table (claims) and the refusals with their tests;
  - the limitations: binary treatment and outcome, three strata, GLM learners, no weights,
    clusters, missing outcomes, repeats or multi-arm treatment.
- [ ] J3. In `validation-grid.md`, add the new row, and update the property counts and limitation
      cells of the seven changed rows. Add the entry and the toctree line in
      `method-evidence/index.md`.
- [ ] J4. Ordinary survival and competing pages: replace the limitation "does not validate a
      simultaneous band" (`ordinary-survival-curve-longitudinal-tmle.md:231`) with the measured
      reading, the two-horizon limit and the duplicate pairs. Keep the limitation on the
      cross-fitted sibling pages (`cross-fitted-survival-curve-longitudinal-tmle.md:236`,
      `cross-fitted-competing-risk-longitudinal-tmle.md:229`). Update
      `ordinary-multi-arm-tmle.md:114`, and the DR-TMLE, clustered and regime pages.
- [ ] J5. `inference.md` "Simultaneous bands": a table of each registered joint cell (study, shape,
      m, R, n), a table of the unmeasured shapes with a link to the new roadmap row, and a statement
      of the fixed multiplier seed (R5).
- [ ] J6. `point-treatment-tmle.md` "Weights, strata, and clusters": link the strata study and
      extend the evidence table.
- [ ] J7. `evidence.md` "Estimator variants over registered targets": the stratum-conditional
      parameters, their instruments and their blind spots.
- [ ] J8. `references.md`: the tmle3 `tmle_stratified` locator at `ed72f8a`. Keep the "standard
      consequence" wording of the band entry and add the evidence pointer.
- [ ] J9. Apply the STE rules. Run `python -m tests.prose`, review each finding, run `--update`,
      and judge each retained finding in `tests/prose-report.md`.

### K. Roadmap
- [ ] K1. Delete the RM36 row and the `### RM36` details section.
- [ ] K2. Add a tier-f row (the next unused ID, expected RM38) with its details section: "Default
      simultaneous bands of the unmeasured shapes". It lists point and longitudinal MSM
      coefficients, shift grids, incremental grids, weighted fits, missing-outcome fits other than
      the arm-indexed study, CDE, categorical regimens, the cross-fitted longitudinal siblings, and
      multi-arm DR-TMLE. Each needs a registered joint cell or a recorded default change.
      Acceptance: the same as RM36. Set tier `f` to that row. Keep the remediation table with this
      one row.
- [ ] K3. X8 dependency (line 88): replace "RM36" with a link to the strata study.
- [ ] K4. X14 (line 530): replace the RM36 sentence with "Part (b) supplies a one-step band over
      the whole curve. The [survival-curve study](...) measures the band of the shipped per-horizon
      curve."
- [ ] K5. `grep -rn "RM36"` over the repo returns nothing. Do not name a row ID in code comments.
- [ ] K6. If a red cell is published, add its owner row in Red-cell owners and its ledger row.

### L. Checks
- [ ] L1. Run `ruff format .`, `ruff check .`, mypy as configured, the fast suite,
      `python -m tests.prose` and `nox -s docs`. Record the regenerated studies, their commands and
      the moved artifacts in the PR.

---

## 5. If a cell is red

This section is declared now, before any run.

1. **No remedy that buys a pass.** Do not raise a budget, move a margin, or change the law,
   learner, n, seed, `n_multiplier` or multiplier kind after a verdict is seen. The design test fixed
   each control's discrimination, so it is not re-declared either.
2. **A refused run's artifacts.** The driver writes every artifact and the manifest before the gate
   raises (`tests/canonical/regenerate.py:425-477`).
   - Copy the refused artifacts to a scratch directory outside the repo for the diagnostic read.
     Then revert the study directory with `git checkout -- tests/canonical/<dir>`.
   - Only the declared diagnostic read (step 3) inspects the copies. Nothing else reads them.
3. **Diagnose before choosing a route.** For a red band cell, compute the oracle band
   `psi_j +- c* se_j` for each replication, where `c*` is the design-test critical value. Compute
   its joint coverage on the same rows, then read the result:

   | finding | reading | action |
   | --- | --- | --- |
   | the oracle band covers and the package band does not | the multiplier critical value is the cause | look for a defect in `simultaneous_bands` or `multiplier_critical_value` (centering, scale, cluster sums, block). Fix a defect in this PR, add its unit witness, and regenerate every affected study once under the same declarations |
   | both bands under-cover, and the family's pointwise calibration sits at the lower edge (as survival `static_t2` does) | a finite-sample shortfall in the pointwise SE that carries into the band | go to step 4 |

4. **Route.** Record the route on the method page.
   - **A finite-sample reading with no defect.** Keep the default.
     - Commit `publication_policy="reporting"` for that study first.
     - Re-run that study once with the same seeds and no `--allow-failures`. The re-run must
       reproduce the refused run's artifacts hash for hash, except `manifest.json`, whose policy
       field differs. Verify this against the scratch copies.
     - Publish the red cell, and add a Red-cell owners row and a ledger row. The owner is X14 for
       the survival curve. For any other family, the owner is a new owner id whose acceptance is
       "a registered band cell that passes at the declared budget".
   - **A structural shortfall that is not a defect and does not contract.** The multiplier band is
     not valid for that shape at practical n. Turn the default to `simultaneous=False` for that
     engine and shape. Keep the cell published under `reporting` (same re-run procedure) as the
     evidence for the change. Update the API docstring and the inference page.
   - **DR-TMLE.** That study is already `reporting`, so a red cell publishes without a refusal. It
     takes the same diagnostic and an owner row. The `RM18-boundary` or `RM18-one-sided-bias` owner
     row is extended if the diagnostic attributes it to the same cause.
5. **Strata cells.** A red strata calibration or comparator cell follows the same rule. A
   stratum-alignment or embedding bug in `cleverly` is a defect: fix it, add a witness, and
   regenerate.

---

## 6. Risks and decisions

All open questions are resolved:

| item | decision |
| --- | --- |
| D1 scope | the five families, with the dedicated competing cell (2.5) and the survival curve cell (2.4) |
| D2 DR-TMLE | measured in `canonical-drtmle` (2.6), with the replay precondition. Multi-arm DR-TMLE is not used: its artifacts are a targeted seed repair and its calibration cell is red (RM18-boundary). It is listed in the new tier-f row |
| D3 other shapes | clustered (2.7) and deterministic regimes (2.8) measured. The rest go to the inference page table and one new tier-f roadmap row (K2) |
| D4 stratified ATT/ATC/PAR pairing | excluded, with the reasons (a) and (b) and the PAR reason (2.9) |
| D5 cross-fitted strata comparator | pair the in-sample fit only. The default cross-fitted path takes subject cells with a declared family (2.9) |

Remaining risks:

| id | risk | handling |
| --- | --- | --- |
| R1 | stale committed studies. `canonical-multi-arm-tmle` was last run at `14a54274` (2026-08-27), the longitudinal studies at `c355a275`, and DR-TMLE at `7f479ec4`. Each manifest records a worktree that was not clean | the mandatory replay witness (F3) |
| R2 | the survival band sits near the margin (2.4) | section 5 |
| R3 | tmle3 row alignment | the runner asserts it on every replication. A misalignment is a comparator defect: work around it in the runner (sort by `V` and keep a row id) and record it on the page |
| R4 | `second_moment` on a banded estimate | a smoke check; not expected (2.9) |
| R5 | fixed multiplier seed. Every fit uses one seed, so all replications at one n share one multiplier sign matrix, and the band's Monte Carlo error is correlated across replications | this is the shipped behavior, so the cells measure it as shipped. The inference page states it |
| R6 | memory in the tmle3 phase | `--reference-jobs 8`. The harness fails on a dropped `mclapply` worker |
| R7 | later rows move these studies | X14 adds a new estimator and X22 keeps its defaults bit-identical, so no later beta row is expected to force a second run |

---

## Review disposition

Every finding in `RM36-plan-review.md` is adopted. No finding is rejected.

| finding | disposition | where |
| --- | --- | --- |
| 1 competing sizing | adopted. Verified `horizons=(2,)` at `ltmle_competing_properties.py:167`. The cell reusing the calibration fit is recomputed (m = 10, p0 = 0.7576, c = 2.644). The dedicated `curve_always` fit uses `horizons=(1, 2)`, n = 32,000, R = 2,400 (m = 4, p0 = 0.8364, c = 2.459) | 2.1, 2.5 |
| 2 tmle3 ATE spec | adopted. The reference runs two stages, TSM and ATE | 2.9, D3, F1 |
| 3 ATT/ATC reason | adopted. Reasons (a) and (b); PAR is unverified as safe on a subset; the denominator argument is removed | 2.9, J2 |
| 4 DR-TMLE | adopted, with the replay precondition. Verified `ESTIMANDS` at `canonical_drtmle.py:59`, `simultaneous=False` at line 365, and that it is absent from the seed-repair list. The review names `rm18_boundary` only. Per the roadmap's Red-cell owners table, `rm18_one_sided_bias` also reads this study (`double_robustness` cells). Both are named | 2.6, 5 |
| 5 other shapes | adopted. Clustered gets a dedicated batch, because its `declared_cells()` would collide on a reused fit. Deterministic regimes reuse the calibration fit through a `fit_regimes` keyword (verified 3 reported parameters). One tier-f row lists the rest | 2.7, 2.8, K2 |
| 6 refused-run artifacts | adopted. Scratch copy, revert, diagnostic-only read, hash-identical reporting re-run, policy commit first, never `--allow-failures`. Re-run costs are in section 3 | 5, 3 |
| 7 `declared_cells()` | adopted. `multi_arm_tmle_properties` gains `declared_cells()`, and the clustered and strata modules expose theirs. Stream disjointness is stated | 2.0, 2.2, E3 |
| 8 Monte Carlo covariance | adopted. N = 2,000,000, seed 20261003, for the multi-arm, DR-TMLE and clustered laws. The strata law is finite-support and exact | 2.1 |
| 9 provenance nuances | adopted. LF-blob sha256, and the test recomputes `properties.csv` | 2.0, B2, B4 |
| 10 survival duplicates and wording | adopted | 2.4, J4 |
| 11 cross-fitted strata family | adopted. `estimands=("ey","ate")` gives a band family of m = 12 | 2.9 |
| 12 refusal pinning tests | adopted | D7 |
| 13 efficiency bounds with conditional shares | adopted | 2.9, D1, D6 |
| 14 compute | adopted. Recomputed to about 4 to 5 hours wall with eight studies; the replay is mandatory | 3, F3 |
| 15 decisions table | adopted | 6 |

---

## Amendment (orchestrator, 2026-10-02): measure every remaining shipped default band shape

The orchestrator overrides K2: **no new remediation row (RM38).** Every remaining shipped default
simultaneous-band shape is measured in this PR. A shape that cannot be measured without a new
design of more than 2 extra CPU-hours is reported to the orchestrator instead of a roadmap row.

### A1. Route: one new unpaired study with dedicated batches

Reusing an existing calibration fit ("piggyback") forces a full regeneration of the host study:
every property family, and the R reference phase. For the remaining shapes that costs far more
than a dedicated batch, and it re-exposes about twenty stale studies (most manifests record a
dirty worktree) to unrelated moves. So the remaining shapes go into **one new registered study**
with dedicated batches that reuse each source study's law, sampler, truth oracle and *subject fit
function* unchanged (only `simultaneous=True` is passed, through a new keyword whose default is
`False`). Measured per-fit cost (probe `%TEMP%/rm36_probe_shapes.py`, one thread) makes the whole
study about 4 CPU-hours.

| field | value |
| --- | --- |
| slug | `default-simultaneous-bands` |
| name | "default simultaneous bands across shipped fit shapes" |
| modules | `tests/studies/default_bands.py` (record, primary), `tests/studies/default_band_properties.py` |
| artifacts | `tests/canonical/default_bands/` (no reference; empty equivalence) |
| document | `docs/technical-reference/method-evidence/default-simultaneous-bands.md` |
| primary scenario | `default_fit`: the literal shipped `TMLE()` defaults (`cross_fit=True`, 10 folds, pooled, default estimands, default band) with main-terms logistic learners on the `canonical-tmle` binary law; n = 1,000; R = 1,000; pointwise truth gates |
| property family | `simultaneous_coverage` only: `<label>__simultaneous_band` and `<label>__pointwise_joint_control` per shape, section 2.1 rule |
| seeds | `stream_seed(STUDY, "property_sample", "simultaneous_coverage", <label>, r)`, drawn through the source study's own `draw_from_seed` |
| policy | `reporting`, declared now. Reason: three shapes carry a pointwise calibration cell that is already red under an RM18 owner (weighted LTMLE ordinary and cross-fitted static calibration, multi-arm DR-TMLE calibration). Section 5 still applies to every red cell: diagnosis, route, owner row |
| `declared_cells()` | yes; one `PropertyCell` per joint cell with a zero-truth joint law, so the truth-binding gate reads it |

### A2. Shapes measured in the new study

Each shape is the source study's subject fit (`fit_cleverly`) at the source study's primary law
and primary n, with the shipped default band (engine-default `n_multiplier`, rademacher, the
subject fit's `random_state`). The band family is every estimate the fit reports.

| label | source study | shape | m | n |
| --- | --- | --- | ---: | ---: |
| `default_fit` | primary scenario of this study | shipped `TMLE()` defaults, cross-fitted, 7 default binary estimands | 7 | 1,000 |
| `ordinary_binary` | `canonical-tmle` | in-sample TMLE, ten estimands incl. `rr`/`or` (log band) and `paf` (fraction scale) | 10 | 1,000 |
| `fold_evaluated` | `fold-evaluated-cvtmle` | `cv_evaluation=True`: cross-validated variance beside globally centred multiplier draws | 5 | 1,000 |
| `weighted` | `weighted-tmle` | fixed observation weights, ratios | 5 | 2,000 |
| `learned_weighted` | `learned-weighted-tmle` | weighted, linear fluctuation | 3 | 2,000 |
| `missing_outcome` | `mar-tmle` | missing outcome | 3 | 2,000 |
| `missing_outcome_drtmle` | `mar-drtmle` | DR-TMLE with missing outcome | 3 | 2,000 |
| `drtmle` | `canonical-drtmle` (scenario `both_correct`) | cross-fitted DR-TMLE, corrected curves | 3 | 3,000 |
| `multi_arm_drtmle` | `canonical-multi-arm-drtmle` | multi-arm DR-TMLE, ratios | 9 | 2,000 |
| `cde_z0`, `cde_z1` | `cde-tmle` | one band per intermediate level, from one fit | 5 each | 2,000 |
| `point_msm` | `point-msm` | point MSM coefficients | 3 | 2,000 |
| `clustered` | `clustered-tmle` | grouped cross-fit, cluster multipliers | 3 | 2,000 |
| `shift_grid` | `shift-policies` | shift grid with contrasts | 5 | 2,000 |
| `incremental_grid` | `incremental-interventions` | incremental odds grid with contrasts | 5 | 2,000 |
| `stochastic_regimes` | `stochastic-regimes` | known stochastic regime | 3 | 2,000 |
| `deterministic_regimes` | `deterministic-regimes` | dynamic rule | 3 | 2,000 |
| `ltmle_crossfit` | `canonical-ltmle-crossfit` | cross-fitted end-of-study regimens | 5 | 2,000 |
| `survival_crossfit` | `canonical-ltmle-survival-crossfit` | cross-fitted survival curve, two exact duplicate pairs | 10 | 2,000 |
| `competing_crossfit` | `canonical-ltmle-competing-crossfit` | cross-fitted cumulative incidence over all horizons, four exact duplicates | 20 | 4,000 |
| `weighted_ltmle` | `weighted-ltmle` | weighted end-of-study regimens | 5 | 2,000 |
| `weighted_ltmle_crossfit` | `weighted-ltmle-crossfit` | the same, cross-fitted | 5 | 2,000 |
| `categorical_ltmle` | `canonical-categorical-ltmle` | five categorical regimens | 9 | 2,000 |
| `categorical_ltmle_crossfit` | `canonical-categorical-ltmle-crossfit` | the same, cross-fitted | 9 | 2,000 |
| `longitudinal_msm` | `longitudinal-msm` | longitudinal MSM coefficients | 2 | 2,500 |

**R per cell.** R = 2,400 unless the design computation finds control power below 0.99 at 2,400;
then the smallest of 4,000 or 9,600 that reaches 0.99. A shape whose control cannot reach 0.99 at
9,600 keeps only its positive cell, and the page states the reason (the family is close to
collinear, so the band and the pointwise intervals nearly coincide). The values are fixed in the
declaration commit, before any run.

**Design covariance for these shapes.** Monte Carlo: the empirical covariance of the reported
influence curves from one subject fit at a declared large n through the source sampler at a
declared seed, then 2,000,000 normal draws at seed 20261002 for p0, the oracle critical value and
the control power. This is a design computation, not a verdict, so reading the package's own
curves is acceptable. The declared numbers are committed in the study module; the fast test
recomputes them.

**Truths.** Each source `draw_from_seed` truth map. The survival and competing duplicates take the
truth of their exact twin (`always` at t = 1), which the source laws state as an identity. CDE
levels take `truths(cde.PROBS, ESTIMANDS, level)`.

### A3. Changes to sections 2.6 to 2.8 (deviation, for compute)

The DR-TMLE, clustered and deterministic-regime cells move from piggybacks in their own studies
(2.6 to 2.8) into the new study (`drtmle`, `clustered`, `deterministic_regimes`). This removes three
full regenerations (about 9 CPU-hours for DR-TMLE alone, plus three R phases) and the RM18 re-read
risk, for about 0.6 extra CPU-hours. `canonical-drtmle`, `clustered-tmle` and
`deterministic-regimes` are therefore **not** regenerated. Their subject fit functions only gain
the `simultaneous` keyword (result-neutral; recorded in "Study module edits after a run").

The five roadmap families stay as planned in existing studies: multi-arm (2.2), LTMLE (2.3),
survival (2.4), competing (2.5) and strata (2.9, new study).

### A4. Shapes with no default band (stated on the inference page, no cell)

| shape | why no band is published |
| --- | --- |
| repeated cross-fitting (`repeats > 1`) | refused with two or more estimands (`tmle.py:1323`) |
| fold-targeted CV-TMLE, learned-rule CV-TMLE, natural-course mean, calibration-slope fit | one estimate per fit |
| C-TMLE selector and OAT paths | non-inferential status, so no band is built |
| omitted-variable bound ends | not a band; the underlying `ate`/`att`/`atc` fit is the `ordinary_binary` shape |
| canonical continuous scenario | the `ordinary_binary` engine path without ratio estimands; not repeated |

### A5. Edits elsewhere

- Section 3 compute: drop rows 2, 3 and 8 (regimes, clustered and DR-TMLE regenerations). Add the
  new study (about 4 CPU-hours, no R phase). Run order: multi-arm, strata, default bands, LTMLE,
  survival, competing.
- K2 is void: no tier-f row. The RM36 row and its details leave the roadmap. J5's "unmeasured
  shapes" table becomes the A4 table.
- Provenance: each source module whose subject fit gains the keyword gets one "Study module edits
  after a run" row per study whose manifest records it.

### A6. Strata law and necessity cells (implementer, before the declaration commit)

The declared law failed two of the plan's own design conditions (2.9): the stratum ATEs were
0.1645, 0.1467 and 0.1031 (closest pair 0.0178 apart, condition 0.03), and the
marginal-fluctuation control was displaced -0.69, 0.05 and 1.34 SD (condition 1 SD in every
stratum). Two `Q` coefficients moved, as 2.9 allows: treatment 0.7 to 1.0 and `V` 0.6 to 0.9.
Then the ATEs are 0.2325, 0.1754 and 0.0899, and the control displacements are -1.15, 0.22 and
2.50 SD. The middle stratum cannot reach 1 SD with any law whose arm means stay away from 0 and 1
(a coefficient search put the ceiling near 0.3 SD below a 0.95 arm-mean cap): the omitted-`V` bias
is close to linear in `V` and the marginal score cancels its average. So `stratum_targeting_necessity`
reads the two outer strata (`v0_ate`, `v2_ate`); the exact-law witness (D6) covers every stratum's
score block. The `both_wrong` robustness control is displaced 1.31, 0.87 and 0.52 SD, so it keeps
all three strata.
