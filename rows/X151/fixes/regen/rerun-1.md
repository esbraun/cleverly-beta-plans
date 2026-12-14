# X151 F1+F5 regen: rerun batch 1 (runner S1R)

Runner S1 stopped five rows in their property phase on two study-harness bugs, both fixed in
cleverly-tmle 48b65a74d3 on `claude/project-thread-rnoq4v` (the provenance note is in
`tests/canonical/provenance-revisions.md`). Library `src/` is identical to 9029c60e. This
runner regenerates the five rows again, from scratch, at the fixed commit.

Model: Sonnet 5.5 medium. Report to the X151 row thread
`cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR` once, at finish or failure.

## How

Follow `runner-brief.md` (this directory) exactly, setup, smoke, launcher, polling, checkpoint
push, restart and finish rules included, with these two changes to the env file:

```bash
RUN=48b65a74d3d1ff1fed1462f187cd9fccb1260963
BR=claude/x151-regen-$SLUG-r1   # new results branch, in both repositories
```

Every other line stays as written (the scikit-learn `<1.10` pin still applies: 48b65a74 is a
child of 9029c60e). The resume keys include `HEAD`, so nothing from S1's checkpoints is reused;
do not copy them.

## Rows (in order), 4 cores, about 7.3 core-h, about 2 h wall

| row | form | command |
| --- | --- | --- |
| `cvtmle_fold` | shared, no reference | `$PY -u -m tests.canonical.$DIR.regenerate --output $O --jobs $J` |
| `zepid_cvtmle` | shared, `--skip-reference` | the same plus `--skip-reference` |
| `tmle3_stratified` | shared, `--skip-reference` | the same plus `--skip-reference` |
| `default_bands` | shared, no reference | `$PY -u -m tests.canonical.$DIR.regenerate --output $O --jobs $J` |
| `multi_arm_tmle3` | shared, `--skip-reference` | the same plus `--skip-reference` |

One results branch per row as `BR` names it, finish commit per `runner-brief.md`. A non-zero
exit is reported, never rerun.
