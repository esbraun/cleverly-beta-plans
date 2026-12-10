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
    Findings review 2 (F4, F5, F6 and the F5 plan) done and remediated:
    [findings-review-2.md](findings-review-2.md).
- Implementation phase (2026-12-09, same thread): F1 plan reviewed; F1, F2, F3, F4, F5, F6 all
  fixed on cleverly-tmle `claude/project-thread-js8wuo`, tmle PR #1121 (one natural PR; breaking:
  `EquivalenceBands.minimum_draws` removed). Opus implementation review: no blocker; major
  (prose paragraph lengths) and minors remediated. Merges on green CI.
- Branches: plans and tmle `claude/project-thread-js8wuo`.
- Merged: plans #1517, tmle #1121 (0af2a366, 2026-12-10): F1-F6 fixed; R1 plasmode and sim
  registered in `rows/X143/audit-evidence-X173.md`.
- Running jobs: reassignment runner (cells R0-reassign, R1-reassign) from
  [rows/X143/x173/brief-reassign.md](../X143/x173/brief-reassign.md); reports to this row's thread.
- Open decisions: none for Eric.
- Scratch: `/tmp/audit-X173` (probe logs, harness scale folder `/tmp/audit-X173/scale`); delete
  at row close.

## Next steps

Remaining: (a) register the reassignment runner's R0 and R1 cells (R0 must complete under 3 GB,
fits equal planned) in the evidence file; (b) step 6 below, the F6 level study; then close the row.

Implementation-phase steps 1-5 and 7 are done:

1. Opus medium review of fixes/F1/plan.md (F5 plan reviewed in findings review 2); remediate.
2. F5 fix first (blocker), on a cleverly-tmle branch with the plan's witnesses; then rerun the
   harness cell R0-reassign (must complete under 3 GB, fits equal planned).
3. F1 fix.
4. One minors PR for F2, F3, F4 and F6 (code-free except F2's band validation). The F5, F1 and
   minors changes may share one natural PR per the PR-granularity rule.
5. Start the R1 runner from [rows/X143/x173/brief-R1.md](../X143/x173/brief-R1.md) (cells
   R1-plasmode and R1-sim, 2 to 4 h, Sonnet medium); R1-reassign runs after the F5 fix merges.
   Fill the evidence file's R1 section from its report.
6. F6's level study: binary `dummy_outcome` and bounded `simulated_outcome` (the non-Gaussian
   processes that read the SE ratio) failed 11-12% by chance against the documented 7%. Declare a
   level study on those laws (Opus design review first) before the docs state a registered rate or
   the bands change.
7. F5 plan was reviewed in findings review 2 and remediated; the implementation review still
   checks it against the code.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-09: plan phase in thread "Deliver audit row X173": promises P1-P23, probes p01-p11,
  findings F1-F6, findings review 1, F1 and F5 fix plans, scale harness (8 cells; reassignment
  R0 out of memory), TRACKER fix rows 1i and 9n, R1 brief.
- 2026-12-09: implementation phase: all six findings fixed, tmle PR #1121; F5 witness corrected
  (see fixes/F5/plan.md remediation note).
- 2026-12-10: tmle #1121 merged (0af2a366); TRACKER fix rows 1i and 9n removed; reassignment
  runner brief written.
