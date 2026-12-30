# X400: refuse duplicate parameter names in mediation, blip, exact-time and point fits

Split from [X394](../X394/plan.md) on 2026-12-30 by its [independent plan review](../X394/independent-plan-review.md),
major 3. The plan is X394's: rule 2 (points 3 to 5), section 3 without its longitudinal grid part, and
test T3. It needs X394's shared duplicate check, and nothing else from it. No study moves.

**Silent, so first.** One stored number replaces another with no message:

- incremental mediation, with an intervention named `natural`, or both `L` and `L|natural mediator`
- structural and projection blips, with a treatment `A` at level `b:c` beside `A:b` at level `c`
- `AdaptiveIPTW` with strata, regimens `a` and `a][S=1`: 0.4153 is replaced by 0.7779
  ([script](../X394/review-probes/strata.py))

**Loud but late.** The fit ends in an error after the learners have run; refuse in the preview and before
fitting: exact-time arms and causes that hold `, `, tuned and fold-average policy names, TMLE strata.

**Reads.** Arm codes and kinds of point contrasts whose labels hold ` vs `. No interval moved in 18 clustered
contrasts, so the test asserts the codes.

**Done when** each witness of X394's probes is refused before any learner, its clean rename gives the same numbers as today,
and no fit with distinct names is refused.
