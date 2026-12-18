# X151 post-release records: the twelve pending registrations

Status 2026-12-16: **briefs only, no runner started.** The coordinator asked Eric whether to spend
the large runs (12-16 15:13Z). Launch nothing until the row thread records his answer here.

Status 2026-12-18: Q1 to Q3 ran. Q1 stopped `inverse_weight_calibration` (IW) and
`learner_assessment_point` (LAP) partway, because they need about 60 h and 50 h on 4 cores. Eric
approved both in the cloud on 2026-12-18 15:04Z ("Run both in the cloud now"). They run from
their own briefs:

- [`post-iw-brief.md`](post-iw-brief.md): 4 shards that reuse the 67,082 checkpoints of the Q1
  attempt, then `--merge`.
- [`post-lap-brief.md`](post-lap-brief.md): one runner at a time, relayed through pushed
  checkpoints.

Those two briefs replace this file's Q1 entries for IW and LAP.

## Why every record reruns

The [release plan](https://github.com/esbraun/cleverly-beta-plans/blob/1fe29fbf0391b7fa0ad816261fea7d0d4d4c7b5b/rows/RELEASE-0.2.11/plan.md#twelve-pending-records)
registers each of the twelve records in its own records PR on post-release main, re-pinned to
that main. Usable output exists for none of them, as of 2026-12-16:

- Every regen run of these rows was at a pre-release `RUN` (`9029c60e`, `daf64b25`, `7b31d2e0b3`
  or `4be7f710`). Each `RUN` is 26,000 or more `src` lines behind main. The 0.2.11 integration
  branch also changed result-determining code after those runs, for example the omitted-variable
  `_clamped_limit` leverage multiplier.
- No run finished:
  - C2R `few_cluster_floor_tmle`: checkpoints only.
  - S3R `learner_assessment_point` stalled on resume, and the three `ctmle_oat_per_arm_parametric*`
    rows never pushed a record.
  - P5R and P8R: checkpoints only.
  - L-D3R, L-A2R and L-A1 stopped when the local queue paused (plans #1602).
  - IW and T12 never started.

So each record is a fresh declared run at `RUN` = the cleverly-tmle main head at launch. The one
exception, `few_cluster_point_estimands`, is [step 0](#step-0-replay-check-for-the-property-shards)
below.

## Records and placement

Core-hours are from `inventory.md` (committed runs) or the record's `run.log`. Cloud walls assume
a 4-core, 16 GB runner.

| group | manifest directories | core-h | where | wall | blocked on |
| --- | --- | --- | --- | --- | --- |
| Q1 (IW, T12, S3R) | `inverse_weight_calibration`, `clustered_in_sample_tmle`, `ctmle_oat_per_arm_parametric`, `ctmle_oat_per_arm_parametric_crossfit`, `ctmle_oat_per_arm_parametric_extensions`, `learner_assessment_point` | about 13 | 1 cloud runner | about 4 h | none (Eric 12-16 "Resume all of X151 now") |
| Q2 (C2R) | `few_cluster_floor_tmle` | 61 | 1 cloud runner | about 15 h | none (Eric 12-16 "Resume all of X151 now") |
| Q3 (P5R, P8R and primary) | `few_cluster_point_estimands` | 919 for a full property rerun, or 154 after step 0 | step 0 first | see step 0 | Eric's go, and a design review of step 0 |
| Q4 (L-A1) | `few_cluster_adaptive_learners` | 376 | local (about 23.5 h), else a GCE VM (study-vm.md), because one 4-core cloud runner would take about 94 h, beyond the 24 h limit, and the driver has no `--shard` | 23.5 h local | the laptop, or Eric's go for a VM |
| Q5 (L-D3R, L-A2R) | `two_phase_tmle`, `ltmle_few_cluster`, `adaptive_iptw_pairing` | 43 + 12 + 154 | local only: each declared run builds an R Docker image in the same run (no `--skip-reference`), and the cloud blocks CRAN (`runner-brief.md`, Before launch 2) | about 13.5 h local | the laptop |

The total is about 1,580 core-h without step 0, and about 813 if step 0 passes (Q3 then costs
154).

## Step 0: replay check for the property shards

Ten of the twelve property runners (P0 to P4, P6, P7, P9 to P11) finished every key at
`RUN 9029c60e`. P5 and P8 stopped with partial checkpoints. A full property rerun at main costs
919 core-h.

Proposal: replay a stratified sample of finished draw keys at main and compare them with the
`9029c60e` rows.

- **Sample:** at least one key per scenario and estimator family, at 50 draws each.
- **If every row is equal:**
  - P5 and P8 finish at `9029c60e` (about 154 core-h).
  - The primary runs at main.
  - The records PR registers the combined shards and declares the replay in
    `tests/canonical/provenance-revisions.md`.
- **If any row differs:** the full property rerun runs at main.

**Revised after the design review (2026-12-17, `step0/review.md`).**

- **Scope.** Every finished key's full 100-draw audit block is replayed at `RUN` 08a5e5ac
  (`step0/replay.py`, brief `step0/brief.md`).
- **What must match.** Bytewise on every audit column, plus the replacement records and lost
  counts. No tolerance.
- **If every key is equal:** P5 and P8 finish at 9029c60e, split over 4 runners (about 154
  core-h, about 13 h). The primary runs at `RUN`. The records PR declares the property commit as
  `step0/review.md` requires.
- **If any key differs:** the full property rerun runs at `RUN` (919 core-h, 16 runners × 6
  shards).

## How (each group)

Follow `runner-brief.md` exactly for set-up, launch, foreground polling, hourly checkpoint pushes,
restart and resume, and finish. Use these values:

```bash
RUN=08a5e5acfd881c0c0b6c08a80c859da3f2d8a831   # cleverly-tmle main after #1202 (ATT_ARM_FLOOR 24), pinned 2026-12-17
BR=claude/x151-post-$SLUG            # new results branch in cleverly-tmle and in plans
```

- Every run is a full declared refit from an empty `$O`. No checkpoint from an older branch is
  reused (the resume key includes `HEAD`).
- **Q1:** run the rows in the table's order.
  - `learner_assessment_point` goes last, detached. It stalled at "reusing 16 checkpointed
    replicates" at `7b31d2e0b3`. If it makes no progress in 30 minutes, capture `py-spy dump`
    stacks and report without retrying.
- **Q2:** the few-cluster finalize spool needs about 6 GB of disk beside the checkpoints and about
  9.7 GB of RAM (C1R, 12-13).
- **Q3:** properties as in "Property runners", at the step 0 outcome's `RUN`, then the primary.
- **Q4 and Q5:** the local sections of `runner-brief.md` ("The local machine", "Local rows on
  Windows"), with `RUN` and `BR` above.
- Model: Sonnet 5.5 medium, one run-only thread per group. Report to the X151 row thread at the
  finish or on failure. A non-zero exit is reported with its traceback, never rerun.

## Registration (row thread)

Each record gets its own cleverly-tmle records PR on main. That PR:

- copies the run's directory;
- removes the record's row from `tests/canonical/reruns-pending.md`, its entry in
  `cleverly._reruns_pending.RERUNS_PENDING`, and the "Rerun pending" notes on its page, grid row
  and linking pages;
- updates the readings that moved;
- names red cells with their owners (X151-F5 owns the over-width reds, per Eric 12-13 22:43Z).

The body states `study moved: <study> regenerated in #N`.
