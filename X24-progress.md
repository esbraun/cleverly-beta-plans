# X24 progress

- 2026-10-03: merged agent/beta-x23 (contains origin/main f16e5b7d, F4) into agent/beta-x24 at 0b1bd781.
  Doc conflicts resolved: references.md (x23 side, superset), natural-extension-verdicts.md and
  scope-and-refusals.md (X8 side; x23 side equal to base).
- 085360f8: dropped the roadmap sentence "strata= on a composite DRTMLE stays with [X8](#x8-...)"
  (X23 text; the X8 anchor no longer exists on beta-x8). FLAG for orchestrator: X8 owner should
  confirm the composite-DRTMLE strata contract text when X23 and X8 meet on main.
- Known upstream link failures (pending study runs, not X24): tmle_mar_attributable (F20) and
  drtmle_composite (X23) artifacts.
- 6c237420 Commit 1 (D0): cross_validated_variance cluster branch = sum_v influence_variance(fold)/V^2;
  `_preflight_cluster_validation_folds` refusal in `_repeat_draws`; tests/unit/test_fold_evaluated_cluster_variance.py.
  Plan deviation: DRTMLE refuses cv_evaluation=True entirely (drtmle.py:757), so the refusal is TMLE-only.
  Calibration test (60 seeds, J=40, V=10): new 1.015, old 0.895; mutation via ratio new/old > 1.08 (1.134).
  Mutations (backup _x24_backup/, script _x24_mutate.py + _x24_mutations.json): uncentred sum KILLED by
  hand-formula test and by the ratio test; dropping the fold check KILLED. The (0.85,1.20) band alone did
  not kill the old rule (0.895), hence the ratio test.
  test_cv_targeting.py: singleton-cluster test rewritten (centred per fold, n_v/(n_v-1) vs rows),
  longhand loop centred, clustered-vs-naive witness moved to 2 folds of 5 clusters (ratio 3.9).
  Step-3 grep: no study in tests/studies sets cv_evaluation with id= (canonical_cvtmle, fold_targeted_cvtmle are iid).

## X24 code (uncommitted at time of writing; see commits below)

- `_inference_status.py`: `unequal_cluster_plugin` deleted; `few_cluster_plugin` narrowed to < 4
  (`MINIMUM_INTERVAL_CLUSTERS`), reopened_by F28; new `T_REFERENCE_NOTE`, `NO_T_REFERENCE_BANDS`,
  `T_REFERENCE_BOOTSTRAP_NOTE`. Reason keeps the registry phrase "no confidence interval, no p-value
  and no standard error" (plan text lacked it).
- `inference/cluster.py`: `cluster_inference_status(cluster, *, strata, weights)` (no cross_fit, no
  size branch); `cluster_reference_df(cluster, weights, rows)`.
- `inference/delta.py`: `reference_quantile`, `one_sided_quantile`, `wald_ci` (replaces `normal_ci`),
  `wald_statistic(..., df=)`, `two_sided_pvalue(..., df=)`.
- `inference/influence.py`: `ParameterEstimate.reference_df`, `WaldTest.reference_df`,
  `ClusterReference`, `stamp_inference(estimates, status, reference)`, `minimum_reference_df`,
  `has_t_reference`, `reference_label`, `bootstrap_is_diagnostic`; `make_estimate(reference_df=)`;
  median takes the min.
- `results.py` smooth_contrast / ratio_contrast take the min (covers result.contrast / ratio, LTMLE
  contrast/ratio). `logistic_plugin` is CTMLE only (refuses id=), so it stays normal (wald_ci df=None).
- tmle.py: hook without cross_fit; `_stratum_estimates` returns (estimates, {name: code}); stamp with
  `ClusterReference` (only under inferential status); CVTargeting.stamped(status, reference);
  default band skipped when any estimate has a t reference.
- longitudinal: `_reference_df(data, inference)` passed into `_estimates`/`_msm_estimates`; summary df
  column + notes; band skip.
- multiplier: `T_REFERENCE_BAND_REFUSAL` CapabilityError.
- sensitivity: missingness tilt `wald_ci(df=)`; omitted-variable `one_sided_quantile(level, df)`.
- base.py summary: df column, T note, NO_T_REFERENCE_BANDS, bootstrap label via bootstrap_is_diagnostic.
- roadmap: F28 grid row + section ADDED (registry test needs the anchor). X24 row/section deletion,
  F22 narrowing, X25 cross-reference: STILL TO DO after X8 lands.

