# RM39a1 progress

Worktree: C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rrunner
Branch: agent/beta-rm39a1 (from origin/main 572501b8)

## Status

- [x] step 0 of checklist: branch created; X15 (origin/agent/beta-x15) and X17 (origin/agent/beta-x17)
      have no edits to study_harness.R, the three in-place runners, regenerate.py or declared_run.py.
- [x] plan rev 3.2 changelog (M16, n14-n21) as section 11 of RM39-plan.md; n19 in section 6
- [x] harness R functions (3.1, 3.2, 3.5, M16): shared block in _rm39a1_shared_block.R, spliced by _rm39a1_splice.py (rerun after any block edit)
- [x] three in-place runners spliced; RM19 wrapper sets CLEVERLY_R_NO_RETRY=1 with header comment
- [x] fixtures (fixture_runner.R, fixture_random_runner.R), smoke.py, determinism.py written (NOT run: need the machine)
- [x] regenerate.py / declared_run.py / seeds.py
- [x] fast tests: test_harness_drift.py, parity widening, test_canonical_resume.py (key, leaf, lock, exit, scope, cleanup, seeds), test_harness_fixture.py (gate; RED until smoke runs)
- [x] provenance rows via _rm39a1_ledger.py (RERUN after any edit of the harness or the 3 runners)
- [x] docs (testing-strategy 'Resume a study run', method-benchmarking bullet) + roadmap row rewrite + prose ledger clean; nox -s docs passed
- [ ] machine-heavy: step 0.1, 0.2, 0.3, smoke runs, fast suite (WAIT FOR GO)

## Recorded hashes (origin/main 572501b8)

- study_harness.R 63defdd896ff... in 45 manifests
- run_ctmle3_oat.R 13621c4382f4..., run_ctmle.R d8567c5d8a3b..., run_drtmle.R d3e3814046e5...

## Notes

- Light probes (1 GB, tiny data) in %LOCALAPPDATA%/Temp/rm39a1probe passed: plain, kill, kill twice (exit 3), error (exit 1, _fatal), vanish (no progress, exit 3), onecore, preschedule kill, scenario shape, stream kill, STOP_AFTER resume bit-identical with random fixture, 1 vs 2 cores identical, calibration fitter+stream. These are debugging probes, not the committed smoke.
- Smoke docker runs use --init so an in-container parent kill exits 137 (PID 1 ignores SIGKILL otherwise). Reference.run adds --init on the Rscript path.
- Re-splice after any shared-block edit: .venv/Scripts/python.exe ../cleverly-beta-plans/_rm39a1_splice.py, then _rm39a1_ledger.py.
- Two probes (tmle_cde/probe_native_result2.R, tmle_mar_arm_indexed_cvtmle/probe_scale_workaround.R) source the harness but fit inline: the driver skips calibration for any runner without study_fitter/study_stream/study_calibrate (regex _CALIBRATES). Their fits do not go through study_fit_group, so the harness edit cannot reach them.
- Nested-fork grep (determinism.nested_fork) excludes the shared block, comments, the group dispatch mclapply and future::plan(future::sequential): 0 of 53 targets flagged.
- Stream ids r%09d need replicate-ordered archives; study_stream refuses otherwise (guard added). Step 0.2 runs every stream runner and would expose a misordered archive.
- Host scratch key (runs/<slug>/<host12>) cannot include the samples hash (drawn later); the leaf key12 adds reference files, harness, samples and truth content. Seeds file and group-id list are functions of key fields, so not hashed separately.
- Light test status (2026-10-08): ruff clean, mypy clean; new tests pass (test_canonical_resume 38, drift 10, declared_run incl. --fresh and resume-note, regenerate, parity widened 252, rm19, study_provenance). test_harness_fixture RED by design (no fixture-manifest.json until the smoke runs).
- An earlier combined -n 2 run had one xdist worker die near the end ('node down'), with X15/X13 jobs loading the machine; rerunning files separately to find it.

## Handback 1 (2026-10-08): code and light tests done, waiting for the machine

