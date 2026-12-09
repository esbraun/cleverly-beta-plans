# X165-F10 fix plan: a learner-free minority count floor for SNMM blip columns

Rev 1, 2026-12-09. Finding: [X165-F10](../../../../external-review/library-audit-2026-12-06/findings/X165-F10.md).
Builds on [the F1 plan](../F1/plan.md) (count rule m = 1, identification ratio warning), which is
cleverly-tmle #1090. Code: `src/cleverly/longitudinal/structural.py` (`_refuse_unsupported_levels`,
`_check_positivity`). Severity is on a card to Eric (recommended: major, fix after the audit phase).

## Evidence (probe q01, this folder)

[q01_count_vs_coverage.py](q01_count_vs_coverage.py) runs the r04 law (n = 2,000, five folds, `GLM`
nuisances, `blip_features={2: ["A1"]}`) at three positivity levels, 300 reps each, on #1090
(4a095621). Here k is the learner-free count of the feature's rows (A1 = 1) at the minority level of A2.
The raw CSVs are next to the script.

| k | c = 4.0 fit / cover | c = 5.0 | c = 6.4 |
| --- | --- | --- | --- |
| 0 | - | 0 / refused (F1) | 0 / refused (F1) |
| 1-2 | - | 30 of 58 fit / 0.57 | 46 of 167 fit / 0.70 |
| 3-5 | 9 / 1.00 | 163 / 0.91 | 23 / 0.78 |
| 6-10 | 126 / 0.95 | 71 / 0.96 | - |
| 11-20 | 164 / 0.95 | - | - |

Coverage is a function of k, not of c or the propensity learner. SE/SD tracks it: 0.45/0.65 at
k ≤ 2, 0.33/0.33 at 6-10. The fits with k ≥ 1 that fail are `GLM` separation crashes
(`DataError`: "information matrix is singular") in a training fold that holds none of the k rows.
That is a second defect: the F1 count rule (m = 1) admits samples that cross-fitting cannot use.

## Problem

The g-estimating equation's information for the column (feature f, level l) at node t is carried
by the feature's rows with A_t at the minority level. With k such rows, the coefficient is a
k-observation contrast. Then the sandwich (HC0-type) variance is biased low: those rows have
leverage near 1/k, and the out-of-fold propensity puts their residual near ±1. The normal reference
fails as well. The identification ratio (F1) only partly sees this, because a shrinking learner
can keep the ratio above 0.01 at k = 2.

## Change

1. **Minority count floor (refusal).** Before any learner, for each categorical or binary node t,
   each feature f of t (the intercept included) and each level l of A_t, count the rows with
   `phi_f != 0`, `w > 0` and `A_t = l`. If any count is below `K` (the study fixes it; the candidate
   is 10, the smallest round floor above the band where q01 covers), raise the existing
   invalid-declaration refusal, as a `DataError` since it is a data condition. The refusal names
   the node, the feature, the level and the count, for example "node 2 (A2): only 2 rows with
   A1 != 0 take level 0, and a blip coefficient needs at least 10, so the blip of A1 at node 2 is
   too weakly identified for its interval". This generalizes F1's m = 1 to m = K: one rule, one
   message shape. The alternative stays ("Drop the feature, merge treatment levels, or collect
   more data"). No fold-count advice (X165-F9). K is a module constant read by the docs, not a
   keyword: a user-tunable floor would let a fit buy `supported` by lowering it.
2. **Fold check (refusal, cross-fitting only).** With `n_folds > 1`, every (node, feature, level)
   cell above must keep at least one row in every training fold, using the realized split. That
   replaces the separation crash with the same refusal family ("...all k rows fall in fold j, so its
   training fold has none"). Once K ≥ 10 this almost never fires. It is kept because the
   split is data-dependent and the crash message is wrong.
3. **Ratio warning.** Unchanged (F1). It stays the only check for dose nodes and continuous
   features, where a count is undefined. The docs say that coverage under weak positivity for a
   continuous feature is unverified, and the warning says so too.
4. **Variance.** No small-sample correction. q01 shows HC0 at nominal from k ≥ 6. A leverage
   correction would change every registered SE, and it would not fix the k ≤ 2 normal-reference
   failure. The study keeps one HC3-type arm as a diagnostic only, so the reviewer can see the
   alternative.
5. **Docs.** TR-S refusals row (the floor, its value, the fold check) and Status/positivity
   paragraph; the `positivity_margin` docstring points at the floor; UG-E sentence.

## Witnesses and tests (targeted)

- Refusal at k = K - 1 and none at k = K, on a constructed binary law and on a three-level law where
  the missing mass is the reference level. Also covered: a product feature (count on the rows where
  every factor is nonzero), and a zero-weight row that must not count. The fits use `GLM`,
  `LogisticRegression` and `HistGradientBoosting` nuisances, cross-fitted and in sample.
- Fold check: a k = K law whose minority rows are forced into one fold by a supplied split refuses
  naming the fold, and the crash path is gone (mutation: drop the check and the `GLM` separation
  `DataError` returns).
- No over-refusal: the registered `structural-nested-mean` laws at their declared n (F1 review: the
  minimum count is 37, on SP at n = 500), and the doc example bit for bit.

## Study (declaration after plan review; Opus design review before any run)

The purpose is to fix K and to show that coverage holds at nominal above it. The cells are four laws:
- the r04 binary law;
- a three-level node law;
- a product-feature law;
- a law where the weak cell is the reference level.

Each law runs at n ∈ {500, 2000}, with c tuned so that k spans 3-40. Nuisances are `GLM` and one
flexible learner. The statistic is coverage of each blip coefficient by k band ([K, 2K), [2K, 4K)).
The pass rule is the guide's family-wise rule with its pass probability. A control fixes K = 1 and
must show the under-coverage at k ≤ 2. The registered `structural-nested-mean` cells are not
rerun: no law comes near K (study moved: none for them).

## Open questions for the plan review

1. Is refusal right above k ≥ 1, or should 1 ≤ k < K fit with a learner-free warning and an
   `experimental` row instead? Labels are key-level evidence today (F1 rev 2, item 3).
2. Is K a single constant, or should it scale with the number of blip columns at the node?
3. For continuous features, does a learner-free analogue of k exist (for example a Kish effective
   count of the weighted feature mass at the minority level)?
