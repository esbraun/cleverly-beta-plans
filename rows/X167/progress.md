# X167 progress

## Current state

- State: IMPLEMENTATION PHASE (thread "Implement X167 Deep LTMLE memory fix"). Changes 1-7 and 9 implemented on cleverly-tmle `claude/x167-f1` (head b9e2509f, base main f29d9f85): compact `PanelTokens`, chunked padded build with the sequential carry, float32 compact training cache gathered per batch, chunked forward passes (power-of-two rows), callers, docs paragraph, `_DISPATCHING` allow-list edit (pre-approved shared test: adds `TDTransformer._fit_batches`, removes the stale `predict_panel` entry). Unit witness `tests/unit/test_joint_panel_chunks.py` (change 8 (a)) passes, 21 tests incl. all mutation controls; 287 targeted torch/joint tests pass; ruff and mypy clean.
- Plan rev 3.2 amendments: A1 intercept (354 MiB PSS per worker, line stated with intercept separate, Eric card 12-10 19:33Z), A2 torch kernel batch-size non-invariance and power-of-two forward chunks.
- Branches: cleverly-tmle `claude/x167-f1`; plans `claude/project-thread-02mm12`.
- Open PRs: this plans PR.
- Running jobs: none.
- Scratch: /tmp in the thread container only.
- Open decisions for Eric: none.
- Next step: runner briefs (A/B identity per A2, calibration grid for the guard joint family, check cells incl. the default-route R1 time cell) with an Opus medium design review, sent via the coordinator; guard joint family (change 10) and X163 owner sign-off; docs_impact and `nox -s docs`; fresh Opus medium implementation review; F3 if R1 exceeds 4 h; PR after studies pass.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-10: thread "Deliver audit row X167" took the row; probes p01, p02 written and pass.
- 2026-12-10: probes p03 (refusals), p05 (labels), p06 (memory trace), p07 (memory guard) and the scale n ladder; blocker X167-F1 confirmed and reported to the coordinator; F2 minor; promises, coverage and evidence written.
- 2026-12-10: findings review 1 (Opus medium); F1 fix-table entry 1j; plan rev 1, plan review 1, rev 2, plan review 2, rev 3, delta review 3, rev 3.1. Plans PR #1552. ensemble-n2k stopped after fit0 (1,061 s, partial record). Plan phase handed off.
- 2026-12-10: implementation phase started; intercept measured (354 MiB PSS/worker), Eric card: line with intercept separate. Changes 1-7, 9 pushed to claude/x167-f1; unit witness passes; torch batch-size finding recorded as plan amendment A2.
