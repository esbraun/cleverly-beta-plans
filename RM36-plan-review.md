# RM36 plan review

Reviewer: plan reviewer (read-only). Worktree `cleverly-tmle-beta-rm36` at 8ec68865. Every
`file:line` below is in that worktree unless it names a tmle3 source, which was read at the pinned
commit `ed72f8a20e64c914ab25ffe015d865f7a9963d27` from GitHub.

Verdict: the plan is sound in structure (shared harness, declaration-before-run, red-cell policy,
single final run) but it has two blockers in the study designs and several majors. Fix the
findings below before the declaration commit.

---

## Blockers

### 1. Competing-risk cell is mis-sized and does not cover "horizons of one fit"

- Evidence: `tests/studies/ltmle_competing_properties.py:162-175` passes `horizons=(2,)` to the
  calibration fit. `tests/e2e/test_ltmle.py:1372-1380` confirms `horizons=` restricts the
  reported parameters. So the piggybacked fit reports 3 regimens x 2 causes = 6 incidences + 2
  contrasts x 2 causes = 4 contrasts = **10** parameters, not the 20 the plan declares
  (section 2.5 and the 2.1 power table, m = 20, p0 = 0.6373, c = 2.824). The roadmap row demands
  "joint coverage over the causes and horizons of one fit"; a one-horizon fit cannot answer it.
- Required change:
  1. Keep the piggyback cell as `all_reported__*` with m = 10 and recompute its p0 and critical
     value in the design test.
  2. Add a dedicated cell, mirroring survival Cell A: `LTMLE({"always": ...}, horizons=(1, 2))`
     with the calibration learners, n = 32,000 (the study's calibration size, so the horizon-1
     incidence is on the same footing as the committed t=2 cells), R = 2,400, reported family
     `cif_regimen[always, relapse|death @ t=1|2]` (m = 4). Seeds
     `stream_seed(STUDY, "property_sample", "simultaneous_coverage", "curve_always", r)`. Cost
     about 2,400 x (0.3 + 0.3) s = 0.4 CPU-hours. Cells `curve_always__simultaneous_band` and
     `curve_always__pointwise_joint_control`.
  3. Declare the m, p0 and critical value of both cells in the design test.

### 2. The tmle3 runner cannot emit `ey[1]`, `ey[0]` from `tmle_stratified(tmle_ATE(1, 0))`

- Evidence: `tmle3/R/tmle3_Spec_ATE.R` `make_params` returns `list(Param_ATE)` only, and
  `tmle3_Spec_stratified.R` `make_params` wraps each base param in `Param_stratified`. So the
  plan's runner yields three rows per replication (`ate[V=s]`), not the nine the primary scenario
  declares (section 2.6, "Paired estimands: ey[1], ey[0], ate per stratum (9)"; checklist D
  "emit ey[1], ey[0], ate per stratum").
- `Param_TSM$estimates` (tmle3/R/Param_TSM.R) enumerates `cf_tasks` on the task it is handed, so
  it is subset-safe inside `Param_stratified$estimates`. `tmle_TSM_all()` therefore gives
  `ey[a | V=s]` for both arms.
- Required change: run two stages per replication, as `tests/canonical/tmle3/run_tmle3.R:89-94`
  already does for the unstratified pairing: `tmle_stratified(tmle_TSM_all(), FALSE)` for the
  six arm means and `tmle_stratified(tmle_ATE(1, 0), FALSE)` for the three contrasts. Record on
  the page that tmle3's ATE comes from a one-column-per-stratum fluctuation while `cleverly`'s
  `estimands=("ey","ate")` uses the two-arm-column mean group, the same convention the
  canonical point-treatment row already pairs under. Alternatively derive `ate` by the delta
  method from the TSM stage's IC matrix as `tests/canonical/multi_arm_helpers.R` does; pick one
  and declare it. Smoke step F must check 9 rows per replication under the chosen route.

---

## Major

### 3. The ATT/ATC exclusion is right, but the stated reason is wrong

- Plan text (section 2.6): "`Param_stratified` multiplies the base clever covariate, so a
  stratified `Param_ATT` keeps the marginal arm share, which `TMLE._stratified_submodel`'s
  docstring names as the wrong denominator".
- Evidence: in `tmle3/R/Param_ATT.R` the `Y` clever covariate is
  `HA = I(A=1) - I(A=0) g/(1-g)` with no share at all; the share `pA1_overall` enters only as a
  constant scaling of the IC, which does not change the span of a logistic fluctuation column.
  The real reasons the comparison is not well-posed are: (a) `Param_ATT$estimates` reads
  `self$cf_likelihood_treatment$cf_tasks[[1]]`, the training task's cached counterfactual, rather
  than enumerating on the task it is handed (contrast `Param_TSM`/`Param_ATE`, which call
  `enumerate_cf_tasks(tmle_task)`), so on a stratum subset `EY1`, `EY0`, `pA1` are full-length
  vectors against a subset-length `Y`, and `psi` is the marginal ATT; (b) `Param_ATT`
  `update_nodes` includes the `A` node, with `CY` centred at the marginal `psi`, which
  `cleverly` does not fluctuate.
