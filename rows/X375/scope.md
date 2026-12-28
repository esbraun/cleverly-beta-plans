# X375 A fold-average target stops with ZeroDivisionError when a fold has no weight

Opened on 2026-12-28 from the [check](https://github.com/esbraun/cleverly-beta-plans/blob/a5053a9bb8f22cd39f1a378d07d744b75e363d2b/rows/X355/independent-review-repeat-check.md) of X355's independent repeat, finding 1.2. This page is the short plan.

## Finding

`target="fold_average"` (a `FittedPolicy` or a tuned cap) averages the weighted mean of every fold. A fold can have units and a total weight of zero. Then its mean does not exist, and the fit stops with `ZeroDivisionError: Weights sum to zero, can't be normalized`, after the learners have run. `Folds` checks that a fold has rows, and `check_weights` checks the total of the whole sample.

| route | where it stops at cleverly-tmle `f0a75a97` |
| --- | --- |
| `LTMLE` | `longitudinal/sequential.py:5475` |
| `SDR` | `longitudinal/sdr.py:957` |
| point `TMLE` with a `FittedPolicy` | `inference/influence.py:6329` |

It is the same on main `a94a4998`. With 1 of 10 clusters at weight zero and 10 folds every fit stops. With 3 of 10 and 5 folds, 5 of 20 seeds stop.

Rank S4: no wrong number comes out, and the data are rare.

## Reproduction

[zero_fold.py](probes/zero_fold.py) and [zero_point.py](probes/zero_point.py), under a minute.

## Fix

Raise a `DataError` that names the folds and the remedy, before any learner. To leave the fold out would change the target. [tried-longitudinal.patch](tried-longitudinal.patch) does it for `LTMLE` and `SDR`: the cases above raise the new error, 57 estimates of other fits are bit-identical, and the 208 tests of fitted policies and tuned caps pass. It has no test yet. Still to do:

- the same check for the point fit (`estimators/_tuned_policies.py`, beside the check for one fold near line 886);
- the preview of planned fits (`plan_tuned_fits`), which should raise it too;
- a row in `scope-and-refusals.md`.

## Acceptance

- `LTMLE`, `SDR` and the point fit raise the `DataError` before a learner is fitted, for a `FittedPolicy` and for a tuned cap. The tests fail without the check.
- The population target with such a fold fits as before.
- No other estimate changes.
- [test_population_target.py](probes/test_population_target.py) joins `tests/unit/test_unseen_history_share.py`, which X355 did not add.
