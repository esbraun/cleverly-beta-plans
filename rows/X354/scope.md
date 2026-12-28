# X354 Merge the approved G14 exception on its own

Opened on 2026-12-28 from X316. The owner approved one exception on 2026-12-27
([decision](../X316/g14-decision.md)). The change that carries it is built and
[reviewed](../X316/independent-review.md) without a fault, but its branch also holds 63 earlier commits of X316 that no
session outside that row has reviewed. This row merges the exception alone. X316 keeps its hold and everything else.

## In scope

1. A branch from cleverly-tmle main with exactly what
   [the review lists](../X316/independent-review.md#a-pull-request-with-only-the-g14-change): commit 7a7542d6 with only the `g14_width`
   entry in `tests/tiers.py`; `curve_levels_recount.py` and `curve_levels_replay.py`; and the corrected column count in
   `point_survival_common.py` and the six study modules that call it. The count must ship with the exception, because
   main counts 23 columns where the study's learner fits 31.
2. Minor findings 2 to 4 of the review: the three missing sentences of the approved text with assertions, the witness for
   the other arm's lower bound, and the two pairs of boundary tests.
3. The six pages that `docs_impact` names, updated or waived with a true reason.

## Not in scope

The primary studies of X316, the G51 text, any run, registration or launch, and any other label.

## Done when

- The check of the finished branch has read the two census modules and the column correction, which had only X316's own
  reviews, and has found no blocker. It then clears the hold.
- 1,592 of the 1,600 recorded fits regain their label, and no other label or number moves.
- CI is green and the pull request is merged. X316 then drops the exception from its open work.
