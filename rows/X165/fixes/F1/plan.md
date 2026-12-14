# X165-F1 fix plan: refuse an SNMM blip column the data cannot identify

Rev 2, 2026-12-09 (plan review 1 in [plan-review-1.md](plan-review-1.md)). Finding: [X165-F1](../../../../external-review/library-audit-2026-12-06/findings/X165-F1.md).
Code: cleverly-tmle `src/cleverly/longitudinal/structural.py` (`_check_positivity`, line 1792;
`_smallest_eigenvalue`, line 984). Branch: cleverly-tmle `claude/project-thread-295nza` (shared with
the F2 fix).

## Problem

Node t's g-estimating equation solves `E_n[w Z̃_tt (Ỹ_t - Σ_j Z̃_tj ψ_j)] = 0` with
`Z̃_tt = (φ_t ⊗ c(A_t)) - E[φ_t ⊗ c(A_t) | H_t]`. Column k = (feature f, coding component l) of that
block is `φ_f (c_l(A_t) - g_l(H_t))` when the feature is determined by H_t (always, by the
grammar). Its population second moment is `E[w φ_f² Var(c_l(A_t) | H_t)]`. When the treatment is
deterministic on the support of φ_f (positivity fails there), this is zero and ψ_{f,l} is not
identified. The shipped check standardizes the block to unit diagonal before its eigenvalue
test, which removes exactly this scale, so the refusal fires only on exact collinearity (a 1x1
block always reads 1).

## Change (rev 2, after plan review 1)

1. **Support count (the refusal).** Before any learner, for each categorical or binary node t and
   each feature f of that node (the intercept included), among the rows with `phi_f != 0` and
   `w > 0`, every level of `A_t`, the reference included, must be observed at least once. Otherwise
   raise the existing `_invalid` refusal (`invalid_declaration`), naming the node, the feature and
   the missing level, e.g. "node 2 (A2): no row with A1 != 0 takes level 0, so the blip of A1 at
   node 2 is not identified". The alternative stays ("Drop a feature, merge treatment levels, or
   check positivity"). A product feature is nonzero where every factor is. The count is exact on
   discrete supports and needs no learner, so a `GLM` fit gets this refusal instead of the
   separation crash, matching `BlipProjection`'s pre-learner support refusal. `m = 1`: a zero
   count is unidentified in the sample whatever the population.

2. **Identification ratio (a warning and a diagnostic).** After the nuisances, for each column k =
   (f, l) of `Z̃_tt`, `r_k = E_n[w Z̃_tt,k²] / (E_n[w phi_f²] · Var_w(c_l(A_t)))`, the squared
   out-of-fold residual over the product of the feature's second moment and the coding's marginal
   variance over all rows of the node (weights as in the fit). Scale free for binary, categorical,
   dose and product features. One `PositivityWarning` per fit names each (node, feature, level)
   with `r_k < positivity_margin` (0.01 at the default): weak identification, the interval may
   under-cover. r is never a refusal: its size depends on how a learner shrinks rare events (plan
   review 1, M2). For a dose node or where the feature is continuous, the count rule says nothing
   beyond nonzero variance, and r is the only check (doc note).

3. **Label.** Unchanged under the warning: the label states registered evidence for the key, and
   the warning states a data condition of this fit, as the extreme-weight warnings of the other
   estimators do. The warning text says the interval may under-cover.

4. **Keep** the standardized eigenvalue test for collinearity. Record `r` per node in
   `StructuralDiagnostics.identification_ratio`; its summary prints the smallest per node.

5. **Docs.** TR-S refusals row (count rule) and Status/positivity (the warning), the
   `positivity_margin` and `min_eigenvalue` docstrings, UG-E one sentence. Check every doc page or
   tutorial output that prints `structural_diagnostics`.

## Witnesses and tests (targeted, rev 2)

- Refusal before learners: binary p03d law; three-level with A2 = 2 when A1 = 1; three-level with
  A2 in {1, 2} when A1 = 1 (reference missing, M3); each with `LogisticRegression`,
  `HistGradientBoosting` and `GLM` nuisances, cross-fitted and in sample. Mutation controls: on the
  first law the old standardized eigenvalue exceeds 0.9, and the rev 1 support-restricted
  denominator is infinite.
- No over-refusal and no warning: laws S2, S3, H, K, C, SP of the registered study at n = 2,000
  with cross-fitted `GLM` (min r 0.56); the doc example bit for bit.
- Warning: the 0.999 weak law with `LogisticRegression` warns (19 of 20 draws below 0.01 in the
  review); a zero-weight row on the support does not count.
- Existing: `tests/unit/test_structural_nested_mean.py`, `test_structural_support.py`.

## Study impact

No registered law comes near either floor (plan review 1: min r 0.56, min count 37 on SP at
n = 500). `study moved: none`; if implementation shows otherwise, stop and return to review.

## Resolved question (rev 1)

Is `positivity_margin²` the right refusal floor, given the estimated propensities carry their own
error (an out-of-fold logistic gives about 0.995 where the truth is 1)? Alternatives: a count rule
(both treatment levels observed at least m times among rows with φ_f ≠ 0, per fold), which is
exact on discrete supports but blind to continuous features; or both.

## Rev 3 (2026-12-09): the cell rule, from X165-F10 plan review 1

[F10 plan review 1](../F10/plan-review-1.md), finding 1, showed that the per-feature count misses a
determined complement cell. Take features {1, A1} with A2 fixed on every A1 = 0 row: the intercept
is not identified, yet every per-feature count passes. A `LogisticRegression` fit then returns the
intercept at 4 to 7 (truth 0.5) with no warning, and reads `supported`.

**Change.** Add `_refuse_unidentified_cells` after the per-feature count, still before any learner:
1. The features whose factors are all 0/1 (levels and indicators, the intercept included) form
   cells, one per row pattern.
2. For each level l of the node, compute `M_l = Σ_c φ_c φ_cᵀ n_{c,l}(n_c − n_{c,l})/n_c`.
3. Refuse when `rank(M_l) < rank(Σ_c n_c φ_c φ_cᵀ)`, naming the cells where the level is all or none.

Two scope rules:
- An additive design with one determined joint cell still fits.
- A feature with a continuous factor joins no cell: the ratio warning covers it.

Collinear features are left to the eigenvalue check.

**Witnesses.** The complement law is refused under `GLM` and `LogisticRegression`. The additive law
with a determined (1, 1) cell fits. As a mutation control, without the rule the complement law fits.
The registered `structural-nested-mean` laws at n = 500 (100 draws each, all 14 setups) never refuse.
