# X27 progress (implementation agent)

- b867be5e merged agent/beta-x25 into agent/beta-x27. Conflicts: roadmap (dropped both X8 and F20
  sections/rows: X8 delivered in stack, F20 delivered on main), references.md (main's F20 text),
  natural-extension-verdicts.md (e from main, f/g from x25).
- Bit-identity probe `_x27_baseline.py` (record before edits, compare after): 8 subjects
  (longitudinal-msm, ltmle crossfit/survival/competing/weighted/categorical, clustered, logit
  in-sample MSM) EQUAL after the refactor and after the deletions.
- a2f549e0 core implementation + rewritten tests (1667 related tests pass at -n 2).
  Deviations: T1 saturated reduction needs tol=1e-12 (at 1e-10 one stacked solve stops one
  Newton step from separate ones: 1.1e-10 relative gap, measured `_x27_sat_probe.py`);
  T11 uses J=40 and J=21 (X25 floor 20 made J=12 non-inferential); T8 witness reads any node
  (1-NN at the outcome node moved no other-fold row on the chosen draw).
- next commit: new test file, T1-T14 + M1-M8 all pass (40 tests, ~25 s at -n 2).
  T14 measured ratios (seeds 0-4): max 0.104 -> pin 0.35 (`_x27_t14_probe.log`).
- e0e17486 docs (msm-projections pooled construction + theory + evidence table + limits;
  longitudinal-tmle, user guide, notebook where-next cell, architecture-invariants, evidence.md
  row, references.md note, verdicts part (l), scope row deleted, ordinary MSM page limit).
  sphinx -W build succeeded (evidence.md edited after build start: re-run at handoff); prose
  ledger 0 undecided; doc tests 1893 pass.
- d88613e7 study declaration: tests/studies/canonical_crossfit_longitudinal_msm.py,
  crossfit_longitudinal_msm_properties.py, tests/canonical/lmtp_ltmle_msm/{regenerate.py,
  run_study.R, README.md}, registry, descriptions, DIAGNOSTIC_PROPERTIES += in_sample_agreement,
  tests/unit/test_crossfit_longitudinal_msm_design.py. Smokes: primary-only 2 reps with R lmtp
  (early plan OK, lm.wfit identity OK, cleverly-lmtp mean diff ~1e-3); property budget=2 smoke,
  declared == published, summary == property_cells (_x27_smoke.log); timings 0.08-0.9 s/draw
  (~2 CPU-h Python total); band design p0=0.9245, corr -0.838 -> BAND_REPLICATES 4,000
  (_x27_band_design.log); failure probe 200/fit set: 0 failures (_x27_failure200.log).
  Plan deviations: link_calibration lives in interval_calibration as label duration_logit
  (same rule, derived controls); targeting untargeted arm = projection of the same fit's
  stitched initial (no extra fit); in_sample_agreement is a reported (diagnostic) family with
  its own law name (discrete_agreement) on the ladder stream; registered before run, so
  artifact-dependent fast tests (provenance/method-evidence) fail for this study until the run,
  as for the stacked X8/X24/X25 studies.

## READY FOR MERGE/STUDY - remaining steps
1. When X25 (and X8/X24) gain commits or land: merge them (and origin/main) into agent/beta-x27;
   rerun `_x27_baseline.py compare` is not needed post-merge unless sequential/msm change.
2. Roadmap (after X25 lands): delete X27 grid row + section; add to F1 acceptance "cross-fitted
   msm= over policy cells, through the pooled stacked update, with the T19 saturated reduction
   at n_folds=5"; rewrite any remaining #x27- links (grep docs).
3. With cores free: failure-only probe 2,000/fit set
   (`python _x27_probe.py failure 2000`, or failure_probe(2000, n_jobs=all)); drop any failing
   fit set (update STUDY.property_cells, FIT_SETS, design test) before the run.
4. Push agent/beta-x27 (run guard), then once, nothing else running:
   `python -m tests.canonical.lmtp_ltmle_msm.regenerate` (Python then R phase; image
   cleverly-lmtp-crossfit:1.5.4). LF artifacts; verify manifest hashes.
   Red-cell route + failure rule as declared in the study module.
5. `python -m tests.studies.evidence.document --slug cross-fitted-longitudinal-msm`; write the
   page docs/technical-reference/method-evidence/cross-fitted-longitudinal-msm-projection.md
   (measured table, limits: no repeated-sampling cell for survival/competing/weighted/clustered;
   lmtp two-construction caveat + 9996b04; learner caution); link it from msm-projections
   evidence table (~:281 and the new evidence table), evidence.md row, index.md, validation-grid,
   ordinary-longitudinal-msm page limit line, references if needed.
6. ruff, mypy, full fast suite `pytest -q -n auto --dist loadgroup`, prose (+--update, judge),
   `nox -s docs`.
7. PR body: default change (LTMLE(msm=...) now cross-fits with 10 folds; CausalStudy
   MSMProjection with default CrossFitting runs), deletions (slabs, fold-local path, stitching
   rows/STITCHED_SCORE_Z_TOLERANCE/z), bit-identity probe, mutations M1-M8, study + command.

## Impl review remediation (50af4f5a)
- All 10 findings addressed. Finding 1 per orchestrator decision (recorded in X27-plan.md
  "Orchestrator decision"): harness-supported X25-style rule. Finding 2: REDUCTION_TOL 1e-11
  (_x27_tol11_probe.py: all fits converge, max gap 4.7e-12 coef / 4.7e-11 curve), pins 10*tol
  and 50*tol, ConvergenceWarning -> error, msm-projections gap sentence. Finding 4:
  in_sample_agreement rows = |diff|/SE_cf, summary column mean_abs_difference_over_se (page must
  quote it via claims.py after the run). Finding 10: study "covers/pairs" claims removed until the
  run (re-add to msm-projections evidence table, evidence.md row, ordinary MSM page limit with the
  new page link in step 5).
- Checks: ruff, 1861 related tests at -n 2, prose 0 undecided, sphinx -W build succeeded.
- Remaining steps unchanged (list above).

## Run and publish (2026-10-04)
- 463eb85d merged agent/beta-x25 0dcffe6b (contains main 12fd6820): roadmap took x25 side,
  verdicts row (f) ours. X27-related tests 203 pass.
- Roadmap: X27 row+section deleted; F1 acceptance gains cross-fitted policy cells; no #x27- links.
- Declared failure probe 2,000/fit set (_x27_failure2000.log): n_500 rung 5 failures (streams
  393, 602, 945, 1323, 1813; "always" followers in a training fold all events) -> dropped per rule;
  rate rows need 3 sizes -> sibling n_1000 rung substituted after its own 2,000 probe (0 failures,
  _x27_n1000.log). Note: commit 7a? "Drop the n = 500 rung" was pushed with a failing design test
  (fixed in the next commit 00d43889).
- Study run once at pushed 00d43889 on 16 cores: EXIT 0; 4/4 truth, 2/2 paired, 37/37 properties.
  Manifest hashes match committed blobs (LF).
- Page generated; links: validation grid, tech-ref index, method-evidence toctree, msm-projections,
  evidence.md, ordinary MSM page. document.py renderer for in_sample_agreement; post-run
  None->NaN in summarize (byte-identical CSV; module hash in manifest is pre-edit).
- Full fast suite 15996 passed/247 skipped; ruff, mypy, prose 0 undecided, nox -s docs OK.
- Pushed; branch ahead of main 21, behind 0 (no conflicts). PR body at X27-pr-body.md.
- Merged origin/main d05a0eee (X25 landed), clean; 4830 related tests pass; pushed; compare main...x27 ahead, behind 0.
- Ledger row for the post-run properties-module edit (gate reads study_module_sha256); 4723 gate tests pass; nox docs OK; pushed.
