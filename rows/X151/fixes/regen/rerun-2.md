# X151 F1+F5 regen: rerun batch 2 (runner S1R2)

Runner S1R regenerated four of rerun-1's rows; `tmle3_stratified` stopped in its property phase on
a third study-harness bug: the `stratum_targeting_necessity` control read `std_error`, which
raises on property replicate 829 (a constant arm in stratum 2, `constant_arm_cell_plugin`). It is
fixed in cleverly-tmle ded3efe56d on `claude/project-thread-rnoq4v`, with a witness test and a
provenance note. Library `src/` is identical to 9029c60e. This runner regenerates that one row
again, from scratch, at the fixed commit.

Model: Sonnet 5.5 medium. Report to the X151 row thread
`cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR` once, at finish or failure.

## How

Follow `runner-brief.md` (this directory) exactly, setup, smoke, launcher, polling, checkpoint
push, restart and finish rules included, with these two changes to the env file:

```bash
RUN=ded3efe56d2e78cc7a573c4c71e5e5b6b56a8e1d
BR=claude/x151-regen-$SLUG-r2   # new results branch, in both repositories
```

Every other line stays as written (the scikit-learn `<1.10` pin still applies). The resume keys
include `HEAD`, so nothing from earlier checkpoints is reused; do not copy them.

## Row, 4 cores, about 2 h wall

| row | form | command |
| --- | --- | --- |
| `tmle3_stratified` | shared, `--skip-reference` | `$PY -u -m tests.canonical.$DIR.regenerate --output $O --jobs $J --skip-reference` |

Finish commit per `runner-brief.md`. A non-zero exit is reported, never rerun.
