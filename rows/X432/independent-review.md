# X432: independent review of the build and its design

**Verdict: clear after one repair by the reviewer.** 0 blockers, 1 major, 1 minor. Read at cleverly-tmle `54e84aa8`, against `cbdafb5c`. No plan was written, so the design is reviewed here too. The repair is one commit on top, `1d0e721d`, and waits for its reading.

## The design

The build filters the training rows once, where the classifier is fitted, and hands the same rows to the callback that predicts. So the point route and both panel routes share one rule, and the range cannot differ between fitting and prediction. The rows with weight also decide which step columns vary. Predictions still cover every row. This is the smaller change, and the right place for it.

- A set with no positive weight is handled.
- Atom counts, their refusals, the warning for doses outside the range and the warning for a policy that moves nobody all read rows with weight, in the preview and in the fit.

## Major, repaired: the ratio trim

The build left one question open: `ratio_trim` takes its quantile over every row, weight 0 included. It is the same fault on the same routes, so it belongs to this row. Moving the doses of excluded rows moved the .95 fit by .0011 in outcome units, by the build's own measure.

- The threshold, the error for a quantile of zero and the reported shares now read rows with positive weight.
- Three new tests (`LTMLE`, `SDR` and the hazard route) compare threshold, share, estimate and verdict with the fit that drops the rows. They fail when the filter is taken out.

## Minor, left as it is

The new test module repeats the sample and the route fits of `test_density_bins_consistency.py`. Copies can drift apart, but both are short.

## Checks with no finding

[folds_and_moved.py](independent-review/folds_and_moved.py), largest move in standard errors, for `TMLE`, `LTMLE` and `SDR` with the default classifier and five folds:

| change | `TMLE` | `LTMLE` | `SDR` |
| --- | --- | --- | --- |
| 40 added rows of weight 0 far outside the sample, in uneven folds | 7.6e-7 | 1.5e-6 | 1.5e-6 |
| lowest and highest 3% given weight 0, then moved to [-9, 14] with flipped outcomes | 0 | 0 | 0 |

The first line is solver tolerance. 588 tests of the changed modules pass.
