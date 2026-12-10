# X170 progress

## Current state

- State: audit pass done except the scale runner cells (thread "Deliver audit row X170"), pinned cleverly-tmle main f29d9f85 (0.2.10). Coverage: [coverage.md](coverage.md); promises: [promises.md](promises.md).
- Findings: X170-F1 (minor crash: degenerate inputs), X170-F2 (minor refusal: unvalidated settings), X170-F3 (time, major provisional: default fit grows about as n^1.8, R0 projected about 3.7 h on one core, no cost statement before the fit). String covariates: X163-F1 residual (line added there).
- Branches: plans claude/project-thread-2zn8yw; plans claude/x170-scale-route holds the route commit 2a78792f3 the runners read (delete after the scale cells are registered).
- Open PRs: the X170 plan-phase plans PR.
- Running jobs: scale runners A (R1), B (threads), C (R0, n) from [brief-scale.md](brief-scale.md), requested from the coordinator 12-10; they report to this row's thread and push to plans claude/x170-scale-{A,B,C}.
- Open decisions: none.
- Next step: when the runners report, read R1 class, R0 overhead and peak, the n exponent and the n_jobs=4 wall; settle X170-F3's severity (blocker if R0 overhead > max(30 min, 5 x R1 learner time)); file a memory finding if the R0 default-budget peak passes 3 GB with no time gain (the 10k cell shows the 1 GB budget runs as fast as the default's 4.5 GB); then the implementation phase (minors batch F1+F2, F3 fix plan).
- Scratch: /tmp/audit-X170 (cloud session disk; deleted at phase end).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-10: audit restarted at f29d9f85; probes law.py, p01, p02 committed.
- 2026-12-10: probes p03-p06, tutorial refit, promises.md, coverage.md; findings F1, F2, F3; scale pilots 10k/30k and the 1 GB budget cell; runner brief; plans PR.
