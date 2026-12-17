# X142 part 1 plan: the density checks' basis and projection (fix-table 9v: X179-F4, X179-F7)

Rev 3.1, 2026-12-16 (plan review 1: NOT READY, 11 findings, taken in rev 2; plan review 2: NOT READY,
6 findings, taken in rev 3; plan review 3: READY, one minor and one nit, taken here). Comparison plan under the scaling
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

## 2. The change (analysis-preserving, plus one declared correction)

One object, `_Projection`, replaces `_orthonormal` and the pinv:

1. **Build the basis in row blocks.** `coverage_basis` keeps its form choice (splines, linear, PCs;
   the spline transformers and PC loadings are fitted on all rows exactly as now) but returns the
   row map and `c` without materialising the design. Blocks of `b = max(4c, 8192)` rows are built
   by the same map (`transform(rows)`). The block boundaries are fixed first: a remainder block with
   fewer than `c` rows is merged into the block before it, and the buffer is then allocated at the
   largest block, `(b + c - 1, c)` at most, so every `Q_i` is `m_i x c` with
   `m_i >= c`. When `n < c` (a user basis wider than the rows), there is one block and the reduced
   QR gives `Q` of `n x n`; the rank rule then runs on the `n x c` `R` unchanged.
2. **Blocked Householder TSQR, without the back-multiply.** Each block `B_i = Q_i R_i`
   (`np.linalg.qr`, reduced); `Q_i` is written into a preallocated `(n, c)` array. The `R_i` are
   stacked and reduced by one more QR, `[R_1; ...; R_k] = Q_2 R`. `Q` is never formed as one
   matrix: `Q^T E = sum_i Q_2,i^T (Q_i^T E_i)` and `Q x = [Q_i (Q_2,i x)]`, both on `c`-row
   operands, which saves the `2 n c^2` back-multiply. Its price is the `Q_2` products inside every
   redraw chunk, about `2 k c^2` per redraw (`k = n / b`), roughly `c / b` of the redraw work (5-10%
   at `c` 401 to 771, `b = 8192`); since `M <= 3,999 < b` this is still a net saving. The stacked `R` and `Q_2` are `k c x c`, about
   `c / b` of `Q` each (under 10%; 0.6 GB at 1M x c = 771, stated in the reading). One block
   (`n <= b`) is one `np.linalg.qr` with `Q_2 = I`.
3. **Rank rule on R.** `R = U_r diag(s) V^T` (SVD of a `c x c` matrix). `keep = s > s.max() *
   max(n, c) * eps`, the current threshold with the same `max(basis.shape)`; the singular values of
   `R` equal those of `B` to rounding.
4. **Uses.** `z = U_keep^T (Q^T E)`.
   - history statistic: `sum(z**2) / n` per redraw (`||u_keep^T e||^2`, invariant to the rotation
     inside the kept subspace, so equal to rounding where the kept set is well separated from the
     cut; section 5);
   - coverage global: `fitted = Q (U_keep z)`, block by block;
   - coverage local: `V_keep diag(1 / s_keep) z`. **This is a correction, not a refactor.**
     `np.linalg.pinv` in numpy 2.x defaults to `rcond = 1e-15`, not `max(M, N) eps`; on a spline
     basis with a full one-hot set plus the intercept the collinear direction sits at about
     `2.4e-15 s_max`, `pinv` keeps it at weight about `4e14`, and the local fits differ by 3%
     (coefficients by 100%) from the rank-cut operator (review 1, item 1). The local statistic now
     uses the same cut as the global one. Witness and study check in sections 6 and 7.
5. **Redraws in row blocks.** Inside each 256-redraw chunk (chunk size unchanged: it fixes which
   uniforms each draw gets), the uniforms are drawn row block by row block,
   `rng.random((m_i, 256))` in order, which reproduces `rng.random((n, 256))` exactly (row-major
   stream; checked in review 1). Per block: codes, the residual block, `Q_i^T E_i` accumulated into
   a `c x 256` sum. The `n x 256` uniforms, codes, float copy and residual (about 0.6 GB at 100k)
   are gone; the per-chunk peak is `O(b x 256)`.
6. **Why `Q` is held.** Every redraw needs `Q^T e`, so an exact projection reused over up to 3,999
   redraws holds an `n x c` factor (`Q` or the basis itself); rebuilding the basis per chunk
   costs 16 basis-and-QR passes. Holding the orthonormal factor rather than the basis keeps kept
   directions near the cut accurate (section 4). This replaces the F4 disposition's "never holding
   Q", which assumed a Gram route; the fix-table 9v text is updated to match.
