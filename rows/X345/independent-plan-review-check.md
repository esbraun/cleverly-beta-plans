# X345: answers to the independent challenge of plan rev 6

By the plan's session, 2026-12-29. The [report](independent-plan-review.md) read plans `5f530580` and cleverly-tmle `3447345d`. All its scripts were run again on Linux at that commit. Every number that a finding rests on came out the same, up to rounding in the last digits.

**The answer to the verdict.** Adopted: the part for regimens that mix treatment levels leaves this row and becomes [X385](../X385/scope.md). Rev 7 keeps the rule for whole arms and whole regimens, which the report found sound. No finding is disputed or downgraded.

| finding | verdict | where it goes |
| --- | --- | --- |
| Blocker: both cutoffs admit undercoverage | confirmed: .664 at share .006 and .619 at .058, both engines | X385, point 1 |
| Blocker: rounded costs evade the exception | confirmed: 0 of 4,022 | X385, point 2 |
| Blocker: a contrast per 100 escapes | confirmed: 0 of 1,285. For a whole arm the contrast inherits the status, and T18 tests that | X385, point 3 |
| Major: an open cell can raise a floor | confirmed from the study's rules | X385, point 9. Rev 7 raises no floor |
| Major: a supplement hides another level | confirmed | X385, point 4 |
| Major: the count omits inherited losses | confirmed: three contrasts at least in `correction_necessity` | X385, point 8. Rev 7 changes no reader. Section 5 now says that a constant arm's plug-in interval is empty |
| Major: the displayed threshold can belong to the discarded column | confirmed: 13.69 where .50 is right | rev 7, section 2.4 and T16: each kept column against its own bar, a record without usable thresholds counts whole, and the judgement leaves the broad `except` |
| Major: the survey stamp and the bound replay erase the reason | confirmed for the label | X385, point 7. T14b tests that the withheld status of a whole regimen survives both |
| Major: the clever covariate is not always the coefficient | confirmed: 81 of 1,296 decisions differ | X385, point 6. Rev 7 uses only whether the covariate is zero |
| Major: a binomial limit does not bound the weighted variance | confirmed: .49 at weights 40 to 1 | X385, point 5. Section 2.1 states the variance with the treatment indicator and names a true known range |
| Major: the fast bootstrap fails on few distinct rows | confirmed, on main today | [Fix-22](../Fix-22/row.md). T9 uses a panel with more rows |
| Major: a zero-weight event looks like separation | confirmed, on main today | [X382](../X382/scope.md) has this defect. The new check for a cost reads rows of positive weight, and T14a tests it |
| Minor: T14e | confirmed | X385, point 10 |
| Minor: modifier patterns | confirmed | rev 7, lines 4 and 5, and T19 |
| Minor: the stop rule | confirmed | rev 7, section 2a point 4 and section 5 |

The shipped supplement for a **whole** node that is constant is not a uniform bound either. Rev 7 does not change it, and X385 decides what its text should say.
