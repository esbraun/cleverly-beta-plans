Merge after fixes. The plotting fixture fix is complete, subject to green CI.

Blockers 0 · Majors 0 · Minors 0 · Nits 0

## Verified, no finding

Repeat review of 2709488f488..aa7636196f9, limited to the shared plotting fixture and its consumers.

- Shard 6 failed the distinct-weight witness at tests/unit/test_plotting_x100.py:838 before drawing. A fixed data seed alone leaves the inner splits variable. The only edit fixes the ensemble seed at 0 and explains why.
- Traced the 600-row fixture locally on Python 3.13. The longitudinal hazard block passes the outcome learner to fit_hazards (estimator.py:9972–9975). Through cross_fit_predictions and fit_on_rows, all six SuperLearner.fit calls received 0. The stack still constructs three stratified folds and learns from held-out predictions (learners/super_learner.py:381–402).
- Directly ran both test functions. The logit weights differed by about 0.604, 0.069 and 0.606 across the three nodes, well clear of rounding. Both the default and explicit cause drawings matched their fitted rows. The merged-cause mutation triggered the expected bar-check assertion.
- No fitted weight is prescribed. The original witness, bar counts, tolerances, titles, note and mutation remain intact. No threshold, skip, exemption, production code, study or documentation claim changed. No broad checks rerun.

## Findings

None.
