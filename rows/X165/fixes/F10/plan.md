# X165-F10 fix plan: a learner-free effective-count floor on the SNMM's identifying cells

Rev 2, 2026-12-09, after [plan review 1](plan-review-1.md) (verdict: revise). Finding:
[X165-F10](../../../../external-review/library-audit-2026-12-06/findings/X165-F10.md). Builds on
[the F1 plan](../F1/plan.md) rev 3, which is cleverly-tmle #1090: the per-feature level count, the
cell rule (`_refuse_unidentified_cells`, joint across levels) and the identification-ratio warning.
Code: `src/cleverly/longitudinal/structural.py`. Severity is on a card to Eric (recommended: major,
fix after the audit phase).

## What changed from rev 1

| review item | rev 2 |
| --- | --- |
| 1 (blocking) count on `phi_f != 0` | count on the identifying cells, one form: `k_eff` from the cell information matrix. The empty-complement case went to F1 and is refused there (#1090) |
| 2 K = 10 | candidates {5, 6, 8, 10}; the study fixes the smallest that passes |
| 3 open questions | refuse; no scaling with n or columns; fold count is a study factor; no continuous analogue |
| 4 HC3 arm | diagnostic arm is a t reference with `k_eff - 1` df, read below K; not adopted, reasons below |
| 5 study design | two records (n = 500, n = 2,000); c tuned per band; bands sized on kept fits; SE pilot; in-sample arm; the [K/2, K) band replaces the K = 1 control; complement and additive laws added |
| 6 fold witness | `refit(frozen_folds=...)`; training-fold check uses the same cells; exception types recorded |
| 7 weights | Kish effective counts per cell and level |
| 8, 9, 10 | over-refusal list, split evidence table, message names the cell |

## Evidence (probe q01, this folder)

[q01_count_vs_coverage.py](q01_count_vs_coverage.py) runs the r04 law (n = 2,000, five folds, `GLM`
nuisances, `blip_features={2: ["A1"]}`, 300 reps per c) on 4a095621. There, k is the count of A1 = 1
rows at A2's minority level, which for this design is the identifying cell's count. Fits out of
reps, coverage (MCSE):

| k | c = 5.0 | c = 6.4 | c = 4.0 |
| --- | --- | --- | --- |
| 1 | 0 of 20 | 0 of 113 | - |
| 2 | 30 of 38, 0.57 (0.09) | 46 of 54, 0.70 (0.07) | - |
| 3 | 51 of 54, 0.86 (0.05) | 19 of 19, 0.74 (0.10) | 2 of 2 |
| 4 | 65 of 65, 0.92 (0.03) | 4 of 4 | 1 of 1 |
| 5 | 47 of 47, 0.94 (0.04) | - | 6 of 6 |
| 6-10 | 71 of 71, 0.96 (0.02) | - | 126 of 126, 0.95 (0.02) |
| 11-20 | - | - | 164 of 164, 0.95 (0.02) |

Coverage follows k, not c: it recovers from about 5 or 6. Every failed fit is a `GLM` separation
`DataError` ("information matrix is singular") in a training fold holding none of the k rows; all 133
reps at k = 1 fail, because the one row's fold leaves its training fold empty. The review's
`comp.py` moved the weak cell to A1 = 0 and saw the same failure (k 1-2: coverage 0.75, SE/SD
0.47/0.67) with every per-feature count near 345, which is why the count is now per cell.

## Change

1. **Effective count per identifying cell (refusal).** Before any learner, at each discrete node t,
   reuse the cells of F1's cell rule: one per pattern `phi_c` of the 0/1 blip features, with
   counts `n_{c,l}` of each level l. With `p_c` the cell's level shares over the non-reference levels,
   form the learner-free information `J = sum_c n_c kron(phi_c phi_c', diag(p_c) - p_c p_c')`. This
   is the g-estimation Jacobian when the propensity is saturated in the cells, the oracle the
   learners approach. F1's rule guarantees J has full rank on the discrete block. Define
   `k_eff = 1 / max_{c, l} (phi_c ⊗ e_l)' J^{-1} (phi_c ⊗ e_l)`, the maximum over occurring cells
   and non-reference levels: the number of minority-row equivalents behind the least-informed
   cell contrast. For a binary node in a saturated design, a cell's term is
   `1 / (n_c p_c (1 - p_c))`, so `k_eff` is about the smallest minority count of any cell when the
   cell is lopsided; for an additive design with an empty joint cell it reads the cells that
   identify it through additivity. One form covers both, so there is no saturated special case. If
   `k_eff < K`, refuse with `DataError` (a data condition, as with F1). The message names the cell
   and level that attain the maximum: "node 2 (A2): rows with A1 = 0 carry about 2 rows' worth of
   contrast at level 0, and each blip coefficient needs at least K, so the blip at node 2 is too
   weakly identified for an interval". Alternative: "Drop the feature, merge treatment levels, or
   collect more data". No fold-count advice (X165-F9). K is a module constant the docs read, not a
   keyword: a tunable floor would let a fit buy `supported` by lowering it.
2. **Weights.** `n_{c,l}` is the Kish effective count `(sum w)^2 / sum w^2` over the cell's rows
   at level l with `w > 0`, and `n_c = sum_l n_{c,l}`. With equal weights this is the row count.
   Under strongly unequal known weights a cell of 10 rows carrying one row's mass reads about 1.
3. **Training-fold check (cross-fitting only).** With `n_folds > 1`, apply F1's cell rule to the
   complement of each realized fold, so every training fold can identify the coefficients. The
   refusal replaces the separation crash ("the rows that identify ... all fall in fold j, so its
   training fold cannot fit"). At k_eff ≥ K it almost never fires; it stays because the split is
   data-dependent and the crash message is wrong. The learner's own inner CV (`learner_folds`) can
   still separate; that is the learner's concern and the plan does not claim otherwise.
4. **Ratio warning.** Unchanged (F1). It remains the only check for dose nodes and continuous
   features. Review 1 tried `1 / max leverage` on the doc example: it reads 9 to 22 and would
   refuse a registered, covering fit, so there is no learner-free analogue. The docs say coverage
   under weak positivity for a continuous feature is unverified.
5. **Variance.** Unchanged. The diagnostic arm (study) is a t reference with `k_eff - 1` df on the
   same SE, read on the [K/2, K) band. It is not adopted even if it covers there: no theory
   supports a t reference for cross-fitted g-estimation with estimated nuisances, it would move
   registered SEs or intervals, and a t reference drops the simultaneous bands
   (`has_t_reference`). A comparator would not replace that theory.
6. **Docs.** TR-S refusals row (the floor, K, the training-fold check, the weights rule) and the
   Status/positivity paragraph; the `positivity_margin` docstring points at the floor; one UG-E
   sentence.

Expected refusal rates from q01's k (n = 2,000; k approximates `k_eff` for this design):

| K | c = 4.0 (k mostly 6-20) | c = 5.0 (k mostly 2-6) | c = 6.4 (k mostly 1-3) |
| --- | --- | --- | --- |
| 5 | 1% | 61% | 100% |
| 6 | 3% | 76% | 100% |
| 8 | 14% | 95% | 100% |
| 10 | 34% | 99% | 100% |

The c = 4.0 column is the cost of a large K on a moderately weak law that covers at 0.95. The study
states the realized rates at the chosen K.

## Witnesses and tests (targeted)

- Refusal at `k_eff` just below K and none just above, on: the binary law (weak cell at A1 = 1),
  the complement law (weak cell at A1 = 0, both `GLM` and `LogisticRegression`), a three-level law
  whose thin level is the reference, a product feature, and the additive law with an empty joint
  cell whose other cells are thick (must not refuse). Learners that raise if touched show the floor
  runs first, with `n_folds` 1 and 5.
- Weights: the same rows with one cell's weights made unequal refuse; equal weights do not.
- Training-fold check: `refit(frozen_folds=...)` with the identifying rows forced into one fold
  refuses naming the fold; a deliberate mutation that drops the check brings back the `GLM`
  separation `DataError`. The check runs on the refit path.
- `k_eff` matches the minimum cell minority count within 10% on a lopsided saturated design, and
  reads the additive cells on the additive law (exact-value unit tests of the helper).
- No over-refusal: the doc example (`make_longitudinal(n=300)`, two folds; A1 × A2 cells hold 40 or
  more rows on seeds 0-4), the model-based-over-time tutorial bit for bit, and every registered
  `structural-nested-mean` law at its declared n with `k_eff` recomputed. If any falls within 2K
  of the largest candidate, stop and return to review.

## Study (declaration after plan review 2; Opus design review before any run)

Purpose: fix K as the smallest candidate in {5, 6, 8, 10} above which coverage holds on every law,
and show the boundary sits there.

- **Laws:** r04 binary; complement cell (weak cell at A1 = 0); three-level node with a thin
  reference; product feature; additive design with an empty joint cell (identified through
  additivity, weak elsewhere).
- **Records:** n = 500 and n = 2,000 are two records.
- **Arms:** `GLM` and one flexible learner, cross-fitted at `n_folds` ∈ {2, 10} (10 is the
  default); plus an in-sample (`n_folds=1`) `GLM` arm.
- **Bands:** for each candidate K, [K/2, K) and [K, 2K) in `k_eff`. c is tuned per (law, n, band)
  so k concentrates in the target band. Each band is sized on kept fits (refused and crashed reps
  do not count) to the guide's calibration rule, about 2,400 kept fits for 0.95 pass probability
  with the SE-ratio 99% interval inside [0.93, 1.07]. Pilot the SE-ratio interval first, because SE
  is heavy-tailed at small k (k = 2: mean SE 0.39, median 0.22).
- **Readings:** coverage and SE/SD per (law, n, arm, band); the t-reference arm on [K/2, K);
  refusal and crash counts with exception types.
- **Rule:** K is the smallest candidate whose [K, 2K) bands all pass the guide's family-wise rule.
  The [K/2, K) band must fall below the coverage floor for that K or the next smaller candidate on
  at least one law, or K is not where the boundary lies and the plan returns to review.
- The registered `structural-nested-mean` cells are not rerun if no law comes within 2K (study
  moved: none for them).
