# X424: reading of the study

2027-01-02. Run on Google from 4a5594c1, results in cleverly-tmle under `tests/canonical/x424/`. I recomputed every count from the rows.

**All eight checks pass.** Five laws as shipped cover 3,807, 3,944, 3,987, 3,879 and 3,822 of 4,000 (the line is 3,724). The three controls fall below it: 3,690, 2,581 and 3,485.

What the overall counts hide:

- **No responder in the small group, 5 folds:** 1,333 of 1,480 covered (.901). The move is a bound, and the sampling noise comes on top. In sample 1,335 of 1,436. Open as [X433](../X433/scope.md).
- **One success and one failure in the small group:** 1 of 20 and 0 of 9. The rule widens nothing there. The docs say so (`policy-ratio-interval.md`).

The review of the finished change is in [independent-review.md](independent-review.md).
