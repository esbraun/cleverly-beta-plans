# X318 progress

## Current state

- **State:** implemented, reviewed once ([review 1](impl-review-1.md): 0 blockers, 3 majors, 4 smaller, all fixed). The study
  `snmm-clustered-thin` is declared and not run.
- **Branches:** cleverly-tmle `claude/project-thread-hp3eyb` holds the code, tests and the study's declaration. It has no PR until the study
  has passed, because a PR starts CI.
- **Open PRs:** none in cleverly-tmle.
- **Study:** the sizing pilot ([study/sizing.txt](study/sizing.txt)) and design reviews [1](design-review-1.md) and [2](design-review-2.md) are done,
  and their findings fixed.
- **Next step:** the run from [study/brief.md](study/brief.md), in a run-only thread. Results go to cleverly-tmle `claude/x318-clustered-thin`.
- **After the run:** the support row licenses `wald_t` (`_support_rows.py`, `cluster_limits.py`, `support_dispositions.py` and their
  tests), study registration (registry, descriptions, pages, grid), `recorded-before.md` rows, the docs of plan section 7, F28 in the
  roadmap, release notes, `docs_impact`, `nox -s docs`, PR.
- **Open decisions:** none waiting on Eric.

## Decisions made in implementation

- A fit whose clusters are all one row is an unclustered fit. It records no reference design and keeps the unclustered reference.
- The per-estimate status and df come from `ClusterReference.withheld_status` and `reference_df`. `contrast()` reads them through a
  `reference_of` callback.
- The count is an approximation where several directions decide an estimate. On the two-node laws it reads 2% high with 6 thin rows of
  400, and 5% high with 6 of 120. The tests and docs say so.
- Until the study passes, a thin estimate reads `experimental`, because the support row licenses no `wald_t`.
- The study adds a primary phase of 2,000 fits for each of its six gated cells, as every registered study has. The plan's count of 370,000 is
  the property phase, which design review 1 raised to 470,000 (`dense40` at 160,000).

## Log

One dated entry per step, newest last.

- 2026-12-23: row opened.
- 2026-12-23: Claimed. Pilot run, plan rev 1 written, X319 opened for the other clustered estimators.
- 2026-12-23: Review 1: 1 blocker, 5 majors, 7 minors, all adopted in rev 2. The study's laws changed and were prototyped.
- 2026-12-23: Review 2: 0 blockers, 3 majors, 4 minors, 1 nit, all adopted in rev 3.
- 2026-12-23: Review 3: 0 blockers, 0 majors, 4 minors, 2 nits, all adopted in rev 4. Plan phase closed and handed off.
- 2026-12-23: Implemented. Implementation review 1: 0 blockers, 3 majors, 3 minors, 1 nit, all fixed. Study declared.
- 2026-12-23: Sizing pilot, design reviews 1 and 2 (no blocker, 5 should-fix in all, fixed). The study is ready to run.
