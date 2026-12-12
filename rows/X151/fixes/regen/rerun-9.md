# X151 F1+F5 regen: rerun batch 9 (few-cluster rows, S3, and the dead P5/P8 shards)

## Why

Runner F (RUN `9029c60e`) failed its three few-cluster rows on the harness checks
`reference_df == J - 2` (or `J - V`). X151 F1's effective-cluster df reads `max(K_df - 2, 1)`,
which lies below `J - 2` when cluster sizes are unequal (local fits of `unequal40` at J = 4 read
1.21 to 1.77, with no F5 leverage on those fits). The checks predate F1. Harness fix:
cleverly-tmle `7cb27a80ae` (`within_cluster_df` in `tests/studies/evidence/properties.py`, used by
seven few-cluster harnesses; witness tests in `tests/unit/test_estimand_floors.py`;
provenance-revisions entry). C1 and C2 run two of the same harnesses and stopped on 12-10 with
checkpoints only, so they rerun at the fix too. S3 never pushed a row; under the rerun-4 lesson
(re-pin unstarted runners when a harness fix lands) it starts at the fix.

P5 and P8 (property shards of `few_cluster_point_estimands`) stopped on 12-10 (last checkpoints
22:13Z and 19:48Z). The other ten property runners finished at RUN `9029c60e` with no harness
failure, so P5 and P8 **resume at their original RUN and branch**: the shards must combine with
P0 to P11 at the same commit.

Runner F's other rows: `learned_rule_stacked` is collected (tmle `7b31d2e0b3`);
`few-cluster-confirm` passed (all 112 gating cells adequate; see `few-cluster-confirm/`);
`continuous_time_longitudinal` is dropped from X151. It fits no clusters and no point-TMLE arm, so
neither F1 nor F5 moves it; it was in the regen only for its Fix-21 pending row, and main already
holds its passing X171-F7 record (627986d3). The red `cont_cf` calibration row on
`claude/x151-regen-continuous_time_longitudinal` is the Fix-21 run's row reproduced exactly
(SE ratio 1.0468), from a commit before the F7 window-design fix; it is not collected.

Model: Sonnet 5.5 medium, one cloud runner each. Report to the X151 row thread
`cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR` once per runner, at finish or failure.

## Runners

| runner | rows (in order) | RUN | BR | core-h | wall (4 cores) |
| --- | --- | --- | --- | --- | --- |
| C1R | `few_cluster_arm_means` | new | `claude/x151-regen-$SLUG-r9` | 64 | 16 h |
| C2R | `few_cluster_floor_tmle` | new | `claude/x151-regen-$SLUG-r9` | 61 | 15 h |
| FR | `few_cluster_floor_ltmle`, `few_cluster_arm_means_ltmle`, `few_cluster_crossfit_ltmle` | new | `claude/x151-regen-$SLUG-r9` | 25 | 6.5 h |
| S3R | runner S3's rows exactly as `runner-brief.md` lists them (the 27 small declared rows of `inventory.md`, then the three `ctmle_oat_per_arm_parametric*` rows) | new | `claude/x151-regen-$SLUG-r9` | 40 | 10 h |
| P5R | property runner `I=5` | original | `claude/x151-regen-property-P5` (unchanged) | about 77, less what is checkpointed | up to 26 h |
| P8R | property runner `I=8` | original | `claude/x151-regen-property-P8` (unchanged) | about 77, less what is checkpointed | up to 26 h |

```bash
# "new" RUN (C1R, C2R, FR, S3R): carries 48b65a74, ded3efe56d, daf64b25, aba633e7cc,
# 2198ab0f6d, b9de19ae53 and 7cb27a80ae
RUN=7b31d2e0b3fcff49d2a7bdff9c677687d128a872
# "original" RUN (P5R, P8R): exactly as in runner-brief.md
RUN=9029c60edcc18b29f7da62a8c22462064330eaaa
```

## How

Follow `runner-brief.md` exactly (set-up, launch, foreground polling, hourly checkpoint pushes,
restart and resume, finish), with `RUN` and `BR` from the table; every other line of the env file
is as there.

- **C1R, C2R, FR, S3R** are full refits: the resume key includes `HEAD`, so no checkpoint from
  the old branches is reused. Start from an empty `$O` on the new `-r9` branches.
- **P5R, P8R** resume: run the property set-up with `I=5` or `I=8`, recreate `$P` from the
  existing results branch (it holds the last pushed checkpoint, finished keys and chunk files), and
  relaunch the launcher. Finished keys are skipped; an in-flight key resumes from its last
  200-replicate block. Never pass `--fresh`.

Keep the session active with foreground sleep-and-check polling for the whole run, never ending
the turn mid-run, and resume from checkpoints after any restart. Push checkpoints and partial
results to `$BR` hourly and at the end.

In the report, give each row's exit code, branch and tmle commit. A red verdict or non-zero exit
is pushed as produced and reported with its traceback, never rerun. Runners do not change code,
thresholds, seeds, tests or artifacts. Scratch under `/tmp/claude-0` is deleted at the end of the
job.
