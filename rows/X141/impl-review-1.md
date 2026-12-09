# X141 part 1, implementation review 1

Commit read: cleverly-tmle `claude/project-thread-dy0om6` at `ed2674ed` against base `bcf54f01`
(`git diff bcf54f01 ed2674ed`, 12 files). Plan read: `plan.md` rev 8, sections 1-4, and
`solver-plan-fable.md`.

**Verdict: changes requested.** No blocker. The moment algebra, the solver and the streamed
dictionary are correct as far as I could test them. The Schur-corrected `G` and `b`, the
coefficient back-transform, the Newton direction and line search, the refinement contraction,
the LARS interpolation, the support counts and the bias-factor column order all check out by
derivation and against the verbatim `bcf54f01` copies (which are AST-identical to the base). The
memory guard's prediction is not an upper bound at the default block size. Two of the plan's
mutation controls are not real: the code mutation they stand for passes the tests.

Counts: blocker 0, major 3, minor 6, nit 4.

Targeted tests run: `pytest -q -n 4 tests/unit/test_atmle_streamed.py
tests/unit/test_atmle_selection_equivalence.py tests/unit/test_atmle_engine.py
tests/unit/test_planned_fits.py`: 389 passed in 181 s. The new guard tests take 51 s, 48 s, 43 s
and 29 s, which is inside `unit_seconds`. Probes are in
`/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/implreview1/`.

## Major

### M1. The selection's predicted peak is 2.5 times too low when the row blocks dominate

`src/cleverly/estimators/atmle.py:2937-2972` (`_dictionary_bytes`, `_lasso_bytes`) and
`src/cleverly/estimators/_working_basis.py:660`.

**Failure scenario.** Take a default fit with n = 150,000 and p = 6, or any fit whose dictionary
has at most about 2,000 columns and whose selection has enough rows to fill a 32 MiB block. The
guard predicts 96.6 MiB. One selection then peaks at 240 MiB. A
`runtime.max_memory_bytes` of 128 MiB is admitted, and the fit then needs almost twice that
budget. The plan states that "each prediction is an upper bound by design". The refusal text also
says the prediction may exceed the true peak, never that it may fall short.

**Evidence.** `probe_block_peak.py` measures `_select` with tracemalloc inside a real
`fit_adaptive_tmle` (cv, 3 folds) and reads the figure the guard checked:

| n | p | kept phi / psi | predicted | measured | ratio |
| --- | --- | --- | --- | --- | --- |
| 400,000 | 2 | 14 / 28 | 96.0 MiB | 241.0 MiB | 2.51 |
| 150,000 | 6 | 52 / 104 | 96.6 MiB | 240.4 MiB | 2.49 |

`probe_stage_peak.py` splits the stages at n = 400,000, p = 2:

| stage | predicted | measured |
| --- | --- | --- |
| `WorkingDictionary.fit` | 64 MiB (`2 B`) | 115.6 MiB |
| `_RLoss` build | 96 MiB (`B + C`) | 236.3 MiB |

The model counts one block `B` in the lasso phase and two in the dictionary phase. Each pass
actually holds several block-sized temporaries at once:

- In `_RLoss.__init__`: the built block, `fixed @ projection`, `centred`, `weighted`,
  `penalized - mean` and its square, and `penalized[informative]`.
- In the `_Columns` build: `dictionary.psi`'s `out`, plus the raw block and its
  `_with_constant` copy inside `phi`.

The selection-equivalence test's own docstring records this ("in one block, the block's
temporaries stand in for the dense copies (5.3 measured)"). The tightness test
`test_the_selection_peak_is_within_its_prediction` (`tests/unit/test_atmle_streamed.py:532`)
patches `B` and `C` to 1 MiB (`_small_buffers`, line 483), so no test checks the block terms.

