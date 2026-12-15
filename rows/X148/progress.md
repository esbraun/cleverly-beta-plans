# X148 progress

## Current state

- State: fixing. Audit done (11 findings). Minors merged (cleverly-tmle #1015, 7777a350). F7 merged (#1025, 81da6e96). X148-F11 (minor: the adaptive TMLE cv form's df and acceleration read the terms its variance sums) is implemented on cleverly-tmle `claude/x148-f11`; its regeneration design review (Opus) is clean after a fold-size witness was added. Brief `rows/X148/fixes/F11/brief.md`: declared reruns of `adaptive_tmle_trial` (cloud runner) and `adaptive_tmle_selective` (local queue). Next: the runners report; read the gates, check only CI and coverage moved on cv cells, refresh the quoted figures, open the F11 PR. Then C5 (X145 label cross-check).
- Branches: cleverly-tmle `claude/project-thread-r287e0` (#1015), `claude/x148-f7` (F7, no PR yet); plans `claude/project-thread-r287e0`.
- Open PRs: cleverly-tmle #1015; the plans PR of this step.
- Running jobs: none that need handoff (local targeted tests and the impact script are rerunnable: scratchpad `f7/study_impact.py`, copied into `fixes/F7/study_impact.py`).
- Scratch: /tmp/audit-X148 (delete when the row closes).
- Open decisions: none.
- Next step: merge #1015 on green CI (merge commit) and tell the coordinator, X146 (F6 fixed X146-F7) and X150 (base.py hunks). Run the F7 implementation review (Opus medium, fresh subagent) on `claude/x148-f7`, remediate, open its PR after #1015 merges, merge on green. Read X145's label cross-check output for C5 when it is ready.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: promises.md (35 promises), 13 probes, findings X148-F1 to F9, coverage.md; exploratory save size at 100k x 100.
- 2026-12-06: R0 save and load cells on the X145 harness (default and keep_learners): file 2.07 frames, load peak 1.3 designs, no threshold breach; `rows/X136/audit-evidence-X148.md` started.
- 2026-12-06: findings review (Opus, fresh subagent): no blocker or major; all nine confirmed; new X148-F10 (point result not a Mapping); F6 marked duplicate of X146-F7, F8 partial duplicate of X149-F4 (also-seen line added); coverage gaps closed (bit-for-bit repeats, rcParams and thread pools, R0 warning count, hand-read summaries).
- 2026-12-06: R1 save cell (CatBoost, kept learners): file 2.18 frames, load peak 1.5 designs, fit 194 s warm; evidence file complete. Minors fix plan written (rows/X148/fixes/minors/plan.md), plan review running; cleverly-tmle branch claude/project-thread-r287e0 has F6 and F8.
- 2026-12-06: plan reviews 1 and 2 (rev 3); all nine minors implemented with tests; X145's fuzz leads on the dose and mediation frames are F2 (fixed); Opus implementation review (1 major: object-array digest unstable; 6 minors) remediated; docs build clean; cleverly-tmle #1015 opened.
- 2026-12-07: F7 implemented on cleverly-tmle `claude/x148-f7`: `fold_evaluated` rule (rows, clusters with the fold partition, ATMLE fold-centred form), repeated point fits combine covariance, contrast, ratio and MSM means over stored draws. Study impact over every cv_evaluation study module with a draw_and_fit: `fixes/F7/study-impact.md`.
- 2026-12-07: F7 implementation review 1 (Opus, fresh subagent): 2 test blockers, 3 majors (adaptive TMLE cv df moved registered intervals by up to 0.1 % of width; stale docs; missing part (a) tests), minors and nits; all remediated on 47654aba. The adaptive TMLE within-fold df split out as X148-F11 (needs study regeneration); F7 keeps the shipped reading, re-measured 0 change. Re-review running.
- 2026-12-07: F7 re-review (Opus): one blocker (inference.md paragraph over six sentences) and nits, fixed on 551cbc13; adaptive_tmle_selective re-measured 0 on final code. #1015 merged after fixing the survival job-order test to read `result.fit_warnings` (records_fit keeps its records). F7 PR #1025 opened.
- 2026-12-07: #1025 (F7) merged. F11 implemented; Opus regeneration review: fix right, full rerun of both records forced, no verdict can flip, one major (no witness for the fold-size weight) fixed. Smoke at 4 replicates on 4 cores: trial 66 s, selective 331 s. Brief written.
- 2026-12-07 18:20Z: F11 runs started at 65a9ed7f. Trial on a cloud runner (4 jobs, scratch /root/.cache/cleverly/runs/adaptive-tmle-trial/978a30682e76, result to claude/x148-f11-trial, about 13 h). Selective on eudaimonia (queue 69, 16 jobs, same stack as the record, result to claude/x148-f11-selective, about 2026-12-08 17:30Z). Checkpoints on tmle claude/x148-f11-ckpt.
- 2026-12-15: resumed after the pause. X148-F11 had merged as cleverly-tmle #1110 (2026-12-10, both records regenerated at 65a9ed7f, no verdict changed; the old records predated the skew-widened t on this estimator, so every interval widened about 0.4 %, not only by F11's within-fold df). C5 closed with X145's cross-check at main 5535a74b (coverage.md). Row closed.