7. **One pass per node.** `run_history` takes `c` from the basis map's column count without
   building the design and passes it to the estimate; `dim(B)` in the plan reading becomes "at most
   c" (the test's own reading keeps the kept count; nothing reads `dim(B)` as the kept count,
   review 1 item 9). `plan_only=True` builds no projection. For the built-in basis it builds no
   basis either (`c` is known from the form). A callable `history_basis` is called on all rows in
   `plan_only` (the basis only, no QR, freed at once) to read `c`, since a callable fitted on its
   input can change width on a slice without an error. A full call with a callable does the same
   for every node before the first node runs, so the one warning can cover the call: the
   callable's basis is built twice per node (once to read `c`, once for the test), which the
   reading states; the built-in basis reads `c` from its form. On a clustered fit the `c` read on
   all rows is an upper bound for the subset the test uses.
8. **The estimate bounds the call.** `redraw_seconds` becomes `history_seconds`: the redraws as
   now plus the basis and TSQR, priced at a measured rate the way `redraw_rate()` is (`4 n c^2`
   flops for the QR, geqrf plus orgqr; `2 k c^2` per redraw for the `Q_2` products, the basis at a per-cell rate from a one-off small timing, cached). The reading
   says "at most N s" for the whole call. The warning moves from per node to per call (the sum over
   nodes) and is raised before the first node runs.

## 3. What stays expensive, and the open decision

The redraws: `n x c x M` per level, `M` up to 3,999 for a family of 10 nodes. At LTMLE R0
(`c` 606 to 771) the redraws alone exceed the time line max(60 s, 0.5 x fit) whenever the
sequential stop does not fire, and a result-preserving change cannot remove them (an analytic null
is ruled out in X179-F7: the registered evidence rests on the Monte Carlo p-value). Results do not
record the fit's wall time, by design (`LTMLE.profile_phases`, `utils/phases.py`), so the warning
keeps its fixed threshold (`REDRAW_WARNING_SECONDS`, 600 s) applied to the whole-call bound, and
the reading states the audit line.

Stating the cost does not excuse the diagnostic time line: the audit's stated-cost exception
covers unusable defaults, not a diagnostic with no refit (review 1, item 6). So part 1 closes
X179-F4 and the double-pass and unbounded-estimate parts of X179-F7; the H-L time line stays open
as a time major unless Eric amends the line for the history check. That choice is put to Eric
(decision card in the X142 thread, 2026-12-16): amend the line for a stated, pre-run bounded
history check, or keep F7 open for a part 1b that replaces the Monte Carlo null (a study move with
its own plan and review). Part 1 is needed either way and proceeds.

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
| H-S | point binary ATE, logistic nuisances, `learners(checks=("history",))` (`external-review/library-audit-2026-12-06/evidence/X179/probes/p05_memory.py`) | 10k (control), 100k, 300k | 100 | peak RSS above the fit, wall |
| H-P | same, `plan_only=True` | 100k | 100 | peak, wall |
| H-W | same | 100k | 300 | peak, wall |
| H-L | LTMLE history, harness spec `external-review/library-audit-2026-12-06/evidence/X179/scale/specs/R0-ltmle-history.json` | 100k | 100 | stage walls, peak |
| C-D | density coverage check, continuous-treatment point fit, `density_bins=17` | 100k | 100 | peak, wall of the check |

Procedure: a noise pilot first (H-S at 10k, five paired repetitions, to size the wall noise),
then the R0 stage pilot of H-L (one node, both codes) before the full cells. Baseline and candidate
alternate (A B B A) within each cell; three repetitions where the cell is under 2 minutes, one
otherwise; walls reported as median with min-max, peaks as single values (deterministic). A 1M x
100 H-S cell runs on the candidate only (the baseline needs about 11.6 GB) to confirm the slope.
The memory denominator for H-L is the widest history design of the family (`n x c_max` floats),
reported beside copies of X. Each component (basis, QR, redraws, coverage) gets its own verdict.

Acceptance, fixed now:

- **Memory (F4):** H-S at 100k x 100 under 8 copies of X above the fit and under 3 GB; ladder
  10k/100k/300k/1M linear with slope at most half the baseline's 11.6 KB/row; H-P under 1 copy;
  H-L under 2 widest-history-designs above the fit.
- **Time (F7):** H-L history stage at most 0.70 x the baseline's 566 s (one pass removed, the
  back-multiply skipped; arithmetic gives about 0.67 after the per-redraw `Q_2` products, the
  margin covers noise sized by the pilot);
  H-S at 10k at most 1.1 x the baseline; `plan_only` under 5 s at R0; the printed bound at least
  the measured call on every cell, and at most 3x it on calls whose nodes run to `M` (where the
  sequential stop fires the bound is the stated maximum, not a prediction).