- Required change: state (a) and (b) as the declared exclusion on the method page and in D4.
  Do not cite the denominator argument. Keep PAR excluded with the reason "tmle3
  `Param_PAR` not verified subset-safe at ed72f8a".

### 4. D2 (DRTMLE): decide yes, with the replay condition

- Evidence: `tests/studies/canonical_drtmle.py:59` `ESTIMANDS = ("ey0", "ey1", "ate")`; line
  365 passes `simultaneous=False`; `guard` is non-empty, so the band would run over the
  corrected curves, a distinct engine path. `publication_policy="reporting"` (line 111). The
  study is not in `tests/canonical/seed-repair-plan.json` `studies` (which lists only
  canonical-cvtmle, canonical-multi-arm-drtmle, canonical-tmle, fold-evaluated-cvtmle,
  fold-targeted-cvtmle, repeated-crossfit-tmle).
- Required change: add `calibration__simultaneous_band` / `__pointwise_joint_control` to
  `canonical-drtmle` by threading `simultaneous=` through `fit_cleverly` for the calibration
  cell only. The replay witness (F) is a mechanical precondition, not a verdict read. If any
  committed row moves, the RM18-boundary diagnostic `tests/diagnostics/rm18_boundary/` and the
  red-cell ledger must be re-read in this PR (brief: fix study-moving changes, do not defer).
  Add the drtmle regeneration to section 3 and budget its R phase (800 reps).

### 5. D3 (other shapes): measure two more, record the rest

- The brief prefers measuring over recording a gap. Two shapes are cheap and one is a distinct
  code branch with no repeated-sampling witness:
  - **clustered**: `simultaneous_bands(..., cluster=)` routes through `cluster_sums`
    (`src/cleverly/inference/multiplier.py:303`). Its only witness is the unit test
    `tests/unit/test_inference.py:972` ("clustering widens the bands"). Add a joint batch to
    `clustered-point-treatment-cv-tmle` with a three-estimate fit (`estimands=("ey0","ey1","ate")`,
    `id="cluster"`) at its calibration n, R = 2,400, plus the control; the design test uses the
    cluster-level exact covariance.
  - **deterministic regimes**: `tests/studies/deterministic_regime_properties.py:120-146` already
    fits `interventions=(Static(0.0), Static(1.0))` and `estimands=("ey0","ey1","ate")` with
    `simultaneous=False`. If the calibration cell's fit reports two or more estimates, piggyback
    it; otherwise add a small batch.
- Record MSM coefficients, shift grids, incremental grids, weighted, MAR, CDE, longitudinal MSM
  and categorical regimens as unmeasured shapes in the inference-page table and open one tier-f
  roadmap row that lists them. Budget: about +1 to +1.5 hours wall (two more R phases).

### 6. The red-cell route must say what happens to a refused run's artifacts

- Evidence: `tests/canonical/regenerate.py:425-477` writes every artifact and the manifest
  *before* the gate raises. A refused gated run therefore leaves new artifacts in the study
  directory. Section 5.3 says "set `publication_policy="reporting"` in a commit, then re-run
  that study once (deterministic, same seeds; verify identical rows)".
- Required change: state that the refused run's artifacts are reverted (`git checkout --`), that
  only the declared diagnostic read (5.2) inspects them, that the reporting re-run must
  reproduce them hash-identically, and that the policy flip commit precedes the re-run. Do not
  use `--allow-failures` on a gated record. Also note the re-run cost for competing (2.3
  CPU-hours plus the lmtp phase) in section 3.

### 7. The multi-arm joint batch must be visible to the seed-collision gate

- Evidence: `tests/unit/test_method_evidence.py:1315-1328` reads `properties.declared_cells()`
  and keys on `(cell.dgp.name, cell.seed)`. A custom `map_parallel` loop that bypasses
  `PropertyCell` is invisible to that gate, and `canonical-multi-arm-tmle` declares `cells()`
  through `PropertyBatch` (`tests/studies/multi_arm_tmle_properties.py:15-19`).
- Required change: expose the joint batch through `declared_cells()` (a `PropertyCell` with a
  distinct seed root, or an equivalent record with `.dgp.name`, `.seed`, `.property`), and
  state that the label-keyed `stream_seed` draws are disjoint from the integer-root streams
  `run_cells` uses (`tests/studies/evidence/properties.py:237-251`).

