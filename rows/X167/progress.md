# X167 progress

## Current state

- State: IMPLEMENTATION PHASE (thread "Implement X167 Deep LTMLE memory fix"). 12-10 late: Opus medium implementation review (covers X163 invariants; no blocker, M1/M2 + m1-m3 remediated at tmle 0c4171f6, 244 targeted tests pass, `nox -s docs` pass); runner C R1 cold wall 84.3 min on 4 cores, so no F3 in this PR (plans #1561); X137 thread confirmed no conflict with b202dd66. Plan rev 3.4 (A6: remediation, held-out acceptance). Job H (held-out, H1-H4, change 11 cells restored) brief written; Opus design review (5 must-fix) remediated (traced twins at 100k tiny, mechanical acceptance rule in A6, collect.py skips sidecar-less cells, stack flagged at tmle 99b2c364, torch pinned to B's 2.15.0+cpu). Change 10 (guard joint family) DONE on `claude/x167-f1`: code 8ec5cf22, fit b202dd66 (records `tests/diagnostics/x106_j2d_memory/joint/`, generator `joint_*`, reference section "The joint learner in the guard", test `test_longitudinal_memory_guard_joint.py`, 16 pass; 231 guard/joint targeted tests pass); amendment A5 in plan rev 3.3. Changes 1-7 and 9 implemented on cleverly-tmle `claude/x167-f1` (b9e2509f, base main f29d9f85): compact `PanelTokens`, chunked padded build with the sequential carry, float32 compact training cache gathered per batch, chunked forward passes (power-of-two rows), callers, docs paragraph, `_DISPATCHING` allow-list edit (pre-approved shared test: adds `TDTransformer._fit_batches`, removes the stale `predict_panel` entry). Unit witness `tests/unit/test_joint_panel_chunks.py` (change 8 (a)) passes, 21 tests incl. all mutation controls; 287 targeted torch/joint tests pass; ruff and mypy clean.
- Plan rev 3.2 amendments: A1 intercept (354 MiB PSS per worker, line stated with intercept separate, Eric card 12-10 19:33Z), A2 torch kernel batch-size non-invariance and power-of-two forward chunks (eval_rows correction, loss-only rule fixed before launch, build-only budget), A3 (no 1,000-level cell: LongitudinalData caps covariates at 50 levels; grid adds worker and batch cells; held-out set = `cells.py heldout`), A4 (two-epoch calibration with an in-range default-epoch control; R1 carries a sidecar).
- Runner briefs written and Opus medium design review remediated (plans 553351b08, 98d4d0813, 172047f97, 79a3ef6de): A = A/B identity (`rows/X167/fixes/F1/ab/runner-brief.md`, 12 runs); B = calibration (41 cells), C = R1 time cell on 4 cores, D = pin-vs-branch pair (all in `rows/X167/fixes/F1/guard/runner-brief.md`). Commits for runners: tmle claude/x167-f1 b9e2509f, pin 4b50873d, plans 79a3ef6de.
- Branches: cleverly-tmle `claude/x167-f1`; plans `claude/project-thread-02mm12`.
- Open PRs: plans #1559 (runner B results); this plans PR (collect.py, A5).
- Running jobs: B DONE (41 cells, plans #1559). A, C, D requested/started 12-10 (Sonnet medium); results branches claude/x167-cal-results, claude/x167-time-results, claude/x167-pair-results (and the A/B brief's).
- Scratch: /tmp in the thread container only.
- Open decisions for Eric: none.
- Next step (12-10 late): Opus design review of job H, coordinator starts H1-H4 at tmle 99b2c364 + plans head; read A, D, H reports; extend JOINT_RANGE per A6; docs_impact; tmle PR. Superseded next step: X163 owner sign-off on the `_memory_guard.py` diff (owner branch gone; coordinator asked); `nox -s docs` and docs_impact; fresh Opus medium implementation review; held-out cells runner (`cells.py heldout`, at tmle b202dd66 or later); read runner A, C (R1 time: F3 if > 4 h on 4 cores) and D reports; PR after studies pass.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-10: thread "Deliver audit row X167" took the row; probes p01, p02 written and pass.
- 2026-12-10: probes p03 (refusals), p05 (labels), p06 (memory trace), p07 (memory guard) and the scale n ladder; blocker X167-F1 confirmed and reported to the coordinator; F2 minor; promises, coverage and evidence written.
- 2026-12-10: findings review 1 (Opus medium); F1 fix-table entry 1j; plan rev 1, plan review 1, rev 2, plan review 2, rev 3, delta review 3, rev 3.1. Plans PR #1552. ensemble-n2k stopped after fit0 (1,061 s, partial record). Plan phase handed off.
- 2026-12-10: implementation phase started; intercept measured (354 MiB PSS/worker), Eric card: line with intercept separate. Changes 1-7, 9 pushed to claude/x167-f1; unit witness passes; torch batch-size finding recorded as plan amendment A2.
- 2026-12-10: runner briefs A-D, probe sidecar (VmHWM reset), cell sets; Opus medium design review (2 must-fix, 10 should-fix) remediated; amendments A3, A4; runners requested.
- 2026-12-10: runner B done; per-cell counts collected (`guard/collect.py`), joint family fitted (two-stage LP), constants and box installed, reference section and unit test added (tmle 8ec5cf22, b202dd66); amendment A5.
- 2026-12-10: implementation review (Opus medium, X163 invariants covered) remediated (tmle 0c4171f6); runner C 84.3 min (no F3); amendment A6; job H brief (held-out cells, two-fold cell added, collect.py prefix); design review remediated, four machines, stack flag (tmle 99b2c364).
