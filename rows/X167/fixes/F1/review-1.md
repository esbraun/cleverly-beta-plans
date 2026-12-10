# X167-F1 plan review 1

Reviewer: Opus (medium), subagent. Code pinned at 4b50873d (verified). Time class section skipped as instructed.
Scratch checks: /tmp/x167f1rev/ (sumorder.py, carry.py, cumsum.py, batchinv.py), numpy 2.5.5.

## Verdict

Not ready; revise. The core design is sound: a compact panel, chunked tensor builds, and a joint guard term. But the bit-identity argument has two holes that measurements confirm (summation order, epoch loss accumulation). The memory arithmetic leaves out the per-chunk float64 passes and `hidden`. n_jobs=4 is not shown to be feasible. The guard is not specified against the existing generate.py pipeline. Items 1-9 are must-fix.

## Must-fix

### 1. Summation order in `_token_scale` (change 2): per-block sums are bit-identical only for some shapes

Evidence: at the pin, `_token_scale` (transformer.py:1403-1411) sums `(n,S,W)` and `(n,S,1)` arrays over axis 0, and numpy accumulates those row by row; an explicit Python loop matches it exactly. In carry.py, per-block numerators matched the pin for `(n,wb)` with wb>1, `(n,T,wt)` and `(n,3T)`, and totals taken from the `(n,S)` visible x weights matrix matched too. Bits differed (about 3e-16) for 1-D `(n,)` sums and for `(n,1)` and `(n,1,1)` sums, where numpy switches to pairwise summation. Those shapes are exactly a per-token total computed from a 1-D present vector, a single scalar column, and a `w_b=1` baseline block. A chunked sum of chunk sums also differed. Two carries matched exactly: `np.concatenate([acc[None], chunk]).sum(axis=0)` for 2-D blocks, and `np.cumsum` with a carried value for 1-D.

The plan gives the wrong reason padded columns come out at centre 0 and scale 1 ("no observing unit"). Their total is > 0; the values there are simply zero. The result is still 0 and 1, but the stated invariant is false and should be corrected.

Change:
- Specify a sequential carry: concatenate-carry, or cumsum-carry for 1-D.
- Take totals from the full `(n,S)` visible x weights layout. Never use a 1-D per-token present vector summed with `.sum()`.
- The equality test must cover w_b=1, w_t=1, an empty block, node widths that differ, T=1, and an n that is not a multiple of the chunk size. Compare with `np.array_equal` (exact), not allclose.

### 2. Epoch evaluation accumulated in float64 (change 3) breaks bit-identity of training

Evidence: `_core.train()` evaluates the whole train and validation sets each epoch through `weighted(rows)`, which computes a float32 torch `(loss*weights).sum()/total`. The plan's float64 chunk accumulation changes the train and validation losses. Those losses drive early stopping (and so the selected state), and they are recorded in NetworkDiagnostics.

batchinv.py ran the default TDTransformerModule (T=5, S=21, W=355, eval mode, no_grad). Per-row q outputs were bitwise identical for a full batch of 12,000 rows and for chunks of 4,096 or 64.

Change:
- Run the forward pass in chunks, concatenate the per-row float32 losses, and evaluate the identical `(loss*weights).sum()/total` once on the full vector (n floats, negligible). That path is bit-identical.
- Add a test that n_epochs, best_epoch, both loss tuples and the `state_dict` bytes equal those of the reference (unchunked) path.

### 3. Chunk size must be bounded in bytes, not rows

Evidence: at 4,096 rows x 21 x 355, one float64 pass is 244 MB, about 0.74D (D = one harness design). Out of place, `_standardized` (`(values-centre)/scale` followed by `np.where`) creates about 3 temporaries of that size. Add R+1 regimen passes and their float32 copies and a chunk comes to about 3.3D per worker. The pin's `predict_heads` chunk is already about 1 GB per worker. At n_jobs=4 that alone breaks 8D, and the plan's row-count chunk (tied to `predict_batch_size`, default `DEFAULT_PREDICT_BATCH = 4096`) inherits it.

Change:
- Derive internal chunk rows from a byte budget (for example rows = budget / (S*W*8*k)).
- Standardize in place: subtract, divide and mask into one buffer. Elementwise this is bit-identical.
- Build regimen passes one at a time, not as a list.
- Decouple the internal chunk from `predict_batch_size`, or make that default byte-derived.

### 4. `hidden` is a missed n x width term

