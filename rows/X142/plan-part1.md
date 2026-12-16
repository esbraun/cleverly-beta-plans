# X142 part 1 plan: the density checks' basis and projection (fix-table 9v: X179-F4, X179-F7)

Rev 1, 2026-12-16. Comparison plan under the scaling
[review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md).
Owner: X142 thread. Baseline: cleverly-tmle main `e211f7cd`.

## 1. What is slow and large

Public entry points: `result.diagnostics.learners()` with the `history` check (point and
longitudinal, `checks=` default) and its `plan_only=True` form; the density `coverage` check of a
continuous-treatment fit. Module: `src/cleverly/validation/_density_checks.py`.

- **Basis** (`coverage_basis`, line 246): the `n x c` design, `c = 1 + 4 p_cont + p_bin`, built as
  one list of spline parts and then `np.column_stack`, so the parts and the stacked copy coexist.
- **Projection** (`_orthonormal`, line 230): a thin SVD of the whole `n x c` design (LAPACK copies
  it, returns `u`, and `u[:, keep]` copies again). `history_test` (line 1025) holds `q = u[:, keep]`
  for its redraws; `coverage_test` (line 414) also holds `np.linalg.pinv(design)`, a third
  `c x n` array from a second SVD.
- **Twice per node** (X179-F7): `run_history` (`_learner_families.py:169`) calls
  `_basis_columns` (`_learner_longitudinal.py:917`), which builds the basis and its SVD only to
  read `dim(B)` for the printed estimate; `history_test` then builds both again. `plan_only=True`
  runs that first pass for every node.
- **Estimate** (`redraw_seconds`): covers the redraws only, so the printed "at most" does not bound
  the call.

Measured (X179-F4/F7, `rows/X142/audit-evidence-X179.md`): +1,155 MB above the fit at
100k x 100 (14 copies of X), linear in n; plan_only the same; the LTMLE R0 history call 566 s
against a 133 s fit, two basis-and-SVD passes plus redraws, every node at its full 3,999 redraws.

## 2. The change (analysis-preserving)

One object, `_Projection`, replaces `_orthonormal` and the pinv:

1. **Build the basis in row blocks.** `coverage_basis` keeps its form choice (splines, linear, PCs;
   the spline transformers and PC loadings are fitted on all rows exactly as now) but returns the
   row map and `c` without materialising the design. Blocks of `b = max(4c, 8192)` rows are built
   by the same map (`transform(rows)`), into a preallocated `(b, c)` buffer.
2. **Blocked Householder TSQR.** Each block `B_i = Q_i R_i` (`np.linalg.qr`, reduced). `Q_i` is
   written into a preallocated `(n, c)` array `Q`; the `R_i` are stacked and reduced by one more
   QR, `[R_1; ...; R_k] = Q_2 R`; each block of `Q` is then multiplied by its `c x c` slice of
   `Q_2` in place (one `(b, c)` temporary). `B = Q R` with `Q` orthonormal to working precision.
   A single block (n <= b) is one `np.linalg.qr`.
3. **Rank rule on R.** `R = U_r diag(s) V^T` (SVD of a `c x c` matrix). `keep = s > s.max() *
   max(n, c) * eps`, the current threshold with the same `max(basis.shape)`; the singular values of
   `R` equal those of `B` to rounding.
4. **Uses.** `Q^T E` is formed block by block (`E` the residuals), then `z = U_keep^T (Q^T E)`.
   - history statistic: `sum(z**2) / n` per redraw (unchanged formula: `||u_keep^T e||^2`,
     invariant to the rotation inside the kept subspace, so equal to rounding);
   - coverage global: `fitted = Q (U_keep z)`, block by block;
   - coverage local: `pinv @ below = V_keep diag(1 / s_keep) z`. `np.linalg.pinv` uses the same
     cut (`rcond = max(M, N) * eps` relative to the largest singular value), so this is the same
     operator to rounding. No `c x n` pinv is held.
   `Q` is the only `n x c` array held (`Q_i` blocks are views). `u` from the full SVD, the stacked
   design and the pinv are gone.
5. **One pass per node.** `run_history` takes `c` (columns before the rank rule) from the basis
   map's column count without building the design, and passes it to the estimate; `dim(B)` in
   the plan reading becomes "at most c" (the rank rule can only lower it; the test's own reading
   keeps the kept count). `plan_only=True` builds no basis and no projection. A callable
   `history_basis` is called on one row to read `c`.
