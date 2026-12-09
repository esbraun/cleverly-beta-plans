# X141 plan rev 2, review 2

Verdict: **amend then implement**

- Plans commit read: `810b868` ("X141 plan rev 2: remediate plan review 1"). Diff read:
  `git diff c6b37b3 810b868 -- rows/X141/plan.md`. Code read at cleverly-tmle `bcf54f01`
  (`git show bcf54f01:<path>`, and review 1's `base/` copies through `loadbase.py`). The
  groundwork commits after `bcf54f01` were not read; they belong to the implementation review.
- Counts: blocker 1, major 7, minor 6, nit 1.
- Scratch: `/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/review2/`.
  Each script there is run as `python <script> ../review1` from that directory where it loads the
  `bcf54f01` modules. scikit-learn is 1.9.1.

## Review 1 findings

| finding | closed? | note |
| --- | --- | --- |
| B1 k = 2 centering | closed for `G` | per-arm centering is right. The linear term needs the Schur correction (new M1). The scale formula loses accuracy (new minor 1) |
| B2 risk ties | closed | a deduplicated risk with one matrix-vector product per block in fixed order gives bit-identical risks for identical vectors across folds and blocks. Test 4's mutation control depends on the BLAS (new minor 2) |
| M1 duplicate ties | partly | the effect dictionary is covered. The bias dictionary is not, ties between dependent non-duplicate columns remain, and the C1 contract has a hole (new M3) |
| M2 memory | **not closed** | the buffer list misses most of the LARS and screen buffers (new M4). The `_unit` term cannot be known before learners and is undercounted 5x in `form="cv"` (new B1). The band contradicts the guard's factor (new M5) |
| M3 live reference | closed | |
| M4 docs list | closed | |
| M5 C1 | closed in form | the reference may share the new solver (new M6). Provenance and the order of reruns are unstated (new minor 5) |
| M6 n ladder and pilot | closed | the cells conflict with the guard (new B1) |
| M7 time | closed | the miss path is declared and F2 stays open |
| minor 1, 3, 7, 8, 9, 10; nits | closed | minor 8 is moot because no fold subtraction remains |
| minor 2 | closed | |
| minor 4 | partly | `max_iter` and starts are covered. The path array and LARS's second Gram copy are not (new M4) |
| minor 5 | partly | test 5(b)'s reference is not independent (new minor 3) |
| minor 6 | partly | the Cholesky rule for the collinear `ValueError` is wrong at k = 2 (new M2) |

## New findings

### Blocker 1: the `_unit` term of the guard cannot be computed before learners and is undercounted 5x in `form="cv"`

Section 3's peak model counts "the selected-column arrays of `_unit`: `n x (selected)` times 4,
bounded by the KKT-selected width".

- The selected width is known only after the lasso, and so only after the learners. The guard
  runs before the first learner.
- In `form="cv"`, the default (`methods.py` `form ... default="cv"`), `_fit_kept` keeps every
  selection's evaluation unit and its training unit until `_target_cv`
  (`units.append(...)`, `trains.append(...)` at `atmle.py` around 2350). That is `n + 4n = 5n`
  rows, each holding `phi[:, sel_e]` and `psi`, `psi0`, `psi1` at `sel_b`.
- At full width the term dominates every large cell. Evidence: `python widths.py ../review1`
  (`q_e` from the default `WorkingBasis`, `5 n (q_e + 3 q_b) 8` bytes):

```
p=20 q_e=311 q_b~622 n=  100,000: _unit arrays at full width, cv form = 8.7 GB; plan's n*4*q_b = 2.0 GB
p=20 q_e=311 q_b~622 n=1,000,000: _unit arrays at full width, cv form = 87.1 GB; plan's n*4*q_b = 19.9 GB
p=100 q_e=5551 q_b~11102 n=  100,000: _unit arrays at full width, cv form = 155.4 GB; plan's n*4*q_b = 35.5 GB
```

So either the guard bounds the term by the worst case and refuses the C2 cells that must
complete (100k to 1M at p = 20, and R0 at 100k x 100), or it uses a guess and can admit a fit
whose arrays exceed memory. In the second case X154-F1's release gate passes for the wrong reason.

Remediation:

- Split the guard. Before learners, check the dictionary and lasso phases, whose widths are
  known.
- After the selections and before `_unit`, check `5n` rows (cv) or `n` rows (pooled) at the
  actual selected widths, through the same `check_memory_budget`.
- `planned_fits` states the second check as width-dependent.
- Test 10 gains a witness that the post-selection check refuses when a fixture selects wide.

### Major 1: the linear term `b` needs the Schur correction, and test 2 is blind to its absence

Section 2.1 says that for k = 1 "`S_uk = 0` up to rounding, the Schur complement is `S` itself",
and pass 2 accumulates `t = sum m^2 phi~ (r/m)` and `t_k`. Taken as written, this gives
`b = t / N`. The computed `phi~` keeps a residual weighted mean of order `eps |c|`, which is
multiplied by `t_k = sum m r`. Evidence: `python k1_t.py`. Rows: n = 4000, columns
`2026 + 1e-4 N(0,1)`, response with `mean(r/m) = 5`, 50 repetitions, long-double reference.

```
{'dense': '1.9e-08', 'moment, t only': '3.4e-05', 'moment, t - S_uk t_k/N': '4.6e-14'}
```

The error is proportional to `mean(r/m)`. A test-2 fixture whose response has mean zero hides it,
which is the vanishing-term case named in CLAUDE.md.

Remediation:

- State `b = (t - S_uk S_kk^-1 t_k) / (N s)`, and the same Schur form for `S`, for k = 1 and,
  per arm, for k = 2. The correction is cheap.
- Test 2 uses a response with `|mean(r/m)|` far above its spread.
- Add a mutation that drops the correction and must fail the `1e-9` bar.

### Major 2: the collinear-unpenalized rule on a Cholesky factor of `S_kk` misdecides at k = 2

Section 2.1 decides the `ValueError` from `S_kk` "by the same relative-diagonal rule on its
Cholesky factor". With an arm of zero weight, `S_kk = [[N, N1], [N1, N1]]` is exactly singular.
The dense QR of `[m, mA]` refuses it every time. Cholesky gives a rounding-sized second diagonal
(about `1e-8`, against the `1e-10` tolerance) or fails. Evidence: `python chol_k2.py`.

```
{'error(neg)': 6820, 'diag2==0 refused': 0, 'passed (not refused)': 3180} max diag ratio among passed 2.140337049752864e-08
dense QR not refused: 0 of 2000
```

In 32% of the trials a collinear problem goes on to solve with a singular `S_kk`. Squaring the
condition number also leaves the rule unable to resolve `1e-10` in general.

Remediation:

- For binary `A`, use the exact factor from the per-arm totals: `sqrt(N)` and
  `sqrt(N0 N1 / N)`.
- Back-solve `b_k` in that per-arm form.
- Test 1's k = 2 case must include an arm with zero weight.

### Major 3: the duplicate rule is undefined for the bias dictionary, and its contract fails outside duplicates

- **Bias dictionary.** The bias dictionary's columns are never streamed (section 2.3), so its
  duplicates cannot come from column digests. They arise on the bias rows:
  - `A phi_j == phi_j` when `phi_j` is zero on every control bias row;
  - `phi_j == phi_k` on the bias rows only.

  Without a rule, the pivoted QR of the assembled R picks by rounding. Review 1 measured 28 of 300
  differing from the dense pick. Test 7's "first member every time" and C1's exact selected sets
  then fail for no defect. Per-arm digests (with a zero-column digest) are needed.
- **Ties in dependent columns that are not duplicates.** Columns with equal residual norms that
  carry an exact dependency also give different kept sets: a full one-hot encoder with equal level
  counts, or scalar multiples. Evidence: `python onehot_ties.py ../review1` (dense
  `independent_columns` against the same function on `R`, no exact duplicates):

  ```
  one-hot equal-count, no exact duplicates: kept sets equal 169 differ 131 examples [[np.int64(1), np.int64(2)], [np.int64(1), np.int64(3)], [np.int64(2), np.int64(3)]]
  ```

  So "same kept set outside exact-duplicate groups" (2.3, test 7) is false for supported user
  transformers.
- **Signed zeros.** A byte digest treats `-0.0` and `0.0` as different. `bias_columns` forms
  `a * rest`, which gives `-0.0` on control rows for negative entries. Canonicalize with `+ 0.0`
  before hashing.
- **Rows outside the selection.** "Same span" holds on the selection rows only. In
  `form="cv"` the dictionary is evaluated on `assignment == v` (`atmle.py` around 2318), where
  the members of a group can differ. C1 compares kept sets under the duplicate contract and runs
  the reference selection on the candidate's dictionary. So a replicate whose dense run kept `k`
  where the candidate keeps `j`, with `j` selected, counts as a match while its estimate
  differs. "Study moved: none" can then pass for the wrong reason. This needs a group whose members
  differ on the evaluation rows, which the default basis at p <= 3 is unlikely to produce. That is
  why this is a major, not a blocker.

Remediation:

- Define per-arm digests for the bias dictionary.
- Canonicalize zeros before hashing.
- State the contract as same rank and same span on the selection rows, with names equal only where
  no pivot tie decides.
- In C1, compare kept sets by name exactly (any difference is a mismatch).
- Correct section 2's "same span" claim for `form="cv"`.

### Major 4: the peak model's buffer list undercounts the LARS and screen phases about twofold

Section 3 lists, for the lasso, the problem's moments and Gram plus "the LARS copy `q^2`" and
"LARS's Cholesky buffer `q^2` at most". It lists `2 x 4 q_e^2` for the bias screen. Measured:

- **LARS.** scikit-learn 1.9.1's `_lars_path_solver` allocates `Gram.copy()` (with `copy_Gram`)
  and an unconditional `Gram_copy = Gram.copy()`. It also allocates `L` (`max_features^2`) and
  `coefs` of `(max_features + 1, q)`, which `np.resize` grows past `q` knots. `python lars_mem.py`
  (tracemalloc peak inside `lars_path_gram`, `max_iter = 10q + 100`):

  ```
  n=400 q=600 copy_Gram=True knots=620 peak/q^2bytes=6.03 (path array 1.03 q^2) 4.4s
  n=3000 q=600 copy_Gram=True knots=591 peak/q^2bytes=4.99 (path array 0.99 q^2) 2.4s
  ```

  That is 5 to 6 `q^2` against the plan's 2. With the plan's `max_iter = 10q + 100`, the path
  array alone can reach `10 q^2`, about 9.7 GB at `q_b = 11,102`.
- **Screen on R.** `independent_columns` adds 4 times the size of its input
  (`scaled`, `residual`, and the Q and R of the pivoted QR). `python ic_mem.py ../review1`:
  "independent_columns peak above input = 4.00 x size(R)" for k = 1 and 2 at 1000 and 2000. With
  the assembled `2q_e x 2q_e` matrix and its R, the phase is about `26 q_e^2`, against the plan's
  `10 q_e^2`.
- **The full problem.** The full problem is built first, as the grid needs its `lambda_max`, and
  re-solved after the folds (`atmle.py:709-730`). The plan says neither that it is released nor
  that it is held, and the model counts one problem. Holding it adds `q^2` to `2 q^2`.

At n = 10,000, p = 100 the corrected lasso phase is about `8 q_b^2`, roughly 8 GB, not "about
4 GB". Test 10's fixture may not trigger the lazy LARS at all, so the test can pass with the
undercount.

Remediation:

- Rewrite the list from these buffers:
  - LARS: `copy_Gram=False` with the problem's own Gram given up, plus `Gram_copy`, `L`, and the
    path array at its `max_iter` bound, or chunk the path with `alpha_min` per grid segment;
  - the screen: 4 times the assembled R;
  - the full problem: released and rebuilt, or counted.
- Make test 10's fixture force the LARS path and the bias screen.

### Major 5: C2's 0.8 to 1.5 band contradicts the guard's contract and test 10

`check_memory_budget`'s `factor` is "how far the prediction may exceed the true peak"
(`utils/memory.py:237-288`), so the prediction must be an upper bound: measured / predicted in
`[1/1.5, 1]`. Test 10 and the 10k x 100 row use that. C2's text keeps rev 1's "0.8 to 1.5" band,
which accepts a guard that under-predicts by up to 50%. The refusal's own sentence would then be
false.

Remediation: state one band, measured / predicted in `[1/1.5, 1]`, for C2 and test 10.

### Major 6: C1's reference may share the new solver

C1 uses "the test 8 reference". The current reference in `test_atmle_selection_equivalence.py`
calls the library's solver (`atmle._lasso` at line 248 of `bcf54f01`'s test), and test 8 "keeps"
it. If it stays that way, C1 compares the candidate's moments against dense moments solved by the
same new solver. The solver changes (closed-form segment, Cholesky solves, lazy LARS, the CD cap)
are invisible to C1, and "study moved: none" can pass with a solver-driven support change.