Tests: new `test_cluster_ratio_variance.py`, `test_few_cluster_reference.py`, law module
`tests/studies/clustered_unequal_laws.py`; rewrote `test_cluster_status.py`,
`test_longitudinal_cluster_status.py`, registry, simulation summary, contrast conveniences,
gateaux attributable, test_inference (normal_ci -> wald_ci).
Source mutation proofs (script `_x24_mutate.py`, `_x24_mutations.json`, backup `_x24_backup2/`, hash
verified after): floor <=, threshold >, df J-1, count every label, normal quantile always, bootstrap
label by status, reference before status, max rule, drop stratum mapping, drop band refusal: all KILLED.
In-test monkeypatch controls: cluster-mean aggregation, +psi builder, weights of one, size branch,
J-1/normal reference.

Plan deviations recorded:
- Truths use the exact 1-D logistic-normal reduction (scipy quad, tol 1e-13), not 3-D Gauss-Hermite:
  GH orders 40/60/80 differ by 1e-4..1e-3 because the 8*a*w3 term makes the integrand steep. 1-D
  truth reproduces clustered_dgp(binomial) ate 0.1040492 (package quadrature 0.1040497).
- Unit law for the estimand tests: (delta=1, gamma=-2, effect_modifier=0), J=1000 (not 400): at
  J=400 the weighted fit read only ~5-7 se from mu_I; at J=1000 seed 20261011: -1.1/-14.7 se
  unweighted, 10.2/-1.5 weighted. Curve-term witness uses ey0 (share 167%; ey1 only 4.6%).
- TestTheFitVarianceCalibrates: band (0.85,1.20) alone does not kill the old rule (0.895), so a
  ratio test new/old > 1.08 (measured 1.134) is the mutation control.

## BLOCKER: Study A gamma pilot fails (declared fallback: stop and redesign)

Declared pilot (plan 3.3; 200 draws, seed 20261012, J=200, stacked ATE, delta=0.5), log
`_x24_gamma_pilot.log`:
  gamma 0.5: gap 0.0284, sd 0.0354, 0.80 SD; 1.0: 0.52; 1.5: 0.20; 2.0: 0.11 SD. None reaches 8.
Cause: the 8*a*w3 effect modifier of clustered_dgp(binomial) blurs arm 1 (sigma ~8.6) and dominates
the SD. Probes (`_x24_redesign_probe.log`): binomial without the modifier peaks ~4.5-5.7 SD
(k=0, delta=1, gamma=-2: 5.7 SD, iid/sd 0.69); Gaussian clustered_dgp(k=0) reaches 7.6 SD only at
gamma=4. Size-driven separation and between-cluster SD both scale with gamma, so gap/SD saturates
near sqrt(J) x const; 8 SD at J=200 is near the ceiling for ANY size-informative law.
Options for the orchestrator (decide before any Study A/B code is declared):
  (a) keep J=200, change the pilot multiple to what the controls need (the `*_truth` controls need
      99% upper coverage < 0.50, i.e. ~2.5 SD; e.g. declare 4 SD) and pick the law
      (k=0, delta=1, gamma in {-0.5,-1,-1.5,-2}) by the same smallest-gamma rule;
  (b) keep 8 SD, raise J for the estimand_weighting cells (e.g. J=800: ~2x the SD ratio);
  (c) Gaussian clustered_dgp with k=0 and gamma=4 (7.6 SD; still short of 8).
Study B reads "Study A's informative law at J=20", so it waits on the same decision.

## Commits (agent/beta-x24, not pushed)
- 0b1bd781 merge agent/beta-x23 (origin/main f16e5b7d); 085360f8 drop dead X8 roadmap pointer;
  6c237420 commit 1 (cv_evaluation fix); bfd01601 X24 code + tests + docs (+ F28 roadmap section).
- Checks at bfd01601: ruff format/check clean, mypy clean, prose ledger clean (no new rows),
  sphinx -W build succeeded, 94-file related subset at -n 2: 6138 passed; only failures are the
  two upstream study-artifact links (F20 tmle_mar_attributable, X23 drtmle_composite), pending
  their study runs. test_fold_policy_rules variable-importance fixtures moved 12 -> 3 clusters.

## Status: BLOCKED for the study harness (not "ready for merge/study")
Study A and B declarations wait on the orchestrator's choice of law redesign (see BLOCKER above).

