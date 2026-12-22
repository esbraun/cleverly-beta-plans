# X313 Soften the df hold at the arm count floor

Follow-up to X151-F18 · S3 · owns the exception Eric accepted for 0.2.12 (2026-12-22) · method and study

## Evidence

`f18-result.md` and `f18-result-review.md` (X151-F18 step 7), at cleverly-tmle `0d99f070`. X151 is
closed; `python tools/tracker.py --closed` names the plans commit that holds its other files.

- Where one row or cluster holds more than half of an arm's variance share (`1 - 2A + B < 1/2`), the
  library labels the estimate, holds that arm's factor at 3 and holds the degrees of freedom at 1.
- The factor is continuous at that point and the degrees of freedom are not: on an unweighted
  clustered fit they fall from about 38 to 1. In `ct_equal100` the median EY1 width over the
  uncorrected one goes from 1.76 to 11.23.
- 488 fits with enough rows are labelled there. Their uncorrected intervals cover 0.80 to 0.93, so
  the label is warranted. The shipped intervals cover all 488 and say little.
- Read on the label, the control share of rule 3′ (a) is 0.983 on the ATE and 0.965 on the ATT,
  against a bar of 0.99.
- The review's approximation, a factor of 3 with 31 degrees of freedom, covers 0.975 to 0.986 on
  these fits. The draws suggested it, so they cannot support it.

## Readings inherited from X151

X151 closes with these seen and not fixed. Read them on this row's fresh draws; none gates it.

- `W_heavy_cl` (few clusters, heavy known weights) stays wide: ATE coverage 0.980. The few-cluster
  reference (median df 10.7) gives the width, not the leverage factor
  (X151, `fixes/F5/v0212/diagnosis-5c.md`). Library roadmap F28 is the limit.
- ATT intervals of the `SATT` cells run 6% to 10% wide, and `ATT30_0.6_noid` reads SE/SD 0.927 on EY0.
- X151-F15, F16 and F17 (ATT just above the floor on mixture laws, steep tails, cells at the floor)
  were accepted by Eric as limits. Library roadmap F44 states them.

- The rerun of `few_cluster_point_estimands` waits for a fix that narrows clustered intervals at 9 to
  20 clusters. Check whether this row's rule does, with the projection in
  `../X151/fixes/regen/screen/plan.md`, section 0.

## First step

Derive a degrees-of-freedom rule that is continuous across the floor for clustered fits, and plan its
study. Read F5's rejection of a cluster-count df (X151, `fixes/F5/plan.md`, "ct still rules out
vs_cl").

## Acceptance criteria

- Width does not jump at the floor, and coverage holds on fresh draws of laws with treatment assigned
  by cluster, on both sides of it.
- The study's label-share control reads the shipped label, and the plan says what share is
  acceptable on such laws, declared before the run.
- The study's mutations include one that drops the count-floor label.
- The exception in `sparse-arm-support` closes, or its replacement is put to Eric.