A related point is in `_arm_factors`. `factors[t] = r[: min(r.shape)]` (`_working_basis.py:660`)
is a view, so each arm factor keeps its whole `(q + block rows) x q` trapezoid alive. With
`WorkingBasis().fit` on 3,000 rows, the factor is `(22, 22)` and its base is `(1506, 22)`. The
"trimmed TSQR factors" commit therefore trims the shape but not the memory.
`test_the_arm_factors_do_not_grow_with_the_rows` (line 661) checks `factor.shape` and so cannot
see the difference.

**Remediation.**

1. Count the block temporaries the code actually holds. From the figures above, that is about
   `7 B` in the lasso phase and `4 B` in the dictionary phase, or fewer if the passes are
   rewritten to reuse buffers.
2. Copy the trimmed factor: `r[:k].copy()`, or `np.array(r[:k])`.
3. Add a tightness case at the default `B` and `C`, with a narrow dictionary and enough rows to
   fill a block: n of about 150,000 with p = 2 to 6, which takes under a minute on the selection
   alone. Assert that the measured peak is at most the prediction.
4. Make the arm-factor test check `factor.base is None or factor.base.nbytes == factor.nbytes`.

### M2. The per-arm centring test cannot fail under global centring

`tests/unit/test_atmle_streamed.py:160-174` (`test_the_arm_offsets_are_centred_per_arm`).

**Failure scenario.** Mutate the code's pass 2 so that a k = 2 problem centres on the global
weighted mean rather than on the span of `[m, mA]`, keeping the exact Schur correction. This is
the review-1 mutation that plan test 2(b) requires to fail. The test still passes.

**Evidence.** `probe_centring_mutation.py` and `probe_centring_entry.py` run this mutant
(`mut/atmle_mut.py`, which replaces `fixed @ projection` with `mean`) on the test's own fixture,
`_offset_problem(5, 400, 2, 1e-3)`:

| quantity | shipped | mutant | test bound |
| --- | --- | --- | --- |
| `G` norm-relative error | — | 9.8e-16 | 1e-9 |
| `b` norm-relative error | — | 2.5e-15 | 1e-9 |
| entrywise error on the offset column's diagonal | 0 | 1.39e-3 | — |

The offset column's standardized diagonal is `5.1e-13`, while the other entries are about 1. A
Frobenius-relative tolerance therefore cannot see that entry at all.

The test's "mutation control" builds a different matrix: globally centred columns with no
partialling-out of `A`. That matrix is wrong by O(1) for reasons unrelated to centring, so it
witnesses nothing about the shipped algebra.

**Remediation.**

1. Compare the offset column's entries relative to themselves, for example
   `abs(diag(new) - diag(exact)) / diag(exact) < 1e-9` and the same for that column's `b` entry.
   Alternatively, compare unscaled Schur moments relative to their own diagonal.
2. Replace the control with the code's own algebra under global centring plus the Schur
   correction. It should fail with about 1e-3 on that entry.

### M3. A wrong bias-factor assembly passes every test

`src/cleverly/estimators/_working_basis.py:510-521` (the in-place fill of `bias_factor`), with the
tests at `tests/unit/test_atmle_streamed.py:368` and `:416`.

**Failure scenario.** Change line 521 so that the `A * phi` columns are filled from the control
factor in the top rows, `bias_factor[:top, ~plain] = control[:, order[~plain] - q]`. This puts
the arm products on the wrong arm, and is the kind of mask or block error CLAUDE.md asks a
mutation control to catch. All tests still pass, for two reasons:

- `test_the_screen_keeps_the_dense_columns` uses continuous normal covariates. Every supported
  bias column is then independent, so `independent_columns` keeps all of them whatever the
  factor holds.
- `test_the_assembled_bias_factor_has_the_bias_gram` checks a block matrix that the test
  assembles itself with `np.block`. It never calls the code's assembly, so its "mutation" is not
  a mutation of the code.

**Evidence.** `probe_assembly_mutation.py` runs the mutant (`mut/wb_mut.py`) against the dense
`bcf54f01` basis:

