# X137 part 3: implementation review 1

Reviewed: `git diff origin/main...HEAD` on branch `claude/x137-part3`, against `plan-part3.md` rev 4.

**Verdict: READY WITH FIXES**

I found no bit-identity or correctness bug in the library code. Here is what I checked directly:

- **Routing.** `_fit_node_regression` sends a regression to `CovariateHistoryRows` exactly when
  `data.markov_order is None and not plan.has_policy`. That is the same case in which
  `outcome_design` returns `covariate_history` (sequential.py:3648-3652).
- **Arm blocks.** The arm block order and the row-wise encoders match main's stacking.
- **Rebuilt panels.** A rebuilt node panel (`NodeFits[k]`) equals the fitted panel in every
  dataclass field. I checked every node, cross-fit and in-sample.
- **Liveness.** Node 1's and node 2's sub-panel baselines are dead by the following node. After
  `assess()`, the only `LongitudinalData` still alive is `result.data`.
- **The finite memo.** It is keyed by a weak reference to the scope token and dropped by
  `__getstate__`, and a nested `fit_cache()` reuses the outer scope. It is sound.
- **Mutations.** "Misaligned flags" and "fill only the first chunk" both fail the tests. Both
  mutations were restored, and `git status` in the worktree is clean.
- **Shared-test edits.** The spy edits in `test_sequential_design.py`,
  `test_structural_nested_mean.py` (the M2 control still returns the coarsened ndarray at time 2)
  and `test_structural_nested_mean_design.py` (`_materialise`) are needed adaptations. They weaken
  no assertion.

The fixes below concern a circular test oracle, readers that pay for a rebuild they do not need,
untested cost pins, and docstring sections.

## Findings

### 1. major: T1's equivalence oracle is circular

`tests/unit/test_history_rows.py:123` (`test_history_rows_equal_the_indexed_design`) compares
`history_rows` against `history_design`. But `history_design` now delegates to `history_rows`
(`src/cleverly/longitudinal/data.py:3797`), so the test compares the function with itself.

As a check, I mutated the finiteness flags passed for the Markov window to
`(finite[0], *finite[start - 1 : time])`. All 48 equivalence cases still passed. Only
`test_outside_a_fit_a_block_written_in_place_is_filled` (line 172, Markov `None`, small panel)
caught the mutation. A misalignment confined to the Markov path would pass every test.

**Fix.** Build the oracle inside the test the way main built it:
`np.nan_to_num(np.hstack([window covariates, *arm blocks]))` from the raw arrays, then index rows.
Assert equality with `history_rows(...).rows(index)` for Markov `None`, 0, 1 and 2, with and
without `include_current` and treatment overrides. Also assert `np.isfinite(rows).all()` on a
panel that has non-finite covariates in a Markov-window block.

### 2. major: `score_report` and `nuisance_report` rebuild every node's sub-panel

`src/cleverly/longitudinal/blip.py:2530` (`score_report`) reads only `fit.msm_fits`.
`src/cleverly/longitudinal/blip.py:2434` (`nuisance_report`) reads
`fit.diagnostics.nuisance_models()`, which works on the slim fit. Both iterate `self.node_fits`,
so each call runs `from_node` once per node; I measured calls at times [1, 2, 3] for each. At
1M x 100, each rebuild costs seconds and about 3.3 GB transiently. That defeats the plan's goal
that only readers which need the panel pay for a rebuild.

**Fix.** Iterate `self.node_fits.slim` in both methods. `support_report` (line 2393) does read
`fit.data.reports_curve`, so it either keeps rebuilding or reads that flag from the parent panel.
Audit the other `node_fits` readers the same way: `_learner_families.py:1520, 1532, 1560`,
`_weight_refusals.py:187`, `_weight_longitudinal.py:1254`, `_learner_assessment.py:772, 1069`,
`assessment.py:6286` and `_blip_summary.py:141`. Move every reader that never touches `.data` to
`.slim`.

### 3. minor: `assess()` makes 25 `from_node` calls for 3 nodes, and no test pins the count

On a 3-node `BlipProjection`, `assess()` triggers 25 `from_node` calls, about 8 rebuilds per node
(2.1 s at n = 400). The plan's T6 pin, "from_node call count during assess()", is missing. Nothing
fails if `_learner_assessment.py:926` is reverted from `node_fits.slim` to `node_fits`.

**Fix.** Add a test that counts `from_node` calls during `assess()` (and during `score_report` /
`nuisance_report` after finding 2) and asserts the expected number. Once finding 2's audit is done,
state the remaining rebuild cost of `assess()` in the `BlipProjection` Notes.

### 4. minor: worker processes and threads rescan finiteness on every call

The plan says a process worker rescans once per fit. But `map_parallel`
(`src/cleverly/utils/parallel.py`) runs folds on joblib workers or threads, and those do not
inherit the context variable. There `_fit_cache.scope()` is `None`, so every
`history_rows` / `covariate_rows` call rescans every covariate block. I estimate about 0.34 s per
call at 1M x 411, paid per fold for the training design and again for each predict design. The cost
notes in the SNMM Notes (`structural.py` ~1102) and the blip Notes (`blip.py:855`) do not mention
this.

**Fix.** Preferred: when a scope is active, compute the flags in the parent and carry them on
`HistoryRows` / `CovariateHistoryRows`, so workers never rescan. Otherwise, state the per-call
rescan in parallel folds accurately in both Notes blocks and in the plan.

### 5. minor: new public members lack Parameters / Returns sections

numpydoc validation reports PR01/RT01 on:

- `LongitudinalData.history_rows` (`data.py:3843`)
- `LongitudinalData.covariate_rows` (`data.py:3878`)
- `HistoryRows` and `CovariateHistoryRows`: these are frozen dataclasses, and
  `.claude/rules/docstrings.md` requires their fields to be listed under Parameters
- `HistoryRows.rows`
- `_fit_cache.scope` (`_fit_cache.py:112`, no Returns section)

Neighbours such as `history_design` fail the same checks, so the `-W` docs build probably does not
validate these members. The rules file still requires the sections.

**Fix.** Add Parameters and Returns sections to each of these members.

### 6. nit: T4's comment about node 1 is wrong, and node 1 is left unchecked

`tests/unit/test_blip_node_fits.py:103` reads `if node.time > 1:  # node 1's sub-panel is the
panel itself`. In fact `from_node(1)` builds a new panel whose baseline is `[W, L1]`, and that
panel is dead by node 2.

**Fix.** Drop the guard, check node 1 as well, and assert that the checked times are `[1, 2]`.

### 7. minor: the blip docstring omits the time cost the plan promised

The blip Notes (`blip.py:855-860`) and `docs/.../blip-projections.md` say that `node_fits[k]`
rebuilds a sub-panel. They do not state the fit-time cost of the block-wise fill, as the plan said
the blip docstring would. The SNMM Notes do state it (1.5x).

**Fix.** Add one sentence with the measured time ratio for `BlipProjection` and the learned
regimen. Include the parallel rescan from finding 4 if it is not removed.

### 8. minor: `covariate_history` now returns a read-only alias in one case

Outside a fit, `_covariate_history` (`data.py` ~3466-3476, `_is_filled`) now returns a read-only
view of the baseline when the panel has a lone finite, C-contiguous float64 block. Main returned a
writable copy. The callers I found (riesz, refute, `history_frame`) only read it, so nothing breaks
today. Still, the array's writability and aliasing changed silently.

**Fix.** Say in the docstring that the result may be a read-only view, or return a copy in that
branch if the memory saving there is not needed.
