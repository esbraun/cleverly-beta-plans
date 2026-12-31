# X392: reading of the study and its registration

Study: all 63 `projection_log_ratio` keys of `few_cluster_point_estimands` at cleverly-tmle
`42b7b1aaa3fc46f9cb296ea175bdef5a6d8214f5`, 8,000 draws each, 25.7 CPU-hours on three machines. Checkpoints:
branches `claude/x392-run-a` (`cfee63bb`), `-b` (`a0f470ac`), `-c` (`723faac9`) of this repository. Combined
manifest `f5fa239fca0a93ec8ef80c71e75e444255195d8c4951ae8363cfa83290d677be`. Registration: library branch
`claude/project-thread-fkq6tl`, commit `87f12b08008c102da051e547d71ea9a17d5ac319`, after a merge of main. Repaired in
`d1813ba05d65e040ae48cc60b88a3bbc599eea80` after the [independent reading](registration-reading.md). The repair
amended the manifest (generation mode, failure bound, digests of the inherited rows), now
`fa51040a27ac5caa59cf2170440942e89c4250328a4bd2c83d1be4bc4dcaf967`. No result file changed.

## Result

- Entries unchanged: 9 in sample, 10 stacked. Every positive from its entry up passes. The lowest 99%
  coverage limit there is .9055 (it was .9184).
- Of 504 positives, 48 are red (none before): 42 slopes and 6 intercepts, at 6 clusters (27), 7 (13), 8 (6)
  and 9 (2, both stacked). All fail on all-draw coverage
  (.648 to .908). Shown intervals cover in at least .951 of the draws. 15 also fail accounting, none fails bias.
- Only the 2,520 rows of these keys differ from the earlier record. Every other row is identical.
- One more lost fit (6 clusters, replicate 3874, no event in the untreated arm). The code before X392 loses
  the same fit, with a raw `LinAlgError`.

## Why intervals are withheld

The earlier run is at `871dbf76`, before X319/X336 and X343. The library's
`tests/diagnostics/x392_withheld_intervals/run.py` fits 400 fresh draws (stream `x392-diagnosis`) of all 16
law and count designs that hold a red, with three versions: `871dbf76`, the base `828d34e3` and the build.
`reading.csv` beside it has one row per estimate and covers all 48 reds. It replaces the first diagnosis
in `study-reading/` (12 designs, 30 of the 48 reds; its paired total was 38,394, not 38,397).

- Known mechanism, 25,600 estimates: 25,476 intervals shown by `871dbf76`, 24,290 by the base, 24,271 by the
  build. X392 loses 84 and regains 65. Hits 24,542, 23,680 and 23,586: .959, .925 and .921.
- Estimated mechanism, 25,594 estimates: 25,470 shown, then 23,726 by the base and the build alike. X392
  moves no standard error or interval there.
- All 2,949 intervals lost since `871dbf76` carry `few_deciding_units_plugin`. No point estimate moves with
  X392. The largest standardized bias is .18.
- On the 48 reds alone, mean fresh coverage is .955, .859 and .858.

So most of the loss predates X392, and X392 adds a little where the mechanism is known, because its standard
error changes which draws trigger a safeguard. The record cannot separate X319, X336 and X343.

The plan expected 0.5 to 1 point less slope coverage at 9 and 10 clusters. For the known mechanism against
the earlier record it is .7 and .2 points in sample, 1.2 and .4 stacked, safeguards included.

## Route of the reds

The plan (lines 332 to 339) allows a calibration exception only where the coverage upper limit reaches .95 and
the SE-ratio interval holds 1. No red meets it: the largest upper limit is .916. All 48 lie below their entry
and take the study's existing owner, `X54-estimand-floor`. The manifest reads them as `finite-sample`, not
`availability`, because the second reading needs, by the study's rule, a shown-coverage interval that holds
.95 and an SE-ratio interval that holds 1. The withheld share is still what puts them below .90, as the page says.

## Not checked

The full fast suite was not run locally. After the repair the static tier (12,417 passed) and the
modules nearest the change (1,218 passed, 1 failed) were, including the method-evidence tests of this study.
The failure is `test_the_magnitude_bounds_are_the_pilots`, a last digit under pandas 3.0.5. It passes with the
pinned versions and fails without this change too.
