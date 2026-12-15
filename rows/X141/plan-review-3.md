# X141 plan rev 3, review 3

Verdict: **amend then implement**

- Plans commit read: `6ec6482` ("X141 plan rev 3: remediate plan review 2"). Diff read:
  `git diff 810b868 6ec6482 -- rows/X141/plan.md`, against `rows/X141/plan-review-2.md` and its
  remediation table. Only the changed text and what it touches were checked. Code read at
  cleverly-tmle `bcf54f01` (`git show bcf54f01:<path>`). On the code branch only
  `tests/unit/_atmle_dense_reference.py` was read, to check the plan's claim about it.
- Counts: blocker 0, major 2, minor 7, nit 3.
- Scratch: `/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/review3/`
  (`S` below). Scripts that load the `bcf54f01` modules run from `../review1` (its `loadbase.py`).
  numpy float64, scikit-learn 1.9.1.

## Review 2 findings

| finding | closed? | note |
| --- | --- | --- |
| B1 `_unit` term | closed in design | the guard is split, and the second check reads the actual widths. The row count it states is twice the real one (new major 2) |
| M1 Schur on `b` | closed | the stated `G`, `b` and `b_k` reproduce the dense values (check 1). The margin of test 2(c)'s mutation is not fixed (new minor 7) |
| M2 collinear k = 2 | closed | the dense `n x k` QR and its rule are kept, so the refusals are the dense ones |
| M3 duplicate rule | closed | the tie rule is dropped and C1 counts any kept-set difference. Test 7's near-duplicate case at `1e-11` is also rounding-determined (new minor 3). "Duplicate digests" remain in section 3's file list (new minor 4) |
| M4 buffer list | partly | the buffers are listed. Test 10's fixture was not made to force LARS, so the measured peak cannot reach the band (new major 1). The `6 q^2` from review 2 already held the path array, which is counted again |
| M5 band | closed in text | one band, `[prediction / 1.5, prediction]`, in C2 and test 10. It cannot be met as the model stands (new major 1) |
| M6 shared solver | partly | C1 and 5(b) name the verbatim module. Its 15 definitions are identical to `bcf54f01` (check 2). Test 8 does not name it, and the module has no dictionary screen yet (new minor 5) |
| M7 fold KKT | partly | the refusal is stated, but the test with a forced cap that the remediation asked for is missing, and so is how the residual is computed (new minor 1) |
| minor 1 scale | closed | the global-mean two-pass form, checked in check 1 |
| minor 2 test 4 mutation | **not closed** | the reversed block order is no deterministic tie-breaker (new minor 2) |
| minor 3 test 5(b) | closed | |
| minor 4 VmHWM | closed | `clear_refs` resets `VmHWM` on this machine (check 5) |
| minor 5 C1 bookkeeping | closed | |
| minor 6 per-arm R | closed | `4 q_e^2` counted |
| nit citations | partly | the grid ratio is still cited at `atmle.py:270`. It is at 271 (new nit 1) |

## Checks

1. **Section 2.1 formulas as written.** `S/plan_formulas.py` builds `G`, `b`, the scales and
   `b_k` exactly as section 2.1 states. It uses blocks of 700 rows, the dense `n x k` QR and
   the Schur form. The dense `_RLoss` comes from the reference module, and the truth is long
   double. The fixture: n = 4000, columns `2026 + 1e-3 N(0,1)` (with `A *` copies for k = 2), and
   a response with nonzero arm means of `r/m`. 20 repetitions. The numbers are the maximum
   norm-relative error.

   ```
   $ cd S && python plan_formulas.py
   k=1 {'G dense': '2.2e-11', 'G plan': '6.7e-15', 'b dense': '2.6e-11', 'b plan': '6.1e-15', 'b plan no Schur': '1.7e-08', 'bk plan vs dense': '7.2e-16'}
   k=2 {'G dense': '2.6e-11', 'G plan': '6.4e-15', 'b dense': '1.6e-11', 'b plan': '4.5e-15', 'b plan no Schur': '1.2e-08', 'bk plan vs dense': '4.2e-15'}
   ```

   No finding on the formulas: they are more accurate than the dense code. The mutation
   margin is the subject of minor 7.
