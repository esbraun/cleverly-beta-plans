# X151 F1+F5 regen: rerun batch 3 (local runner L-A2R)

L-A2 regenerated `adaptive_iptw_pairing` at 9029c60e (exit 0), but its record is red on a
study-harness gap, not a library change: the drtmle agreement compared the package's standard
error, which now carries the X151-F5 leverage multiplier (1.0076 on `pd_known_arms_one_step`,
square root 1.0038), with drtmle's, which does not. All five keys of that verdict scenario missed
the exact 1e-4 SE bound (`se_gap_q99` about 0.0043; estimate gaps about 1e-8). Fixed in
cleverly-tmle daf64b2556 on `claude/project-thread-rnoq4v`: each subject row carries its
multiplier beside the published columns and the agreement divides it out; the bound is
unchanged, with unit tests and a nonzero witness. Library `src/` is identical to 9029c60e.

The same commit also carries 1486f13cfd (two stale unit tests) and the collected records; none
touches this row's inputs. No other queued row compares standard errors across implementations
at an exact bound (checked: the drtmle-family rows read the SE only for the score bar).

Model: the local Remote Control queue thread. Report to the X151 row thread
`cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR` once, at finish or failure.

## When

Queue it after the row running now (L-D1 to L-D4 order unchanged) and before L-A1, so the red
row is answered first. It is a full refit: the resume key includes `HEAD`, so L-A2's
checkpoints are not reused. Delete L-A2's run scratch (`d4b3bda2e8f5` under `CK`) and worktree
once this run starts cleanly.

## How

Follow `runner-brief.md` ("The local machine" and "Local rows on Windows") exactly, with these
changes:

```bash
RUN=daf64b25564789555bce9b1fef1b4aead84dd2be
BR=claude/x151-regen-$SLUG-r3   # new results branch in cleverly-tmle
```

A fresh worktree at `RUN`, its own venv as in "The local machine", an empty output folder,
Docker running, and the wrapper form:

```bash
$PY -u $PLANS/rows/X151/fixes/regen/windows_map_release.py tests.canonical.adaptive_iptw_pairing.regenerate --output $O --jobs $J
```

Do not pass `--reuse-subject` or `--skip-reference`: the committed replicates lack the
multiplier column and the agreement refuses them. About 154 core-h, about 10 h on 16 cores.

Finish commit per `runner-brief.md`. In the report, say the row used the wrapper and quote
`failure-accounting.csv`'s agreement line and `agreement.csv`'s `pd_known_arms_one_step` rows
(`se_gap_q99`, `multiplier_max`, `passed`). A non-zero exit is reported, never rerun.
