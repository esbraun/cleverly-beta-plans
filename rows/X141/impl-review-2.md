# X141 part 1, implementation review 2

Commit read: cleverly-tmle `claude/project-thread-dy0om6` at `0040fc95`. The base is `bcf54f01`,
and review 1 read `ed2674ed`. The new code read is `git diff ed2674ed..0040fc95 -- src tests`.
Plan read: `plan.md` rev 9 (sections 1, 3 and 5), `impl-review-1.md` with its Remediation
section, and `impl-review-X154.md` from plans branch `claude/project-thread-0lvstd`.

The branch moved during this review, to `9b80f5f7`. The three new commits change `src` only in
docstrings. They rewrite `tests/canonical/atmle_equivalence.py` and add
`tests/unit/test_atmle_equivalence_hook.py`. The hook findings below are against `0040fc95`,
and each one says what `9b80f5f7` changes.

**Verdict: changes requested.**

Counts: blocker 0, major 2, minor 3, nit 1.

Every review-1 finding and every X154 guard item is fixed. I checked each fix with a probe or a
mutation, not by reading the remediation table. The prediction is an upper bound in every
configuration I measured at the shipped code: 25 configurations, ratios from 0.35 to 0.90.

The kept Cholesky factor is correct. On 40 near-collinear problems it gave the same selections as
the dense LU path, with coefficients within 6.2e-15. The C1 hook is read-only: five study
scenarios gave rows identical to the unhooked fit, apart from the timing columns.

The two majors are these:

- One fast-suite test fails. It has failed since `49297c57`.
- Two terms of the byte guard are needed for the upper bound, but no test fails when either one
  is removed.

Tests run:

| command | result |
| --- | --- |
| `pytest -q -n 3 tests/unit/test_atmle_streamed.py tests/unit/test_atmle_selection_equivalence.py tests/unit/test_atmle_engine.py tests/unit/test_atmle_exact.py` | 234 passed, 117 s |
| `test_docs_map`, `test_documentation_api`, `test_memory_budget`, `test_planned_fits`, `test_study_provenance`, `test_test_tiers`, `test_atmle_workflow` | 863 passed |
| `test_curve_assessment`, `test_assessment_cache_budget`, `test_atmle_refusals`, `test_method_engine_options`, `test_atmle_equivalence_hook` | 279 passed, **1 failed** (finding J1) |

Probes and mutants are in
`/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/implreview2/`:

| file | what it does |
| --- | --- |
| `peak.py` | the tracemalloc peak of `_select` inside a real fit, against the guard's figure |
| `mutate.py` | applies one mutation to a scratch copy of the tree and runs the named tests |
| `factor_probe.py` | the kept factor against the dense LU path |
| `search_peak.py` | the memory of the feature-sign phase with the kept factor |
| `hook_readonly.py` | the hooked study fit against the unhooked one |

## Major

### J1. One fast-suite test fails, `test_every_direct_fit_is_classified`

The test is `tests/unit/test_assessment_cache_budget.py:1094`. It reads the `_DIRECT_FITS` entry
for `estimators/atmle.py` at line 1039, which still declares 1 direct fit.

**Failure scenario.** The fast suite (`pytest -q -n auto --dist loadgroup`) fails on every
interpreter, so CI fails. The test counts the `.fit(` lines in `src`:

- `estimators/atmle.py` now has 2. `_fitted_basis` (`atmle.py:3227`,
  `clone(chosen).fit(covariates)`) adds the second, beside `WorkingDictionary.fit(` at `:3428`.
- The declaration still says `(1, "fit time")`.

**Evidence.**

- The assertion fails with `{'estimators/atmle.py': 2} != {'estimators/atmle.py': 1}`.
- `git show <c>:src/cleverly/estimators/atmle.py | grep -c '\.fit('` gives 1 at `bcf54f01` and 2
  at `ed2674ed`, `72027013` and `0040fc95`.
