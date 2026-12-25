Merge after fixes for the supplemental curve tests only. 0 blockers, 0 majors, 0 minors, 0 nits. No fixes required in this diff.

# X314 supplemental curve review

Reviewed [check 5](targeting-repair.md) and the [previous review](curve-review.md)
at plans `dd4df7d6f5b5`. Library `codex/x314-treatment`,
`066b8519f64..1f2de1d6bc7`, only `tests/unit/test_treatment_curve.py`.
Static inspection. The implementer reports all ten supplemental cases passed.
No runs here. The row hold stays in effect.

## Verified, no finding

Each mutant uses the original pooled, estimated, both-guard drtmle path
and requires an assertion containing its own equality label. A solver error
or a different equality failure escapes that check.

| Mutation | First violated equality |
| --- | --- |
| Old floor | Prime (8) requires the treated low rows to use 1/.12. |
| qr on Q | Initial qr design requires arm probabilities varying by group. Q is .46. |
| Unsigned gr2 | The off-arm response changes from -1 to +1. |
| Reversed bivariate index | The gr1 design requires Q first and g second. |
| Unbounded gr1 | Outer round one (10) divides nonzero gr2 by bounded gr1 at both extremes. |
| Complement sign | The first treatment design requires -1 in the middle group's lower column. |
| Stale closing | The second treatment design requires the refitted upper qr over current g. The initial qr used .7 times initial g in the last group. |

The foldwise test reconstructs each training trajectory from .3 using
the production coefficient and three different slope factors. Round one
moves production to .4. Round two doubles the second group's slope.
On each refit both arms' qr inputs and gr2 responses must match their own
training rows and the probabilities must differ from production. Two
rounds and six calls per role pin the initial fit and both refits.

The equal-pair cases keep raw predictions below the reference floor.
An exactly zero qr isolates rule selection from a spurious nonzero tilt.
Balanced outcomes still give individual residuals of opposite signs.
The fit, loaded result and retarget all check both policy records, final
probabilities, both arm curves and their difference against the chosen
raw or clipped mechanism. The earlier nonzero tilt controls remain.
No threshold, shared exemption or production behavior changed.

## Remaining scope

Keep the distinct-fold, carry and isolation controls in the final audit.
The comparison of unaffected routes against `613d6582743`, including
initialization and carries, remains due on the actual release diff.
This review grants no clearance for the [shared routes](route-audit.md),
launches or merge.
