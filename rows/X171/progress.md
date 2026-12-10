# X171 progress

## Current state

- State: **fixing** (audit done 2026-12-10, thread "Deliver audit row X171"). Findings
  (`external-review/library-audit-2026-12-06/findings/X171-F*.md`): majors F5 (continuous-time
  default unusable at R0, no cost stated), F6 (default cache fills about two thirds of free
  memory), F8 (nuisance phase about 10 frame-sized copies, about 19 to 20 GB at 1M x 100); minors F1
  (raw `ValueError`), F2 (no provenance), F3 (`regimes=` naming), F4 (label-table text), F7 (arm
  relabeling moves estimates: baseline 0 filler for `A(s_{k-1})`). Reviews:
  `findings-review-1.md` (F1-F6 and the F5/F6 plan), `findings-review-2.md` (F7, F8).
  Coverage: `coverage.md`. Fix table: TRACKER 9t (F5, F6), 9u (F8), 9v (minors).
- Branches: plans `claude/project-thread-mdp1u0`. cleverly-tmle: none yet (pinned 4b50873d).
- Open PRs: the plans PR for this branch.
- Running jobs: none after this PR (scratch `/tmp/x171`, `/tmp/x171-review` on the audit thread's
  container, deleted at hand-off).
- Open decisions: none for Eric.
- Next phase (implementation thread, Opus medium):
  1. F5/F6: implement plan `fixes/F5/plan.md` rev 2; write its calibration study declaration and
     runner brief (Opus medium design review first); route shared edits: `CostWarning`/`_cost.py`
     to X138, `_memory.py`/`_chunked.py` to X170, `_planned_fits.py` to X147.
  2. F8: `tracemalloc` breakdown of the nuisance phase (`probes/p14_nuisance_phase.py`), cut the
     copies (likely `by_baseline`, `StandardScaler` copies, per-fold fancy-index copies), then
     recalibrate the guard's nuisance term; close at 1M x 100 under 8 GB and R0 under 3 GB on
     three n. Coordinate with X137 and X136.
  3. Minors PR (F1-F4, F7) with witnesses; F7 changes every nuisance design, so
     `continuous_time_longitudinal` regenerates once after it, together with the Fix-21 fix 5
     rerun (tell the Fix-21 thread before that study's rerun registers).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-10: claimed by thread "Deliver audit row X171"; promises.md (C1) and probes p01, p08 committed. p01 at n=1000 on law CT: default fit 158-232 s on 4 cores, estimates within 1.5 SE of truth, to_frame/save/load/repeat all equal. p08: refusals as documented except a static regime level outside the data's levels raises builtins ValueError.
- 2026-12-10: probes p09-p18, coverage.md, findings F1-F8, findings reviews 1 and 2, F5/F6 plan rev 2, fix-table entries 9t-9v; row set to fixing.
- 2026-12-10 (impl thread "Implement X171 cost and memory fixes"): F6 on tmle `claude/x171-f6` (ba9280f3; 2 GiB resident ceiling, `default_budget`). Minors F1-F4 + F7 on tmle `claude/x171-minors` (627986d3), implementation review (Opus medium) remediated. **F7 deviation from the disposition:** the baseline `A(s_{-1})` filler is the midpoint 0.5 and `1{k = 0}` is appended as the last window column (by_baseline interacts it with W, L, s_k); every column maps affinely under A -> 1-A, so every default library, the L1 lasso included, is exactly coding-invariant (relabel gap ~1e-15 vs 0.004-0.05 before). The disposition's unpenalized-indicator route is not expressible in sklearn and not exact. Regeneration brief `fixes/F7/regen-brief.md` (3 shards at frozen `claude/x171-f7-run`), design review `fixes/F7/regen-review.md`: run as briefed; at merge re-pin or remove the carried cont_cf red row (M1), update floors constants + docs numbers (M2), merge on the run commit (M3). F5/F6/F8 must be result-neutral (bit-equal) so the study regenerates once. X170 parked F3 until after 0.2.11 (no walk field needed before then).
- Next: runners G1-G3; F8 (bit-equal); F5 cost warning on `claude/x138-cost`; register the record; minors PR.