- `git log -S` dates the second fit to `49297c57`, the guard WIP commit.
- Review 1 did not run this module.

**Remediation.** Classify the new fit in `_DIRECT_FITS`: the count becomes 2, with a reason such
as "fit time; the selection guard fits the working basis, a transformer of W, before any
learner". Then run the fast suite once before the handoff, as CLAUDE.md asks.

### J2. Two terms of the guard's bound have no witness: `_ROW_VECTORS` and `_BUILD_SHARE`

The terms are `src/cleverly/estimators/atmle.py:3124` (`_ROW_VECTORS = 12`) and
`src/cleverly/estimators/_working_basis.py:651` (`_BUILD_SHARE = 4`). The tests are
`tests/unit/test_atmle_streamed.py:703` and `:714`.

**Failure scenario.** Either constant can be dropped, and every targeted test still passes. A
dropped constant breaks the contract that the prediction is an upper bound:

- With `_ROW_VECTORS = 0`, a narrow dictionary with many rows peaks above the prediction.
- With `_BUILD_SHARE = 1` (phi and psi built in whole blocks, as before the M1 fix), a
  controls-only fit on a dictionary of about 200 raw columns peaks above the prediction.

The only test at the shipped blocks, `test_the_block_terms_of_the_prediction_hold_at_the_default_blocks`,
uses 150,000 rows by 4 covariates. That fixture has a margin of 0.72, so it sees neither term.

**Evidence.** Mutants run by `mutate.py` against the two tightness tests, and measured inside a
real fit by `peak.py` (cv, 3 folds, shipped 32 MiB blocks):

