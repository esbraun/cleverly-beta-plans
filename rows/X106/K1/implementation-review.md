# X106 part K1a implementation review

Reviewed: `git diff origin/main HEAD` in `/tmp/claude-0/wt/cand` (branch
`claude/project-thread-bhbvsj`, one commit `04358dd4 Build counterfactual designs per fold instead
of holding them whole`, on `origin/main` `5d34744c`), against comparison-plan.md rev 3 (K1a
sections) and design reviews 1-2. Independent Opus-medium review, 2026-11-18. No code edited.

## Verdict

**READY.** No correctness or equivalence defect found. Add the roadmap line (1) when the PR is
assembled, as NEXT.md step 3 already plans. Findings 2-6 are test-strength gaps and nits, none
blocking.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 0 |
| minor | 2 |
| nit | 4 |

## What was checked

- **Evidence is for this code.** The acceptance runs record candidate head `10b4e9e0` against
  base `b2cc2573`. The branch has since been rebased to `04358dd4`. The `+/-` lines of
  `git diff b2cc2573 10b4e9e0` and `git diff origin/main HEAD` over `src/` and the test file are
  identical, and `git diff b2cc2573 origin/main` does not touch `causal_data.py` or `_nuisance.py`.
  M1-M4, T1, T2 and S therefore measure the reviewed code.
- **Values.** `_counterfactual_blocks` is the old body of `counterfactual_design` up to the final
  `np.hstack`, so validation, refusal order, messages and the vector branch are unchanged.
  `counterfactual_design` is now `np.hstack(blocks)`, which builds the same array as before.
  Every block is row-wise (treatment block from `treatment_block(values)`, the shared covariates,
  and a constant level column), so `hstack(b[idx] for b) == hstack(b)[idx]` holds element by
  element. The level column is `np.full(..., float(level))` in both routes.
- **Memory layout.** I probed `from_arrays` with C- and F-ordered input, sliced covariates, and
  binary, three-arm and continuous treatments, over `arange`, permuted, single, empty and strided
  indices (numpy 2.5.4). In every case `rows(idx)` and `full[idx]` match in bytes, C/F flags and
  strides, and so do `rows(None)` and `full`. CausalData stores covariates F-ordered. The full
  binary design is F and the three-arm design C. Indexed rows are always C, as the `rows`
  docstring says. The row witness asserts the flags, so a future numpy that changes either rule
  fails the fast suite rather than silently changing a BLAS path.
- **Read paths.** `predict_all` (per fold and `rows=None` single fold), the stacked branch
  (`np.vstack` of `_design_rows`, same values and size), `_mechanism_designs` (missingness,
  intermediate, `fit_fold_mechanisms` with `policy_set=None`), `fit_inner_designs` (predict
  designs and the `own` companion slice, formerly `matrix[own]`), probes, CDE levels, policy
  shifts, continuous MSM and dose nodes (same loop), and learned-rule companions (materialized
  once with `_design_rows(..., None)`, the same values as the old shared array). The
  `outcome_by_arm` path still builds and validates the designs it does not use, so its refusals
  are also unchanged. Nothing else indexes these dicts: a grep of `designs[` and
  `counterfactual_design` across `src/` finds only `ctmle.py` and `_oat_stack.py`, which keep
  `counterfactual_design` and are out of scope. Process pools: `RowDesign` uses `__slots__` with
  no custom state and pickles by the default protocol. The `n_jobs=2` fit runs under loky and is
  bitwise equal. The vector branch in `_mechanism_designs` repeats what `counterfactual_rows`
  already does for a vector treatment. The plan keeps it on purpose (design 7) because the
  source-text mutation tests read that line, and `test_point_vector_mutations` and
  `test_point_vector_coarsened` pass.
- **Witnesses.** `tests/unit/test_counterfactual_row_designs.py` has 28 tests, all passing in
  9.8 s with `-n 4`. The process-pool fit takes 4.0 s and the memory guard 1.5 s. The fit list
  covers the plan's 14 fits. The mutation control does move the fingerprint.
- **Memory guard robustness.** Measured in-process: lazy peak 44.8 MB (43.5 MB when run second),
  materialized 59.5 MB. The difference is 0.90-0.98 of `design_bytes` (16.3 MB) against the
  required 0.6. `tracemalloc` counts only allocations made after `start()`, so test order and
  xdist workers do not shift the baseline. A mutant that builds the full design and then indexes
  it inside `rows` would save only about 0.5 of `design_bytes` and would be caught. The bound
  compares two routes in one process, so floating library versions move both sides together.
- **Static checks.** `ruff check` and `ruff format --check` pass on the three files. `mypy` on the
  two source files is clean. On the test file it reports one `union-attr` error (finding 4).
  `tests/` is not in `[tool.mypy] files`, so CI does not run that check.