| fixture | shipped vs dense | mutant vs dense |
| --- | --- | --- |
| the existing test's fixture | — | `psi_keep` equal on 10 of 10 seeds |
| `W1 = W0` on treated rows only, so `A*W1` duplicates `A*W0`; `WorkingBasis(interactions=False)`, n = 300 | `psi_keep` equal | `psi_keep` differs |

The arm-dependent fixture catches the mutant. The order permutation and the `plain` mask are
similarly unwitnessed.

**Remediation.**

1. Add arm-dependent dependence fixtures to the kept-set comparison against the dense basis:
   - a covariate equal to another on one arm only;
   - a one-hot group present in one arm;
   - the controls-only case, and the case where the bias rows are a strict subset of the
     selection rows (the `else` branch at line 498, which no caller reaches today).
2. Test the code's factor directly. `_with_constant` and `bias_columns` give the dense bias
   columns, so compare `bias_factor.T @ bias_factor` against `psi.T @ psi` at `psi_supported`,
   through a small seam such as a helper that returns the factor.

## Minor

### m1. The risk-tie mutation control is a tautology

`tests/unit/test_atmle_streamed.py:236`.

`test_a_tie_split_by_one_ulp_moves_the_choice` lowers the test's own copy of `risk` by one ulp
and checks that `argmin` moves. No code under test runs after the mutation. The real hazard is a
kernel that scores identical vectors unequally (the plan's batched `(rows, q) @ (q, 100)`
product). Removing the deduplication in `_held_out_loss` would not fail either test, because the
per-vector `gemv` is deterministic.

Remediation: drop the tautology and state it as a nonzero witness instead. Assert that the tied
fixture has at least two exact ties produced by `_held_out_loss` itself. If wanted, also
monkeypatch `_held_out_loss` with a variant that perturbs each non-first duplicate, and show
that the chosen index moves.

### m2. The renamed near-duplicate cost guard no longer measures the fallback's work

`tests/unit/test_atmle_engine.py:262`.

The test still counts `np.linalg.lstsq` calls (`solves <= 10`), but `_newton` works by Cholesky
factorizations. `probe_duplicate_cost.py` shows:

| noise | `lstsq` calls | `cho_factor` calls | path |
| --- | --- | --- | --- |
| 1e-6 | 0 | 27 | — |
| 1e-8 | 3 | 127 | the last resort |

A regression that ran all `60 x 50` Newton steps would pass. The threshold was not lowered, but
the counted quantity no longer bounds the cost the test was written for.

Remediation: count `scipy.linalg.cho_factor` calls as well, with a bound near the measured 127.
Optionally also assert that the 1e-8 case reaches `_support_solution`.

### m3. Plan test 9 is only partly implemented

`tests/unit/test_atmle_selection_equivalence.py:322`.

The end-to-end comparison runs on one 600-row, two-covariate frame. It swaps only
`select_working_model`, not the dictionary. No fit on the fixtures of `test_atmle_engine.py` or
`test_atmle_workflow.py` compares the TSQR screen and streamed `phi`/`psi` against the dense
dictionary, so finding M3's class of defect is also invisible end to end.

Remediation: as the plan states, also monkeypatch `WorkingDictionary` to the dense reference, and
run the engine and workflow fixtures.

### m4. `Selection.inexact` and `worst` have no witness

`atmle.py:465-468` and `1211-1234`.

No test reads either field. A mutation that never increments `inexact`, or that drops the
fold-path contribution at line 1211, passes.

Remediation: a fixture with the slack patched tighter than the solver reaches, but inside the
tolerance, asserting `inexact > 0` and `0 < worst <= 1`. Optionally also assert that the fold
problems contribute.

### m5. The refusal for unguarded fits still omits adaptive TMLE

`src/cleverly/methods.py:1445`.

`memory_budget_refusal` says `max_memory_bytes=` is the budget of "the LTMLE, SDR and IPSI fits
and of the continuous-time TMLE". Plan section 3 adds adaptive TMLE to that list. Other engines
raising this refusal now misstate where the setting applies. This is a code string, not a docs
page.