2. **The reference module is verbatim.** An AST comparison of each top-level definition in
   `tests/unit/_atmle_dense_reference.py` against `bcf54f01`'s `atmle.py`:
   `_RLoss, _lasso_objective, _slack, _optimality, _lasso, _feature_sign, _MAX_SWEEPS,
   _DEPENDENT, _DEPENDENT_SHARE, _coordinate_descent, _support_solution, penalty_grid,
   lasso_solutions, kkt_residual, select_working_model` all print `identical`. The module
   imports only constants and dataclasses from the library: `_N_LAMBDA`, `_RANK_TOLERANCE`,
   `KKT_TOLERANCE`, `LassoSolution` and `Selection`. No finding on the solver part.
3. **The units the form holds** (`bcf54f01` `atmle.py:2329-2360`). Each of the V selections
   appends one evaluation unit on `assignment == v` and, in `form="cv"`, one training unit on
   `assignment != v`. The rows held together are `sum_v (|v| + n - |v|) = V n`, so `5 n` at
   5 folds. The plan says `2 x 5 n` (major 2).
4. **The peak model against the band.** `S/band.py` evaluates section 3's model at test 10's
   fixture and at the C2 p = 100 cells. Widths come from the default `WorkingBasis`, with
   `q_b = 2 q_e`. Fixed terms: `B = 32 MiB` and a 64 MiB chunk.

   ```
   $ cd ../review1 && python S/band.py
   p=30 n=300: q_e=616 q_b=1232 pred=0.247 GB; no-LARS model peak/pred=0.60; pred/1.5 floor=0.165 GB; constants (chunk+B) share of pred=0.41; one row block of phi=1.4 MiB
   p=100 n=10000: q_e=5551 q_b=11102 pred=11.942 GB; no-LARS model peak/pred=0.52; pred/1.5 floor=7.961 GB; constants (chunk+B) share of pred=0.01; one row block of phi=32.0 MiB
   ```

5. **`VmHWM` reset.** After a 400 MB allocation was freed, `VmHWM` read `420216` kB. Writing `5`
   to `/proc/self/clear_refs` succeeded, and `VmHWM` then read `29720` kB, equal to `VmRSS`.
   No finding.
6. **Test 4's mutation.** `S/reverse_ties.py` sums random positive per-block risks forward and
   reversed, 10,000 draws each:

   ```
   blocks=1: reversed lower 0, equal 10000, higher 0 of 10000
   blocks=2: reversed lower 0, equal 10000, higher 0 of 10000
   blocks=3: reversed lower 1244, equal 7497, higher 1259 of 10000
   blocks=8: reversed lower 2536, equal 4991, higher 2473 of 10000
   ```

7. **Near duplicates at the tolerance.** `S/near_dup.py` compares the dense
   `independent_columns(X, 1)` with `independent_columns(qr(X, mode="r"), 1)`. Each matrix has
   one column `x_1 (1 + eps N(0,1))` appended, n = 400, 300 seeds.

   ```
   $ cd ../review1 && python S/near_dup.py
   p=4 eps=1e-09: kept sets differ in 0 of 300
   p=4 eps=1e-11: kept sets differ in 7 of 300
   p=30 eps=1e-09: kept sets differ in 0 of 300
   p=30 eps=1e-11: kept sets differ in 0 of 300
    seed 23 dense [0, 2, 3, 4, 5] on R [0, 1, 2, 3, 4]
    seed 50 dense [0, 1, 2, 3, 4] on R [0, 2, 3, 4, 5]
    seed 55 dense [0, 1, 2, 3, 4] on R [0, 2, 3, 4, 5]
   ```