## Remaining steps, in order
1. Orchestrator decides the Study A law/pilot redesign (options a/b/c above); record it in the plan.
2. Write tests/studies law constants (GAMMA, GAMMA_PILOT record) and Study A
   (`clustered-unequal-cvtmle`: primary ey0/ey1/ate x3 scenarios 800 reps; clustered_inference 4
   pairs incl. the fold-variance cluster-covariate cell J=40 V=10; estimand_weighting family;
   cluster_aggregation_rule reported) and Study B (`clustered-few-cluster-tmle`: LTMLE vs R ltmle
   1.3-0 J=20 primary; few_cluster_reference family 5 fits x J{4,10,20,30} x sizes, t critical per
   cell, failed_replicates, reporting policy, owner F28), StudyRecords, descriptions keys, verdict
   functions, declared_cells equality test, band gate, R runner/Dockerfile reuse; bump any cache
   generation (ParameterEstimate gained a field).
3. After X8 merges to main: merge origin/main; roadmap: delete X24 grid row + section, narrow F22
   (C-TMLE only, drop "moved to X24"), rewrite X25 "inherits the rules of X24" sentence, grep
   `#x24-` and "X24"; cv-tmle.md still links X25 (fine).
4. Re-execute docs/examples/cross-fitting.ipynb (cell 22 rewritten; Step 8 4-team fit has no
   cv_evaluation) and verify outputs/gated stamp.
5. Smoke both studies (20 reps, single process); then full Study A, then Study B, serially, LF
   artifacts, hash check; red-cell ledger row (F28 text in plan 3.4) only if a red row exists;
   study pages, evidence.md, validation-grid.md, technical-reference index.md.
6. python -m tests.prose (+ --update), nox -s docs, full fast suite `pytest -q -n auto --dist loadgroup`.
7. PR body: lead with the cv_evaluation tier-a fix; record contract refinements (min-df rule,
   plugin_interval follows ci), the 1-D truth deviation, and the pilot redesign.

## For X8 (orchestrator request)
- After the X23 merge, check how `strata=` on a composite DRTMLE reads in docs/roadmap.md: X23's F5
  section said "`strata=` on a composite `DRTMLE` stays with [X8](#x8-...)"; agent/beta-x24 commit
  085360f8 deleted that sentence because the X8 anchor no longer exists on beta-x8. X8 should state
  the shipped contract (no refusal of composite DRTMLE strata exists in the code) wherever it belongs.

## Orchestrator decision applied (option a)
- Plan: appended "Orchestrator decision" section to X24-plan.md.
- d3891863 "Declare the clustered unequal-size study law before any run": delta=1, gamma=-3,
  effect modifier 0, REQUIRED_SEPARATION 4, GAMMA_PILOT record (6.42 SD).
- Harness: tests/studies/clustered_unequal_cvtmle.py (+_properties), clustered_few_cluster_tmle.py
  (+_properties), tests/canonical/{clustered_unequal_cvtmle,ltmle_few_cluster}/ (regenerate, README,
  R runner reusing the cleverly-ltmle-reference:1.3-0 image), registry, descriptions, band gate
  (MAPPED_TO_DEFAULT_BANDS: unequal-size cross-fitted clustered band -> default-bands "clustered"),
  test_method_evidence family classification + multi-pair clustered gate,
  tests/unit/test_clustered_unequal_study.py (declared_cells equality at budget 2, streams, law).
- R runner smoke (6 reps, docker): point parity <= 1.2e-9, SE ratio <= 1.0e-9, initial <= 9e-11;
  runner checks its household SE equals ltmle's own to 1e-10.

## Harness commits
- d3891863 law declaration; 39c0ff87 both studies declared (registry, descriptions, band gate,
  test_method_evidence classification + multi-pair clustered gate, design test).
- Pre-run changes recorded in X24-plan.md ("Implementer pre-run declaration"): Study B grid
  J in {10,20,30} (J = 4 draws fail 0.25-9%, `_x24_failrate.log`); Study A fold-variance pair
  targets ey1 (ATE IID control 0.96 could not discriminate). ORCHESTRATOR: please acknowledge.
- Smokes (20 reps, one process): A props 41 s, primary 3.4 s/20x3; B props 288 s for 4 J (now 3).
  Budget: A about 1.5 CPU-h; B about 120,000 fits x 0.15 s = 5 CPU-h plus R 1,000 x 2 fits.
- Framework tests: both studies red only on artifact/manifest/page checks (expected until run).

## STATUS: ready for merge/study. Remaining steps
1. After X8 merges: merge origin/main; roadmap: delete X24 row/section, narrow F22, rewrite X25
   cross-reference, grep `#x24-`/"X24"; prose --update.
2. Re-execute docs/examples/cross-fitting.ipynb (cell 22 rewritten) and verify the gated stamp.
3. Push agent/beta-x24 (run guard), then with nothing else on the machine:
   `python -m tests.canonical.clustered_unequal_cvtmle.regenerate` then
   `python -m tests.canonical.ltmle_few_cluster.regenerate`; LF artifacts, hash check; apply the
   declared red-cell routes (A: diagnose, else switch to reporting with F28 before one re-run;
   B: reporting, F28 owner row only if a red row exists, text in plan 3.4).
