# X238 progress

## Current state

- **State:** implementation. The library change, its tests, the study (declared, not run) and the docs
  are pushed. [Implementation review 1](impl-review.md) and [design review 1](design-review.md) are
  remediated, and so are [round 2](impl-review-2.md) and [design round 2](design-review-2.md).
- **Branches:** cleverly-tmle `claude/project-thread-kjbr9u`, from main 4940e26b.
- **Open PRs:** none in cleverly-tmle. None may open until the coordinator says the 0.2.12 release PR
  is in.
- **Running jobs:** the declared study run, from [the runner brief](runner-brief.md), once its thread starts.
- **Open decisions:** none. Eric decided the label question on 2026-12-22: "Keep supported, state the
  limit". The size gate of plan section 3, "Switching the label rule", is not built.
- **Next step:** merge library PR 1269 once every CI job on its head is green, then delete the
  runner's branch `claude/project-thread-w819mt-ckpt`.

## Post-run

- Review 1 (opus, fresh): the 52-cluster unequal cells were quoted on `T12`, but every draw reads
  `T11.in_sample` (34 effective clusters). Fixed, and the design test now reads each cell's row from the
  parquet. Copied margin notes, "below the floor" for a lower end, and the rounded 88% are fixed.
- Review 2: three wrong sentences and minors, fixed. A swap of two pairs inside one limit is not tested.
- The clause search was stopped at 177 of 913 kinds, when all six clauses had a witness. The PR's
  differential job judges every kind.

## Remediation of the first reviews

- Implementation review: both majors, minors 3 and 4 and the nit are fixed. Minor 5 (structural, blip
  and effect-curve notes print no number) stays, as the plan allows it.
- Design review: S1 to S3 and N2 to N5 are fixed. N1 stays: two cells declared "red" may be "not
  predictable" on pooled draws, and both labels take the same reading.

## Choices made while implementing

- `sampled_clusters` is a small record, the count with the group it counts, because the note words
  the group. A derived estimate has no count when any input's count is unknown.
- Stochastic and policy regimens on categorical nodes print the condition without a number.
- The score assessment adds the condition after its reference is restamped, and only where an interval
  is shown. The plan had an argument of `_score_support`.
- Summaries of numbered rows print the note in place of the condition text.
- The condition also joins exposure-ranking p-value claims, targeting curves and curve plots.
- `RARE_CLUSTER_READING` in `_summary/vocabulary.py` quotes 87.6%, the lowest coverage over `ate` and
  `ey1` in the rare cells, and a test reads it from the artifact.

## Remediation of the second reviews

- Implementation: all 5 majors and 6 minors fixed. An outcome condition stays in the experimental
  reason (`stated_support`), because it can be the only one. Only the cluster condition is stated apart.
- The continuous-policy path has no mutation that changes the count: `followed_through` is true for every
  row of such a plan. Its test fixes the count under censoring.
- Design: S1 fixed. A row stops the run unless its interval is the SE times the t quantile at the
  rule's degrees and the leverage cap, and the design test holds the rule to a hand Kish and
  Bell-McCaffrey count on all 24 designs. N1 to N4 fixed.

## Notes for the implementer

- Do not run a plain `git fetch origin` in a cloud clone: it stalls on every branch. Use
  `git fetch --no-tags origin main`.
- The site pilots run at 65 to 90 fits a second on 4 cores with one thread per process.
