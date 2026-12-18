# X141 part 3 plan: blip projection and SNMM memory

Rev 1, 2026-12-18. Code cited at cleverly-tmle main `aafe5f1d`. Scope: `../scope.md` chokepoint
3 (the blip projection's stacked design) and `../audit-evidence-X165.md` (SNMM and
`BlipProjection` run no memory guard). X165-F11 (history-design copies) was fixed by X137
(#1140) and is not in scope. Eric 2026-12-17: exact speedups only, and the docs state what
remains. A comparison plan under
`external-review/scaling-assessment-2026-11-14/review-procedure.md`.

## 1. The problem, measured

R0 on main `f1be1d38` (X145 harness, `rows/X165/probes/x165_routes.py`, 100,000 x 100,
longitudinal family without censoring, L0 learners, 4 cores; tables in `evidence/`):

| route | wall | peak | peak above data, in designs | fits |
| --- | --- | --- | --- | --- |
| `BlipProjection` | 96 s | 1.73 GB | 2.80 | 450 |
| `StructuralNestedMean` | 69 s | 1.15 GB | 0.91 | 200 |

Both are within the audit's R0 lines now. Two gaps remain:

- **No guard.** Neither estimator takes `max_memory_bytes` or predicts its peak before its
  learners (`blip.py:1021` `fit`, `structural.py:1552` `fit`). At 300k x 100 X165 saw
  `BlipProjection` pass 9.6 GB before X137's fix, stopped by the harness, not the library. A
  user at 1M rows learns of a shortfall from the kernel.
- **The stacked design** (`_prefix.py:622`). With censoring, each earlier node `s` of node `t`'s
  pre-node stage solves one logistic fluctuation over the `w` non-constant components of
  `F = (w phi gamma_t, vech(w phi phi'))`, `q_t = k + k(k+1)/2` for `k` features. The design is
  `np.kron(I_w, 1_n)`: `8 n w^2` bytes, and `solve_fluctuation` holds several copies of it
  (`fit_submodel.observed[mask]`, `x * variance[:, None]` per Newton iteration). At `k = 8`
  (`w` up to 44) and 1M rows one copy is 15.5 GB. Only `w` columns of each row are needed: the
  design is block-diagonal with one indicator block per component.

## 2. Theory of the stacked fluctuation

Rows `(j, i)` of the stack carry component `j` of row `i`; the design row is `e_j`. So `x @ eps`
is `eps[j]`, `x' v` is the per-component sum of `v`, and the Hessian `x' diag(v) x` is diagonal
with the per-component sums of `v` (its off-diagonal products are exact zeros). The joint
Newton of `_newton_logistic` (`iterative.py:1426`) therefore needs no design: the same gradient,
Hessian, `_solve_step`, the joint backtracking line search on the summed quasi-likelihood, the
joint `tol` tests and `solve_fluctuation`'s outer loop (relative score over all components,
`score_scale`, `max_iter`, the failure classification) can run on `O(n w)` stacked vectors and
an index of the component of each stacked row. Separate per-component solves would not do: the
line search and the stopping rules are joint, so iteration counts and the reported failure can
differ.

Exactness: the stacked solver computes the same quantities with different summation order
(per-component sums by `np.add.reduceat` over the contiguous blocks, in place of BLAS `x' v` over
the stack). Values agree to rounding; iteration counts, convergence flags and failure labels
match except on a near tie, which C1 records. The diagonal Hessian solve gives `g_j / h_jj`;
`_solve_step`'s `np.linalg.solve` on a diagonal matrix returns the same quotient.

## 3. Code

- **Stacked fluctuation** (`fluctuation/_stacked.py`, new; joins `tests/docs_map.py`): a solver
  for a block-indicator design that mirrors `solve_fluctuation`'s default route
  (`kind="logistic"`, `stopping="relative"`, `iterate="last"`, no carry, no bound, no
  `target_weights`), returning a `Fluctuation` with the same fields (`epsilon`, targeted fit,
  iterations, trace, converged, failure, the warning). `target_prefix` calls it in place of the
  kron design; nothing else changes. Any other route keeps `solve_fluctuation`.
