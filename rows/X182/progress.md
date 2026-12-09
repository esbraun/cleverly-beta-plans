# X182 progress

## Current state

- State (2026-12-09 09:10 UTC): label fixes F5, F7, F9, X151-F12 (first part), X156-F8, X150-F6
  and the minors are merged (see the log). Open on cleverly-tmle:
  - X182-F8: PR #1099 (branch `claude/x182-f8-study`, head 4d3fc8bb): study
    `clustered-in-sample-tmle` run and registered as row T12; hard qualifier `large_clusters`
    for in-sample clustered fits (largest cluster > 18 rows, or > 7% of the rows at 40+
    clusters); T11.in_sample declares it. Waiting on CI, then admin-merge.
  - X182-F12 (X151-F12 second part: a two-phase fit with non-constant user weights over the
    phase-two rows keys `user_weights="non_constant"` and matches no row): PR #1102 (branch
    `claude/x182-f12`). Waiting on CI.
  - X182-F10: implemented and reviewed on `claude/project-thread-8so6ov`; PR after #1093.
- Open work, not started:
  1. Cluster-size gap in the other clustered rows. `large_clusters` (#1099) keys only
     `scheme == "in_sample"`. The stacked and fold-evaluated clustered rows (T09
     `clustered-tmle`, T10 `clustered-unequal-cvtmle` both schemes, T11.stacked,
     T37.clustered / T37.few_cluster (30 clusters of 34 rows), T42.clustered, D04, D05) match a
     fit at any cluster size. Starting design: each clustered row declares the largest cluster
     (rows) and largest share its study's law drew, recomputed by a test from the study module
     as `test_support_rows.py` does for T12, and `point_key` keys a hard qualifier when the fit
     exceeds the row's limits (or a per-scheme limit if the rows of a scheme share one). Needs a
     plan and an Opus plan review; studies moved: none expected (labels only).
  2. X165-F6: `G66` names both the three-node learned-regimen row and the blip projection rows
     (X165 promises P33). Give one of them a new id and update the cross-references.
  3. Refusal-table cross-check against X145's output (dose-response fits write no record by
     design, `DOSE_RESPONSE_MEASURED`: exempt them).
  4. A7 horizons; row-level p03 (needs p01's cell resolution); the X156-F6 repros
     (`X156-F6/`, `X156-repros/`).
- Not X182: the law CS regeneration of `learner_assessment_families` is left to X132.
- Running jobs: none for X182.
- Open decisions: none.
- Next: merge #1099 and #1102 on green; then items 1 to 4 (item 1 first: it is a label bug).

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
