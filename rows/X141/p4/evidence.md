# X141 part 4: X159-F5, projection TMLE basis copies (2026-12-18)

Code: cleverly-tmle branch `claude/x141-p4` (from main `f1be1d38`). Machine: 4-core cloud
container, 15 GB. Probe: point design, binary outcome, logistic nuisances, `ConditionalContrast`
with `interactions(Additive(Linear(m) for m in modifiers), order=2)`, `n_jobs=1`.

## Where the copies were (memray high-water mark, n = 30,000, p = 40, 30 modifiers, 466 terms; one basis 112 MB)

Before (main): peak 1.48 GB, about 11.5 basis copies at the high-water mark:

| holder | copies |
| --- | --- |
| constant-cell pattern scan: `np.unique(signature[rows], axis=0)` (`tmle.py` `_coefficients_on_constant_cells`) | 5 |
| the scan's `contrast.subset(positions)` (`_modifier_cells`) | 1 |
| `msm_submodel` (the `(n, K, p)` covariate and the observed covariate) | 3 |
| the nuisance's evaluated basis | 1 |
| `absolute_score_weights` kept on the fluctuation | 1 |
| influence curves (`effect_modification_coefficients`) | 1 |

The next phases peaked just below: the influence curves (plug-in, contribution, the solver's
copies), the projection's closed form (four weighted copies), `score_scale` (four), and the
observed covariate's einsum temporary.

## The fix (exact up to rounding in the influence curves)

- The pattern scan reads rows through `positions` (no subset copy) a block of 4,096 rows at a
  time, keyed by each row's bytes after `+ 0.0` (so `-0.0` equals `0.0`, as `np.unique`
  compares), and stops at the first pattern past the term count.
- The influence curves are built a block of rows at a time against one LU factorization of the
  Jacobian (LAPACK `getrf`/`getrs`); an exactly singular Jacobian still raises
  `LinAlgError("Singular matrix")`, with no warning first.
- The projection's closed form keeps one weighted copy (Gram, moment, residual), then reuses it
  for the absolute values.
- `score_scale` and `absolute_score_weights` fill their output a block at a time; the observed
  covariate is scaled in place.

Every elementwise value is computed with the same operations in the same order. The blocked LU
solve of the influence curves agrees with `np.linalg.solve` to rounding, not bitwise, on wide
bases: implementation review 1 found 412 of 1,477 numbers different at 20 modifiers (211 terms,
n = 3,000), largest relative difference 9.2e-15; at 11 and 56 terms they were equal. A/B against
main `f1be1d38` on 14 fits (difference and log-ratio scales, missing outcomes, weights,
continuous outcome, strata, DR-TMLE projection, per-arm C-TMLE, cosine basis, cross-fitting,
three sample sizes up to 9,000 with several influence blocks), each with its effect curve where
defined: every number of `to_frame()` and the curve bitwise equal. Rounding-level differences
move no study row: study moved: none.

## After

| cell | before | after | bar |
| --- | --- | --- | --- |
| 30,000 x 40, 30 modifiers (memray peak) | 1.48 GB | 0.96 GB (about 6 copies) | |
| 100,000 x 100, 30 modifiers, fit and report (max RSS) | 4.47 GB (X159, R0) | 2.76 GB | under 3 GB |
| 50,000 x 100, 70 modifiers, fit (max RSS) | not run | 6.59 GB (6.4 copies of 0.99 GB) | |
| 100,000 x 100, 70 modifiers, fit (max RSS) | killed past 14 GB (X159) | 12.5 GB (6.3 copies of 1.99 GB) | under 8 copies |

The remaining six copies at the peak: the submodel's covariate at both arms and its observed
covariate (3), the evaluated basis (1), the kept score weights (1), the influence curves (1).
Each is held by design (the fluctuation updates both arms; the result keeps the score weights
and the curves).

## Not in this part

- The point-treatment memory check counts no projection basis, so a 70-modifier fit at R0 is
  admitted on a machine that cannot hold its 12.5 GB. A basis term (about `8 n p (K + 4)` bytes
  with `K` arms) goes with the guard-coverage work of part 3 (X165's missing blip guard).
- The report stage at 100k x 100 with 30 modifiers took about 250 s here (curve, band and
  heterogeneity test); time is not part of X159-F5's bar.

## Reviews

- Implementation review 1 (`impl-review-1.md`): 0 blockers, 1 major (the bitwise claim for the
  influence curves, corrected above), 2 minors (singular-Jacobian warning; scan tests that cross
  the block boundary), nits. The minors and three nits are fixed on the code branch; the
  DR-TMLE corrections across blocks are covered by an existing test (review 2 checked it with a
  mutant).
- Implementation review 2 (`impl-review-2.md`): 0 blockers, 0 majors, 0 minors, 3 nits (this
  heading; the first commit message's "bitwise"; process-wide warning state, fixed by calling
  `getrf`/`getrs` directly).