Remediation: copy `bcf54f01`'s `_lasso`, `_feature_sign`, `_support_solution`,
`_coordinate_descent`, `_optimality` and `_slack` verbatim into the reference, and say so in
test 8 and C1.

### Major 7: the capped coordinate descent is not covered by the KKT acceptance on fold paths

Section 2.2 says a capped fallback that misses the slack "still ends in the existing KKT
acceptance". In fact the KKT check (`atmle.py:732`) reads only the full problem's solution at the
chosen penalty. Fold paths compute no KKT residual (comment at `atmle.py:717-718`), and `_lasso`
returns the better of two non-optimal points without signalling. Above q = 1,000 the cap (about
9,000 sweeps at q = 11,000, against 100,000) can let inexact fold solutions enter the CV risk and
move the chosen penalty silently. This is the regime with no comparator.

Remediation: record each fold solution's optimality residual. Refuse, or record a diagnostic,
when any of them misses the KKT tolerance after the fallback, and test that with a forced cap.

### Minor findings

1. **Scale by the parallel-axis sum.** The sum subtracts nearly equal arm means
   (`mu1 - mu0`), so "none subtracted" is false, and the scale loses accuracy against the dense
   two-pass form. `python k2_scale.py` (k = 2 columns `2026 + 1e-3 N` with arm shifts and
   `A *` the same, long-double reference): "scale rel err: parallel-axis max 1.9e-10; dense max
   2.6e-16". Remediation: accumulate `sum m^2 (phi - c)^2` at the global center `c` in pass 2,
   which is the dense formula. Add the default k = 1 bias assembly with offset columns to test 2.
