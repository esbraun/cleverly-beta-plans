# X392: reading of the study and its registration

Study: all 63 `projection_log_ratio` keys of `few_cluster_point_estimands` at cleverly-tmle
`42b7b1aaa3fc46f9cb296ea175bdef5a6d8214f5`, 8,000 draws each, 26.6 CPU-hours on three machines. Checkpoints:
branches `claude/x392-run-a` (`cfee63bb`), `-b` (`a0f470ac`), `-c` (`723faac9`) of this repository. Combined
manifest `f5fa239fca0a93ec8ef80c71e75e444255195d8c4951ae8363cfa83290d677be`. Registration: library branch
`claude/project-thread-fkq6tl`, commit `87f12b08008c102da051e547d71ea9a17d5ac319`, after a merge of main.

## Result

- Entries unchanged: 9 in sample, 10 stacked. Every positive from its entry up passes. The lowest 99%
  coverage limit there is .9055 (it was .9184).
- Of 504 positives, 48 are red (none before): 42 slopes and 6 intercepts, at 6 clusters (27), 7 (13), 8 (6)
  and 9 (2, both stacked). All fail on all-draw coverage. Shown intervals cover in at least .951 of the draws.
- Only the 2,520 rows of these keys differ from the earlier record. Every other row is identical.
- One more lost fit (6 clusters, replicate 3874, no event in the untreated arm). The code before X392 loses
  the same fit, with a raw `LinAlgError`.

## Why intervals are withheld

The earlier run is at `871dbf76`, before X319/X336 and X343. `study-reading/dg.py` fits 400 fresh draws
(stream `x392-diagnosis`) of 12 designs with three versions: `871dbf76`, the base `828d34e3` and the build.
`diagnosis.txt` holds the table.

- Of 38,397 paired estimates, 1,966 lose the interval that `871dbf76` showed. All carry `few_deciding_units_plugin`.
- Fits with an estimated mechanism are identical in base and build, and lose most of them.
- Known mechanism: base covers in 17,763 of 19,200, build in 17,701 (.925 and .922). 60 lost, 52 gained.

So the reds are not a defect of X392. The plan expected 0.5 to 1 point less slope coverage at 9 and 10
clusters. For the known mechanism against the earlier record it is .7 and .2 points in sample, 1.2 and .4
stacked, which includes the effect of X319, X336 and X343.

## Not checked

The full fast suite was not run locally. The static tier (12,413) and the seven nearest modules (1,232 passed, 1 failed) were.
The failure is `test_the_magnitude_bounds_are_the_pilots`, a last digit under pandas 3.0.5. It passes with the
pinned versions and fails without this change too.
