# X151 F1+F5 regen: rerun batch 7 (cloud S2R2: `band_t_reference`)

S2R (`rerun-6.md`, RUN `aba633e7cc`) stopped with rc=1 after 1.5 h: `AssertionError: the
crossfit_strata fit reported no simultaneous band` (`t_band_rows`). Replicates 1395 and 5506 of
`crossfit_strata` hold a constant `V=2|A=1` cell; the package skips its band over it, and the
harness raised instead of writing the not-covered sentinel the study's rule already assigns to
such a replicate. Harness fix: cleverly-tmle `2198ab0f6d` (witness test, provenance-revisions
entry). Both replicates were refit through `fit_replication` at the fix and write the sentinel.

Everything else is as in `rerun-6.md`, with:

| runner | slug |
| --- | --- |
| S2R2 | `band_t_reference` |

```bash
RUN=2198ab0f6d261ba2944e25626cf30530fae297bc
BR=claude/x151-regen-$SLUG-r7   # new results branch, in both repositories
```

A full refit from an empty `$O` (the resume key includes `HEAD`). Keep the session active with
foreground sleep-and-check polling for the whole run, never ending the turn mid-run; push
checkpoints and partial results to `$BR` hourly; resume from checkpoints after any restart. Report
the exit code and tmle commit to the X151 row thread `cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR`
once, at finish or failure; a non-zero exit is reported with its traceback, never rerun. Runners
do not change code, thresholds, seeds, tests or artifacts. Scratch under `/tmp/claude-0` is
deleted at the end of the job.
