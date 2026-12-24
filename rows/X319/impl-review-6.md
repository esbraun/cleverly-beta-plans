# X319 implementation review 6: the separation rule and the shards

Fresh reviewer, Opus 5.6 medium, 2026-12-24. Scope: cleverly-tmle `6bacaa0d..b2c1e44e` (the rule for silent cells, the study's shards). A second fresh reviewer then checked the fix (`b2c1e44e..12570304`).

**Verdict: one blocker, now fixed. The check of the fix found no blocker or major.**

| finding | severity | outcome |
| --- | --- | --- |
| One linear program over every cell needs n by n numbers: a fit of 30,000 rows with a thin feature and a continuous modifier ran out of memory. | blocker | Fixed in `12570304`. The program starts from 256 cells and adds the cells that its direction breaks. 100,000 rows take 1 second and 0.3 GB, with at most 256 cells in one program. |
| `linprog` can return no solution. | minor | The coefficient is then withheld. Tested. |
| Two groups with a small gap between them. | minor | The second reviewer found that one border cell was missed at a gap below 1e-4, so the intercept kept its interval. A second program for the cells left behind finds them down to 1e-7. Tested. |
| The rule needs a design of full rank. | minor | Stated in the docstring. The fit refuses other designs before. |
| Sorting the distinct cells costs up to 5 seconds at 100,000 rows. | minor | Accepted. |

What held: the rule agreed with one program for each cell on 2,500 random designs, and the new form did on 3,700 more, also with a working set of 1. Unseparated designs were never flagged, except 2 of 200 whose certificate has multipliers of 1e-7. The shards cover the run and merge to its rows.