| mutant | tests | fixture | predicted | measured | ratio |
| --- | --- | --- | --- | --- | --- |
| shipped | — | 600,000 x 2, cv | 138.8 MiB | 115.0 MiB | 0.83 |
| `_ROW_VECTORS = 0` | both pass | 600,000 x 2, cv | 102.1 MiB | 115.0 MiB | **1.13** |
| shipped | — | 60,000 x 20 rare binary, controls only | 110.0 MiB | 92.7 MiB | 0.84 |
| `_BUILD_SHARE = 1` | both pass | same | 110.0 MiB | 111.4 MiB | **1.01** |
| `_BUILD_SHARE = 1` | — | 150,000 x 4 (the test's fixture) | 108.2 MiB | 98.2 MiB | 0.91 |
| `_BLOCK_COPIES = 2` | killed | 150,000 x 4 | — | — | — |

**Remediation.** Add two fixtures to the default-block tightness test (or a parametrization).
Each takes about 20 s.

1. A narrow dictionary on many rows, so that the row arrays are a large share of the
   prediction: n = 600,000 with p = 2, cv. Under `_small_buffers` the row term dominates at a
   smaller n, about 100,000 x 2.
2. A controls-only fit whose dictionary is about 200 raw columns wide, such as rare binary
   covariates at n = 60,000 with p = 20.

Assert `peak <= prediction` on both. Then confirm that each mutant above fails.

## Minor

### m1. Three changes in `_ActiveCholesky` and its caller have no witness

The code is `atmle.py:825-941` and `:1039-1052`. The tests are `test_atmle_streamed.py:1023-1085`.

`mutate.py` ran 13 mutants, first against the section 14 tests and the segment test, then
against all four targeted modules for the survivors. Nine were killed:

- skip the Givens rotations;
- delete the wrong column;
- take the identity column order in `order`;
- drop the off-diagonal column in `_add`;
- solve with one triangle only;
- drop the factor's index map in `curvature`;
- drop the pivot check in `_add`;
- zero the last coefficient in `_gradient`'s whole-product branch;
- the review-1 mutants of M2 and M3, rewritten for the new code, and two of psi's raw-column
  and arm maps.

These survive all 234 tests:

- **The refresh.** `REFRESH = 10**9` passes, and so does dropping `self.updates += changed`.
  The test comment at `:1040` says the sequence goes "past REFRESH updates", but
  `factor_probe.py` counts at most 8 updates between refactors, against a `REFRESH` of 64.
  Rounding growth over long update runs is therefore never exercised.
- **The dense-path curvature.** `float(direction @ direction)` passes in place of
  `direction @ (sub @ direction)` at `:1052`, which is the curvature used when `follow()`
  returns `False`. The fresh-LU comparison test (`:1066`) cannot see it. The search still
  converges, and the wrong segment values only change which point each step takes. This
  computation moved out of `_segment_values` in this diff, so it is a change with no witness.
- **The refactor pivot check.** `and True` passes in place of the check at `:858`. No test
  refactors a dependent active set: `test_a_dependent_entering_column...` reaches the
  dependency only through `_add`.

**Remediation.**

1. Drive the factor through more than 64 random enter and leave updates, and assert that it
   refactors (patch `_refactor` to count calls). Assert also that the solve stays within 1e-10.
2. In a path with `follow` forced to `False`, check each segment value against
   `_lasso_objective`, for example by wrapping `_segment_values`.
3. Call `follow` on a fresh factor with an active set that contains the dependent column, so the
   call goes through `_refactor`. Assert that it returns `False`.

### m2. The refusal says the prediction exceeds the peak by at most 1.5 times; it can be 2.6 times

The code is `atmle.py:3292-3347` (`check_selection_budget`, `factor=_BUDGET_FACTOR`), with the
text built in `utils/memory.py:292`.

**Failure scenario.** The user reads "The prediction may exceed the true peak by up to a factor
of 1.5". On a wide dictionary whose screens drop most columns, the prediction is about 2.6
times the measured peak. A user who sets a budget just under the prediction, trusting the 1.5,
is refused although the fit needs less than half of it.

This follows from the design, which predicts from the pre-screen widths. The plan only claims
tightness where every term is exercised. The sentence in the refusal is still false.

**Evidence.** `peak.py` at the shipped blocks, cv:

| fixture | kept phi / raw phi | predicted | measured | ratio |
| --- | --- | --- | --- | --- |
| 3,000 x 30, collinear copies of one covariate | 8 / 616 | 86.7 MiB | 33.6 MiB | 0.39 |
| 3,000 x 30, rare binary | 138 / 471 | 56.1 MiB | 21.9 MiB | 0.39 |

**Remediation.** For this check, word the factor as a bound before the screens. For example:
"the prediction counts the dictionary's columns before its screens drop unsupported and
collinear ones, so it can exceed the true peak by more where many are dropped". Alternatively,
pass no factor sentence for this check.

### m3. The C1 hook at `0040fc95`: four defects, now fixed; one plan requirement still missing

The file is `tests/canonical/atmle_equivalence.py`.

The hook installs in every worker and reaches every selection and dictionary call inside a
replicate:

- `partial(_primary, ...)` reads the replaced `_primary` in the parent, and the
  `HookedPrimary` instance pickles by reference.
- The K2 mutation saves and restores the hooked function.
- `hook_readonly.py` ran scenarios a0, e1 (K2), a3_pi (K3), f1a (pooled) and h2_pooled (K5) at
  n = 4,000, unhooked and then hooked. Every row field was identical except `fit_seconds` and
  `truth_seconds`. The 3 to 30 calls per replicate all matched.

`0040fc95` has these defects:

1. **Restarts.** `records` kept the line that came last in the order the files sort by pid
   string, not the latest line written. A rerun in pid `10234.jsonl` therefore lost to a stale
   record in `9876.jsonl`.
2. **Candidate errors.** A replicate whose candidate raised had no record of that call, and its
   `match` was `True` whenever its other calls matched. `replicates_mismatched` left it out.
3. **Completeness.** `summarize` never compared the number of replicates against the declared
   count.
4. **Values and timing.** The rule compared only the kept-column sets, not the values of `phi`
   and `psi`. The timing columns silently included the reference's seconds, about twice
   `fit_seconds` (measured).

`9b80f5f7` fixes all four, by reading:

- `written_ns` with conflict reporting;
- `line_matches` requires no error, and candidate refusals are compared against the reference's;
- `expected_replicates` and `complete`;
- a values comparison, and a run-log note giving the reference's seconds.

The tests are in `test_atmle_equivalence_hook.py`.

Still missing at `9b80f5f7`:

- Plan section 5 says "the run checks that the hooked and unhooked first replicate of each
  scenario give identical artifacts". Nothing in the hook does this. The probe above is evidence
  that the hook is read-only, but the run should record that check itself.
- The plan says "the study's manifest records the hook module's hash". The hash goes to
  `run.log` through `RUN_NOTES`, not to `manifest.json`.

**Remediation.** In `run`, fit the first replicate of each scenario unhooked as well, and write
the comparison to the record directory, excluding `fit_seconds`, `truth_seconds` and
`cell_seconds`. Alternatively, amend the plan to accept the probe and the run log.

## Nit

- **n1** (`atmle.py:1062` with `:981-985`). The chunk now gives the points and their absolute
  values `_SEGMENT_BYTES` together. The `crossing == t` boolean mask adds another sixteenth, so a
  chunk holds about 1.06 `C`, against the `min(C, 16 (q + 1) q)` the guard counts. This is
  negligible beside `5 q^2`.

## Review-1 and X154 items, checked

| item | check | result |
| --- | --- | --- |
| M1 bound at default blocks | `peak.py`, 25 configurations | Shipped blocks: ratios 0.72 to 0.90 over cv and pooled, both arms and controls only, the default and additive bases, duplicated, collinear and rare-binary covariates, n from 3,000 to 600,000. Small buffers (`B = C = 1 MiB`, or `B = 4 MiB`): ratios 0.35 to 0.81, including 4,000 x 40 (raw phi 1,021) at 0.77. No overshoot. |
| M1 arm factor owns its memory | `np.triu(qr[:k])` copy; mutation without `triu` | killed |
| M1 `_BLOCK_COPIES` | mutation to 2 | killed by the default-block test |
| M2 per-arm centring | code mutant: `weighted = penalized - mean`, with the Schur correction kept | killed |
| M3 bias assembly | code mutants: wrong-arm fill of the top rows; `plain = order <= q`; reversed bias-row subset | all killed |
| psi's in-place build | mutants: no arm product; carries swapped; raw map shifted | all killed |
| m1 tie | test patches `_held_out_loss` to score duplicates one ulp apart | real code path, moves the index |
| m2 near-duplicate cost | the test counts `cho_factor` calls, `0 < factors <= 200` | present |
| m3 public fit | the dense dictionary and selection swapped together, on three frames, cv and pooled | present, passes |
| m4 | `test_solutions_accepted_outside_the_slack_are_recorded` | present |
| m5 / m6 / nits | `memory_budget_refusal` names adaptive TMLE; the units refusal names `cleverly.WorkingBasis(interactions=False)`; the alternative keeps `n_knots` (probe: `WorkingBasis(interactions=False, n_knots=3)`) and names `working_basis=` and `basis=` | fixed |
| X154 1 export | `cleverly.WorkingBasis`, API entry, example (`test_documentation_api` passes) | fixed |
| X154 2 GiB | `check_memory_budget` prints GiB at 1 GiB and above; the shared guard tests run pass | fixed |
| X154 3 lazy alternative | probe: `selection_budget` called once on a passing check, twice on a refusal | fixed |

## Checked and found correct

- **`_ActiveCholesky` algebra.**
  - `_add` solves `R' c = G[idx, j]` (`trans="T"`). The pivot `G_jj - c'c` makes
    `[[R, c], [0, sqrt(pivot)]]` the factor of the bordered block.
  - `_remove` deletes column `p`. The rotation of rows `(k, k+1)` from column `k` on zeroes the
    subdiagonal, because rows `k` and `k+1` are zero left of `k` once the earlier rotations are
    done. The rotations are orthogonal, so `R'R` is kept, and the zero last row is dropped.
  - `follow` removes in reverse position order, so the earlier positions stay valid.
  - `order` is `searchsorted(active, index)`, and `active` is sorted (`flatnonzero`).
  - `solve` and `curvature` permute to the factor's order and back.
  - A failed `_add` leaves `valid=False`, and the next `follow` refactors from scratch. In
    between, the caller uses the dense `sub`, its LU solve and `sub`'s curvature.
  - The Gram is not changed in place during a path: `_shifted_factor` copies, and
    `lars_path_gram` runs with `copy_Gram=True`.
  - `factor_probe.py` ran 40 cv selections on near-collinear designs: 300 rows, 41 columns of
    rank 10 plus noise from 1e-7 to 1e-3. It recorded 3 dense fallbacks. Selected sets and
    penalties were identical to a path with `follow` forced to `False`, and the largest
    coefficient gap was 6.2e-15.
  - `search_peak.py` shows that the kept factor adds no memory the guard misses. Feature-sign
    paths at q = 800, including 26 Newton fallbacks, peak at 0.05 to 0.34 of the searching term
    less the Gram.
- **`_gradient`'s whole product** gives the same value, and the mutant was killed.
- **`_segment_values`** takes the curvature from the factor or from `sub`; both are `d' G_AA d`.
- **psi's raw-column map** `[0, 0, 1..q-1, 1..q-1]` with `carries` `[F, T, F.., T..]` is
  `bias_columns(phi)[:, keep]`, because `phi`'s column 0 is the constant.
- **`_r_in_place`.** It queries the workspace, then runs `geqrf` in place, and the upper triangle
  is copied out.
- **`_blocks(rows=)`** reads the bias-row subset a block at a time, with `treated` given on those
  rows.
- **Shared-test edits.** The `test_atmle_engine.py` changes are a `_stalled` signature
  passthrough and an added factor count. The selection-equivalence changes add the dense
  dictionary and two frames. No threshold is lowered and no assertion is removed.

## Remediation

| finding | change |
| --- | --- |
| J1 | `_DIRECT_FITS` counts 2 direct fits in `estimators/atmle.py` (the dictionary fit and `_fitted_basis`); `test_assessment_cache_budget.py` passes (73). |
| J2 | `_ROW_VECTORS`: `test_the_row_arrays_of_the_prediction_hold_on_long_narrow_data` (100,000 x 2 at 4 MiB blocks, about 8 s; ratio 0.86, 1.27 with `_ROW_VECTORS = 0`). `_BUILD_SHARE`: `test_building_the_dictionary_holds_at_most_one_block_beside_its_output`, controls-only and not, 60,000 x 20 rare binary at the shipped blocks: `phi`'s and `psi`'s temporaries beside their output stay within one block (16.8 MiB of 32; 66.9 MiB with a share of 1). Both fail with the mutations. |
| m1 | `test_the_active_factor_is_refactored_after_refresh_updates` (74 single additions; the count never passes `REFRESH` and resets), `test_a_nearly_dependent_block_is_not_factored_from_scratch` (a column `1e-7` off a sum of two: Cholesky succeeds with squared pivot `2.7e-15` relative), `test_the_dense_step_uses_the_curvature_of_the_active_block` (spies the curvature the line search reads on the dense path). Each fails with its mutant. The old test's comment no longer claims a refresh. |
| m2 | `check_memory_budget` takes an `excess=` sentence; the selection checks state that the prediction is computed at the pre-screen widths, so it may exceed the peak by up to 1.5 times when the screens keep most columns and by more when they drop most. |
| m3 | Fixed by `9b80f5f7` (C1 design review 1). The hooked-vs-unhooked check is now run in the row thread (plan section 5); the plan says the note goes to `run.log`. |
| n1 | Accepted: 6% over `_SEGMENT_BYTES` per chunk, within the `_BLOCK_COPIES` margin. |