Evidence: `predict_heads` concatenates `hidden`, a float64 `(n_test,S,d_model)` array, because the default module returns `hidden=hidden`. That is 672 floats per unit, about 1.6D per member per pass at n_test=n. For an ensemble, `everyone` holds every member's full heads, hidden included. `predict_panel` keeps `observed` alive while it runs each regimen pass. With n_folds=1 plus full_path_ensemble this exceeds 8D on its own.

Change:
- Give `predict_panel` an internal path that drops hidden per chunk (or keeps only the positions it needs) and accumulates the ensemble mean, not a list of members.
- Add acceptance cells at n_folds=1 and n_folds=2, where n_test is a large share of n.

### 5. n_jobs=4 feasibility is not shown

Evidence:
- A fresh process with torch and cleverly imported is about 397 MiB RSS (base 11, numpy+sklearn 166, cleverly 221). The findings review measured 2.85 GB at n=600 for n_jobs=4, which implies an intercept of roughly 1-2 GB.
- `map_parallel` uses loky, which already auto-memmaps arrays over 1 MB, nested ones included, into /dev/shm. So the plan's loky memmap point is already true at the pin and is not a change. It also means the compact panel sits once in /dev/shm (+1D) while the parent keeps its copy (1D).
- The per-worker blow-up at the pin comes from `subset` copies and per-worker tensors.

Change:
- Do the n_jobs=4 arithmetic explicitly: intercept + 2D panel + 4 x (chunk set + activations + model).
- Measure the intercept before implementation.
- Forbid any per-worker gather of whole-fold rows. `_token_scale` must stream from the memmap by index.
- If 8D is infeasible at n_jobs=4, escalate to Eric or amend the plan rather than missing the target silently.
- Coordinate with X136 Part A (X150-F8), which may change `map_parallel`.

### 6. R1 and stack depend on other rows