- **Equivalence:** on the study and acceptance cells, the statistic, `null_mean`, `draws`,
  `stopped`, `columns` and the coverage global statistics equal the baseline to `rtol = 1e-9` and
  the p-values exactly, on the same seed stream, provided `kappa_kept = s_max / s_min_kept <= 1e6`
  (printed per cell; review 2 measured 1e-8 differences already at `1e3` times the cut, the error
  scaling as `eps kappa_kept`). Above `1e6` both codes are at noise level: the statistic must agree
  with the baseline within `10 eps kappa_kept |stat|`, a kept count may differ only when a singular
  value lies within `10 eps s_max` of the cut, and p-values may differ by the draws whose tie or
  exceedance comparison flips. Near-cut correctness is checked against an exact reference
  (section 6), not against the baseline. Coverage local statistics are compared separately (section 6), since they
  change by design where `pinv` kept a sub-cut direction.

## 6. Tests

- Equivalence witnesses against a reference copy of the current SVD code (kept in the test):
  random spline, linear and PC bases, well conditioned; an exactly duplicated column; `n <= b` (one
  block), `n` a non-multiple of `b`, a remainder block shorter than `c` (merged), and `n < c`;
  binary and three-level history; coverage global.
- Near-cut witnesses against an exact reference: a small fixture (n about 50) with dyadic,
  exactly representable entries, two columns differing by `2^-j` times an integer vector, the
  projection and statistic computed in `fractions.Fraction` arithmetic (no new dependency). Two
  values of `j`, calibrated at the fixture's `n` (cut about 1.1e-14 there): one with the
  difference's singular value well above the cut (kept, matches the exact value with the
  direction kept, within `10 eps kappa_kept` relative as in section 5) and one well below it
  (dropped, matches the exact value with it dropped to `rtol 1e-9`).
- The local-statistic correction: a spline basis with a full one-hot set plus the intercept, where
  the new local coefficients match the exact (`Fraction`, dyadic fixture) minimum-norm solution with the
  collinear direction dropped (`rtol 1e-9`), and a mutation control (the old `np.linalg.pinv` operator) that
  must fail it. Well-conditioned bases: local statistics equal the old operator to `rtol 1e-9`.
- Mutation controls: skipping the `Q_2` application must fail the equivalence test; drawing the
  uniforms in a different block order must fail the seed-stream test.
- Seed stream: block-wise `rng.random` equals `rng.random((n, 256))` for block sizes 1, `c` and
  `b`.
- Memory: `tests/memory_budget.py` gate on `history_test` at n = 40,000, p = 50 (peak under 4
  copies of the basis), and `plan_only` builds no basis (spy).
- A callable `history_basis` that fits on its input and changes width with the rows (a PCA keeping
  a variance share): `plan_only` reports the width of the full-row call.
- The printed bound covers a measured call on a small fixture run to `M` (a timing test with
  slack).
- Existing tests that change: `test_t5j` (asserts "Estimated redraw time" and
  `values["redraw_seconds"]`) moves to the new key and wording.

Docs: `docs/technical-reference/validation-methods.md` near line 4541 (the bound
`n_t dim(B) M`, "above ten minutes", per-node warning), `methods-learners.md` near line 800,
`docs/user-guide/run-time-and-memory.md` if it states the check's cost; then
`python -m tests.docs_impact` on the PR body.

## 7. Studies

The history statistic and coverage global statistic change only at rounding and the seed stream
is unchanged. The coverage local statistic changes on designs that have a singular value in the
band `(1e-15, max(n, c) eps] x s_max`. Before the PR, a script rebuilds the basis of every
committed design whose local p-values are registered (the dose study,
`_learner_assessment_dose_cells.py:122`, and `learner_assessment_dose_supplement.py`; and any other
`coverage_test` caller with a committed artifact, found by grep) and prints its smallest singular
values against the band. If none falls in it, the local values move only at rounding: study moved:
none, with the script's output in the PR. If any does, those studies' local columns are
regenerated in the same PR under a design review first (project rule), and the PR says which.

## 8. Rollback

If a cell misses the time target but meets memory and equivalence, ship memory and the bound; F7's
time line stays open pending Eric's decision (section 3). If equivalence fails on a fixture, the TSQR route
is withdrawn and the fallback is the single-pass change (2.7, 2.8) and the blocked redraws (2.5)
on the current SVD, with the local-statistic correction kept.
