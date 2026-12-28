# X347 check of the independent plan review, second repeat

Checked: the refusal of a policy level without weighted followers in plan rev 6 (`f8d07226`), against the library at `e59fdeb8`. The report is
[independent-plan-review-repeat-2.md](independent-plan-review-repeat-2.md).

**Recommendation: the amendment stands and closes its finding. Add two test cases to T15. The merge does not wait for another repeat.** The route that the report calls a
blocker is a real fault of the shipped code, but weights play no part in it, so it gets its own row, [X355](https://github.com/esbraun/cleverly-beta-plans/blob/a5053a9bb8f22cd39f1a378d07d744b75e363d2b/rows/X355/scope.md).

| finding | their rating | verdict | checked severity | for this row |
| --- | --- | --- | --- | --- |
| 1. The hazard model also reads the policy at treatment histories that nobody has | blocker | confirmed, and older than the row, with or without weights | major, of X355 | no |
| 2. T15 misses three gaps | major | two of the three belong here | minor (tests) | yes, two cases |
| 3. `guard.py` needs the repaired prototype | minor | confirmed | minor (note) | no |

## 1. Histories that nobody has

`dropped.py` runs the report's law on the shipped code with the rows of weight 0 kept and then removed. The policy's second step gives .9 to a level only after a
first step that no unit of that covariate value took. No weighted unit received the level.

| learner | rows of weight 0 kept | rows of weight 0 removed |
| --- | --- | --- |
| constant | .3784 (.3054 to .4573) | .3784 (.3054 to .4574) |
| one that extrapolates differently | .4761 (.3999 to .5535) | .4761 (.3998 to .5535) |

- **The fault is real.** Two learners that agree on every observed row give .38 and .48, each with a narrow interval.
- **It is not about weights.** The sample without the weight-0 rows gives the same numbers, on the shipped code. This row makes the two samples agree, and here they already do.
- **It has another cause.** The support check reads the policy at observed histories. The hazard model without later covariates walks all treatment paths. It needs at least two treatment times and a policy that reads an earlier treatment.

## 2. T15

Both cases protect code that this row writes, since the masks move into the two shared checks:

- A level that only one held-out row may draw, and only that row received (weight 1): fitted in sample, refused with five folds. It fails if the demand is read from the training rows alone.
- A replicate that removes the last weighted recipient of a level while other followers remain: that replicate fails by name. It fails if the check reads the original weights.

The third gap is finding 1.
