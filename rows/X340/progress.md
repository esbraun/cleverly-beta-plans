# X340 progress

## Current state

- State: the rule is final at rev 15 of [plan.md](plan.md), reviewed and piloted ([pilot](evidence/pilot/README.md)). The study is declared at cleverly-tmle `1af7b0df`: `canonical_cumulative_bound_omission.py`, `cumulative_bound_omission_properties.py` and `tests/canonical/cumulative_bound_omission/regenerate.py`, which holds the reading of a red cell.
- Branches: `claude/project-thread-qairtg` in cleverly-tmle, with main `f8088a90` merged.
- Open PRs: cleverly-tmle [1329](https://github.com/esbraun/cleverly-tmle/pull/1329). Not to be merged before the study is registered. It needs the `full-ci` label before the final merge.
- Running jobs: the declared run in three shards ([brief](brief-run.md)), once handed over. No commit that changes library or study code goes on the run's branches meanwhile.
- Open decisions: none.
- Next step: merge the shards (end of the brief), read the gates, then register: `registry.py`, `descriptions.py`, `document.py`, the evidence page with its place in the index, the per-family entries of `test_method_evidence.py`, a test that binds the committed truths, the two audits and `clause-bindings.csv`.

## Log

One dated entry per step, newest last.

- 2026-12-25: row claimed, gap reproduced, rule chosen from 71 configurations, plan rev 1 written.
- 2026-12-25: first plan review and rev 2.
- 2026-12-25: second plan review and rev 3.
- 2026-12-25: third plan review and rev 4. The decision for X338 is in its [progress.md](../X338/progress.md).
- 2026-12-25: implementation phase claimed.
- 2026-12-25: census first pass done, second pass running. It reopens the plan in two places (Current state).
- 2026-12-25: rev 5 (a raw 0 read as the pooled share) and its [review](plan-review-4.md): 1 blocker, 3 majors, 3 minors. The pooled share can hide a thin cell.
- 2026-12-25: rev 6 reads a raw 0 as the smaller of the pooled share and the prediction of the same learner on every row. Measured on three registered cells and 16 laws with thin cells (section 5a).
- 2026-12-25: [review 5](plan-review-5.md) of rev 6: 1 blocker, 1 major, 5 minors. Rev 7 withholds at every raw 0, and the code lost the stand-in and its extra fit.
- 2026-12-25: [review 6](plan-review-6.md) of rev 7: no blocker, 1 major, 6 minors. Rev 8 answers them, and the missing tests are written.
- 2026-12-25: [review 7](plan-review-7.md) and the [design review](design-review.md). Rev 9: a stop rule read on 1,000 draws, larger C and E cells, new pilot rules.
- 2026-12-25: [review 8](plan-review-8.md), rev 10 and the pilot's brief. Main merged into the branch: its new rule for working-model coefficients reads the 5% line, and the branch gives it that line.
- 2026-12-25: ten evidence pages got a Recorded before note with a ledger row. PR 1329 opened. The pilot waits for both reviews of the change, as section 8 of the plan says.
- 2026-12-26: CI repair by another session: `93253c53`, and X327 merged at `72a83545`. CI passed.
- 2026-12-27: work resumed after a pause.
- 2026-12-28: the reach coded and reviewed; [replays with the final code](evidence/final/README.md); the independent review answered at `f1fe16cf`.
- 2026-12-28: the patch of the repeat applied unchanged at `a3c27f4b`, with one older test (`test_ltmle_multivalue.py`) back at main's version, because the reach shows that interval again.
- 2026-12-28: pilot read, main merged, study declared. The review of the declaration: no blocker, 1 major (the red-cell reading differed from the plan on two gates), 6 minors, all fixed at `1af7b0df`. The whole path (shards, merge, gates, accounting, publication) was rehearsed on six draws a cell of a separate stream.