8. **Exact dependence in the bias dictionary from the default basis** (review 2 M3's
   `A phi_j == phi_j`). Effect columns must be nonzero on `k_min` control rows of the same
   selection rows (`supported_columns`, `_working_basis.py:299`, as the `WorkingDictionary`
   docstring states). So `phi_j` cannot vanish on every control row, and that route to exact
   dependence is closed. Rev 3's contract claim holds for this case. No finding.

## New findings

### Major 1: the band `[prediction / 1.5, prediction]` cannot be met by the model as written, at test 10's fixture or in a C2 cell where LARS does not run

Section 3's lasso phase is `2 q^2 + 2 q^2 + 6 q^2 + q (2q + 100)`, about `12 q^2`, plus the fixed
`B` and the 64 MiB chunk. Two terms make the measured peak fall below `prediction / 1.5` with
no defect present:

- **LARS is lazy.** Section 2.2 computes LARS only after more than 8 active-set iterations at
  some penalty. When it does not run, the model's own buffers give a stage peak of 0.60 of the
  prediction at p = 30, n = 300 and 0.52 at p = 100, n = 10,000 (check 4). Both are below 0.667.
  Review 2's `6 q^2` (6.03) already included the path array (1.03 `q^2`), which section 3 then
  adds again.
- **The fixed terms do not scale with the data.** At test 10's fixture, `B + chunk` are 41% of
  the prediction (check 4), but one row block of `phi` is 1.4 MiB. Even with LARS running, the
  measured peak is about `10 q^2` bytes, which is 0.121 GB, below the 0.165 GB floor.

Review 2 M4 asked for test 10's fixture to force LARS and the bias screen. Rev 3 did not adopt
that part. The C2 p = 100 rows apply the same floor. So the tests fail for a non-defect, or the
implementer loosens the band ad hoc. Neither gives a pass for the wrong reason, which is why
this is a major and not a blocker.

Remediation:

- Size `B` and the chunk from the data: `min(32 MiB, rows x width x 8)`, and the chunk from the
  active width.
- Count the path array once.
- Test 10 forces LARS by patching the 8-iteration trigger to 0, and its fixture drives the bias
  screen.
- In C2 and test 10, record whether LARS ran. Apply the lower bound only when it did. Otherwise
  the acceptance is `measured <= prediction`, with the ratio recorded.

### Major 2: the second check counts `2 x 5 n` unit rows where `form="cv"` holds `5 n`

Section 1 item 5 states the units as "`2 x 5 n` rows at 5 folds". The code holds
`V n = 5 n` (check 3). A prediction twice the true size breaks `check_memory_budget`'s contract,
the one M5 was about: the refusal states a looseness of at most 1.5. It also refuses fits that
fit. At the C2 n = 1,000,000, p = 20 cells, which must complete on 15 GB, the selected-width
limit for the units is `sel_e + 3 sel_b` below about 375 at `5 n`, against 187 at `10 n`. The
accompanying sentence, "Selected widths are bounded by the rows, so this check rarely refuses",
gives no support: at n = 1M the row bound allows widths far past either limit.

Remediation:

- State the count as `sum_v (|evaluation_v| + |training_v|)` from the split: `V n` for `cv`, `n`
  for pooled.
- Drop "rarely refuses", or support it with the selected widths that C2 measures.

### Minor findings

1. **M7, partly.** The fold-path KKT refusal has no test. Remediation: a test that patches the
   `10^8 / q` cap down at a q > 1,000 fixture and checks the refusal. Also state how the fold
   residual is computed. From the fold's moments (`G c - b` in standardized form) is cheap.
   The existing `kkt` streams the original rows, and run at every penalty of every fold it
   adds `K x 100` passes.
2. **Test 4's mutation is no deterministic tie-breaker.** Floating addition is commutative. With
   1 or 2 blocks the reversed sum equals the forward one in every draw. With 3 or 8 blocks it is
   lower, which is what moves the index, in 12% to 25% of draws (check 6). So at most one of the
   three block sizes can fail, and only on some fixtures. Remediation: the mutation lowers every
   other tied penalty's risk by one ulp (`np.nextafter(risk, -inf)`). The index check then fails
   on any tie fixture.