6. **The estimate bounds the call.** `redraw_seconds` becomes `history_seconds`: redraws as now
   plus the basis and TSQR, priced at a measured rate the way `redraw_rate()` is (`n c^2` flops for
   the QR, the basis at a per-cell rate from a one-off small timing, cached). The reading says
   "at most N s" for the whole call. The warning fires on the bound for the whole call.

## 3. What stays expensive

The redraws: `n x c x M` per level, `M` up to 3,999 for a family of 10 nodes. At LTMLE R0
(`c` 606 to 771) the redraws alone exceed the time line max(60 s, 0.5 x fit) whenever the
sequential stop does not fire, and a result-preserving change cannot remove them (an analytic null
is ruled out in X179-F7: the registered evidence rests on the Monte Carlo p-value). Part 1 makes
the cost stated before the run and bounded, which meets the audit rule for an expensive default
("a major unless its cost is stated before the run and a cheaper option is named"): the warning
names `checks=` without `'history'` and a callable `history_basis` with fewer columns, as now.
The warning threshold: the whole-call bound above max(60 s, 0.5 x the fit's recorded wall time)
when the result records it, else `REDRAW_WARNING_SECONDS`, so a call over the audit's time line
is announced. (Open question for the review: whether the result records its fit's wall time; if
not, keep 600 s and state the line in the reading.)

## 4. Alternatives considered

- Gram / Cholesky (`B^T B`): squares the condition number; rejected (X179-F4).
- Holding `B` and computing `z = diag(1/s) V^T B^T e`: error grows with `kappa(B)` for kept
  directions near the cut; rejected in favour of an orthonormal `Q`.
- `scipy.linalg.qr` with `overwrite_a`: still needs the whole design; TSQR avoids it.
- float32 storage: changes results; rejected.
No new dependency.

## 5. Fixtures and acceptance

Baseline `e211f7cd` against the candidate, same data, seeds, thread settings (BLAS one thread, 4
cores), dependency versions.

| cell | entry | n | p | measure |
| --- | --- | --- | --- | --- |
| H-S | point binary ATE, logistic nuisances, `learners(checks=("history",))` (`rows/X179/probes/p05_memory.py`) | 10k (control), 100k, 300k | 100 | peak RSS above the fit, wall |
| H-P | same, `plan_only=True` | 100k | 100 | peak, wall |
| H-W | same | 100k | 300 | peak, wall |
| H-L | LTMLE history, harness spec `rows/X179/scale/specs/R0-ltmle-history.json` | 100k | 100 | stage walls, peak |
| C-D | density coverage check, continuous-treatment point fit, `density_bins=17` | 100k | 100 | peak, wall of the check |

Paired runs, three repetitions where the cell is under 2 minutes, one otherwise (memory is
deterministic; walls are reported as medians).

Acceptance, fixed now:

- **Memory (F4):** H-S at 100k x 100 under 8 copies of X above the fit and under 3 GB; ladder
  10k/100k/300k linear with slope at most half the baseline's 11.6 KB/row; H-P under 1 copy.
- **Time (F7):** H-L history stage at most 0.65 x the baseline's 566 s (one basis-and-orthonormal
  pass removed, TSQR cheaper than the SVD); `plan_only` under 5 s at R0; the printed bound at
  least the measured call on every cell, and at most 3x it.
- **Equivalence:** on every cell and on the unit fixtures below, the statistic, `null_mean`,
  p-value, `draws`, `stopped`, `columns` and every coverage local statistic equal the baseline to
  `rtol = 1e-9` (p-values exactly, since they count draws), on the same seed stream.

## 6. Tests

- Equivalence witnesses against a reference copy of the current SVD code (kept in the test):
  random spline, linear and PC bases; a near-collinear basis (two columns differing by 1e-9) where
  the rank rule drops one; an exactly duplicated column; `n <= b` (one block) and `n` a non-multiple
  of `b`; binary and three-level history; coverage global and local.
- A mutation control: dropping the `Q_2` back-multiplication must fail the equivalence test.
- Memory: `tests/memory_budget.py` gate on `history_test` at n = 40,000, p = 50 (peak under 4
  copies of the basis), and `plan_only` builds no basis (spy).
- The printed bound covers a measured call on a small fixture (a timing test with slack).

## 7. Studies

The statistics change only at rounding and the seed stream is unchanged, so no registered result
moves: study moved: none. The X130 learner-check studies that read these tests keep their
committed artifacts; the fast suite recomputes their verdicts.

## 8. Rollback

If a cell misses the time target but meets memory and equivalence, ship memory and the bound and
record the time cell as stated-cost (section 3). If equivalence fails on a fixture, the TSQR route
is withdrawn and the fallback is the single-pass change (5, 6) on the current SVD.
