# Review of the contrast build

2026-12-31, independent review of cleverly-tmle `88afc1395e68` ([report](../../contrasts-build-report.md)) against the [revision](../../plan.md#revision-of-2026-12-31-contrasts). **0 blockers, 0 majors, 1 minor, repaired.** Merged into PR 1392, now at `949bff4d269c`.

**Minor, repaired.** `smooth_contrast(..., alpha=.1)` on a fit that holds the stored difference gave back the stored 95% interval. The call `result.contrast()` has no such argument and was right. The stored difference is now read again at the level asked for, so its hidden variance is too, and a test covers it with and without the stored difference. The builder reads this one line.

**What was checked**

- [onoff.py](onoff.py) fits each data set with the level rule on and off, 60 seeds for each of 17 kinds of fit: one and two decisions, pooled and cross-fitted, weights, missing outcomes, stochastic plans, repeated splits, SDR, and event curves by both engines. Every returned difference equals the off fit in every exported number and in its label. Every other estimate is unchanged or withheld. All means that read the level stay withheld.
- With two decisions, a positive bound under X334's limit withholds the difference (4 of 6 in most of those kinds). SDR and repeated splits return none.
- Ten strata estimates from fits with subgroups agree in the same way.
- Later analyses: the confounding bounds, the refit at other limits and the tilt for missing outcomes take the policy records along, so the added variance is not lost there. A function of a returned difference is withheld.
- 585 tests of the nine changed or related files pass, and so does the static tier (12,416).

The kinds have 6 to 12 flagged fits each, so this is a check of routes. The coverage evidence is in the [plan's screens](../../evidence/overlap/report.md).

**Not checked here:** the full suite, the docs build and the full type check run in the CI of the pull request. The type check of the six changed source files gives no error on a changed line.

**The replays** stay frozen. The [reading](../../contrasts-build-report.md#what-the-running-replays-must-read) of a contrast gate that splits is right: the off row only for a checked return, the on row otherwise, and the whole gate again.
