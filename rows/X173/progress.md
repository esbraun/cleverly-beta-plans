# X173 progress

## Current state

- 2026-12-10: F1 to F6 fixed and merged (tmle #1121, 0af2a366). Plans #1517 (plan phase) and #1528
  (reassign runner brief, `rows/X143/x173/brief-reassign.md`) merged.
- R1-plasmode and R1-sim done and registered. R0-reassign and R1-reassign completed 2026-12-10
  (R0 1.29 GB, R1 1.43 GiB; F5 blocker cleared), registered in `rows/X143/audit-evidence-X173.md`.
- F6 level study (does the one-in-fifteen false-fail rate hold for binary and bounded processes):
  declared in [fixes/F6/plan.md](fixes/F6/plan.md), design review + confirmation review (Opus
  medium) remediated; six runners per [fixes/F6/runner-brief.md](fixes/F6/runner-brief.md), branches
  `claude/x173-f6-run-1..6`, all six done 2026-12-10, outputs merged into `fixes/F6/out/` with the
  combined analysis (`analysis.md`, `f6_summary.json`). Decision: plan section 5.2 branch 3,
  inconclusive (J1, B1 straddle 0.10; the other 11 hold; no code or band change), registered in
  `rows/X143/audit-evidence-X173.md`. tmle docs PR (validation-methods.md, user-guide
  refutation.md) on branch `claude/x173-f6-docs-1796913880`.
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
- Open decisions: none for Eric.
- Scratch: `/tmp/audit-X173` (delete at row close); runners' `/tmp/x173-f6-<N>`.

## Next steps

Remaining: merge the F6 registration (plans) and the tmle docs PR, then close the row (TRACKER,
delete `/tmp/audit-X173`). Runner branches `claude/x173-f6-run-1..6` are merged here and can be
pruned.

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