2. **Test 4's mutation control depends on the BLAS.** Whether a batched gemm splits a tie depends
   on the kernel. A seed pinned on one machine can leave the mutation passing on CI, and the
   control then fails or proves nothing. Remediation: perturb deterministically in the mutation
   (for example, reverse the order of the duplicate columns' reduction), or search seeds in the
   test and skip with a reason.
3. **Test 5(b)'s reference.** scikit-learn `Lasso` needs `fit_intercept=False` and a
   `max_iter` that reaches `tol=1e-14`. "Polished by the current `_feature_sign`" is the code
   under test. Use the `bcf54f01` copy (M6).
4. **Stage RSS.** "High-water RSS minus the RSS at the stage marker" includes a learner peak from
   before the marker. Reset `VmHWM` at the marker (`echo 5 > /proc/self/clear_refs`) or sample.
5. **C1 bookkeeping.**
   - The coefficient tolerance needs a norm (norm-relative, as in section 4).
   - A run with the reference hook injected from `rows/X141/comparison/` is not the study's
     runner. State that the hook is read-only, and how the regenerated manifest records it.
   - Any code change after C1, such as switching LARS off, requires C1 again on the final code
     before artifacts are committed.
6. **Per-arm R factors.** The selection rows and the bias rows differ, so the dictionary phase
   holds per-arm R factors for both (`4 q_e^2`, not `2 q_e^2`), plus a re-triangularization to
   the kept columns. Fold this into M4's list.

### Nit

1. Line citations: the scale is at `atmle.py:228-229` (plan says 226-228), the collinear
   `ValueError` at 237-238 (plan says 234-236), and the grid ratio at 271 (plan says 270).

## Checks with no finding

- Per-arm centering lies in the span of `[m, mA]`, and the projection removes it (k = 2).
- Deduplicated streamed risk: identical vectors give bit-identical per-fold risks, and they add up
  in fold order, so the first-index rule over exact ties holds across blocks and folds. Near ties
  between distinct vectors can still flip, as in any rounding change; C1 regenerates on them.
- Lazy LARS does not change acceptance: every point must meet `_slack` or fall through, and the
  full problem must meet the KKT tolerance. Only time and the start depend on the trigger.
- C2 thresholds for time: the n-ladder bars are consistent with `O(n q^2)` moment passes at
  p = 20, and the miss path is declared.
- Docs list, test 9 live reference, `check_memory_budget` refusal shape, `PlannedFits` fields.

## Remediation (plan rev 3)

| finding | adopted / rejected | section changed | note |
| --- | --- | --- | --- |
| B1 | adopted | 1 item 5, 3 | guard split: pre-learner check of the dictionary and lasso phases; a second check after selection at the actual selected widths over every unit the form holds |
| M1 | adopted | 2.1, test 2(c) | Schur correction on `b` stated (the branch code already applies it); witness with response in the unpenalized span and a mutation |
| M2 | adopted | 2.1, test 2(e) | the `n x k` unpenalized columns are held densely and factored by QR as now; the collinear rule is unchanged |
| M3 | adopted | 1 item 4, 2, 2.3, test 7, C1 | duplicate digest dropped; contract: same rank and span always, same kept set without exact dependence; C1 counts any kept-set difference as a mismatch |
| M4 | adopted | 3 | peak model rewritten with every buffer, LARS at 6 q^2 plus the path array; LARS `max_iter` capped at `2q + 100` |
| M5 | adopted | 5 C2 | band is `[prediction / 1.5, prediction]` |
| M6 | adopted | 5 C1, test 5(b) | the reference module is the verbatim `bcf54f01` copy (already on the code branch as `tests/unit/_atmle_dense_reference.py`) |
| M7 | adopted | 2.2 | above q = 1,000 a fold solution missing the KKT tolerance after the capped fallback raises the existing refusal |
| minor 1 | adopted | 2.1 | scale by the dense two-pass formula at the global mean |
| minor 2 | adopted | test 4 | deterministic mutation |
| minor 3 | adopted | test 5(b) | verbatim reference plus sklearn Lasso with explicit settings |
| minor 4 | adopted | 5 C2 | `VmHWM` reset at the stage marker |
| minor 5 | adopted | 5 C1 | norm-relative tolerance; hook read-only and recorded; C1 on the final code |
| minor 6 | adopted | 3 | per-arm R factors on both row sets counted |
| nit | adopted | 2.1 | citations corrected |