- **Guards.** `BlipProjection` and `StructuralNestedMean` gain `max_memory_bytes: int | None`
  (the LTMLE keyword's meaning: `None` reads the memory available), checked by
  `check_max_memory_bytes`, and a preflight before any learner that refuses with
  `LongitudinalMemoryError` when the predicted peak exceeds the budget. The prediction is a new
  family of the X106 J2d guard (`longitudinal/_memory_guard.py`): `c0 + 8 n sum_k c_k x_k` over
  counts the estimator knows before its learners (rows `n`, nodes, folds, the widest history
  design, features `k`, components `q_t`, regimen prefixes, `n_jobs`), with constants fitted by
  the J2d generator (`tests/diagnostics/x106_j2d_memory/generate.py`) on a declared grid and
  pinned by the guard tests, `MARGIN` and the upper `FACTOR` as for the other families, and the
  in-range predicate (`FITTED`, `EXTENSIONS`) that tells a user when a fit is outside the
  calibration. `planned_fits` reports the same figure.
- **Docs**: `docs/technical-reference/longitudinal-tmle.md` ("Memory") gains the two families,
  their counts, ranges and evidence; `run-time-and-memory.md` and `settings.md` list the keyword
  for both estimators and the measured times (section 6); the release notes.

## 4. Tests

- Stacked solver against `solve_fluctuation` on the kron design, at small `n`, on fixtures that
  make every branch fire: weights not uniform, rows not observed, a component constant (dropped),
  an outcome at 0 or 1, a step that backtracks, a fit that stops by `max_iter` (the failure label
  and warning), and a near-separable component. Equal iterations, flags, labels and trace length;
  `epsilon`, the targeted values and the trace within a stated rounding bound.
- Mutations, each with a fixture where it changes the answer: separate per-component line
  searches; a per-component stopping rule; the Hessian's diagonal from another component; a
  dropped weight; the observed mask ignored.
- Memory witness: the stacked solver's traced peak grows with `w` linearly (`O(n w)`), the kron
  path's quadratically, on one fixture under the per-test limit.
- Guards: refuse before any learner above the prediction, admit below, the refusal names
  `max_memory_bytes=`; `planned_fits` agrees; the generator reproduces the pinned constants; the
  constants' fit error is within `MARGIN` and the prediction within `FACTOR` of every calibration
  cell.

## 5. C1: equivalence

`BlipProjection` with censoring on its canonical studies (the blip study rows that run the
pre-node stage; the C1 design review names them), at one pin, with a hook that runs the kron
path beside the stacked one on every node and compares iterations, flags, labels exactly and
`epsilon`, targeted values, estimates, standard errors and intervals under a calibrated rule (4
times the larger of the kron path's gap against itself on permuted stack order and `1e-12`
relative), as part 2's C1. The guard is a refusal before computation and moves no result.

## 6. C2: measurements

Paired baseline (main) and candidate, one thread, `VmHWM`:

| cell | bar |
| --- | --- |
| `BlipProjection` with censoring, `k` = 4, 8 features, `n` = 30,000 and 100,000 | median time ratio at most 1.0; peak above data at most main's minus `(c - 1) 8 n w^2` for the copies removed |
| the same at 1,000,000 rows, `k` = 8 | completes once within the guard's prediction (main: predicted out of memory) |
| SNMM and `BlipProjection` R0 (100,000 x 100) | unchanged time and peak (guard only) |

Guard calibration grid (step 2): `n` 2,000 to 100,000, nodes 2 and 3, history widths 10 to 100,
`k` 2 to 8, folds 2 and 5, `n_jobs` 1 and 2, with and without censoring; the J2d records format.

## 7. Order

1. Plan review (Opus medium).
2. Stacked solver and its tests; guard calibration runs and the generator; the two guards.
3. Docs; implementation reviews; C2; C1 design review, brief and runs; PR.

Rollback: revert the PR. No study artifact changes unless C1 shows a moved key.
