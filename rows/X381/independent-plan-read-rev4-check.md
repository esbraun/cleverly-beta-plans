# X381: check of the read of plan rev 4

Reviewed: [plan rev 4](https://github.com/esbraun/cleverly-beta-plans/blob/2efe5461/rows/X381/plan.md). Report: [independent-plan-read-rev4.md](independent-plan-read-rev4.md). Checked by the author of the plan at cleverly-tmle `fcae02df`.

**The report closes the blocker and finds nothing else but three minors. All three are confirmed and written in.** The rule, the code and the tests of the plan do not change.

| # | finding | verdict | answer |
| --- | --- | --- | --- |
| 1 | the coverage numbers of section 2 are approximations | confirmed | called marginal approximations for a normal estimate, with no guarantee among the kept fits (2, 9) |
| 4 | .037 is a change of a standardized distance; the distance reached .479 | confirmed: .4795 over the kept fits with a lost part | the subtraction, the unit and the counts 1,816, 130 and 6 are named (2a.3) |
| 5 | the largest case had 8 events | confirmed: 5 and 3 in the two arms, seed 2014 | the events of the five largest distances are listed ([laws.md](probes/fifth/laws.md)) |

`audit.py`, `check.py`, `laws.py`, `omit_terms.py` and `selected.py` were rerun. They repeat to rounding, except the nearest-neighbour law of `laws.py`: its median error is 16.38 standard errors here and 16.40 in the report. Neither rank covers in any of the 40 draws, as reported, and all read `experimental`. `witness.py`, `rare.py` and `replay.py` were not rerun. The four cases of `witness.py` had been run on this rule before the read, with the same counts at 1e-12.