### 8. The design test's "exact EIF covariance" is not exact for the multi-arm law

- Evidence: `tests/studies/multi_arm_common.law()` is a continuous-covariate law (arm logits in
  `W1..W3`), unlike the discrete longitudinal laws. Section 2.1 says "compute in the design test"
  for m = 9.
- Required change: declare that the multi-arm and strata (if continuous) covariances come from a
  seeded large-sample Monte Carlo of the analytic EIF (state N and seed), and assert control
  power >= 0.99 against that. The strata law in section 2.6 is finite-support, so its covariance
  is exact; say so.

---

## Minor

### 9. Provenance mechanics are read correctly; two nuances

- CLAUDE.md and `docs/development/method-benchmarking.md:251-258` agree: Python module hashes are
  not gated, framework modules under `tests/studies/evidence/` are excluded from the required
  list (`tests/unit/test_study_provenance.py:41`), so moving `_joint_rows` out of the arm-indexed
  study needs only a row in "Study module edits after a run" of
  `tests/canonical/provenance-revisions.md` (no test parses it). Correct.
- Nuances: (a) the `current` hash in that row must be the sha256 of the LF blob (autocrlf
  trap; see the `omitted-variable-bound-se` rows for the CRLF precedent); (b) the fast tier
  recomputes the arm-indexed verdicts through the moved `simultaneous_coverage_verdicts`
  (`test_method_evidence.py:404`), so the move must be behavior-identical, which checklist B's
  unit test should assert against the committed `properties.csv` of that study.

### 10. Survival Cell B duplicates confirmed, and the limitation wording

- `tests/discrete_law_survival.py:141-145`: `always = 1`, `continue_if_l2 = (1, ...)`, so the
  t=1 risks and their contrasts vs `never` are identical pairs. The max-t over a singular
  covariance is fine (`multiplier.py:380-393`). State on the page that the family of 10 holds
  two exact duplicates, so the effective dimension is 8.
- Keep the "no simultaneous band" limitation on the cross-fitted sibling pages
  (`cross-fitted-survival-curve-longitudinal-tmle.md:236`,
  `cross-fitted-competing-risk-longitudinal-tmle.md:229`), which stay unmeasured. Update
  `ordinary-multi-arm-tmle.md:114` and the grid row's limitation cell.

### 11. Strata cross-fitted cell: declare the requested estimands

- `second_moment` arises only for the natural-course group under `cross_fit`
  (`src/cleverly/estimators/tmle.py:4047`; `_is_natural_course` at line 232 is the missing-outcome
  `ey_obs` composition), so R4 is unlikely to bite; keep the smoke check. State which estimands
  the cross-fitted strata fit requests, because the band family of
  `crossfit_strata__simultaneous_band` must be declared (all 24, or ey/ate only).

### 12. Pre-fit refusals the strata page lists need their pinning tests named

- Definition of done: "every well-posed composition still refused has a pre-fit test". The page
  will list `cv_evaluation`/fold targeting (`tmle.py:1316`), DRTMLE `guard` (`tmle.py:347`),
  incremental and non-identity MSM (`tmle.py:376-425`), and the `PointTreatment` audited-result
  refusal (`tmle.py:1903`). Cite `tests/unit/test_stratified_targets.py` and
  `tests/unit/test_refusals_before_the_nuisance_fit.py:502` per refusal, and add a test for any
  refusal with none.

### 13. Efficiency bounds must include the conditional-share curves

- `StudyRecord.efficiency_bounds` publishes `bound:<estimand>_standard_error` per cell. For the
  18 calibration cells the ATT/ATC/PAR per-stratum EIF SDs must use the within-stratum arm
  shares; the exact-law witness in checklist D should assert the same curves, so one derivation
  serves both.

### 14. Compute and run discipline: credible

- Per-fit timings and the 16-worker estimate are plausible; the driver runs Python then R
  sequentially, `map_parallel` is the single layer. With findings 1, 4 and 5 the total rises to
  about 4 to 5 hours wall. None of the five original studies is seed-repaired, and all four
  existing manifests record `cleverly_worktree_clean: false`, so the replay witness is the only
  evidence that their rows are reproducible; keep it mandatory and stop on any difference.

### 15. Open questions, decided

| question | decision |
| --- | --- |
| D1 | yes, plus finding 1's dedicated competing cell |
| D2 | yes, under finding 4 |
| D3 | clustered and regimes measured; the rest recorded (finding 5) |
| D4 | exclude, with finding 3's corrected reason |
| D5 | pair in-sample only; measure the default cross-fitted path with subject cells (finding 11) |
