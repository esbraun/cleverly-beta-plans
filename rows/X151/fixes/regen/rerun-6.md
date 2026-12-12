# X151 F1+F5 regen: rerun batch 6 (cloud S2R: `band_t_reference`)

Runner S2 (RUN `9029c60e`) finished five of its six rows. `band_t_reference` stopped with rc=1:
`AssertionError: strata__pointwise_joint_control: covered=True but statistic 1.96347057 is outside
critical value 1.95996398`. This is the joint-control harness bug (a t statistic compared with a z
critical value), fixed in cleverly-tmle `48b65a74` after S2's RUN. It is the same failure class as
S1's rerun 1; per the lesson in rerun 4, the row reruns at a RUN that carries every harness fix.

Model: Sonnet 5.5 medium, one cloud runner. Report to the X151 row thread
`cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR` once, at finish or failure.

## Row and RUN

| runner | slug |
| --- | --- |
| S2R | `band_t_reference` |

```bash
RUN=aba633e7cc383cb90ef06dacc62ac01aa8b23086   # carries 48b65a74, daf64b25 and aba633e7cc
BR=claude/x151-regen-$SLUG-r6   # new results branch, in both repositories
```

Every other line of the env file is as in `runner-brief.md`. It is a full refit: the resume key
includes `HEAD`, so no earlier checkpoint (including S2's on `claude/x151-regen-band_t_reference`)
is reused. Start from an empty `$O`.

## How

Follow `runner-brief.md` exactly (set-up, launch, foreground polling, hourly checkpoint pushes to
`$Q/out-wip/` on `$BR`, restart and resume, finish) with `RUN` and `BR` above. Keep the session
active with foreground sleep-and-check polling for the whole run, never ending the turn mid-run,
and resume from checkpoints after any restart. Push checkpoints and partial results to `$BR` as
the run goes.

In the report, give the exit code and the tmle commit. A non-zero exit is reported with its
traceback, never rerun. Runners do not change code, thresholds, seeds, tests or artifacts.

Expected time: a few hours on 4 cores (one of S2's six rows). Scratch under `/tmp/claude-0` is
deleted at the end of the job.
