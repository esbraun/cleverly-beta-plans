# X346 Make a result own its data and its learners

Opened on 2026-12-25 from the independent review of [X328](evidence/x328-independent-review-check.md), finding 2. Triaged on 2026-12-25: real, and the data frame has the same defect. [plan.md](plan.md), section 1, has the full list.

## Finding

`result.estimator` is the caller's own object. A learner changed after the fit changes what the result says of the fit, although no prediction moved.
X328 stores the count of columns when the fit completes. These readers still use the live learner:

- whether an in-sample learner is adaptive. An in-sample forest becomes licensed after the learner is replaced, with no change of the fit;
- the learner names in a `FitConfiguration`;
- every refit through the result, such as a refutation. After a change of the learner a refit gave .1685 where the fit gave .1661.

The probe is [probe_other_readers.py](evidence/probe_other_readers.py).

## What to settle

1. Whether the result should hold copies of its learners, which would settle all three, or record each reading at the fit. A copy also changes what a
   refit does for a user who changes the learner on purpose.
2. The same question for the longitudinal and the survival results. Not probed.