Commits on agent/beta-rm39a1 (pushed): 94256627 (the work), merge of origin/main (#275; ledger conflict resolved: keep the four RM39a1 rows, drop the longitudinal_mtp_runner.R row main removed).

Remaining, all machine-heavy (need the go), in this order:
1. Step 0.1: `python -m tests.canonical.harness_fixture.determinism inputs --work W --studies canonical-ctmle-oat,canonical-ctmle-selector,canonical-drtmle` then `... off-harness --work W`. Different bytes -> STOP and report.
2. Smoke: `python -m tests.canonical.harness_fixture.smoke` (tmle3 image; memory cases use -m 6g and a 1.5 GB heap). Commit smoke/*.csv, smoke/results.json, fixture-manifest.json (LF). Then test_harness_fixture.py must pass. If a case fails, fix the harness/fixture, re-splice, rerun _rm39a1_ledger.py, rerun the smoke.
3. Step 0.2: `determinism inputs --work W` (all studies; draws 3 replicates each with draw_and_fit), then `determinism probe --work W`.
4. Step 0.3: `determinism full --work W --runners <consumed or flagged>,ctmle3_oat/run_ctmle3_oat.R,ctmle_selector/run_ctmle.R,drtmle/run_drtmle.R,tmle3/run_tmle3.R,lmtp_regimes/run_study.R`. Any DIFFERS -> STOP and report.
5. Commit determinism.csv; full fast suite `pytest -q -n auto --dist loadgroup`; PR body numbers (determinism table, memory smoke both calibration terms, fork cost, chunk default).
- No scratch was left in %LOCALAPPDATA%/cleverly/runs; the cleverly-cache volume does not exist yet.

## Machine go (2026-10-08)

- Step 1 (0.1): ctmle3_oat, ctmle_selector, drtmle at 572501b8 identical at 1 and 2 cores. Inputs in %LOCALAPPDATA%/Temp/rm39a1det.
- Step 2 (smoke): first run exposed two gaps (chunk not logged without a retry pass; 2 GB plan case did not bind on memory). Fixed (retry-loop log line; per-worker 500), re-spliced, ledger refreshed, smoke rerun: gate 18/18. Committed 9979ae2b. Smoke scratch %LOCALAPPDATA%/Temp/rm39a1smoke.
- Step 3: inputs for all studies running (RM39a1-inputs.log).
- Step 3 (0.2): first probe gave 'exit 1' for stream runners: my probe cut samples to replicate 0 but not truth.csv, so study_collect refused the short table (correct behavior). Fixed with cut_truth; reran those 19. ltmle/generate_reference.R is a fixture generator, not a runner: _RUNNER now needs study_arguments( or length(args) != 3; row dropped.
  Probe result: untouched = drtmle family, tmle3_cvtmle, tmle_* runners, ltmle_few_cluster, multi_arm_drtmle, tmle_cde, point_survival; no harness fit = 2 probes; consumed = tmle3/ltmle/ctmle families and every lmtp/npcausal/categorical/stochastic stream runner.
- Step 4 (0.3): batch A (13 non-stream) running -> RM39a1-fullA.log; batch B (17 stream) next. Batch lists in rm39a1det/batchA.txt, batchB.txt.
- Step 4 batch A: 13/13 identical (ctmle3_oat, ctmle_selector, drtmle, ltmle, ltmle_msm, ltmle_survival, multi_arm_ctmle3_oat, multi_arm_tmle3, tmle3, tmle3_msm, tmle3_stratified, tmle3_stratified_msm, weighted_ltmle).
- Batch B was ~10 min/target and recorded only at the end, so I stopped it (TaskStop + killed the orphan python and container). Rows now record per target. Recovered 2 categorical rows (identical). The 3rd row (clustered-cross-fitted-ltmle) read DIFFERS but only because my stop interrupted both new-code runs (exit 143 = SIGTERM; 3221225794 = 0xC0000142, docker CLI failed to start during shutdown); no new output existed; old 1/2-core identical. Row dropped, target rerun in batch B2 (RM39a1-fullB2.log).
- Step 4 complete: 32/32 full checks identical (13 batch A, 2 recovered categorical, 17 batch B2). Coverage verified: every consumed pair plus drtmle/tmle3/lmtp_regimes has a 0.3 row. Committed 96aebe11.
- Side effect found and reverted: determinism.targets() runpy-ran ctmle_logistic_plugin/regenerate.py (no shared driver), which rewrote that fixture's manifest image_id. Reverted with git checkout; targets() now skips scripts without a driver import.
- Step 5: full fast suite `pytest -q -n auto --dist loadgroup`: 17228 passed, 270 skipped (15 min). ruff clean. Pushed 96aebe11.
- PR body draft: RM39a1-pr-body.md. Volume cleverly-cache holds only empty /cache/harness-fixture-smoke.
## Handback 2 (2026-10-08): steps 1-5 done; PR not opened (orchestrator opens it).
- After handback-2 notes: main moved (#276 X15, #274 X13). Merged (5934d38b). X15 added known_mechanism, known_mechanism_drtmle, known_node_mechanisms (harness 63defdd8, now 48 manifests). Probe: 2 untouched, known_node_mechanisms consumed -> full check identical (old run uses current runner bytes + old harness, since the runner postdates 572501b8). Committed and pushed.
- Fast suite on merged state: 17628 passed, 284 skipped. Final.

## Status 2026-10-11 (orchestrator)

- PR #277 is open at cdafe2e9 with CI green. The Opus implementation review died on the rate limit; re-run it, writing RM39a1-impl-review.md.
- A remediation that touches R behaviour needs the Docker smoke tests and determinism checks re-run locally, through the Study queue.
- Clean up the scratch after merge: `%LOCALAPPDATA%/Temp/rm39a1det`, `rm39a1smoke`, and the cleverly-cache volume path `/cache/harness-fixture-smoke`.
