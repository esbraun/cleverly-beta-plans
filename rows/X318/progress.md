# X318 progress

## Current state

- **State:** implemented, study run and passed (74 of 74 gates), registered, documented and reviewed. In CI.
- **Open PRs:** cleverly-tmle #1300, label `full-ci`. Merge as a merge commit when every job is green.
- **Study:** declared run at `b19edeba`, results at `f82cf47f`. Thin coverage 0.9505 to 0.9555; whole-fit control 0.8507 to 0.8992.
- **Registration review:** 0 blockers, 9 should-fix, 8 minor. All adopted, except a public roadmap line for X319, which stays in plans.
- **Next step:** fix CI if needed, merge, close the row, release X319, delete branch `claude/x318-clustered-thin-ckpt`.
- **Open decisions:** none waiting on Eric.

## Decisions made in implementation

- A fit whose clusters are all one row is an unclustered fit. It records no reference design and keeps the unclustered reference.
- The per-estimate status and df come from `ClusterReference.withheld_status` and `reference_df`. `contrast()` reads them through a
  `reference_of` callback.
- The count is an approximation where several directions decide an estimate. On the two-node laws it reads 2% high with 6 thin rows of
  400, and 5% high with 6 of 120. The tests and docs say so.
- `G42.clustered` licenses `wald_t` on `spread0`, `spread1` and `packed`. The key cannot see how many clusters decide an estimate, so its limits state what was not measured.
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
- 2026-12-24: Study run and passed, registered, docs written, registration review fixed. cleverly-tmle #1300 opened.
