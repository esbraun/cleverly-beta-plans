# X173 progress

## Current state

- State: plan phase (full audit pass) done 2026-12-09. Coverage complete in
  [coverage.md](coverage.md) for T10 and C1 to C7; promises in [promises.md](promises.md);
  scale evidence in [rows/X143/audit-evidence-X173.md](../X143/audit-evidence-X173.md).
- Findings (in `external-review/library-audit-2026-12-06/findings/`):
  - X173-F5 blocker (scale): `reassignment` runs out of memory at R0, the default propensity
    library's pairwise member. Fix-table row 1i. Plan [fixes/F5/plan.md](fixes/F5/plan.md)
    (option A: skip a default expanding member above a size bound, report the skip).
  - X173-F1 major (support label): a user `minimum_draws` below 400 licenses an L2 verdict.
    Fix-table row 9n. Plan [fixes/F1/plan.md](fixes/F1/plan.md).
  - X173-F2 minor (impossible `EquivalenceBands` accepted; `coverage="ab"` crashes after the
    refits), X173-F3 nits (wording), X173-F4 minor docs (reassignment verdict needs exactly
    R = 400, docs say at least 400), X173-F6 minor docs (the one-in-fifteen false-fail rate holds
    only on Gaussian processes with an outcome model that fits the generated mean).
  - Findings review 1 (Opus medium) done and remediated: [findings-review-1.md](findings-review-1.md).
    F4, F5 and F6 came after it.
- Branches: plans `claude/project-thread-js8wuo`. No cleverly-tmle branch yet (audit made no
  library change).
- Open PRs: the plans PR for this phase.
- Running jobs: none. R1 runner not started yet.
- Open decisions: none for Eric.
- Scratch: `/tmp/audit-X173` (probe logs, harness scale folder `/tmp/audit-X173/scale`); delete
  at row close.

## Next steps (implementation phase)

1. Opus medium review of fixes/F5/plan.md and fixes/F1/plan.md (not yet reviewed); remediate.
2. F5 fix first (blocker), on a cleverly-tmle branch with the plan's witnesses; then rerun the
   harness cell R0-reassign (must complete under 3 GB, fits equal planned).
3. F1 fix.
4. One minors PR for F2, F3, F4 and F6 (code-free except F2's band validation). The F5, F1 and
   minors changes may share one natural PR per the PR-granularity rule.
5. Start the R1 runner from [rows/X143/x173/brief-R1.md](../X143/x173/brief-R1.md) (cells
   R1-plasmode and R1-sim, 2 to 4 h, Sonnet medium); R1-reassign runs after the F5 fix merges.
   Fill the evidence file's R1 section from its report.
6. F6's level study: binary and bounded processes fail by chance about one in nine (SE ratio
   moving between held designs). Declare a level study on those laws (Opus design review first)
   before the docs state a registered rate or the bands change.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-09: plan phase in thread "Deliver audit row X173": promises P1-P23, probes p01-p11,
  findings F1-F6, findings review 1, F1 and F5 fix plans, scale harness (8 cells; reassignment
  R0 out of memory), TRACKER fix rows 1i and 9n, R1 brief.