3. **Test 7's near duplicates at `1e-11` are rounding-determined.** A pair whose difference lies
   below the `1e-10` tolerance behaves like an exact duplicate. The dense screen and the screen
   on R keep different members in 7 of 300 seeds at p = 4 (check 7). Test 7 asserts equal kept
   sets on them. Remediation: assert equal kept sets only at `1e-9`. At `1e-11`, assert rank and
   span as for exact dependence, and widen the section 2.3 contract to "dependence at or below
   the tolerance".
4. **Stale text.** Section 3 still lists "duplicate digests" in `WorkingDictionary.fit` (line
   237), which contradicts section 2.3. C2's 10k x 100 row says "about 4 GB", while the rev 3
   model gives 11.9 GB (check 4). The R0 cell, "under 13 GB whole-process", then sits close to
   the guard's own 11.9 GB prediction. Remediation: remove the digests, and restate both rows
   from the model after major 1's change.
5. **M6, partly.** Test 8 still says the reference is "written out in the test". Its current
   reference calls `atmle._RLoss` (lines 175, 241 at `bcf54f01`). Name
   `tests/unit/_atmle_dense_reference.py` there. C1 says the module also holds "the `bcf54f01`
   dictionary screen", but the module has no screen (check 2). The screen also depends on
   `supported_columns`, which this row changes. State that the screen's `bcf54f01` code
   (`WorkingDictionary.fit`, `supported_columns`, `independent_columns`, `bias_columns`) is
   copied into the module.
6. **`planned_fits` and the second check.** B1's remediation asked `planned_fits` to state that
   a width-dependent check follows the learners. Section 1 item 5 and section 3 report only the
   pre-learner peak. Remediation: one sentence in `notes`, and in the `PlannedFits.peak_bytes`
   docstring, saying that a second check reads the selected widths. Test 10's second-check
   witness also needs units larger than the pre-learner prediction. Name its fixture, or the
   patched constant that makes this hold in the fast suite.
7. **Test 2(c)'s mutation margin is unstated.** With `1e-3` noise on offset-2026 columns, the
   no-Schur error is `1.2e-8` to `1.7e-8` against the `1e-9` bar (check 1), one order of margin.
   Review 2's `1e-4` noise gave `3.4e-5`. Remediation: fix the offset and noise scale in 2(c), as
   2(a) does.

### Nits

1. The grid ratio is cited at `atmle.py:270` (line 129). It is at 271.
2. Section 2's paragraph repeats itself ("inside an exactly dependent group of columns, keeps a
   rounding-determined member of an exactly dependent group") and breaks before
   "linear-remainder".
3. Tests 8 and 10 and C1 have unwrapped lines from the rev 3 edits.

## Remediation (plan rev 4)

| finding | adopted / rejected | section changed | note |
| --- | --- | --- | --- |
| major 1 | adopted | 2.2, 3, test 10, C2 | LARS gated by a fixed width (q <= 5,800) and counted only there; one problem held at a time, Gram scaled in place; test 10 forces LARS and patches `B` and `C` to 1 MiB for the tightness check; C2 requires measured <= prediction and records the ratio |
| major 2 | adopted | 1 item 5, 3 | units over `V n` rows |
| minor 1 | adopted | test 11 | fold-path refusal test; fold residual from the fold's standardized `G`, `b` |
| minor 2 | adopted | test 4 | one-ulp mutation |
| minor 3 | adopted | 2.3, test 7 | contract widened to dependence at or below the tolerance; `1e-11` pairs tested by rank and span |
| minor 4 | adopted | 3, C2 | digests removed; C2 rows restated from the model (4.8 GB) |
| minor 5 | adopted | test 8, C1 | reference modules named; the screen copied verbatim into `_atmle_dense_basis_reference.py` |
| minor 6 | adopted | 3, test 10 | `notes` and `peak_bytes` docstring name the second check; second-check fixture named |
| minor 7 | adopted | test 2(c) | offset and noise fixed |
| nits | adopted | 2, 2.1 | text and citation fixed |
