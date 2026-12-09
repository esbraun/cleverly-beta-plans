# X182 progress

## Current state

- State (2026-12-09 plan phase end): label fixes F5, F7, F9, X151-F12 (first part), X156-F8, X150-F6
  and the minors are merged (see the log). Open on cleverly-tmle:
  - X182-F8: PR #1099 (branch `claude/x182-f8-study`, head 4d3fc8bb): study
    `clustered-in-sample-tmle` run and registered as row T12; hard qualifier `large_clusters`
    for in-sample clustered fits (largest cluster > 18 rows, or > 7% of the rows at 40+
    clusters); T11.in_sample declares it. Waiting on CI, then admin-merge.
  - X182-F12 (X151-F12 second part: a two-phase fit with non-constant user weights over the
    phase-two rows keys `user_weights="non_constant"` and matches no row): PR #1102 (branch
    `claude/x182-f12`). Waiting on CI.
  - X182-F10: implemented and reviewed on `claude/project-thread-8so6ov`; PR after #1093.
- Plan phase for items 1 to 4: DONE (2026-12-09). All plans Opus-reviewed to clean.
  1. X182-F13 (cluster-size gap in the clustered rows other than T12): finding
     `external-review/library-audit-2026-12-06/findings/X182-F13.md` (major, label; witnesses
     on #1099 4d3fc8bb). Plan `fixes/F13-cluster-limits/plan.md` Rev 3 (reviews 1, 2 beside it):
     option `cluster_size=(by_rows, by_weight)` max/mean imbalance over the fit and each
     stratum, exact-id `CLUSTER_LIMITS`, required on both sides; replaces #1099's
     `large_clusters`. Implement on main AFTER #1099 merges. Studies moved: none.
     Follow-up finding X182-F14 (minor, open, owner X182): cluster count within a tier and
     size spread that max/mean does not bound.
  2. X165-F6: plan `fixes/X165-F6/plan.md` Rev 3 (review-1.md holds reviews 1 and 2): the
     learned three-node row becomes `G47.three_node`; blip rows keep G66 (manifest embeds it);
     engine test scoped to bare parents plus a mutation control.
  3. Refusal-table cross-check and 4. A7 horizons / reference_df checks: plan
     `fixes/cross-checks-plan.md` Rev 2 (probes p16 refusal table, p17 K-node horizons incl.
     survival at K=6,7, exact reference_df counts; kinds_of / T_REFERENCE_SLUGS extension in the
     strict-p03 minors batch after F13). X156-F6 repros: done.
- Not X182: the law CS regeneration of `learner_assessment_families` is left to X132.
- Running jobs: none for X182.
- Open decisions: F13 equal-size rows (strict measured sizes vs a tolerance), card to Eric
  posted 2026-12-09 in thread "Finish audit row X182"; the implementation phase reads the answer.
- Next phase: IMPLEMENTATION, in order: F13 (after #1099 merges), X165-F6, cross-check probes
  p16/p17 and reference_df checks, then the strict-p03 minors after F13. #1099, #1102, #1087,
  Fix-21, X148-F11, X141 stay with thread "Land X182 findings and owed reruns".

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: promises.md; probes p01 (row cells vs artifacts), p02 (label surfaces), p03 (licensed
  kinds have passing cells: all pass), p04 (available_methods vs fit); findings F1 to F3.
- 2026-12-06: probes p05 to p13; coverage.md; findings F4 to F6; findings review started.
- 2026-12-06: findings review (Opus subagent): F5 raised to blocker with corrected theory and fix
  design; F1, F3, F6 folded into X147-F2, X148-F9, X150-F1; coverage gaps recorded.
- 2026-12-06: F5 plan rev 3 after review 2; implementation commit 4ae2fb01 on cleverly-tmle.
- 2026-12-06: F5 PR #1010 opened; F7 confirmed (p15), planned (rev 2), implemented and reviewed.
- 2026-12-06: X150-F6 taken from X150; plan rev 2 after review 1 (which also found the band
  doubling every condition sentence, fixed on #1010); implementation on `claude/x182-f6`.
- 2026-12-07: #1010 CI: two tests moved by F5 fixed (planned-fits parity, G65 held fixture).
- 2026-12-07: filed X182-F8 from X151's coverage pass. F5: the studied bound became the narrowest
  any cell of the row ran (C12.greedy's LC1 cell ran (0.025, 0.975)); T02.binary, D12 and
  C12.greedy gain entries.
- 2026-12-07: merged #1010 (F5), #1029 (F9), #1044 (X156-F8), #1060 (F7), #1072 (X150-F6), #1074
  (minors). F8 study planned, reviewed three times, declared at 0778311f; brief Ready.
- 2026-12-09: filed X182-F10 (from X164 q03: a `step_bound=` walk held short of its score reads
  `supported`); plan `fixes/F10/plan.md`; implementation on cleverly-tmle
  `claude/project-thread-8so6ov`; PR after #1093 (X164-F3) merges. Study moved: none.
- 2026-12-09: F10 implemented, plan-reviewed and implementation-reviewed (`fixes/F10/impl-review-1.md`,
  remediated at cleverly-tmle ccd9535a; also fixes a pre-existing shared-arm `SurvivalCTMLE`
  report crash). Docs-impact passes and `nox -s docs` builds. Next step: open the cleverly-tmle PR once
  #1093 merges, with body `fixes/F10/pr-body.md`.
- 2026-12-09: plan phase for items 1 to 4: filed X182-F13 and X182-F14; plans F13 Rev 3,
  X165-F6 Rev 3, cross-checks Rev 2, each Opus-reviewed to clean; equal-size card to Eric.
  Studies moved: none. Next phase: implementation.
