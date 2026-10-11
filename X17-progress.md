# X17 progress (implementation agent)

Worktree: C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17, branch agent/beta-x17,
stacked on agent/beta-x15 (f42c42d1 at start; -> agent/beta-x13 -> main 30fa501e with X12).
Venv: worktree .venv (cleverly.__file__ under the worktree, checked). CPU rule while X13 runs:
pytest -n 2, single-process probes < 4 GB.

## Log

- 2026-10-07 start. Read brief, plan rev 2, review.
- Bit-identity pins before any edit: `_x17_bitid.py` dumps 44 subjects (estimates, psi, plugin SE,
  curves, status, bootstrap draws, every repeat's propensity and initial Qbar arrays):
  plain OAT (in sample, cross-fitted, ey1-only, all mean-group estimands, weights CV and in sample,
  delta, strata, repeats=3, three arms in sample and CV, bootstrap, one-step, linear fluctuation),
  TMLE bootstrap, the selector strategies (greedy in sample/CV, ordered, discrete, discrete full),
  one replicate of each subject of canonical-ctmle-oat, canonical-multi-arm-ctmle-oat and their two
  property studies (each cell, n capped at 4000). Baseline `_x17_bitid_base.pkl` at f42c42d1
  (sha256 cff5b6a3...); a second run compares 0 differences. After the edit, plain OAT subjects pass
  oat_design="shared" when the constructor accepts it; study modules pin it themselves.
- Code commit 0a58dc99 (oat_design, per-arm nuisances in sample and per fold, CTMLEOutcomeAdaptiveFit
  design/treatment_risk_by_arm, per_arm_design_admits, OAT_PER_ARM_INFERENTIAL, status hook,
  TMLE._bootstrap_inferential hook, rewritten generated_design_plugin reason, CollaborativeTMLEMethod
  .oat_design, nuisance report per arm when off simplex). Bit-identity after the edit (study modules
  pin oat_design="shared"): 44 subjects, every array equal; the only difference is the stored
  BootstrapSummary.inferential flag of the shared OAT bootstrap subject (True -> False). Its
  published columns were already diagnostic (status generated_design_plugin), so no output moves.
- Deviations from plan, recorded:
  * Estimated weights: TMLE._inference_status never returns estimated_weight_plugin (that status is
    DR-TMLE's); super() gives influence_curve (the interval conditions on the weights, as TMLE).
    Implemented as the plan's code says (super()); test asserts per-arm status == TMLE status.
  * per_arm_design_admits also requires no missing treatment (X15 treatment_delta).
  * Point witness (#2): a constant outcome shift with the saturated learner gives identical
    (unbiased) points in both designs (the error of a constant shift is measurable in the per-arm
    design). The witness uses an unpenalized LogisticRegression mechanism at shift -0.1: |diff ate|
    0.0036 > 1e-3. At exact Qbar both equal the truth to 1e-12.
  * A main-terms outcome GLM makes the designs coincide at K=2 (cubic in shifted logit spans the
    same space), so the fast tests and the study use interaction_outcome(k) (A x W GLM, the plan's
    correctly specified outcome model). Treatment learner: LogisticRegression(C=inf,
    solver="newton-cholesky", tol=1e-10) inside the cubic-logit pipeline, so it converges to glm's MLE.
  * positivity binary report already handles off-simplex columns (ESS per column, most_extreme
    per cell); left unchanged.
- Fast tests: tests/unit/test_outcome_adaptive_per_arm.py (#1-#6, #10, #11, #13-#15, simplex audit
  K=2/K=3: nuisance report per arm, support, truncation curve, assess; missingness tilt on a withheld
  per-arm fit). Status (#8, #9) rewritten in test_outcome_adaptive_status.py. #7 parametrized in
  test_ctmle.py. #12: sweep kind ctmle_oat (per arm, must answer evalue) + ctmle_oat_shared.
  Simulated-confounding surfaces: the existing oat tests now run the per-arm default and pass;
  the shared weights control pins "shared".
- Mutation proofs (_x17_mutate.py + _x17_mutation_plugin.py: exec of a string-mutated copy of the
  function into its module namespace, -n 0, no source file touched; worktree clean after):
  all 9 caught (_x17_mutations.json): swap_columns, block_diagonal (ate curve with permuted D0),
  shared_coefficient (one eps), complement_simplex (K=2 col0 = 1-col1), observed_design (design =
  observed-arm prediction, stands in for "g on targeted Q*"), stitched_global, eif_curve,
  ignore_flag, drop_weights. Status-hook / strata / delta mutations are in-test controls in
  test_outcome_adaptive_status.py. Unmutated: 107 passed.
- R pairing probe (_x17_r_probe.py + _x17_rprobe/probe.R, one sample n=1500 each law, 1 core):
  drtmle binary recode (a_0=c(1,0), Qn=list(qa,qa), adapt_g, glm_g cubic in qlogis(Q1W), tolg 0.01)
  gives length(tmle$est)=2, points and SEs equal to cleverly to ~1e-10, gn to <= 4e-8. Pairing kept.
- Law numbers recomputed inside the repo module (oat_per_arm_laws.design_numbers, 10^6 draws, seed
  20261006; _x17_design_recompute.log): match _x17_law_design.log to the logged digits (psi,
  efficiency ratios 0.4277/0.4281/ate 0.4279; 0.7924/0.1780/0.1784/ate 0.3225, 0.3223; L2 gaps
  0.0591, 0.0591; 0.0374, 0.1141, 0.0586; projection ranges; zero projection share outside
  (0.025,0.975); g0 outside 0.0288; 0.0035/0.0721/0.0650). Learner-limit distances 4e-7, 4e-7;
  1.6e-4, 2.4e-5, 3.7e-5 (all < 0.01; the log's 1e-5-scale binary values used penalty=None lbfgs).
  Curve SDs: binary ate 0.9493; three-arm ate[1 vs 0] 1.2221, ate[2 vs 0] 1.2370.
- Design changes found before declaration (no result seen):
  * Robustness control: the plan's "main-terms GLM without A x W" is NOT a control on these laws
    (_x17_control_bias.log, two cross-fitted fits at n=200k: ate bias 0.0005, 0.0032 ~ 0): its
    per-arm design reads W1 alone and A is independent of W2 given W1, so its error is orthogonal
    to A - G. Replaced by the main-terms GLM WITHOUT W1 (the confounder): bias 0.0738, 0.0773,
    curve SD 1.42 (SD 0.0316 at n=2000), i.e. ~9.5 margins away; declared CONTROL_BIAS 0.0755.
  * Primary n = 1,500 on both laws (harness holds one n per study; plan had 1,000 for binary).
  * Joint cell: RM36 design (_x17_joint_design.log): p0 = 0.8267, oracle critical 2.489, control
    power 1.0 at 2,400 -> JOINT_REPLICATES = 2,400.
  * TMLE efficiency comparison of root_n_and_efficiency: not fitted (no reported-only family in the
    harness). The superefficiency is instead read off the ladder's reported SE against the
    law-level EIF SD (docs/claims), reported, not gated.
- R runner: drtmle returns no TMLE curve (ic_drtmle is the drtmle stage's, ~1e-3 rel. off). The
  runner rebuilds each arm's TMLE Q* on its 1-D logistic submodel at the reported estimate
  (uniroot on eps) and refuses unless the rebuilt SE equals tmle$cov[1,1] to 1e-8; contrasts use
  the rebuilt curves. R smoke via regenerate (--replicates 2, 1 core): every estimand's point, SE
  and CI equal cleverly's to <= 8e-9; gn to <= 2.2e-8; par/paf identical (cleverly's ey_obs
  curve on complete data = Y - mean Y). One three-arm replicate had 1 row at a bound (reported).
- Step 2 (sources): the published article (Stat Sci 35(3):484-495, doi 10.1214/19-STS735) is
  paywalled from this environment (Project Euclid landing page only; no supplement listed there).
  Per plan, the contract cites preprint v1 locators and says so. Confirmed in _x17_bcvdl.txt:
  "Appendix G" cited for conditions (text p.9) which are Appendix F ("Details for Theorem 1");
  Remark (p.10) cites "Appendix F" for direct-ATE CTMLE, which is Appendix D; Appendix D cites
  "condition (iv) of Appendix E" (Appendix F); Appendix F discussion (p.33) "CVTMLE routine
  described in Appendix F" (= Appendix D); placeholders "Appendix 17" (p.3) and "Appendix XXX"
  (p.12). Quotes: Sec 4.1 p.12 "the estimated standard errors of CTMLE had poor performance, often
  underestimating the true variability of the estimator"; Discussion pp.17-18 "an irregular
  estimator, it may perform poorly for certain data generating distributions", "the poor behavior
  of the confidence intervals in both simulations". (docs/references.md already recorded a
  2026-09-21 first-hand read of the published article + supplement by an earlier audit.)
- Docs (STE) done: collaborative-tmle.md (new "The per-arm outcome-adaptive design" subsection with
  the 1.3 contract table, revert flag, shared-design paragraph, bootstrap, evidence table; variations
  row oat_design=), inference.md (status table, band table), scope-and-refusals.md (refusal row,
  multi-arm row), validation-methods.md (describe() table, weights), natural-extension-verdicts.md
  (k) -> shipped + full conditions row, references.md (X17 read, drtmle recode provenance, RM5
  narrowed), evidence.md (per-arm design witness row), validation-grid.md + the two OAT method-
  evidence pages ("this study fits oat_design='shared'"), technical-reference/index.md,
  user-guide/methods-learners.md, ctmle.py module/class docstrings, methods.py docstrings.
  omitted_variable.py:197 refusal text still accurate ("the fitted outcome regression under 'oat'").
  Prose: one paragraph-length finding fixed; --update leaves 3 findings, 0 undecided.
  X29 links point at ../roadmap.md (no anchor) until the roadmap row exists.
- Commit 6f5a7049: study harness (canonical_ctmle_oat_per_arm.py, ctmle_oat_per_arm_properties.py,
  laws extensions, R runner, regenerate.py, registry + descriptions), design test
  tests/unit/test_ctmle_oat_per_arm_study_design.py (14 pass), docs. generated_design_plugin reason
  reworded to "F19 in docs/roadmap.md tracks the shared design, and X29 tracks missing outcomes and
  strata" (test_inference_status_registry requires "<reopened_by> in docs/roadmap.md").
- Checks: ruff format/check clean, mypy clean, sphinx-build -W (nox docs equivalent) exit 0,
  prose ledger 0 undecided. Bit-identity re-run after all edits: unchanged (only the shared OAT
  bootstrap's stored inferential flag). CTMLE/OAT/sweep/doc-runtime group (-n 2): 2149 passed,
  2 failed = docs/examples/interventions.ipynb execution stamp (untouched by X17; pre-existing).
  Registry/evidence group: failures only the known pre-existing X12/X13 artifact set, the declared
  not-yet-run X15 studies, and ctmle-oat-per-arm's artifact gates (no manifest until the run),
  the same pattern X15 records.
- Smoke (20 reps per cell, single process, _x17_smoke_props.log): no failures; measured
  s/fit -> property budget 1.75 CPU-hours single-process timing (generated_design 4x4800 is 0.94 h).
- Failure-only probe (_x17_failure_probe.log): 2,000 draws of all 17 fitted property cells, the
  joint cell, and both primary scenarios (each with the shared fit): 0 failures anywhere.
- Declaration commit 168f0515 (seeds, budgets, revert cells, owner wording, failure probe and
  measured budget in CONFIGURATION). Pushed origin/agent/beta-x17 (run guard needs HEAD = upstream).
- Commits: 0a58dc99 code+tests; 6f5a7049 study+docs; 168f0515 declaration.

## Remaining steps (exact)

1. When agent/beta-x15 gains commits (or after X15 merges): `git merge agent/beta-x15` (or
   `git merge origin/main`), rerun `pytest -q -n 2 tests/unit/test_outcome_adaptive_per_arm.py
   tests/unit/test_outcome_adaptive_status.py tests/unit/test_ctmle.py tests/e2e/test_ctmle.py
   tests/unit/test_ctmle_oat_per_arm_study_design.py`, the bit-identity compare
   (`PYTHONPATH=<wt> .venv/Scripts/python.exe ../cleverly-beta-plans/_x17_bitid.py
   ../cleverly-beta-plans/_x17_bitid_base.pkl compare`; expect only the 5 oat_bootstrap
   boot_inferential diffs), and the mutation runner (`_x17_mutate.py`; expect 9/9 caught).
2. Roadmap (deferred until X15 lands; re-check IDs first): delete the X17 grid row and section;
   add X29 (grid 1.12 right after X17's slot, contract of plan 2.7); narrow F19 to the shared design
   + uniformity for both designs and its grid row ("Every oat_design='shared' fit, and every
   per-arm fit with missing outcomes or strata, refuses ..."); fix every `#x17-...` link
   (`grep -rn "x17-outcome-adaptive" docs src tests`). Point the two `[X29](../roadmap.md)` links
   (collaborative-tmle.md, scope-and-refusals.md) at the new X29 anchor. Add the X29 verdict row in
   natural-extension-verdicts.md: the next free letter is (o) ((m), (n) are taken), with its
   conditions row, and update "fourteen compositions" to fifteen.
3. Run the study once, last, on all cores with nothing else heavy: after re-merging, push again so
   HEAD == origin/agent/beta-x17, then
   `python -m tests.canonical.drtmle_oat_per_arm.regenerate` (Python phase, then R phase; the
   regenerate main does both in order). Gated policy. Apply the declared red-cell rule: a red
   positive coverage/calibration cell in REVERT_CELLS or a red primary coverage row of the subject
   with no defect -> set OAT_PER_ARM_INFERENTIAL = False, add the red-cell sentence to the
   generated_design_plugin reason (drop "For an interval, fit oat_design='per_arm' ..."), switch the
   study to publication_policy="reporting", docs say per-arm intervals are withheld; owner row
   RED_CELL_OWNER gets an ID from the orchestrator. `revert_flag_red_cells(summary, performance)`
   in ctmle_oat_per_arm_properties lists the red revert cells.
4. After the run: write docs/technical-reference/method-evidence/outcome-adaptive-per-arm-c-tmle.md
   from the artifacts (laws + law numbers from oat_per_arm_laws.design_numbers, pairing incl. the
   rebuilt-curve check, design_gap from design-gap.csv quoted through claims.py, fit-diagnostics
   rows_at_bound/gn gap, superefficiency read off the root_n ladder vs the law EIF SD, limits),
   add its validation-grid row and method-evidence index entry, update evidence.md and
   collaborative-tmle.md evidence rows ("Declared, and not yet run" -> results), red-cells.md if
   needed, tests/canonical/drtmle_oat_per_arm/README.md if the harness expects one.
5. Final checks: ruff format/check, mypy, full `pytest -q -n auto --dist loadgroup` (when cores are
   free), `python -m tests.prose` + `--update` (judge findings), `nox -s docs`; `git merge
   origin/main`, CRLF check on added files, then PR (orchestrator).

## Impl-review remediation (2026-10-07, X17-impl-review.md)

Merged origin/main (8d01ee13; X29 free on main, grid keeps main's X31/X26 and this branch's X2/X35).
Commits: 24415951 code+tests (M2, M1, m1, m2, m4, m5), c2934f63 docs+roadmap (M2 docs, M3, m1 docs,
m7), ff550d12 re-declaration (B1, m3, m6). Pushed; HEAD == origin/agent/beta-x17.
- B1: modules= gained the six missing modules; `_required(STUDY) - modules` is empty.
- M1: cross-fitted longhand with weights on both laws to 1e-8 + in-test controls (column swap,
  dropped weights, wrong prediction column, stitched design in each fold).
- M2: per-arm + weights_estimated -> estimated_weight_plugin (precedent_status); reason names both
  fits; weighting.py text; withholding test + mutation control; docs rows (e)/admitted/inference/
  scope/roadmap F5.
- M3: X17 row+section removed, X29 added at 1.11 (+ verdict (o), conditions row, "fifteen"), F19 +
  its grid row narrowed, F21 sentence names X29, both X29 links anchored.
- m1: 13 committed in-test mutation controls (tests/unit/_source_mutation.py) + ignore-flag control;
  docs name them.
- m2: tests/unit/test_shared_oat_replay.py (replicate 0 of both ctmle3 studies, rtol 1e-10).
- m3: power cell n=2,000 (0.9999 per-arm SD, 0.955 EIF SD); EIF_CURVE_SD; SDs tied to the law at
  5,000 draws in the design test.
- m4: weight report text qualified; weighted-fit test.
- m5: Brier per arm and each truncation-curve row recomputed from the arm's own column, with
  complement witnesses.
- m6: R failure probe 100 replicates/law (_x17_rfail): 0 failures, points <= 3.5e-7, SEs <= 5.7e-9;
  gn gap up to 7.3e-3 only on rows at cleverly's two-sided bound (rows_at_bound <= 3 of 1,500).
  NOT changed: R error -> recorded failed replicate. Every R runner in the repo aborts on a raised
  replicate (study_collect refuses), and the Python summary refuses a cell that lost one; changing
  it would need harness changes. Reported to the orchestrator.
- m7: references.md contradiction, validation-methods paragraph split, properties docstring, notebook
  table + both ctmle3 READMEs say shared design, root_n TMLE comparison recorded as a deviation (in
  the properties docstring; add to the PR body).
- Checks: ruff/mypy clean; targeted -n 2 group 4219 passed; bit-identity unchanged (5 flag diffs);
  prose 0 undecided; sphinx -W exit 0. Study not run (orchestrator will give the go).
- Calibration sizing rule (AGENT-BRIEF 2026-10-07): pass probability under perfect calibration
  (calibration_pass_probability of canonical_full_refit_bootstrap, SE band (0.93,1.07), coverage
  band (0.92,0.98), 99%) was 0.39 at R=1,000 and 0.14 at R=800. Raised binary_active,
  three_arm_active, binary_weighted and binary_repeats calibration cells to R=2,000 (0.935);
  generated-design cells at R=4,800 give 1.000. Design test asserts >= 0.90 per positive
  calibration/generated-design cell. Budget about 2.2 CPU-h properties. Commit e95e688f, pushed.

## The run (2026-10-08)

- Merged origin/agent/beta-x15 (fe501200; roadmap conflict: X15 and X17 rows/sections dropped, X29
  kept at 1.11, X35 dependency text from X15) and origin/main (ad722652: #271 TimeToEvent API pin,
  #272 roadmap plan). No new declaration: src/ is unchanged by both merges; the only study-module
  changes are X15's own known-mechanism properties modules, which ctmle-oat-per-arm does not import
  (provenance walk: no unlisted module, no known_* module required). Design test + replay +
  per-arm tests: 65 passed. Pushed; HEAD ad722652 == origin/agent/beta-x17, tree clean.
- Launched `python -m tests.canonical.drtmle_oat_per_arm.regenerate --jobs 12 --reference-jobs 3
  --cache C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x17_cache` at ad722652, PID 21912.
  Logs `_x17_run.log` (stdout) and `_x17_run.err` (stderr). KEEP `_x17_cache` until the PR merges.
- Early stderr: PositivityWarning "6.8% of units outside [0.01, 0.99]" from some fit; check whether
  it is the shared-design design_gap fit (expected: the shared limit separates W1) or the per-arm fit
  (rows_at_bound in fit-diagnostics.csv answers it).

## The revert (2026-10-08, orchestrator decision (b))

- OAT_PER_ARM_INFERENTIAL = False; generated_design_plugin reason names condition (v), R24, the
  study's red cells, "For an interval, fit TMLE", F19 for both designs. estimated_weight_plugin
  reason/docs back to DRTMLE-only; weight report: oat reports no SE.
- Tests pin the withheld status; flag_set fixture (monkeypatch True) keeps the dormant path and
  its controls; revert-flag mutation control kept. e2e per-arm test now withholds; sweep
  ctmle_oat -> *_LIVE; design test asserts flag False.
- Diagnostic committed: tests/diagnostics/x17_generated_design/{__init__,run}.py + reading.txt
  (re-run reproduces _x17_diag.log exactly; reads plugin_std_error).
- Docs: collaborative-tmle (status column, construction note, R24 row, condition (v), key's cases,
  withheld, new section "The applied revert" at file end with red-cell table and diagnostic
  table, evidence rows), inference, scope-and-refusals, methods-learners, verdicts (k) does not
  qualify for an interval / (o) points only, validation-grid "either design", references,
  roadmap (F19 grid row + owner row widened to c'IF_beta and the per-arm red cells, F19 section
  paragraph + open item + acceptance, X29 opening points-only, F5 DRTMLE-only).
- Untracked run artifacts MOVED (cmp-verified) to cleverly-beta-plans/_x17_run_artifacts/.
- Step 3 case: rows READ the status -> the joint band cell (needs result.simultaneous / .ci /
  .std_error) and manifest publication_policy. Needs a fresh `reporting` declaration + a joint
  cell decision. Not re-run; waiting for orchestrator.
- Commits 50f039e4 (revert code+tests), f0fdf007 (diagnostic), 02af6a0e (docs/roadmap), merge
  2476d399 (origin/agent/beta-x15 at 75ff488a; no src change). Pushed; HEAD == origin.
- Checks: ruff, format, mypy clean; prose 0 undecided; sphinx -W exit 0; targeted -n 2:
  3158 passed, 1 failed (study_provenance manifest, unpublished study); test_method_evidence
  minus the slug: 3333 passed, 3 failed, all the unpublished per-arm study (no manifest, no grid
  row, claims.py wants properties.EFFICIENCY_RATIO_BAND because the record keeps
  calibration_efficiency_ratio=True). The last is a declaration defect to fix in the fresh
  declaration (set calibration_efficiency_ratio=False: superefficient estimator, no efficient
  bound claim) -- reproduced with the gated artifacts too.

## Fresh declaration (2026-10-08) -- 2f340342, pushed
- reporting; RED_CELL_OWNER "F19"; joint cell option (A) via _revert_undone() in fit_joint;
  calibration_efficiency_ratio=False; EXPECTED_RED (30 truth + 11 property); CONFIGURATION
  joint_cell / calibration_efficiency_ratio / cache; REFERENCE_METADATA revert_applied /
  expected_red. Design tests: expected-red rows declared; joint fit builds band and restores flag.
- Cache check (_x17_cache_check.py): reps 0,1,399,799 x both scenarios refit at HEAD == cached
  rows, samples, truth, all diffs 0. R runner unchanged since ad722652. Property smoke reps 0,1 of
  every cell (joint incl.) == gated property-replicates bit for bit.
- NOT RUN. Waiting for go (RM39a1 on the machine). Run command:
  python -m tests.canonical.drtmle_oat_per_arm.regenerate --jobs 12 --reference-jobs 3 --cache C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x17_cache
- At publication: add F19 CLAIMS for the per-arm red rows in tests/studies/evidence/red_cells.py,
  grid row, evidence page (state option (A)), document generation; then the unpublished-study
  failures (provenance manifest, ledger FileNotFound, method_evidence grid) clear.

## Re-run (2026-10-08)
- Merged origin/main (60048e47: #276 X15, #274 X13) -> 5f5e5337, pushed, HEAD == origin.
  src changes: tmle.py docstring; results.py/_inference_status.py parameter-status logic
  (constant_node_plugin, longitudinal only); known_mechanism/drtmle/longitudinal/assessment/study
  (not on the study's path); fractional_glm.py docstring. Not result-determining: cache check
  (8 replicates) and property smoke (reps 0,1 of every cell) still bit-identical after the merge.
- Launched PID 11928 at 5f5e5337: regenerate --jobs 12 --reference-jobs 3 --cache _x17_cache.
  Logs _x17_rerun.log / _x17_rerun.err. Python and R phases reused from cache; property phase
  running (~2.2 CPU-h).

## Corrected declaration and second re-run (2026-10-11)
- The first re-run (PID 11928 at 5f5e5337) published 43 red rows against 41 in EXPECTED_RED. The
  extra two, `generated_design/{binary,three_arm}_active__oracle_design`, pass their own rule and are
  red by the family's joint clause (estimated twin fails). REVERT_CELLS, declared before the first
  run, lists both, so EXPECTED_RED was a transcription error (HANDOFF-VALIDATION M6).
- Its 9 untracked artifacts moved, sha256-verified, to `_x17_rerun1_artifacts/` (SHA256SUMS.txt
  there); tree clean before the declaration.
- Declaration **acfaceb2** (pushed): EXPECTED_RED_PROPERTIES gains the two oracle rows with the
  reason; new EXPECTED_JOINT_CLAUSE_RED names them; module docstring paragraph "The corrected red
  set". Design test: the oracle-exclusion assertion became (a) each expected oracle row is a
  joint-clause row in REVERT_CELLS whose estimated twin is expected red, and (b) a post-run test
  (skips until the run is committed): each oracle cell passes its own rule, red_rows reads it red
  by the joint clause only, every other expected property row by its own rule, and the red set ==
  EXPECTED_RED. (b) was exercised against the rerun1 tables before commit: pass. No "11" text
  existed in code or docs (only here and in 2f340342's message). No seed, budget, law, margin or
  cell changed. Design tests -n 2: 26 passed, 1 skipped; ruff format/check clean; LF verified.
- Re-run PID 47612 at acfaceb2 (`regenerate --jobs 12 --reference-jobs 3 --cache _x17_cache`),
  ~12:03-12:12; Python and reference phases from cache, property phase recomputed; stderr empty.
  Logs `_x17_rerun2.log` / `_x17_rerun2.err`.
- Check `_x17_rerun2_check.py` -> `_x17_rerun2_check.log`: OVERALL MATCH True.
  - red_rows: 43 = EXPECTED_RED (30 truth + 13 property), none missing or extra, independent of
    float parsing; joint-clause rows == EXPECTED_JOINT_CLAUSE_RED; 0 paired reds.
  - manifest: subject commit acfaceb2, policy reporting, module/reference/artifact hashes all match,
    manifest expected_red == EXPECTED_RED.
  - vs rerun1: every table identical in content.
  - vs gated run (`_x17_run_artifacts`): properties.csv, fit-diagnostics.csv and
    property-replicates identical; the other tables differ only in float columns, max 1.7e-14
    absolute; every string/bool column (all verdict columns) equal; same red set.
  - With artifacts present, the design test file: 27 passed.
- Artifacts commit **2b5627f9** (9 files: 8 artifacts + manifest, LF, 0 CR bytes), pushed;
  HEAD == origin/agent/beta-x17.
- NEXT (cloud): publication under `reporting` -- F19 CLAIMS for the 13 property red rows in
  tests/studies/evidence/red_cells.py, the grid row, the evidence page (state option (A) and the
  corrected red set), the remaining checks, and the PR from X17-pr-body.md.
