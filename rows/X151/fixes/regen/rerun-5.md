# X151 F1+F5 regen: rerun batch 5 (cloud C3R, C4R: `replicate_weight_tmle`)

The C3 + C4 record of `replicate_weight_tmle` (tmle `80ef1e30cf` on
`claude/x151-regen-replicate_weight_tmle-s2`) is red: every `*_linearized_brr` property cell went
from passing at the pre-F5 record (`se_ratio` 0.97 to 1.02) to failing (1.12 to 1.29), with
coverage 0.97 to 0.98. The refit cells did not move.

Cause: the linearized replicate route reads a Student t at the design df, and since `4081fe7676`
it also took the full X151-F5 arm leverage multiplier. On these survey fits, clustered by PSU, the
record is built from the cluster-level Kish count (about 2 to 37) plus the cluster term `kappa`
(2.42), so the multiplier was 1.12 to 4.06. The design-df t already pays for the small-sample
term, so the factor counted it twice. A simulation of the A15, A31 and A63 cells (1,500 reps each)
gives `se_ratio` 0.98 to 1.01 with no multiplier, 1.00 to 1.10 with a row-level count and no
cluster term, and 1.02 to 1.26 as recorded.

Fix: cleverly-tmle `aba633e7cc` (branch `claude/project-thread-rnoq4v`). A replicate variance,
linearized or refit, keeps its value and takes only the arm leverage df cap and the
`sparse_arm_plugin` label. Decision card to Eric: option "Df cap and label only" (recommended).
No other regen row reaches this route: only TMLE applies arm leverage, and `replicate_weight_ltmle`
fits LTMLE.

Model: Sonnet 5.5 medium, two cloud runners. Report to the X151 row thread
`cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR` once per runner, at finish or failure.

## Rows and RUN

| runner | slug | then |
| --- | --- | --- |
| C3R | `replicate_weight_tmle-s1` | report |
| C4R | `replicate_weight_tmle-s2` | the merge (row 152 of `runner-brief.md`), then report |

```bash
RUN=aba633e7cc383cb90ef06dacc62ac01aa8b23086
BR=claude/x151-regen-$SLUG-r5   # new results branch, in both repositories
```

Every other line of the env file is as in `runner-brief.md`. It is a full refit: the resume key
includes `HEAD`, so no earlier checkpoint is reused. Start from an empty `$O`.

## How

Follow `runner-brief.md` exactly (set-up, launch, foreground polling, hourly checkpoint pushes to
`$Q/out-wip/` on `$BR`, restart and resume, finish) with `RUN` and `BR` above. Keep the session
active with foreground sleep-and-check polling for the whole run, never ending the turn mid-run,
and resume from checkpoints after any restart.

C4R's merge reads both finished outputs from the two `-r5` plans results branches
(`claude/x151-regen-replicate_weight_tmle-s1-r5` and `-s2-r5`, each at
`rows/X151/fixes/regen/replicate_weight_tmle-s<k>/out/`), never from the older C3 or C4 branches.
It finishes on the tmle branch `claude/x151-regen-replicate_weight_tmle-s2-r5`.

In C4R's report, give the merged run's exit code, the commit, and for each
`*_linearized_brr` and `*_refit_brr` cell its `se_ratio`, coverage and pass flag. A non-zero exit
is reported with its traceback, never rerun. Runners do not change code, thresholds, seeds, tests
or artifacts.

Expected time: as C3 and C4 (16 h and 12.5 h on 4 cores, without the riesz rows that C4 already
finished). Scratch under `/tmp/claude-0` is deleted at the end of each job.
