# X171 progress

## Current state

- State: **fixing**. F6, F8, minors F1-F4 and F7, and the F7 regeneration of
  `continuous_time_longitudinal` merged in cleverly-tmle #1144 (2026-12-11, squash 8d4d5386).
  The regeneration closed the carried Fix-21-censoring-variance red row (cont_cf SE ratio 1.037,
  interval 1.006 to 1.069); floors 0.224 / 0.189 / 0.0019. Only F5 (TRACKER 9t) is open.
- F5: implemented and reviewed on cleverly-tmle `claude/x171-f5` (c5d1e9daaa). It builds on X138's
  `claude/x138-cost` (#1098, `CostWarning`), so its PR opens only after #1098 merges. Then: merge
  main into `claude/x171-f5` (main now carries #1144, including its last CI fixes: `_DIRECT_FITS`
  count for `survival/engine.py`, the seven-column stored treatment window, two split doc
  paragraphs), drop nothing, run docs_impact and `nox -s docs`, open the PR, implementation review
  already done. Calibration records: `fixes/F5/calibration/` (KEPT 9.1e-6, STREAMED 6.4e-6 s per
  cell; A1 within 1.15x and 1.8x).
- F8 acceptance (on #1144): p14 added RSS 142 / 343 / 650 MB at 10k / 30k / 100k; R0 peak 1.16 GB
  (under 3 GB); 1M x 100 about 7.5 GB by the traced per-row slope, 8.8 GB if the 100k total is
  scaled through the origin. Guard term `longitudinal_nuisance_bytes` bounds the traced peak
  within 1.17x to 1.24x at 1k to 30k; witness test in cleverly-tmle. A3 at R0 (`probes/p21_r0_plan.py`):
  predicted peak 1.86 GB with every phase term printed.
- Open PRs: this plans PR. Running jobs: none. Open decisions: none for Eric.
- Next: F5 PR after #1098; then close the row.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-10: claimed by thread "Deliver audit row X171"; promises.md (C1) and probes p01, p08 committed. p01 at n=1000 on law CT: default fit 158-232 s on 4 cores, estimates within 1.5 SE of truth, to_frame/save/load/repeat all equal. p08: refusals as documented except a static regime level outside the data's levels raises builtins ValueError.
- 2026-12-10: probes p09-p18, coverage.md, findings F1-F8, findings reviews 1 and 2, F5/F6 plan rev 2, fix-table entries 9t-9v; row set to fixing.
- 2026-12-10 (impl thread "Implement X171 cost and memory fixes"): F6 on tmle `claude/x171-f6` (ba9280f3; 2 GiB resident ceiling, `default_budget`). Minors F1-F4 + F7 on tmle `claude/x171-minors` (627986d3), implementation review (Opus medium) remediated. **F7 deviation from the disposition:** the baseline `A(s_{-1})` filler is the midpoint 0.5 and `1{k = 0}` is appended as the last window column (by_baseline interacts it with W, L, s_k); every column maps affinely under A -> 1-A, so every default library, the L1 lasso included, is exactly coding-invariant (relabel gap ~1e-15 vs 0.004-0.05 before). The disposition's unpenalized-indicator route is not expressible in sklearn and not exact. Regeneration brief `fixes/F7/regen-brief.md` (3 shards at frozen `claude/x171-f7-run`), design review `fixes/F7/regen-review.md`: run as briefed; at merge re-pin or remove the carried cont_cf red row (M1), update floors constants + docs numbers (M2), merge on the run commit (M3). F5/F6/F8 must be result-neutral (bit-equal) so the study regenerates once. X170 parked F3 until after 0.2.11 (no walk field needed before then).
- Next: runners G1-G3; F8 (bit-equal); F5 cost warning on `claude/x138-cost`; register the record; minors PR.
- 2026-12-11: F8 cuts (bit-equal on the same machine), guard term and witness; F5 refit and calibration registered; regeneration G1-G3 merged and registered, every gated row passes. Split: F6, F8, minors and the regeneration landed as cleverly-tmle #1144 (merged 15:15Z); F5 waits on X138 #1098.
