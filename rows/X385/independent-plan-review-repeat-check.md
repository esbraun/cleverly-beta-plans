# X385: answers to the second round of the independent challenge

By the plan's session, 2026-12-30. The [report](independent-plan-review-repeat.md) read plan rev 2 (`08a42a37`) and cleverly-tmle `3447345d`. All its scripts were run again on Linux at that commit, and every number that a finding rests on came out the same.

**The answer to the verdict.** Every finding is confirmed, and none is disputed or downgraded. The report closes blockers 1 and 3 of the first round. This was the last round, so the two open blockers are answered by the simplest safe form and not by a finer rule. The author does not clear the hold. A session that did not write the plan decides whether they are closed.

| finding | verdict | where it goes |
| --- | --- | --- |
| Blocker, floors: a corrected sum keeps a stale extreme | confirmed: `switch.py` goes from pass to fail to pass | rev 3, section 5. No sum is corrected any more. An entry with a flagged draw goes to 40, and only a full new run by the study's driver can give it less. An entry can then be too high but not too low, and too high costs a label, not an interval |
| Blocker, working models: a coefficient reads some rows of a regimen | confirmed: 75 and 11 draws shown, none covers | rev 3, 2.2, line 4, T9. The levels are tested on the rows with a nonzero loading. The [prototype](probes/rev3/results.md) withholds all 86, keeps the sibling each time and no varying draw loses an interval. The same for `SDR`, `IPSI` and the hazard recursion |
| Major: the bound needs an upper risk of at most .5 | confirmed (`more.py`) | rev 3, 2.4 and question 1. Whether the shipped supplement should be capped is a point of [X387](../X387/scope.md) |
| Major: raised floors change labels that nobody compares | confirmed: 3 of 5 | rev 3, section 1 says that labels can change, and step 5 looks the label up on every draw |
| Minor: 26 draws | confirmed: 31 flagged, 21 reach the reader (`stud.py`) | rev 3, section 5 |
| Minor: joint policies at one visit | confirmed (`mixed.py`) | rev 3, 2.2, line 2, T7 |
| Minor: two readings of an event visit | confirmed (`prefix.py`) | rev 3, line 5, T4 on both baselines |
| Minor: the status can change the variance of a refitted design | confirmed (`jk.py`) | rev 3, lines 3, T1 and T6, and step 3 of section 5 |
| Minor: T3 needs controls | confirmed from the code | rev 3, T3, the route table, and the turned expectation of X345's T14a |
| Notes under "no finding" | taken | the weight in the stacked cutoff, the isotonic block in the projection and the replay, bands that miss a member, all 248 registrations |

**Beyond the report.** The first model of blocker 2, written with an intercept and a slope, hides the same group: the slope loads on everybody, so the report's remedy leaves it shown, and it covered in 0 of 44 draws. Rev 3 therefore tests each group of a saturated working model alone. No reviewer has read this part yet, nor the rule for the floors.