- **numpydoc.** `numpydoc.validate` with the `docs/conf.py` checks (GL06, GL07, PR01, PR02, PR04,
  PR10, RT01) reports nothing for `RowDesign`, `RowDesign.rows`, `RowDesign.shape` or
  `CausalData.counterfactual_rows`. The `__init__` parameters are documented under the class
  `Parameters`, and the property has a summary only. `CausalData` is not on the rendered site
  (`docs/api/object-index.rst` does not list `cleverly.data`), so the `:class:`RowDesign`` cross
  references are never resolved by the `-W` build. `RowDesign` is not in `causal_data.__all__`
  or `cleverly.data.__all__`, which is right for an internal type. No API list or
  public-class test needs a change.
- **Neighbouring tests** (with `-n 4`, `-m "not slow"`): the 16 files that reference
  `counterfactual_design`, `_mechanism_designs`, `cross_fit_companion` or `CompanionDesign`, plus
  `test_point_vector_mutations`, `test_study_provenance` and `test_documentation_api`, all pass
  (1283 passed, 1 skipped, 83 s).

## Findings

1. **Minor: the roadmap row is not updated yet.** `docs/roadmap.md` X106 row (k) still lists only
   the Mammen-band delivery. Fix: when the PR is assembled, add one "Delivered" sentence for K1a.
   For example: "the outcome regression and the mechanisms build each fold's counterfactual rows
   instead of holding one full design per arm, level and policy, with bitwise identical results
   and a lower peak (M1 899 to 670 MiB at 300,000 rows and p = 50)." Then run
   `python -m tests.prose` (judge the findings, `--update`, record reasons) and `nox -s docs`.
   NEXT.md step 3 already plans this.

2. **Minor: route counting does not reach the mechanism and DR-TMLE inner keys, or the process
   pool.** Every fit in the list also cross-fits the outcome regression, so the
   `RowDesign.rows` count is positive even if `_mechanism_designs` or `fit_inner_designs` went
   back to `counterfactual_design`. Such a revert is bitwise neutral, so no fit witness notices,
   and the memory-guard fit has no missingness or intermediate mechanism. The process-pool fit
   is exempt from counting altogether. Fix:
   - Extend the routing spy to `_nuisance.cross_fit_predictions` in the missing-outcome or
     intermediate fit, and in `fit_fold_mechanisms` through the AdaptiveIPTW fit. Assert that
     every key except `"observed"` is a `RowDesign`.
   - Spy the `cross_fit_companion` call in `fit_inner_designs` through the foldwise DR-TMLE fit
     the same way.
   - For the pool fit, spy `CausalData.counterfactual_rows` in the parent and assert it returned
     a `RowDesign`. That shows a `RowDesign` was shipped to the workers.

3. **Nit: the `RowDesign` branch of `_companion_matrix` is unreachable and untested.** No caller
   passes a `RowDesign` as a companion design. Rule keys are materialized at the call site,
   `fit_inner_designs` passes slices, and companion data uses `counterfactual_design`. If a
   caller ever did, it would rebuild the whole design once per fold. Fix: either remove
   `RowDesign` from `CompanionDesign` along with the branch, or keep both and add one direct
   assertion that `_companion_matrix(row_design, k)` equals `counterfactual_design(...)` in bytes
   and layout. The plan names the branch, so keeping it with a test fits the plan best.

4. **Nit: mypy error in the test file.** At `tests/unit/test_counterfactual_row_designs.py:127`,
   `data.counterfactual_rows(1.0).covariates` is a `union-attr` on `RowDesign | FloatArray`.
   CI does not gate it. Fix: `lazy = data.counterfactual_rows(1.0)`,
   `assert isinstance(lazy, RowDesign)`, then `assert lazy.covariates is data.covariates`.

5. **Nit: the refusal test has a vacuous assertion.**
   `assert isinstance(full.value, (DataError, Exception))` is always true. Fix: assert the
   expected class for each case, `DataError` or whatever `arm_label` raises for an unknown arm,
   so the test also pins the class and not only class equality between the two routes.

6. **Nit: a discarded allocation.** `counterfactual_rows` keeps `blocks[0]` and `blocks[1]` and
   drops the `(n, 1)` level column that `_counterfactual_blocks` allocated. That costs `8n`
   bytes per key for the length of the call. It is harmless and not worth restructuring the
   shared validation. Mentioned only for completeness.

## Not findings

- `DoseResponseTMLE._preflight_memory` still counts one full design per node. The plan leaves
  that guard unchanged on purpose and hands it to part D.
- `_counterfactual_blocks` has no Parameters or Returns section. It is private and never
  rendered, and the same is true of other private helpers in the file.