### m6. The units-phase refusal names no alternative

`atmle.py:2873-2882`.

Plan section 1 item 5 says that when the second check refuses, "its text names the selected
widths and the same alternatives". The call passes no `alternative=`, so the user sees only
"Pass max_memory_bytes=".

## Nits

- **n1** (`atmle.py:3097-3104`). The alternative tells the user to pass
  `working_basis=WorkingBasis(interactions=False)`, but its figures are computed with the user's
  `n_knots`. It names the method field `working_basis=`, while `fit_adaptive_tmle` takes
  `basis=`.
- **n2** (`atmle.py:3098-3100`). `check_selection_budget` fits the cheaper basis once per
  selection on every default fit, even when the budget holds. Compute it only once the
  prediction is known to exceed the budget.
- **n3** (`atmle.py:1046-1050`). The `lasso_solutions` docstring still describes the
  coordinate-descent fallback.
- **n4** (`atmle.py:523-525` against `:554`). The `_LARS_STEPS_PER_COLUMN` comment says penalties
  below an early-stopped path's last knot start from the previous solution. The `_lars_starts`
  docstring says they start from that knot. The code scores both and takes the better one, so
  one sentence should say that.

## Checked and found correct

- **`_RLoss` algebra.** In pass 2, `weighted = m (phi_u - Phi_k P)` with
  `P = (R'R)^-1 X_k' x_u`. The Schur correction is `moments - cross' (R'R)^-1 cross`. The `b`
  correction is `linear - cross' (R'R)^-1 X_k' r`. The coefficients are
  `b_k = (R'R)^-1 (X_k' r - X_k' x_u b_u)` from the uncentred pass-1 products. `cho_solve` on the
  signed `R` from `np.linalg.qr` is valid. The scales, the constant-column rule, `lambda_max` and
  the grid are the dense formulas. The k = 1 response-correction control is a real code-algebra
  mutation.
- **`select_working_model`.** It releases the full problem and rebuilds it. Fold problems stream
  their own rows. Held-out risk deduplicates per fold and adds the folds in the same order. The
  final KKT is streamed on the original columns. `inexact` and `worst` aggregate over the folds
  and the final path.
- **The solver.**
  - `_segment_values`: base, slope `g'd` and curvature `d'G_AA d` are right, because `c` is zero
    off `A`.
  - Chunked argmin keeps the earliest tie.
  - `_newton`: the Woodbury direction solves `(G + sigma G_{:J} G_{J:}) delta = -G w` exactly, the
    Armijo slope is `w'G delta`, and `x+ = p` at the inner optimum.
  - `_refine` contracts by `1/(1 + sigma mu)`.
  - The `_lars_starts` interpolation indices are right.
  - The LARS gate is the guard's `lars_columns` on pre-screen widths in both places.
  - `thread_limit(1)` restores the pools (tested).
- **`WorkingDictionary.fit`.** The support counts reproduce `supported_columns` for both arms
  and for controls only. The bias column order `[0, q, 1..q-1, q+1..2q-1]` is right.
  `searchsorted(phi_supported, phi_keep)` is right. Releases happen before the bias screen.
- **`phi`/`psi`.** Both slice by `keep[columns]` correctly.
- **Shared-test edits.** The `test_atmle_engine.py` and `_atmle_laws.py` edits are mechanical:
  the `_newton` rename, the signature passthrough of `lars_columns` and `fitted=`, and
  `np.asarray` on `_Columns`. None lowers a threshold. m2 is the one whose counted quantity no
  longer matches its purpose.
- **Removed tests.** The three removed selection-equivalence tests are the ones plan test 8
  names.

## Remediation

| finding | change | commit | status |
| --- | --- | --- | --- |

## Remediation (code `72027013`, `a2564029`)

