# X338 Working-model and blip coefficients whose cumulative bound clips

Fix, S2. Opened on 2026-12-25 from the review of X54's S-l3 record. Checked against cleverly-tmle `9d282be4` and `482e8188` (X319).

## Finding

An `LTMLE` or `SDR` plan mean withholds its interval when the cumulative bound (`g_bounds=`) clips more than 5% of a visit's scored rows, because the standard error then leaves out a first-order term. A coefficient of `msm=` never reads that rule. On the same data, a coefficient that is by construction the contrast of two plans shows an interval that the contrast itself withholds.

That interval is too short. It covers .80 on the law of the report, on independent rows as well as with 40 clusters, .78 to .80 for `LTMLE` and `SDR` with and without folds, and .47 to .79 on the registered working-model law when the bound is raised to .1 to .3. With no clipping the same fits cover .94 to .97. The default bound reaches the gap too: .83 where one plan is rare ([results](evidence/results.md)).

`BlipProjection` runs a working-model fit at each visit and has the same gap: .83 against .95.

`docs/technical-reference/longitudinal-tmle.md` and `blip-projections.md` state the gap as a limit, and a test pins it (`TestWorkingModel` in `tests/unit/test_longitudinal_bounds.py`). It was known to be unmeasured, not known to miss.

## Severity: S2

The interval misses by a wide margin, and the library already holds that no interval can be given there. It is not S1: the estimate is the documented one, the fit raises a `PositivityWarning` when it clips, and under a fixed bound above .01 the support label reads `experimental` and names the remainder.

## Not covered by another row

- X319 corrects leverage. The numbers above include it.
- X54 S-l3 (cleverly-tmle `claude/x54-l3-register` @ 25364f4d, not merged) takes a clipped coefficient off its measured floor below 40 clusters. It gives no status at 40 clusters or more, or without clusters.
- X327 and X336 concern other estimators and other causes. X339 holds the second gap of the same report.

## Acceptance criteria

- A coefficient that reads a plan whose bound clips takes the status that the plan's mean takes, for `LTMLE`, `SDR` and `BlipProjection`, on every route that builds or replays an estimate.
- A coefficient that reads no such plan keeps its interval.
- A declared study gates both, with today's interval as its failing control.
