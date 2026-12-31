# X338: result of the pilot

340,000 pairs in 8 shards at cleverly-tmle d41222c4, 73.4 CPU-hours, one [failed draw](pilot-failed-draw.md). Tables: [gates](evidence/pilot/gates.csv), [readings](evidence/pilot/readings.csv), [terms](evidence/pilot/terms.csv), [decisions](evidence/pilot/decisions.csv). The blocks are on the branches `claude/x338-pilot-1` to `-8`.

**By its own rules the pilot reads `stop`.** Three reasons are given, and none is a gate:

| Stream | Reason | Finding |
| --- | --- | --- |
| I8 | `failed draw` | Explained and repaired before this table was built. With the recovered pair the reason is gone |
| C1 | `reopen the plan` | 6 of 12,000 draws stay shown, and 3 of the 6 cover |
| I8 | `reopen the plan` | 13 of 12,000 draws stay shown, and 8 of the 13 cover |

**What the gates say.** At the pilot's rates each stream passes the declared run with a probability above .9999, or .9997 under the posterior. The whole study passes with .9993. That number joins the gates and their quotas. It leaves out the separate check that the full sample doesn't contradict a gate, which adds a risk below .0000061 ([reading](pilot-reading.md)). The ordinary stop on intervals is clear. Labels stay unassessed, as planned.

| Group | Bounded interval | Small bound, same draws |
| --- | --- | --- |
| Controls C1 to C9, withheld | .179 to .865 | .943 to .955 |
| I8, withheld | .570 | .949 |
| S1 to S4, N1, N2, shown | .943 to .954 | the same |
| O, shown | .940 | .942 |
| E1, shown | .941 | .948 |
| E2, shown | .940 | .947 |
| Mix, shown | .914 | .957 |
| Mix, shown with a low ratio | .913 | .957 |

**Mix is claimed at .90, not at .95.** Its gate asks that shown intervals cover at least .90, and .914 passes that. The bound still costs these intervals 4.3 points of coverage against the small bound on the same draws. The study page states the claim and the loss side by side.

## The two stops on shown draws

The rule said: stop when the shown intervals of a stream cover less than .90. The pilot module applied it to every stream. In a control it can't work. The law of a control is one where the interval undercovers, and its gate wants at least 99.2% withheld. The few draws that stay shown have a ratio at or above .95 by chance, and such draws cover less often than the others. In C1 coverage falls from .85 at a ratio of .7 to .8 to .32 at .90 to .93. So a control that behaves as designed trips the rule as soon as a few draws stay shown.

**Amendment, made after these numbers were seen.** The line of .90 applies to streams with a gate on shown draws: S, N, O, E and Mix. A control keeps its gate on the number of withheld draws and its line on the loss of coverage. The tables still report the coverage of its shown draws. No gate, law, size, seed or threshold of the declared run changes. The amendment is in section 5 of the [plan](plan.md) (rev 12) and in cleverly-tmle 7d548cbf.

**What this does not show.** The shown draws of C1 and I8 are real intervals that miss too often. In C1 that is about 3 in 12,000 fits, and in I8 about 5. The study page will state both counts of the declared run.

With the recovered pair and the amended rule, every stream and the whole read `declare`. An independent [reading](pilot-reading.md) finds the amendment sound, on one condition: the number of shown draws of a control that miss is still judged by a reader. Here it is 3 of 6 in C1 and 5 of 13 in I8, out of 12,000 draws each. The reading and this row agree that these counts are no reason to stop.