| finding | fix |
| --- | --- |
| M1 | Block passes hold one temporary at a time and release each block before the next is built (`_Columns.blocks` drops its reference after the yield; pass 1 reads the informative rows with `where=` reductions; pass 2 reuses one buffer, using `(fixed*m)'(centred*m)` for the cross term; `kkt` scales the block in place). `phi` and `psi` build in quarter blocks (`_BUILD_SHARE`) and write into their output with `np.take(out=)`. The arm factors come from LAPACK `geqrf` in place and are copied (`np.triu`), and a bias-row subset is read per block, not copied whole. The guard now counts `_BLOCK_COPIES = 3` blocks of `min(B, 8 rows width)`, the selection rows' copy of `W` and 12 vectors over them, and the lasso phase as the maximum of its stages (build, feature-sign with segment points, LARS). Measured inside real fits against the new prediction: 400k x 2 0.78, 150k x 6 0.83, 40k x 20 0.79, 200k x 8 (duplicated covariates) 0.82, 60k x 16 (duplicated) 0.81, 3000 x 30 0.40 (the LARS term, an upper bound). New test `test_the_block_terms_of_the_prediction_hold_at_the_default_blocks` (150,000 x 4, shipped blocks, both bounds); the arm-factor test checks the factor owns its memory. |
| M2 | `test_the_arm_offsets_are_centred_per_arm` checks the offset column's diagonal and row entrywise against themselves (0 and 2e-16 shipped); the mutation control is the code's own algebra and Schur correction after global centring (1.7e-3 on that entry), beside the same algebra with span centring (2e-16). |
| M3 | The assembly is a seam, `_bias_factor`, tested directly against `bias_columns` (all columns and a subset dropping a plain and an `A` column; controls-only too) with a wrong-arm control. `test_arm_dependent_dictionaries_screen_as_the_dense_basis` covers a covariate equal to another on the treated arm, a level absent from one arm, controls-only, and a bias-row subset (rank and span on the bias rows, per plan section 5's contract); `test_the_arm_dependent_fixture_sees_a_wrong_arm_assembly` monkeypatches the seam to fill the products from the control factor and fails the comparison. |
| m1 | The tautology is replaced by `test_the_scoring_of_identical_solutions_decides_the_tie`: `_held_out_loss` patched to score repeated vectors one ulp apart moves the chosen index. |
| m2 | The near-duplicate guard also counts `scipy.linalg.cho_factor` calls (at most 200; 27 and 127 measured). |
| m3 | The public comparison swaps both `select_working_model` and the dictionary for the dense reference (a shim gives the dense dictionary the candidate's `fitted=` and column-subset calls), on three frames: continuous, arm-dependent with a three-level covariate, controls-only; cv and pooled. The engine and workflow fixtures are left to C1, which runs the dense reference inside every replicate of both registered studies. |
| m4 | Already covered at `38ea2fd0` (`test_solutions_accepted_outside_the_slack_are_recorded`). |
| m5 | `memory_budget_refusal` names adaptive TMLE among the guarded fits. |
| m6 | The units refusal names `cleverly.WorkingBasis(interactions=False)`. |
| nits | The alternative is built by `clone(basis).set_params(interactions=False)` (keeps `n_knots`), names `working_basis=` and `basis=`, and is fitted only when the check refuses; `lasso_solutions` and the `_LARS_STEPS_PER_COLUMN` comment are corrected. |

X154's guard review (`impl-review-X154.md`) is fixed in the same commits: `WorkingBasis` is exported as
`cleverly.WorkingBasis` with an API entry and an example, sizes print in GiB above 1 GiB, and the
additive basis is fitted only for a refusal. Its F2 information (976 s library time on the
additive basis at 10,000 x 100) led to `a2564029`: the active block's Cholesky factor is kept across
feature-sign steps and penalties (the plan's first remedy for a missed run-time cell), one selection
199 s to 65 s on that cell; C2 adds 10,000 and 100,000 x 100 additive cells.
