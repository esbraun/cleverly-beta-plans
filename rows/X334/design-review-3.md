# X334: check of the repaired study designs

2026-12-30. Read: cleverly-tmle `f01fc632`, the [six points](design-review-2.md#what-to-repair-in-this-order) of the second review, and the builder's report (`rows/X334/build-report-designs-d3.md` on the branch `codex/x334-build-2`, `534b9c2c`).

**All three studies are cleared**, at cleverly-tmle `d14599928a623e604ed672e0abc268757b14a1b0`. That is `f01fc632` plus one repair of the reading step (below). [Runner brief](studies/runner-brief.md).

| study | chance that every gate passes | lowest gate | verdict |
| --- | ---: | --- | --- |
| `correlated-contrast-interval` | .9985 | ceiling of `thin_tilt`, .9985 | cleared |
| `hazard-time-varying-multinode` | .954 | contrast coverage at 2,000 subjects, .968 | cleared |
| `mtp-policy-variance` | .993 | contrast coverage of `pricing_ltmle_tau5_tail`, .997 | cleared |

## The six points

1. **Lost fits: closed.** The slopes are read on the survivors, and on each inner draw the code takes the extreme of every fill that the registered accounting allows. That is at least as strict as the accounting. A rung with fewer than two survivors, or over 1% lost, fails.
2. **Pooling: closed.** Every fit of one law, size, learner and estimand is in, once per seed, the unlucky pilots included. Whole fits are resampled, and the rows that need the flag use the flag pilots alone.
3. **`thin_tilt`: closed.** 20,000 replicates, the limits as they were.
4. **`mtp-policy-variance`: closed.** The whole study runs.
5. **The red test: closed.** Each property module declares the rules of `x334_gates`, and the reader recomputes each verdict of the new rows by them.
6. **The patch: closed.** Both commits are the reviewed ones (equal patch ids), and main `3896fb6b` is merged.

**The missing fresh draws do not matter.** They were left out of the push by `.gitignore`, a fault of this review, and are now at [fresh.parquet](evidence-review/design-2/fresh.parquet). They cover .9440 against .9424 of the pool that holds everything else. So the .954 would rise and not fall. It is a rerun with fixed sizes, so the figure changes no decision. No new computation is needed.

## One fault found in the check

The reading step of `mtp-policy-variance` stopped with a `KeyError` as soon as one primary fit was lost: `x334_gates` asked the control audit for a column that it does not have. It was found by filling all three studies to full size with copies of trial fits, with and without lost fits, and running the driver's own collection ([collect_trial.py](evidence-review/design-2/collect_trial.py)). Commit `d1459992` repairs it with a test. The gate is the registered one and did not change: a lost primary fit turns the control audit red, as in the committed study. No primary fit was lost there in 14,400. With the repair all three collections run to the end, with and without losses, in under two minutes and 2.1 GB. The `static` tier passes (12,306 tests).

## Why the runs need not wait for main

Main has moved to `e49b9c95`, and the branch conflicts with it in `recorded-before.md` and one test. The library changes between the two concern the projections of `DRTMLE` and the text of labels. No fit of the three studies uses them. The merge of main comes after, and the results stand on `d1459992`.