Evidence: the recursion phase is about 8.3D before X137 part 2a (#1097) and 5.5D after it, and 21.8D at n_jobs=4 until X136 lands (X163-F9). `joint_fold_fits` returns from `fit_networks` before `untargeted_fold_recursions` runs, so the tokens are freed first.

Change:
- State the dependency on #1097 and X136/X150-F8, or judge the joint phase on its own and say so in the acceptance table.
- Make the guard's stack term max(joint phase, recursion phase), not a sum.

### 7. Guard spec (change 5) is not specified against the existing pipeline, and the calibration is circular

Evidence: `_memory_guard.py` constants (MARGIN 1.35, FACTOR 3.5, MAX_JOBS 4, WORKER_BYTES, HELPER_BYTES) are generated by `tests/diagnostics/x106_j2d_memory/generate.py`. `tests/unit/test_longitudinal_memory_guard.py` pins them and requires the generated tables to appear in `docs/technical-reference/longitudinal-tmle.md`. Those tests use tracemalloc peaks, which cannot see torch's native allocations. `predict()` combines terms, and the pooled phase enters through `max()`.

Change:
- Add the joint term as a new family in CONSTANTS/FAMILIES/RANGES, with generated docs tables, committed calibration records, and a RANGE for the joint learner. The RANGE needs an explicit extrapolation clause for non-default d_model, n_layers, d_ff and n_networks.
- State the factor the refusal uses (the plan says 2; the module uses 3.5) and why.
- Calibrate on RSS (fresh subprocess per cell), not tracemalloc.
- Split the cells: fit on an n ladder; check on held-out cells (R0, n_jobs=4, p ladder, categorical, ensemble, stack, n_folds=1). Calibrating and checking on the same cells proves nothing.
- Add a term for the torch import and per-worker fixed cost.
- The unit test cannot fit n=10k live: a tiny fit takes about 110 s, RSS needs a fresh subprocess, and `tests/ci-budget.json` applies. Pin the constants to the committed records, use a traced witness for the NumPy part, and add a mutation control: dropping the joint term must make the test fail (it brings back the 65.7 MiB under-prediction).

### 8. Public API and test surface are not covered

Evidence:
- `TrainingData` (`_core.py`:432-470) is public for `train_fn`: it exposes the full `tensors`, `loss`, `batch_loss` and `settings`, and `_run_train_fn` passes the full tensors. Documented in `docs/api/learners.md` and `object-index.rst`.
- `to_tensor` is public (`methods-learners.md:999`, `longitudinal-tmle.md:3065-3072`).
- Callers of `PanelTokens.values` and `subset`:
  - `tests/unit/test_torch_joint_learner.py` (56 tests; `values`, `subset`, `_fit_tensors` and `regimen_values` at 640-650, 730-745 and 790-960). Its `_tensors`/`_loss_terms` helpers mutate `tensors[1]`, an existing counterfactual mutation control (line 959).
  - `tests/studies/deep_ltmle_stack_screen.py:296-312`.
  - `tests/studies/deep_ltmle_crossfit.py:449`: `network_key` digests `tokens.values`. It is an intra-replicate cache key, so changing it is a free refactor.
  - `tests/unit/test_longitudinal_mixed_node.py:514`: the `_DISPATCHING` allowlist names `PanelTokens.subset`, and new functions that read `.treatment` need entries.
- The plan's test list leans on `test_joint_seam.py`, whose 37 tests all stub `fit_networks` (`shipped_stub`), so they never touch the tokens path. `test_joint_stack.py` stubs it too.

Change:
- Say what `TrainingData.tensors` becomes. Either specify a batch builder with a documented `loss(module, batch)` contract, or keep the full tensors on the `train_fn` path and state that it is not memory-bounded. Update the api docs either way.
- Keep `PanelTokens.subset` as a cheap compact copy, or update every caller above in the same change. No alias (CLAUDE.md).
- Document that `to_tensor` on all rows still materializes the full array.
- Name the real gates: `test_torch_joint_learner.py`, `test_joint_stack.py`, `test_longitudinal_mixed_node.py`, `test_longitudinal_memory_guard*.py`.

### 9. Regeneration rule (change 6)

Evidence: the committed records (`tests/canonical/deep_ltmle_crossfit/confirm/n2000`, `deep_ltmle_stack/pilot/n2000`) hold estimates but no epochs or loss histories. `test_study_provenance` gates only `tests/` modules, so src edits are free. Change 6 says 4 draws for the smoke; Order step 3 says 8.

Change:
- Bit-identity must hold by construction (items 1-4) and be proved by a same-machine A/B: pin vs branch, exact equality of estimates, epochs, loss tuples and state bytes.
- Do not compare against committed records at 1e-15. That cannot separate the change from environment drift and does not see epochs.
- Reconcile the draw count.
- Rule: if identity holds, the PR says `study moved: none` and needs no provenance declaration. If any non-identity remains by construction, the change is result-determining and the affected studies regenerate, whatever the smoke shows.

## Should-fix

10. **Witness strength.** The invariance witness law should use a dynamic rule with per-unit arms, so that a row-gather bug shows up. It should also use non-contiguous fold indices, non-uniform weights, censoring with masked tokens, and nonzero centres in every block (CLAUDE.md: exact-law checks are blind to terms that vanish at the truth).
11. **More mutation controls.** Each must make the witness fail: drop the treatment substitution in `regimen_values`; mask before standardizing; replace the sequential carry with pairwise summation (should fail on the w_b=1 cell).
12. **Zero-copy baseline.** `panel_tokens` copies the baseline through `np.nan_to_num(np.asarray(...))`. Store `data.baseline` without a copy when it is float64 and NaN-free. That cuts the build transient and resident copy from about 1D to about 0.15D, which matters on the 1M line: there D = 3.3 GB, and compact plus transient is about 6.6 GB against the 8 GB limit.
13. **Pickle-size witness.** Assert that the fitted learner keeps no reference to the panel under `keep_learners` or after pickling. `__getstate__` drops `_module` today; nothing checks the tokens.
14. **F2 bundling.** Keep F2 out of the blocker PR (section 6: minors are batched after the majors) and away from X182's label files.
15. **Ownership and overlap.** `_memory_guard.py` belongs to the X163 module owner. X168-F6 (`claude/project-thread-xf4rn5`) and X137 have guard work in flight; rebase onto them and get the owner's sign-off. X137's later parts list "Deep LTMLE"; tell the coordinator about the overlap.

## Notes

16. Inputs are bit-identical elementwise provided the build order is kept: raw -> substitute -> standardize -> mask -> float32 cast.
17. The network and optimizer state are negligible at default size (d_model 32, 2 layers).
18. Serial R0 under the plan with items 3-4 applied: about 1D compact + 1.9-3.3D chunk set + about 0.3D activations and hidden = 3.2-4.6D. That meets 8D serially.
19. Small per-unit arrays: visible is 21 B/unit; the `(n,S,S)` attention mask is 441 B/unit if materialized (0.13D). Build it per chunk.
20. Defaults to remember: LTMLE `n_folds=10`, but `_validate_joint_learner` defaults to 2; `joint_initial="network"`; `"stack"` needs n_folds >= 2.
