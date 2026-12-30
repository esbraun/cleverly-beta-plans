# Repeat independent review of X310, finished change

Review commit `962e6322` of cleverly-tmle, branch `claude/x310-two-fold`, against main `fcae02df`. The first review read `4860e529` ([report](independent-review.md), [answers](independent-review-check.md)).
Read only what changed since, in this order.

1. **When a refit is refused** (commit `bad89151`). A refit that reuses the splits of a fit now passes them as `_FitSplits`, which skips the refusal of one split of 2 to 4 folds. New callers:
   `validation/_learner_assessment.py` (`_frozen_options`), `validation/_level_placebo.py`, `sensitivity/omitted_variable.py` and `sensitivity/simulated_confounding.py`.
   Question: can a user obtain, through one of them, an interval of a refused fit that no study measured? Is there a further refit of the fit's own splits that is still refused?
2. **The merge** (`27b932d8`, and `git diff origin/main HEAD -- src`). Labels: `_support_folds.py` lost the learned-rule rows that main withdrew, and `T49.known` stays at 10 folds
   although its thin cells ran five. Question: does any row claim fewer folds or splits than its study fitted?
3. **What the page says** of the two-fold study with round 2 of `TMLE` and the final reading of `BlipProjection` (`docs/technical-reference/cv-tmle.md`, "One split of two folds"), against
   `tests/canonical/two_fold/round-*/reading.json` and [round 1](readings/round-1.md). The refusal itself, its four estimators and support above the measured count are settled by Eric.

Known and accepted: `SurvivalCTMLE` and `SurvivalDRTMLE` still run at 2 to 4 folds and read `experimental`; X380 (closed, cleverly-tmle #1371) will change some standard errors of `BlipProjection` later.
The twins tutorial is still being re-run, so its outputs change after this commit; nothing else will.

Report to `rows/X310/independent-review-2.md`, with a short seeded script for each blocker or major.
