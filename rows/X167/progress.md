# X167 progress

## Current state

- State: IMPLEMENTATION PHASE (thread "Implement X167 Deep LTMLE memory fix"). Changes 1-7 and 9 implemented on cleverly-tmle `claude/x167-f1` (head b9e2509f, base main f29d9f85): compact `PanelTokens`, chunked padded build with the sequential carry, float32 compact training cache gathered per batch, chunked forward passes (power-of-two rows), callers, docs paragraph, `_DISPATCHING` allow-list edit (pre-approved shared test: adds `TDTransformer._fit_batches`, removes the stale `predict_panel` entry). Unit witness `tests/unit/test_joint_panel_chunks.py` (change 8 (a)) passes, 21 tests incl. all mutation controls; 287 targeted torch/joint tests pass; ruff and mypy clean.
- Plan rev 3.2 amendments: A1 intercept (354 MiB PSS per worker, line stated with intercept separate, Eric card 12-10 19:33Z), A2 torch kernel batch-size non-invariance and power-of-two forward chunks (eval_rows correction, loss-only rule fixed before launch, build-only budget), A3 (no 1,000-level cell: LongitudinalData caps covariates at 50 levels; grid adds worker and batch cells; held-out set = `cells.py heldout`), A4 (two-epoch calibration with an in-range default-epoch control; R1 carries a sidecar).
- Runner briefs written and Opus medium design review remediated (plans 553351b08, 98d4d0813, 172047f97, 79a3ef6de): A = A/B identity (`rows/X167/fixes/F1/ab/runner-brief.md`, 12 runs); B = calibration (41 cells), C = R1 time cell on 4 cores, D = pin-vs-branch pair (all in `rows/X167/fixes/F1/guard/runner-brief.md`). Commits for runners: tmle claude/x167-f1 b9e2509f, pin 4b50873d, plans 79a3ef6de.
- Branches: cleverly-tmle `claude/x167-f1`; plans `claude/project-thread-02mm12`.
- Open PRs: this plans PR.
- Running jobs: runners A-D requested from the coordinator 12-10 (Sonnet medium); results branches claude/x167-cal-results, claude/x167-time-results, claude/x167-pair-results (and the A/B brief's).
- Scratch: /tmp in the thread container only.
- Open decisions for Eric: none.
- Next step: wait for runner reports; then fit the guard joint family from calibration records (n_jobs=4 cells: PSS with record baseline_memory, no shm double count; LP objective wording as X137 fit5.py) (change 10) and X163 owner sign-off; docs_impact and `nox -s docs`; fresh Opus medium implementation review; held-out cells runner (`cells.py heldout`); F3 if R1 exceeds 4 h; PR after studies pass.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-10: thread "Deliver audit row X167" took the row; probes p01, p02 written and pass.
- 2026-12-10: probes p03 (refusals), p05 (labels), p06 (memory trace), p07 (memory guard) and the scale n ladder; blocker X167-F1 confirmed and reported to the coordinator; F2 minor; promises, coverage and evidence written.
- 2026-12-10: findings review 1 (Opus medium); F1 fix-table entry 1j; plan rev 1, plan review 1, rev 2, plan review 2, rev 3, delta review 3, rev 3.1. Plans PR #1552. ensemble-n2k stopped after fit0 (1,061 s, partial record). Plan phase handed off.
- 2026-12-10: implementation phase started; intercept measured (354 MiB PSS/worker), Eric card: line with intercept separate. Changes 1-7, 9 pushed to claude/x167-f1; unit witness passes; torch batch-size finding recorded as plan amendment A2.
- 2026-12-10: runner briefs A-D, probe sidecar (VmHWM reset), cell sets; Opus medium design review (2 must-fix, 10 should-fix) remediated; amendments A3, A4; runners requested.