4. `python -m tests.studies.evidence.document --slug ...` for both; write the two method-evidence
   pages (clustered-unequal-cv-tmle.md, clustered-few-cluster-tmle.md), evidence.md,
   validation-grid.md, technical-reference/index.md rows; red-cells.md if needed.
5. prose (+ --update), nox -s docs, full fast suite `pytest -q -n auto --dist loadgroup`.
6. PR body: lead with the cv_evaluation fix; contract refinements; truth 1-D deviation; law
   redesign (orchestrator option a); Study B grid change.

## Floor raised to 10 (orchestrator decision)
- Commit: "Raise the clustered interval floor to the smallest measured count". MINIMUM_INTERVAL_CLUSTERS
  = 10; reason names F28 (owns 4-9); tests pin status at 9 / df 8 at 10; docs + F28 + verdicts +
  notebook cell 22 + Study B declaration updated; X24-plan.md "Orchestrator decision" appended.
- Checks: ruff, mypy, 2,232 related tests at -n 2 (only the 2 upstream study-link failures), prose
  ledger clean. nox -s docs not re-run after this commit (text-only doc edits, no new anchors) —
  run it before the PR. Remaining steps unchanged (see "STATUS: ready for merge/study").

## Implementation review remediation
- Commit "Fix the X24 implementation review findings before any study run": findings 1-5, 7-9 fixed,
  10 recorded in the F28 section; 6 (roadmap) waits for X8 as planned. Fold-evaluated df
  min(J-2, J-V) adopted (orchestrator decision appended to X24-plan.md); Study B now 96 cells
  (adds `tmle_cv_evaluation__*__t_j_minus_2_reference`, reported).
- Checks: ruff, mypy, 6,249 related tests at -n 2 (only the 2 upstream study links fail), prose
  ledger clean. nox -s docs still to run before the PR.

## Note from X25 implementation review (finding 9), for whoever lands last
- docs/roadmap.md F22 grid row (~line 125 on agent/beta-x25) still says a fit with "fewer than 40
  positive-mass clusters ... takes few_cluster_plugin", contradicting X24's floor of 10. X24 owns
  that sentence; the PR that lands last (X24 or X25) must fix it. X25 also adds a cross-fitted
  LTMLE floor of 20 (MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS).

## Runs (2026-10-03)
- Study A: first run red (DR-TMLE g_bounds study defect; covariate fold pair coverage 0.918 lower)
  -> route applied (commit "Apply the declared red-cell route..."), re-run published (reporting):
  primary 9/9; properties 10/12 scored pass, red = fold-evaluated covariate pair (owner F28 row added
  to roadmap red-cell owners, uncommitted with the other docs until B resolves).
- Study B: primary done (6/6 truth pass, 3/3 equivalent, R parity ~1e-10); properties ABORTED by
  the framework: ltmle_in_sample at J = 10 failed once in each size law (2 of 8,000 fits), so the
  summary refuses ("lost replications"). Awaiting orchestrator decision. Uncommitted: B primary
  artifacts, B page draft, grid rows, roadmap F28 owner row, evidence/index edits.

## 2026-10-03 finish
- Fixed the 8 full-suite failures: F28 claims in red_cells.CLAIMS (9 cells), margin rows + document fill on both pages, ltmle commit 338c029 in the grid cell, "No canonical implementation is compared" on the unequal page, result-neutral provenance rows for tests/studies/canonical_tmle.py.
- Full suite -n auto: 15608 passed, 230 skipped. ruff/format clean. prose: 3 findings, 0 undecided. nox -s docs: success.
- Committed 8d2650b0 and pushed agent/beta-x24. origin/main has no new commits since c60bb575. No PR opened.

## 2026-10-03 post-run review
- d31788b5: ClusterReference.stratum_of default factory (Python 3.11 import blocker); all modules import on 3.11.
- Fold-evaluated ratio bias: cautions in cv-tmle.md and inference.md, oracle test tests/unit/test_fold_evaluated_ratio_bias.py (0.1208/0.0554/0.0350 vs measured 0.1228/0.0583/0.0343), F28 rows and owner closing conditions per group, DR-TMLE reading fixed, L1 bounds reason, L3 stacked readings.
- L4: adding canonical_tmle.py to modules breaks test_the_subject_side_is_identified_rather_than_described (manifest must equal modules), so the ledger rows stay.
