# X151 F1+F5 regen: rerun batch 8 (cloud S2R3: `band_t_reference`)

S2R2 (`rerun-7.md`, RUN `2198ab0f6d`) finished with rc=1, "statistical property gates failed"
(tmle `75d10a00cc` on `claude/x151-regen-band_t_reference-r7`). The same two `crossfit_strata`
replicates (1395, 5506, constant `V=2|A=1` cell) were lost as `invalid_result`, "non-finite
estimate for row (row 7)": the pointwise joint control's statistic was `inf` when an estimate
reports no plug-in interval. Losing them failed `crossfit_strata__normal_reference_control`
(5598 replicates, 2 failed); every other gate matched the previous record. Harness fix:
cleverly-tmle `b9de19ae53` (the control's statistic is the finite refused-band sentinel; witness
test, provenance-revisions entry). Both replicates were refit through `fit_replication` at the fix:
every row is finite and not covered.

Everything else is as in `rerun-6.md`, with:

| runner | slug |
| --- | --- |
| S2R3 | `band_t_reference` |

```bash
RUN=b9de19ae53adfa44318b946274bdf99a8c2c4f73
BR=claude/x151-regen-$SLUG-r8   # new results branch, in both repositories
```

A full refit from an empty `$O` (the resume key includes `HEAD`). Keep the session active with
foreground sleep-and-check polling for the whole run, never ending the turn mid-run; push
checkpoints and partial results to `$BR` hourly; resume from checkpoints after any restart. Report
the exit code and tmle commit to the X151 row thread `cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR`
once, at finish or failure; a non-zero exit is reported with its traceback, never rerun. Runners
do not change code, thresholds, seeds, tests or artifacts. Scratch under `/tmp/claude-0` is
deleted at the end of the job.
