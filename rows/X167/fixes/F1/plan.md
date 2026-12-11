# X167-F1 fix plan: a Deep LTMLE fit stores each token at its own width, builds padded chunks on demand, and the memory guard sees it

Rev 3.6, 2026-12-11 (implementation-phase amendments A1 to A8 at the end; the changes above
stand except where an amendment says otherwise). Rev 2 answered [review 1](review-1.md); rev 3 answered
[review 2](review-2.md) (ready after five must-fix items); rev 3.1 answers the delta check
[review 3](review-3.md) (ready after three must-fix items, no further full review asked). "Review dispositions" at the end maps
each item to its change. One cleverly-tmle PR. Finding:
[X167-F1](../../../../external-review/library-audit-2026-12-06/findings/X167-F1.md) (blocker,
memory), with the `n_jobs` and time evidence of
[findings review 1](../../findings-review-1.md) items 1, 2 and 4. Pinned cleverly-tmle `4b50873d`;
line numbers are from that commit. Owner: the X167 fix thread (this audit thread's
implementation phase). X137's later "Deep LTMLE" part is superseded by this fix for the joint
path (coordinator told).

## Problem in one paragraph

`panel_tokens` (`longitudinal/joint.py:274-306`) stores every unit's `S = 1 + 4T` tokens in one
float64 `(n, S, W)` array whose width `W` is the widest token, the encoded baseline (355 columns
at p = 100), though a time-varying token uses 10 columns and a treatment, censoring or outcome
token one. At T = 5 that is 21 x 355 = 7,455 floats per unit where the data are about
355 + 5 x 13 = 420: about 18 times padding. Every later step copies that array whole, in float64:
each fold's `tokens.subset(train)` and `subset(test)` (`joint.py:390-413`), the scaling
statistics' temporaries (`learners/torch/transformer.py:1403-1411`), the standardized observed
array and one standardized counterfactual array per regimen (`_fit_tensors`, `:923-945`;
`regimen_values`, `:1414-1436`; `_standardized`, `:1076-1078`), their float32 copies, each epoch's
unbatched full-set loss evaluation (`learners/torch/_core.py:1023-1028`, `:1069-1075`), and the
float64 `hidden (n_test, S, d_model)` array that `predict_heads` concatenates per pass and per
ensemble member. The result is about 120 designs above the data at one job (0.39 GB per 1,000
units, about 39 GB at R0) and about 540 designs at `n_jobs=4` (5.33 GB above the data at
n = 3,000). The LTMLE memory guard (`longitudinal/_memory_guard.py`) has no joint term: it
predicts the shipped fit's arrays (65.7 MiB against a measured 1,019 MiB at n = 2,000) and admits
fits that cannot finish.

## Target

Section 4 of the audit plan for the joint path, at R0 and R1 with the default `TDTransformer()`
and default estimator settings, one job and `n_jobs=4`: peak above the data at most 8 designs
and at most 3 GB; no extrapolation above 8 GB at n = 1M (one job). The memory guard's prediction
for a joint fit lies between the measured RSS peak and its refusal factor times it on every
held-out check cell, so it neither admits a fit that dies nor refuses one that fits.

The stacked fit (`joint_initial="stack"`) and R1 also run the shipped recursion after the
networks are freed (`joint_fold_fits` returns before `untargeted_fold_recursions`). That phase
is owned elsewhere: 8.3 designs at R1 before X137 part 2a (#1097), 5.5 after; 21.8 at
`n_jobs=4` until X136 Part A (X150-F8, X163-F9) lands. The acceptance table reports the joint
phase and the recursion phase separately; this fix is judged on the joint phase, and the
recursion phase's line is X137's and X136's.

## Options considered

1. **Per-token-type input projections** with compact storage. Removes padding at the source but
   changes the network's parameterization, so every G63 and S-d (G68) number moves and both
   studies regenerate (S-d alone was about 950 CPU-h); it also moves away from the canonical
   dltmle embedding Eric asked to default toward (X94 note, 2026-12-02). Rejected: result-changing
   with no statistical gain; the padding is a storage choice, not a modelling one.
2. **float32 storage of the padded array.** About 60 designs, about 20 GB at R0. Rejected: misses
   the target.
3. **Compact storage, padded chunks built on demand (chosen).** Store each token block at its own
   width; build, substitute, standardize, mask and cast only the rows of one chunk, in the pin's
   order of operations (raw, substitute, standardize, mask, float32 cast). The NumPy part (the
   network's input and the scaling statistics) is bit-for-bit the pin's by construction. The
   losses, the early-stopping decisions and the fitted weights are the pin's when torch's CPU
   kernels give per-row outputs independent of batch size, which review 1 measured for the
   default module on one machine; the same-machine A/B (change 8) is the proof, not an
   assumption. A user `module=` is only required to predict each unit within 1e-5
   (`longitudinal-tmle.md:3062-3063`), so its predictions may move in the last bits under
   chunking, which the no-compatibility policy accepts.

## Changes

1. **Compact `PanelTokens`** (`longitudinal/joint.py`). Replace `values (n, S, W)` with the blocks
   the panel has: `baseline (n, w_b)`, the time-varying covariates (one `(n, w_t)` array per node,
   so node widths may differ), and `scalars (n, 3T)` for the treatment, censoring and outcome
   tokens, each float64 and C-contiguous, plus the layout (`token_width`, `length`, each token's block,
   column count and position). `visible`, `at_risk`, `treatment`, `uncensored`, `event`, `final`
   stay. The baseline is stored as `np.ascontiguousarray(np.nan_to_num(...), dtype=float64)`:
   `LongitudinalData.from_frame` gives an F-ordered baseline, so in practice this is one copy, as
   today, but compact (the panel at n = 1M, p = 100 encoded to 355 columns, T = 5 is about
   1M x 420 x 8 = 3.4 GB instead of 59.6 GB padded). Row gathers and the statistics read
   C-ordered blocks only. `PanelTokens.n` reads `visible.shape[0]`; `fit_panel`'s `JointSpec`
   reads `tokens.token_width` and `tokens.length` (today `values.shape[2]` and `[1]`,
   `transformer.py:815-816`). A method `padded(rows, *, arm=None, scale=None, out=None)`
   returns the padded `(len(rows), S, W)` float64 chunk in the pin's order: zeros, blocks written
   at their positions, the regimen substitution of `regimen_values` (treatment tokens take the
   unit's arm for that node, censoring tokens 1.0) when `arm` is given, in-place standardization
   (`-= centre`, `/= scale`) when `scale` is given, then the visibility mask applied as line 306
   does, into a reusable buffer `out`. `subset(rows)` stays as a cheap compact copy (row gather of
   the blocks, about one eighteenth of today's), so its callers keep working; the fold code
   itself passes index arrays and never calls it on whole folds. `values` is removed, with its
   callers (change 7). No alias (CLAUDE.md).
   **Rows into the fold fit:** `fit_panel` gains a private keyword `rows=` (an index array into
   the panel, default all rows). `validation_split` still receives the fold's row count
   `len(rows)` and the same `rng`, so it draws the same fold-local positions from the same stream
   (`_split_seed` unchanged); those positions map to panel rows as `rows[positions]`, which is the
   row the pin's `subset(train)` put at that position. The weights are indexed the same way.
2. **Scaling statistics on padded chunks, summed in the pin's order** (`_token_scale`). At the
   pin the statistics are axis-0 sums of C-ordered `(n, S, W)` and `(n, S, 1)` arrays
   (`transformer.py:1403-1411`), which NumPy accumulates row by row because the inner extent
   (`S x W` or `S`, at least 5) is above 1. Per-block sums lose those bits: an `(n, 1)` block
   coalesces to 1-D and sums pairwise, and an F-ordered product sums in another order (review 2
   item 1, `carry1.py`). So the statistics are computed on the padded C-ordered
   `(chunk, S, W)` float64 chunk that `padded(rows)` already builds (no `scale`), in two passes
   like the pin (centre, then spread with the unmasked centre as at line 1409), each carried
   sequentially in the pin's own layout: `acc = np.concatenate([acc[None], terms]).sum(axis=0)`
   with `acc` of shape `(S, W)` (or `(S, 1)` for the totals). Review 2's `carry2.py` showed this
   carry equal to the sequential reference for a C-ordered copy of an F-ordered source. No new
   buffer: the chunk buffer is reused. Padded columns: values zero, total positive, so centre 0,
   spread 0, scale 1, as at the pin. An exact-equality test (`np.array_equal`) against the pin's
   `_token_scale` (copied verbatim into the test module as the reference, and fed from the pin's
   `panel_tokens` padded array, also copied verbatim, review 3 should-fix 7) covers `w_b = 1`, a
   `(n, 1)` time-varying block (`w_t = 1`), a baseline built through
   `LongitudinalData.from_frame` (F-ordered, not a hand-made C array), an empty block, unequal
   node widths, T = 1, n not a multiple of the chunk rows with a last chunk of one row, and
   nonzero centres in every block.
3. **Chunk rows from a byte budget.** One float64 chunk at 4,096 rows is 4,096 x 21 x 355 x 8 =
   244 MB (about 0.74 of a design at R0); with the out-of-place temporaries of `_standardized`,
   the `R + 1` passes and their float32 copies, the pin's sizing reaches about 3.3 designs per
   worker. Internal chunks are therefore sized in bytes from `CHUNK_BYTES = 64 MiB`, read at call
   time through a private `_chunk_bytes()` so tests and the A/B runner can force a small budget
   (the guard reads the same function):
   - statistics and float64 builds: `rows = max(1, CHUNK_BYTES // (S * W * 8))`, one reusable
     float64 buffer;
   - forward chunks (evaluation and prediction), which `joint_loss` takes as the observed and
     all R counterfactual float32 inputs together (`transformer.py:1004-1013`):
     `rows = max(1, CHUNK_BYTES // (S * (4 * W * (R + 1) + 4 * act_per_token)))`, where
     `act_per_token = (R + 1) x n_layers x (c1 x d_model + d_ff + n_heads x S)` is the module's
     no-grad activation width per token (the same bracket as the guard's activation term), so
     the `R + 1` float32 casts and the forward activations are both inside the budget
     (review 3 item 2); many-regimen and wide-module fits scale with it.
   `predict_batch_size` stays the user's cap on prediction rows; the effective prediction chunk is
   the smaller of it and the byte-derived rows. Mini-batches of training (`batch_size=64`) are
   already small and keep their size and RNG stream.
4. **Training without full tensors** (`_fit_tensors`, `joint_loss`, `_core.train`). The observed
   and counterfactual padded inputs and the `(n, S, S)` attention mask are no longer
   materialized. **Float32 compact cache (review 2 item 5):** once per fit, after `centre_` and
   `scale_` are known, the observed pass's standardized, masked, float32 compact blocks are built
   chunk by chunk through the float64 path (`(x - centre) / scale`, `np.where(visible, ., 0)`,
   cast), about `n_fit x 420 x 4` bytes, roughly half a design. Standardization, masking and the
   cast are elementwise, so a batch's observed input is the float32 padded buffer zero-filled and
   the cached blocks scattered into their positions: bitwise the pin's
   `torch.as_tensor(_standardized(...), float32)` (padded and masked positions are exactly
   `+0.0` at the pin: `(0 - 0) / 1` and the `np.where` fill). A regimen pass copies the observed
   batch and overwrites only the 2T treatment and censoring tokens with their standardized
   float32 values, computed per batch in float64 from the arm and 1.0 and cast (masked positions
   stay `+0.0` through `np.where`). This avoids rebuilding the R + 1 float64 passes for every
   mini-batch and every evaluation, which review 2 measured at about 0.94 s per 10,000 rows per
   rebuild (about 19 s per epoch at R0 before batch overhead, up to 300 epochs). The cache is a
   per-fit array, counted in change 6's arithmetic and in the guard (change 10). The per-epoch
   `weighted(rows)` evaluation runs the forward pass chunk by chunk under `no_grad`,
   concatenates the per-row float32 losses, and evaluates the unchanged
   `(loss * weights).sum() / total` once on the full vector. Review 1 measured per-row outputs
   of the default module bitwise equal for one batch of 12,000 rows and for chunks of 4,096 or 64
   (`batchinv.py`), so the losses, the early-stopping decisions, the loss histories in
   `NetworkDiagnostics` and the kept state are unchanged. The per-worker scaling statistics read
   the training rows by index from the panel (memory-mapped in a worker), never a gathered fold.
   **The shared `TrainingData` and `train` contract** (`_core.py:432-470`, `:915-1105`, public,
   used by every torch learner, not only TDTransformer): the field `tensors` is replaced by
   `batch: Callable[[rows], Sequence[Tensor]]`, the fit's tensors for those rows, in the order
   `loss(module, batch)` reads them. `loss` and `batch_loss(rows)` keep their contract.
   `_core.train` takes `batch=` instead of `tensors=` and calls it where it indexes today
   (`:1020`, `:1027`). The non-joint core learners pass `lambda rows: [t[rows] for t in tensors]`
   over their existing `(n, p)` tensors, so their behaviour and bits are unchanged; the docstring
   says so for them ("for an `(n, p)` learner, the standardized float32 inputs and the targets
   indexed by row") and says the joint learner builds its batches on demand. Callers that move:
   `tests/unit/_torch_core_learner.py:18-30`, its `train(` call (about line 149) and its
   `TrainingData(tensors=...)` (about lines 198-215); `tests/unit/test_torch_core.py:185-584`
   (the `train_fn` contract tests, including 543-560 on `weights`, `train_rows`,
   `validation_rows`); the `train_fn` parameter docstring (`transformer.py:589-593`); and
   `docs/technical-reference/longitudinal-tmle.md:3040-3046` ("the fold's tensors indexed by
   unit on axis 0"). There is no separate custom-training example page (review 2 checked);
   `docs/api/learners.md` and `object-index.rst` move with the field. `to_tensor` stays public and
   its docs say that on all rows it still materializes the full padded array.
5. **Prediction without `hidden` and member lists** (`predict_heads`, `predict_panel`). The
   internal prediction path drops `hidden` per chunk (the estimator reads only the heads), keeps
   no `observed` heads alive across regimen passes beyond the per-unit values it needs, and
   accumulates an ensemble's mean member by member rather than holding every member's heads. The
   pin computes `np.mean([h.q for h in everyone], axis=0)` over float64 member heads
   (`transformer.py:1213-1218`): a sequential axis-0 sum in member order, then one division by M.
   The accumulation keeps exactly that form (`acc = h_0`, `acc = acc + h_m` in member order, one
   `acc / M` at the end), never `acc += h / M`. The public `predict_heads` keeps returning
   `hidden` when asked (documented as full size). Acceptance adds cells at `n_folds=1` and
   `n_folds=2`, where the held-out share is large, and the combined worst cell `n_folds=1` with
   `full_path_ensemble` (five members, `transformer.py:688`) at 10k.
6. **Fold workers** (`fit_networks`, `joint.py`). `map_parallel` already uses loky, which
   memory-maps arrays above 1 MB into `/dev/shm` (true at the pin; not a change). With compact
   blocks the shared panel is about one design in `/dev/shm` plus the parent's copy. No worker
   gathers whole-fold rows; each holds its chunk buffers, one mini-batch, the network, its
   optimizer and one prediction chunk. Before implementation the thread measures the per-worker
   fixed cost (a fresh worker importing torch and cleverly is about 400 MiB RSS; review 1
   estimates a 1 to 2 GB intercept at `n_jobs=4`) and writes the arithmetic into this plan's
   acceptance table: intercept + panel (parent and `/dev/shm`) + 4 x (float32 cache + chunk set +
   activations + model). At R0 a design is 0.33 to 0.34 GB, so 8 designs is 2.6 to 2.7 GB, under
   3 GB: the 8-design line binds. If the intercept alone makes
   `n_jobs=4` at R0 infeasible, the thread does not miss the target silently: it brings the
   measured numbers to Eric on a decision card (options: the joint path caps its workers by the
   guard's prediction, or the line for the joint path is restated with the intercept separated).
   X136 Part A may change `map_parallel`; the fix thread checks X136's branch first and builds
   on it if it has merged.
7. **Callers and tests that read the old surface.** `tests/unit/test_torch_joint_learner.py`
   (uses `values`, `subset`, `_fit_tensors`, `regimen_values` at about 640-650, 730-745,
   790-960; its `tensors[1]` counterfactual mutation control at 959 moves to the batch view and
   must still fail when mutated); `tests/studies/deep_ltmle_stack_screen.py:296-312`;
   `tests/studies/deep_ltmle_crossfit.py:449` (`network_key` digests `tokens.values`; an
   intra-replicate cache key, so re-keying on the blocks is a free refactor and moves no
   result); `tests/unit/test_longitudinal_mixed_node.py:514` (`_DISPATCHING` allow-list: entries
   for `padded` and any new function that reads `.treatment`; a pre-approved shared-test edit,
   noted in the PR); the `TrainingData` and `train` callers listed in change 4.
   `regimen_values` stays as a thin wrapper over `padded(rows, arm=...)`: `causality_probe`
   (`transformer.py:1618-1623`) and `to_tensor` call it on probe-sized or user-chosen rows; the
   probe's `probe.values` read becomes `probe.padded(all rows)`. Docstrings that describe
   `values` move: the module docstring (`transformer.py:14`), the `PanelTokens` docstring
   (`:340-341`), and the `panel_tokens` doctest `panel_tokens(data).values.shape`
   (`joint.py:258`), which becomes `panel_tokens(data).padded(...).shape` (a doctest fails the
   suite otherwise).
8. **Result-identity proof: same-machine A/B.** The NumPy part is identical by construction;
   the forward passes are identical where torch's kernels are batch-size invariant, measured, not
   assumed. The proof is an A/B on one machine, pin `4b50873d` against the branch, with exact equality
   (not a tolerance) of estimates, standard errors, every fold's `n_epochs`, `best_epoch`, both
   loss tuples, and the kept networks' `state_dict` bytes. It runs (a) as a unit test on a small
   witness law against the verbatim pin reference functions kept in the test module, and (b) as a
   runner job on the first 4 draws each of the G63 (`tests/canonical/deep_ltmle_crossfit`) and
   S-d (`tests/canonical/deep_ltmle_stack`) regenerate scripts in the same venv: **twice at the
   pin** (pin-against-pin control: the S-d draws fit a five-member full-path ensemble with a `poly2` GLM stack, and the control
   shows the run is deterministic, so a mismatch cannot be noise), then on the branch **once at the
   default chunk budget and once at a forced small budget**. The A/B laws are small (G63: 3
   baseline columns, one time-varying column per node, `deep_ltmle_crossfit.py:238-239`, n =
   2,000), so at 64 MiB every chunked path would run as one chunk; the forced budget (through
   `_chunk_bytes()`, change 3) gives about 7 to 50 rows per chunk, with n not a multiple of it.
   The job also records wall time per fit, pin and branch, for change 12. The committed records
   hold no epochs or losses, so they are not the comparison. The witness law has a known dynamic rule with per-unit arms (a row-gather bug
   shows), non-contiguous fold indices, unequal weights, censoring with masked tokens, and nonzero
   centres in every block, an F-ordered baseline from `from_frame`, a `(n, 1)` time-varying
   block, and `n_networks=2` (CLAUDE.md: exact-law checks are blind to terms that vanish). The
   unit witness runs at a forced budget of about 7 to 50 rows per chunk, n not a multiple of it,
   and a last chunk of one row. Mutation controls, each of which must make the witness fail:
   shift one block's column offset by one in `padded`; drop the censoring substitution; drop the
   treatment substitution; mask before standardizing; replace the sequential carry with a
   pairwise sum (run on the `w_t = 1` cell); an off-by-one at the last partial chunk; the
   ensemble mean as `acc += h / M`.
   **Rule:** if the A/B, forced-budget run included, is exact on the runner and the pin-against-pin
   control is exact, the PR body says `study moved: none` and needs no provenance declaration
   (src edits, CLAUDE.md). If the pin-against-pin control is not exact, the thread finds the
   nondeterminism first and does not read the branch comparison. If a branch non-identity
   remains, the change is result-determining and G63 and S-d regenerate whatever the smoke shows;
   the compute (S-d about 950 CPU-h) goes to Eric on a decision card before launch.
9. **No panel in the fitted learner.** A test asserts that a fitted `TDTransformer` (and under
   `keep_learners=True`, the kept fits) holds no reference to the panel or to an n-sized array,
   and that its pickle size does not grow with n (n = 500 against 2,000, within 1 KB, at
   `max_epochs=3` and `patience` above it, so both loss histories have three entries).
10. **Memory guard joint family** (`longitudinal/_memory_guard.py`, generated by
    `tests/diagnostics/x106_j2d_memory/generate.py`). The joint term joins the existing pipeline:
    a new family in `CONSTANTS`, `FAMILIES` and `RANGES`, committed calibration records, the
    generated tables in `docs/technical-reference/longitudinal-tmle.md` "Memory" (which
    `tests/unit/test_longitudinal_memory_guard.py` already requires), and a `RANGE` taken from the
    calibration grid below, with the guard saying it extrapolates outside it, as the shipped
    families do.
    **Functional form** (written into the module docstring beside the shipped families,
    `_memory_guard.py:8-25`; C = computed from shapes, F = fitted):
    - `TORCH_BYTES` (F) is the rise of a process that imports torch and builds the network; it
      is added on top of an idle loky worker's `WORKER_BYTES` (`:307`), never in place of it.
      `panel = n x 8 x (w_b + sum w_t + 3T)` plus the per-unit vectors (C); `panel_parent` is
      the parent's copy and `panel_shm` the `/dev/shm` copy when `n_jobs > 1`.
    - per concurrent worker (`effective_jobs`): `cache = n_fit x compact width x 4` (C);
      `chunks = _chunk_bytes() x 2` (C: one float64 build buffer, one forward chunk set);
      `params = 4 x P x (2 + 1[keep_optimizer_state])` for parameters, gradients and Adam's two
      moments (C, from the module's parameter count); `activations = A x batch_size x S x
      n_layers x (c1 x d_model + d_ff + n_heads x S)` (A F, the bracket C) at the larger of
      `batch_size` rows with gradients and the forward-chunk rows of change 3 under `no_grad`
      (`max(training batch, forward rows x no_grad factor)`, review 3 item 2); the ensemble mean
      `8 x n_test x (R + 1)` (C); and a per-unit residual `B x n_fit x compact width` (F) for what
      the shapes do not name (loss and weight vectors, index arrays).
    - **Placement (review 3 item 1).** The joint fit and the recursion do not overlap
      (`joint_fold_fits` returns before `untargeted_fold_recursions`), so `predict()` takes the
      larger of two phases instead of adding the joint term to `kept`:
      `joint_phase = panel_parent + TORCH_BYTES + (per_worker if effective_jobs == 1 else
      min(jobs, folds) x per_worker + panel_shm + jobs x (WORKER_BYTES + TORCH_BYTES) +
      HELPER_BYTES)`;
      `recursion_phase = kept + max(workers, bootstrap)` as shipped;
      `predicted = MARGIN x (max(joint_phase, recursion_phase) + band + learner)`.
      For the stack, `recursion_phase` is the shipped prediction of the recursion's family; for
      `joint_initial="network"`, it is the targeting step's arrays, with `draw` supplied by the
      point-treatment LTMLE family (`kept`, `workers` and `bootstrap` from its constants). The
      joint counts come from a new `FitCounts` field `joint` (None when no joint fit is
      planned), filled from `_planned_fits` (`estimator.py:8356-8370`) with `n`, `S`, `W`,
      compact width, `R`, `n_networks`, the module's parameter count and its shape bracket.
    **Calibration rule:** the joint constants follow the learner-allowance precedent
    (`_memory_guard.py:96-108`): fitted so that every calibration cell's margined prediction is at
    least `MARGIN` times its traced NumPy peak and at least `LEARNER_RESIDENT_FLOOR` times its
    measured RSS rise (fresh subprocess per cell; tracemalloc does not see torch's native
    allocations), not a bare RSS fit multiplied by `MARGIN` (which would double-count the
    resident excess). The linear program's objective is the shipped one: minimise the largest
    margined prediction-to-measurement ratio over the calibration cells, subject to both floors
    (review 3 item 4). The refusal uses the existing `_factor()` and `FACTOR` (`:1715-1718`); if
    any joint calibration or check cell's margined ratio exceeds `FACTOR`, `_factor()` gains a
    joint branch with its own factor, set by the same rule, before the PR. Held-out cells outside
    the grid's `RANGE` (n 100k and R0, against a 2k to 30k grid) are extrapolation checks and
    are reported as such (review 3 item 5).
    **Grid** (each fitted count varies; harness law otherwise): n 2k, 5k, 10k, 30k at the default
    width; width p = 20, 100, 400 and the 1,000-level categorical at 5k; T = 3, 5, 8 at 5k;
    R = 1, 2, 4 at 5k; `n_networks` 1 and 5 at 5k; tiny and default network at every n; `n_jobs`
    1 and 4 at 5k. Held-out check cells for each count: n 100k (tiny) and R0; p = 300 at 10k;
    T = 6; R = 3; `n_networks` 3; the stack; `n_folds=1`; `n_jobs=4` at 10k and R0. The `RANGE`
    spans the grid. If a held-out cell fails the rule, the count it varies moves into the fit
    with its own coefficient and new held-out cells, before the PR.
    Unit tests: the constants equal the committed calibration records; a traced witness on the
    NumPy part at small n; and a mutation control: with the joint term removed, the 1 MiB control
    refusal falls back to the shipped 65.7 MiB figure and the test fails. No live 10k fit in the
    unit suite (`tests/ci-budget.json`). Ownership: `_memory_guard.py` is the X163 module
    owner's (X137 and X168-F6, branch `claude/project-thread-xf4rn5`, have guard work in flight);
    the fix thread rebases onto whichever has merged and asks the owner thread for sign-off on
    the diff before merge.
11. **Acceptance scale cells** (audit harness, `rows/X167/probes/deep_route.py`, run by a runner
    thread on Sonnet medium after an Opus medium design review of the brief): calibration cells as
    in change 10; check cells against section 4's ladders: n 10k, 30k, 100k and 300k (tiny
    network), R0 (tiny and default), R1 (stack with CatBoost recursion), the p ladder 20, 100 and
    300 at n = 100k (tiny network; section 4's p ladder, since the joint path's memory grows with
    width), R2 (n = 100k, p = 300, L1), a 1,000-level categorical at 10k, `n_jobs=4` at 10k and
    R0, `full_path_ensemble` at 10k, `n_folds=1` and `2` at 10k, and `n_folds=1` with
    `full_path_ensemble` at 10k; a pin-against-branch wall-time pair at 10k (default route,
    review 3 item 6). **Time cell (review 3 item 3):** the default-route R1 cell,
    `joint_initial="network"`, default `TDTransformer()`, `n_folds=10`, `n_jobs=1`, on 4 cores,
    wall time recorded; it decides the time class below. The stack R1 cell stays for memory.
    Timings follow the audit plan's medians of at least 3 repeats except at R1, where one run is
    accepted unless it reads within 15% of 1 h or 4 h, in which case it is repeated twice more
    (or the single run is recorded as an exception with the reason, review 3 should-fix 2). The 1M extrapolation is fitted on the 10k to 300k tiny-network
    cells and the R0 default cell. **Phase peaks:** the runner brief has the probe write a stage
    marker and sample RSS (0.2 s) plus PSS over workers and `/dev/shm` usage; the joint phase's
    peak is the sampled high-water mark up to the end of `fit_networks`, the recursion phase's
    the high-water mark after the marker (`ru_maxrss` alone cannot split them). Records to
    `rows/X167/scale/after/`; the X137 evidence table `rows/X137/audit-evidence-X167.md` gains an
    "after" block with the joint and recursion phases in separate columns. Pass: the target on
    every check cell's joint phase; the guard's rule on every check cell; the 1M extrapolation
    (one job) at or under 8 GB.
12. **Time class.** See "Time class" below (decision rule from the R1 cell; X167-F3 filed only if R1 reads over 4 h).
13. **Docs.** `docs/technical-reference/longitudinal-tmle.md` "Memory" (the guard covers the
    joint fit; generated table), `docs/user-guide/run-time-and-memory.md` "The joint network"
    (memory grows with n x data width, not n x S x widest token; levers `batch_size`,
    `predict_batch_size`, `n_jobs`; measured R0 time and memory), the second-level-access section
    of `docs/user-guide/methods-learners.md` (new `PanelTokens`, `TrainingData.batch`, `to_tensor`
    cost). Run `python -m tests.docs_impact --worktree --body-file <body>` and `nox -s docs`.

X167-F2 (minor) is not in this PR: it goes in the X167 minors PR after this one (audit plan
section 6), and touches only the two docs sentences and a label test, not X182's files.

## Tests (targeted, cloud)

The real gates for the changed path: `tests/unit/test_torch_joint_learner.py`,
`tests/unit/test_joint_stack.py`, `tests/unit/test_longitudinal_mixed_node.py`,
`tests/unit/test_longitudinal_memory_guard*.py`, the torch module tests, and the new tests of
changes 2, 4, 8, 9 and 10, plus `tests/unit/test_torch_core.py` for the `TrainingData` change.
`tests/unit/test_joint_seam.py` (37 today) must stay green but stubs `fit_networks`, so it is not
evidence for this change. The new tests go into `tests/unit/test_joint_panel_chunks.py` (the
exact-statistics, witness and mutation tests at small n, expected under 20 s); it joins the
library tier in `tests/tiers.py` and the longitudinal area of `tests/docs_map.py`, within
`tests/ci-budget.json`. The two-network pin reference stays out of the unit suite: the unit
witness compares against the verbatim pin functions on one network of `max_epochs=3`. The full
suite runs in CI.

## Time class

The usability class (audit plan "Usability of defaults") is judged on the default route at R1:
`LTMLE(joint_learner=TDTransformer())` with the default `n_folds=10` and `n_jobs=1`
(`longitudinal/estimator.py:11459`, `:11474`), the default network and `joint_initial`, on 4
cores. It cannot be measured before this fix, because R1 runs out of memory at the pin (F1).

Evidence so far (one thread, default network): 20 s at n = 1,500 and 87 s at n = 6,000 with two
folds, about linear (findings review 1 item 4); the harness cell `default-n2k` (10 folds, p = 100)
took 439 s end to end on a loaded machine (`rows/X167/scale/default-n2k.record.json`). Ten folds
train on 0.9 n each against two folds on 0.5 n, nine times the work, so R1 extrapolates to about
3.6 h of network time on one thread. Torch's intra-op threads on 4 cores shorten that by an
unmeasured factor, so the provisional class is **slow (1 to 4 h), possibly unusable**.
`full_path_ensemble` (five networks) is not a default and is judged by the thresholds only; it
extrapolates to about 15 to 22 h at R1 on one thread. The ensemble cell `ensemble-n2k` was still
running at plan time; its record is added to `rows/X167/scale/` when it finishes.

Decision rule, applied by the fix thread from change 11's default-route R1 time cell (wall time
on 4 cores; the change 8 A/B and the 10k pair also record pin against branch wall time):
- under 4 h: the class (usable or slow) is recorded in the X137 evidence table and the docs
  (`run-time-and-memory.md` "The joint network" gets the measured R1 time); no finding;
- over 4 h: the thread files X167-F3 (major, class `time`) with a fix-table entry and fixes it in
  this PR, as the audit plan allows: the fit states its cost before running, from
  `_planned_fits` (network count = folds x `n_networks`, which the thread first checks
  `_planned_fits` counts, and the epoch bound), and the docs and the statement name the cheaper
  options (`max_epochs`, `patience`, a smaller `d_model`, fewer folds). A projection from the
  first epoch's measured rate is an extra progress line, not the cost statement. F3 gets its
  own Opus medium review before the PR (review 3 should-fix 3) and is then reported to Eric as
  information, as the audit plan says.
- The branch's wall time per fit must not exceed the pin's by more than section 4's overhead
  line (max(2 min, 0.5 x the R1 learner time)); if the float32 cache (change 4) does not hold
  that, the thread reports the measured overhead before the PR.

## Order and handoff

1. Measure the per-worker intercept (change 6) and record it here.
2. Implementation (Opus medium), changes 1 to 9, on `claude/x167-f1` from main.
3. A/B identity job (change 8b) and the calibration cells (change 10) by runner threads; briefs
   reviewed (Opus medium) first.
4. Guard family (change 10) from the calibration records; docs (change 13) with the measured
   figures.
5. Implementation review (fresh Opus medium) of the whole diff, including the generated
   constants, the `RANGE`, the docs figures and the shared-test edits.
6. Check cells (change 11) by a runner thread.
7. PR, green CI, admin merge; fix-table row X167-F1 closed with `study moved: ...`.

## Review dispositions

Review 1:

| item | disposition |
| --- | --- |
| 1 summation order | change 2: sequential carry, totals from the 2-D layout, exact test over the listed shapes; padded-column reason corrected |
| 2 float64 epoch accumulation | change 4: chunked forward, concatenate float32 losses, one unchanged reduction; test on epochs, losses, state bytes (change 8) |
| 3 chunk in bytes | change 3: `CHUNK_BYTES`, in-place standardize, one regimen pass at a time, decoupled from `predict_batch_size` |
| 4 `hidden` and members | change 5; `n_folds=1`, `2` cells |
| 5 `n_jobs=4` feasibility | change 6: loky memmap stated as existing, intercept measured first, arithmetic in the table, card to Eric if infeasible, X136 Part A checked |
| 6 R1 and stack dependencies | Target paragraph; guard `max` of phases (change 10); phases reported separately (change 11) |
| 7 guard pipeline | change 10: generate.py family, RSS calibration, split fit and check cells, fixed cost, existing factor, mutation control, no live 10k test |
| 8 API and tests | changes 4 (`TrainingData.batch`, `to_tensor` docs), 1 (`subset` kept compact), 7 (callers, `_DISPATCHING`), Tests section |
| 9 regeneration rule | change 8: same-machine A/B, exact, 4 draws each everywhere; rule stated |
| 10 witness strength | change 8 witness law |
| 11 mutation controls | change 8 list |
| 12 zero-copy baseline | change 1 |
| 13 pickle-size witness | change 9 |
| 14 F2 bundling | F2 moved to the minors PR |
| 15 ownership and overlap | change 10 ownership; coordinator told of the X137 overlap |
| 16-20 notes | taken (build order in change 1; attention mask per chunk in change 4; `n_folds` defaults in change 11) |

Review 2:

| item | disposition |
| --- | --- |
| 1 carry for `(n, 1)` blocks, F-ordered baseline | change 2: statistics on padded C-ordered chunks, carried in `(S, W)`; change 1: C-contiguous blocks; test and witness add both shapes |
| 2 A/B never chunks | change 3 `_chunk_bytes()`; change 8 forced small budget in unit witness and runner A/B; last-chunk mutation |
| 3 missing callers | change 4 (`TrainingData.batch`, `train(batch=)`, core learner and its tests, `train_fn` docs); change 1 (`n`, `JointSpec`, `rows=`); change 7 (`causality_probe`, docstrings, doctest) |
| 4 guard grid | change 10: functional form with C/F marks, grid varying every fitted count, held-out cells per count, learner-allowance rule, `TORCH_BYTES` on top of `WORKER_BYTES`, placement in `predict()`, network-only composition |
| 5 per-epoch rebuild | change 4 float32 compact cache; cache in changes 6 and 10; wall time in the A/B (change 8) and change 12 |
| 6 arithmetic | change 6 corrected; change 1 "one eighteenth" |
| 7 casts | change 3 forward-chunk rows include `4 x (R + 1)` |
| 8 ensemble mean | change 5 formula; `n_networks=2` witness; combined cell |
| 9 invariance wording | option 3 and change 8 reworded; rule conditioned on the runner A/B |
| 10 pin-against-pin | change 8 |
| 11 phase peaks | change 11 |
| 12 baseline conditions | change 1 (finite through `nan_to_num`, C-contiguous copy, 1M figure restated) |
| 13 pickle witness | change 9 fixed epochs |
| 14 order | Order: calibration and guard before the implementation review |
| 15 section 4 ladders | change 11: 300k, p ladder at 100k, R2 |
| 16 new test module | Tests section |

Review 3 (delta check of rev 3; its numeric checks of the statistics carry and the float32 cache
passed):

| item | where answered |
| --- | --- |
| must-fix 1 guard placement | change 10 "Placement": `max(joint_phase, recursion_phase)`, `FitCounts.joint`, draw family for `"network"` |
| must-fix 2 forward activations | change 3 forward rows include `act_per_token`; change 10 activation term is the max of training batch and forward rows |
| must-fix 3 default-route time cell | change 11 time cell (network, default module, 10 folds, `n_jobs=1`, 4 cores); decision rule reads it |
| should-fix 1 cost from planned_fits | decision rule: cost statement from `_planned_fits`; first-epoch projection is an extra line |
| should-fix 2 repeat rule | change 11 time cell repeat rule |
| should-fix 3 F3 review | decision rule |
| should-fix 4 LP objective, `_factor()` | change 10 calibration rule |
| should-fix 5 extrapolation checks | change 10 calibration rule |
| should-fix 6 wall-time pair at 10k | change 11 |
| should-fix 7 verbatim pin panel | change 2 exact test |

## Implementation-phase amendments (rev 3.2)

**A1. Per-worker intercept and the joint-path line (change 6; Eric's card, 2026-12-10 19:33Z).**
Measured on a 4-core cloud runner: a loky worker that imports torch and cleverly and builds one
`TDTransformerModule` holds about 354 MiB PSS (Python, NumPy, torch shared libraries and
allocator arenas), so four workers carry about 1.4 GB before any panel data. Eric chose to state
the intercept separately: the joint-path line is **8 designs and 3 GB above the data, with the
fixed per-worker torch intercept stated separately** (the acceptance table reports
`intercept x n_jobs` as its own column). The joint path does not cap its workers.

**A2. Torch CPU kernels are not batch-size invariant; forward chunks are powers of two
(changes 3, 5 and 8).** Measured on the cloud machine (torch 2.15.0+cpu): predicting 137 held-out
units of the witness law in chunks of 3, 7, 10, 11, 13, 14, 15, 18, 19, 21, 23, 26, 27, 31, 35,
38 or 39 rows gives predictions that differ from one chunk of 137 (at 7 rows, up to 7.4e-9 in a
censoring probability, about one float32 ulp in a logit, on the last row of some chunks); chunks
of 1, 2, 4, 5, 6, 8, 9, 12, 16, 32, 64 and 100 matched. Review 1 measured invariance only at 64,
4096 and 12000. The pin has the same sensitivity to `predict_batch_size`. Consequences:

- `_forward_rows` rounds its row count **down to a power of two**. Under the default 64 MiB budget
  the prediction chunk is `min(predict_batch_size or 4096, forward rows)`; on the canonical laws
  (n = 2,000) every held-out fold fits one prediction chunk at the pin and on the branch, so their
  prediction chunks coincide. (Correction, design review of the briefs: the forward rows also set
  the loss-evaluation chunk, `eval_rows`. On G63 they are 256, so the branch scores the 1,280
  training and 320 validation units in chunks of 256 where the pin scores each set in one pass.
  The default-budget A/B therefore does test chunked loss evaluation.) At large n, when the forward rows fall below 4096, prediction chunks differ from the
  pin's and predictions may move by about one float32 ulp, the same size as changing
  `predict_batch_size` at the pin. This is kernel rounding, not a result change, and the
  implementation review checks the wording.
- The unit witness (`tests/unit/test_joint_panel_chunks.py`) forces a build chunk of 5 rows and a
  forward chunk of 4 rows; fold 0 has 156 training and 157 held-out units, so each forced
  chunking ends on a chunk of one unit. The prediction check compares against the pin's
  `predict_heads` chunked at the same size, which is the pin's own behaviour at that
  `predict_batch_size`. The ensemble-mean mutation needs `n_networks=3` (halving two logits is
  exact, so a two-member mean cannot tell `acc / M` from `acc += h / M`); the witness uses three
  networks.
- **Runner A/B (change 8 (b)):** the forced small budget sets the **build** chunk to about 7 to 50
  rows (n not a multiple of it) and leaves the **forward** chunk a power of two (64 rows, through
  the same `_chunk_bytes()` value rounding down). The runner reports the maximum absolute
  difference of every compared quantity whenever a comparison is not exact. Reading rule: the
  default-budget comparison decides `study moved` (it is what the studies run). A forced-budget
  non-identity confined to forward-pass rounding (build-only forcing exact, differences at the
  float32-ulp level) is a kernel batch-size effect; the thread records it and brings it to the
  implementation review, and it does not by itself make the change result-determining. Any
  non-identity at the default budget, or in the NumPy part, follows the rule of change 8.
- **Loss-only differences (decided before launch).** If a comparison differs only in the loss
  tuples, by float32-ulp-sized amounts, while `n_epochs`, `best_epoch`, every `state_dict`,
  every prediction digest and every estimate and variance are identical, it is kernel rounding in
  the loss-evaluation chunks: the reported losses are diagnostics, and nothing a study reads
  moved. It is recorded and brought to the implementation review, and is not result-determining.
  Any difference in `best_epoch`, a state, a prediction or an estimate follows change 8.
- The A/B adds a build-only budget (`--budget build`: build chunk 23 rows, forward chunk at the
  default), so a forced-budget difference splits into its build and forward parts.


**A3. No 1,000-level categorical cell (changes 10 and 11).** `LongitudinalData.from_frame`
refuses a covariate with more than 50 levels (`_MAX_COVARIATE_LEVELS = 50`, `DataError`: "encode
it yourself"), so a 1,000-level column never reaches the joint fit. The harness layout already
gives categorical columns 5 to 50 levels, so the widest one-hot expansion the joint path can see
is in every cell, and token width is varied by p = 20, 100, 400 (calibration) and p = 300
(held-out). The calibration grid drops its categorical cell and the held-out set drops its 10k
categorical cell. After the design review of the briefs the grid adds a second worker cell
(`n_jobs=4`, 30k, default network: the per-worker slope against the panel and helper terms) and
a training-batch cell (`batch_size=1024`, 5k, default network: at the default batch of 64 the
no-grad forward chunk always binds, so the activation term's batch branch was never measured):
20 cells, 40 with twins. The held-out and check cells are `cells.py heldout`.

**A4. Calibration cells run `max_epochs=2`; the R1 time cell carries a sidecar (changes 10 and
11).** Every shape the joint phase holds (compact cache, chunk buffers, parameters, optimizer and
best-state copies, activations) exists from the first epoch, so the calibration cells train two
epochs. The claim is tested in range by one control: the default network at 10k with its
default epochs (RSS twin only), whose joint-phase reading must sit with the two-epoch 10k
default cell (the remaining risk is allocator creep over epochs). Held-out tiny-network cells
keep two epochs like the grid; the default-network R0 cells run the default epochs. The R1
time cell records the joint and recursion phase walls apart, so F3, if needed, targets the slower
phase. Runner brief: `rows/X167/fixes/F1/guard/runner-brief.md`.

**A5. The guard's joint family as fitted (change 10).** Recorded at tmle `claude/x167-f1` b202dd66
(code 8ec5cf22). Differences from change 10 as planned:

- Per worker, a fitted `torch_worker` intercept replaces `j * TORCH` (A1: the worker's PyTorch
  pages are mostly shared, so a full parent intercept per worker overstates the tree).
- One worker's computed part adds the forward chunk to the build chunk, prices parameters as
  `4 P * 5` (weights, gradients, two Adam moments, best-epoch copy) per network, and adds the
  fitted `activation * batch_size * a` and `residual * n_fit * c_w` features.
- The constants stand alone (`JOINT`, `JOINT_RANGE`), not inside the family table.
- Stage 1 of the linear program fits `torch`, `activation`, `residual` on the one-worker cells:
  minimax of the margined prediction over the resident (rss) reading, floors MARGIN x traced and
  1.10 x rss. Stage 2: `torch_worker` is the least value keeping each four-worker tree's PSS
  reading and each worker's share at the 1.10 floor. Traced readings at four workers see only the
  parent's Python allocations: floor only, not in the FACTOR ceiling or the quoted readings.
- The fitted networks every fold returns are a resident term through the recursion; `predict`
  takes max(joint phase, recursion + joint residue), where the residue is the stitched
  predictions, the kept networks, PyTorch in the parent and, when the recursion runs workers,
  `jobs * torch_worker`.
- Folds are not a `JOINT_RANGE` field (every cell ran 10 folds); the held-out set's fold cell
  checks them.
- Fitted (`joint/constants.json`): torch 303,639,112 B, torch_worker 23,970,308 B, activation
  1.6906, residual 3.6858. Box: n 2,000-30,000, T 3-8, regimens 1-4, stored values per unit
  136-1,467, networks 1-5, batch 64-1,024, d_model 8-32, layers 1-2. Readings: joint phase
  1.10-2.98x its reading, whole call 1.14-3.10x (FACTOR 3.5); without the joint terms the
  guard's pre-margin estimate is 0.10-1.27 of the resident peak (mutation control).
- A4 control: the default-epoch 10k cell read 531.9 MiB in the joint phase against 531.2 MiB at
  two epochs, so two-epoch calibration holds.
- Per-cell counts come from `rows/X167/fixes/F1/guard/collect.py`, which replays each cell's call
  up to `check_fit` and records `fit_counts`; counts match the sidecars on every field.

**A6. Implementation review remediation, R1 time and the held-out acceptance rule.** Opus medium
implementation review of tmle `claude/x167-f1` at b202dd66 (no blocker, 2 major, 4 minor; it
also covered the X163 guard invariants, since no live thread owns X163). Remediated at 0c4171f6:

- `JOINT_RANGE` gains `heads` (2-4), `d_ff` (16-64) and `folds` (10-10): a fit with any of them
  off the calibration is named as extrapolation (M1). This supersedes A5's "folds are not a
  `JOINT_RANGE` field".
- A joint fit inside the joint box on the plain setup (family ltmle, levels at most 2, one cause,
  no MSM, no learned nodes, not pooled, no drift, no adaptive density) is no longer also held to
  the recursion family's FITTED/EXTENSIONS box: the joint cells measured the whole call, so all
  41 calibration cells read in range (M2). Off that setup the family box still applies (test).
- Refusal figure test, test docstring and the edge-shape witnesses (single regimen, one-column
  and zero-column nodes, budget-independence) added (m1-m3). m4 is the held-out run below.
- R1 time (runner C, plans #1561): cold wall 84.3 min on 4 cores (torch 2.15.0+cpu), under the
  4 h line, so F3 is not fixed in the F1 PR (it is not a finding at this wall).

- A stacked initial fit (`joint_initial="stack"`) was never calibrated: the joint counts carry
  it and the guard names it as extrapolation (tmle 99b2c364, unit test on the wiring). Job H's
  stack cell checks the floors only.

Held-out run (job H, `guard/runner-brief.md`, sets `heldout-1` to `heldout-4`, torch 2.15.0+cpu
as in job B). It restores change 11's check cells: 10k cells one count off the grid each (T 6,
R 3, three networks, p 300, four jobs), folds 1 and 2 (and 2 folds at four jobs, the
fewer-folds-than-workers branch), the 5k default network at batch 256 (the activation term),
the 10k ensemble with 10 folds and 1 fold, the default network at R0 with one and four jobs, the
tiny network at 100k (p 20, 100, 300) and 300k, the stacked initial at R1 with the R1 learners,
and R2. Not restored: the 1,000-level cell (A3). Of the 10k cells, p 300 and T 6 are the real
interior tests (memory is concave in p and T on the grid); the rest are sanity checks, and the
fold cells move only small terms (about 1% at 10k tiny). Records via `collect.py ... held-`.

Acceptance, cell by cell, read mechanically with the guard at the run's commit and the cell's
collected counts (`joint`, `whole`, `per_worker` as `collect.py` defines them):

1. Floors. MARGIN x `joint_bytes(counts)` against the `joint` reading, and
   `predict(counts).predicted` against the `whole` reading: each at least MARGIN x a traced
   reading (one job) and at least 1.10 x a resident reading; at four jobs at least 1.10 x the
   tree's PSS reading, and the worker part at least 1.10 x `per_worker`.
2. Ceiling. `predict(counts).predicted` at most FACTOR x the `whole` resident reading (one job)
   or PSS reading (four jobs). A ceiling miss adds a joint branch to `_factor()` under change
   10's rule (stated with the cell); it never lowers the prediction by a refit.
3. Range. Cells inside `JOINT_RANGE` on the plain setup read `outside_range` None; every other
   cell names its count. Extensions: n to 100,000 only if all three 100k-at-p-100 cells pass
   (tiny one job, default one job, default four jobs); to 300,000 only if, in addition, the 300k
   cell passes. Folds to 1-10 only if f1, f2 and f2-j4 pass; to 2-10 if f2 and f2-j4 pass and f1
   does not; otherwise unchanged. Every extension is stated in the reference section. The
   stack, ensemble and R2 cells check floors and the ceiling and extend nothing.
4. Misses. A floor miss is fixed by one refit round only: the new held-out cell that replaces
   the missed one is written into `cells.py` before the refit; the missed cell joins the fit;
   after the refit every held-out cell is read again against the new constants. A cell that
   joined the fit never justifies a range extension (a fresh cell at that count does). A second
   miss leaves `JOINT_RANGE` at the calibration box and goes back to review. A stack floor miss
   is answered by keeping the stack outside the joint setup (as now), not by a refit.
5. Replication. One run per cell. A reading within 3% of a floor or the ceiling gets one more
   RSS run on the same machine (pre-registered here), and the larger reading decides.

**A7. Held-out readings (job H), the one refit round and its replacement cells.** Jobs H1-H4
(plans #1566, #1569, #1567, #1572; tmle 99b2c364, torch 2.15.0+cpu) completed all 32 cells.
Read under A6 at 99b2c364:

- Floors met by 26 cells. Misses (6 readings, 4 cells): tiny 10k at four jobs, worker part
  1.08 x `per_worker` (floor 1.10); tiny 100k p 300, joint phase 0.92 x RSS and 1.11 x traced
  (floor 1.35); tiny 300k p 100, joint phase 1.00 x RSS and 1.16 x traced; R2 (default network,
  p 300, L1), joint phase 0.92 x RSS. Whole-call predictions held every floor (at most 3.21 x,
  under FACTOR 3.5), so no ceiling branch. The 100k and 300k misses say the residual term
  (bytes per training row and stored value) is too small at large n x width; the R0 default
  cells (H2) and the stack cell (H4) passed.
- Rule 4, one refit round: the six missed readings join the fit (tmle `joint/held.jsonl`,
  `joined`); the replacement cells below are written into `cells.py` (sets `heldout-5`,
  `heldout-6`) before the refit is committed. Refit: torch 294,949,719 B, torch_worker
  15,281,033 B, activation 1.6906, residual 8.2833 (was 303,639,112 / 23,970,308 / 1.6906 /
  3.6858). After it, all 41 calibration cells and all 32 held cells meet every floor and the
  ceiling (whole call at most 3.21 x, joint phase at most about 2.98 x).
- Rule 3 at the refit, provisional until H5 and H6 are accepted: the three 100k-at-p-100 cells
  (tiny j1, default j1, default j4) pass and none joined, so n extends to 100,000; f1, f2 and
  f2-j4 pass, so folds extend to 1-10. The 300k cell joined the fit, so it extends nothing, and
  no fresh 300k cell is run: a 300k extension would admit 300k at p 400 (about 3x the joined
  cell's residual load, a predicted 28 GiB that no runner machine holds), so n stays at most
  100,000 and a larger fit gets the extrapolation clause. Tmle `held.jsonl` marks the cells that
  justify an extension (`extends`); a test asserts no cell is both joined and extending.
- Replacement cells (design review of A7, Opus medium, remediated): each at a count no fitted cell
  has, at the missed scale and at least as hard as the missed cell. Tiny 20k at four jobs (for
  tiny 10k j4; calibration j4 cells are at 5k and 30k), both twins; tiny 100k at p 400 (for 100k
  p 300; p 400 is the box's widest stored-value count, 1,467 per row, so the cell tests the
  residual term past every fitted n x width), both twins; default network 100k at p 400 with the
  R1 learners (for R2; it is also the default network's corner check at 100k), RSS only. Rule 5
  replications (RSS only), for the two non-joined held cells within 3% of a floor after the refit:
  the 5k batch-256 default cell (joint phase 1.12 x RSS) and tiny 10k f2-j4 (worker part 1.12 x).
  Predicted bytes at the refit constants stay under the cells' 13 GB budget (largest about 9.6
  GiB), so the guard admits every cell.
- Headroom: the refit lowered both intercepts (torch by 8.7 MB, torch_worker by 8.7 MB) while it
  raised the residual slope, so the small-n cells moved toward their floors. The linear program
  holds its binding cells at the floor by construction (calibration: tiny j4 worker part 1.10,
  default batch 1,024 and five networks phase 1.10; held: tiny 10k j4 worker part 1.10, 100k p
  300 traced 1.35). Every non-joined held cell within 10% of its floor: b256 1.12, f2-j4 worker
  1.12, T6 1.15, R3 1.16, f2 1.18, m3 1.19, ensemble 1.19, p 300 at 10k 1.20 (each RSS phase or
  worker part against 1.10).
- Acceptance of `heldout-5`/`heldout-6`, mechanical: the A6 rules against the 278c3f6e constants,
  with no further refit, and nothing else (no `_factor()` branch, no constant edit) may change the
  guard's prediction for any of the 41 calibration or 32 + 7 held cells before the PR. A cell that
  ends in any status other than `completed` (`memory_guarded`, `timed_out`, `error`,
  `memory_budget`, ...) counts as a miss, with no rerun. For a replication the larger of its two
  readings binds: if that reading misses a floor, it is a miss. Any miss is A6's second miss:
  `JOINT_RANGE` goes back to the calibration box (n 2,000-30,000, folds 10) and the guard goes
  back to review before the PR. The f2-j4 and b256 cells, and the n and fold extensions, stay
  provisional until H5 and H6 are accepted; the tmle PR opens only after that.
- Rule 5 amended: the H1-H4 machines are gone, so a replication runs on a new machine of the same
  class (4 vCPU, same CPU vendor and family as the original's README, torch 2.15.0+cpu, at least
  14 GiB); the runner records the CPU model, and `held.jsonl` keeps both readings. Taking the
  larger reading only makes a floor harder to pass.

### A8 (rev 3.6): H5/H6 readings, the second miss, and the review disposition

- Readings at the 278c3f6e constants (plans #1573, #1575), all `completed`. Tiny 20k j4: joint
  phase 1.34 x RSS, whole call 1.53 x, worker part 1.16 (pass). Tiny 10k f2-j4 replication:
  worker part 1.11 at the larger reading (pass). Default 5k batch 256 replication: joint phase
  1.11 at the larger reading (pass). Tiny 100k p 400: joint phase 1.05 x RSS (floor 1.10) and
  1.29 x traced (floor 1.35): MISS. Default 100k p 400: joint phase 1.05 x RSS: MISS.
- Under A7 this is the second miss. `JOINT_RANGE` is back to the calibration box (n 2,000-30,000,
  folds 10; tmle 1c7ff34b), no held cell extends the range, and `held.jsonl` marks the three p 400
  readings `missed`; a test pins each missed cell as failing its floor and reading outside the
  range (tmle 3c77126f). The constants are unchanged; there is no third refit.
- The test's traced floor was 1.0, laxer than rule 1 and the linear program's `_joint_floor`
  (MARGIN); it is now MARGIN, and every non-missed cell still passes.
- Review (Opus medium, after the miss): ship with the calibration box. The guard refuses on the
  whole-call prediction (`MARGIN x (max(joint, recursion) + band + learner)`), not the joint
  phase; on the missed 100k p 400 cells that prediction read 2.45 x RSS and 3.01 x traced, inside
  the floors and the factor, and the recursion term drives it there. The R0 cell reads 2.65 x.
  Refusals are safe; past 30,000 units or at other than ten folds the refusal names the fit as an
  extrapolation.
- The shortfall is in the residual term's form, not its constant: the readings grow convexly in
  width x rows (log-log slope above 20M stored values 1.41 RSS, 2.11 traced; an `n_fit x cw^2`
  term halves the residual RMSE). One wide series at large n cannot identify that term. The
  in-box corner at 30k units and p 400 is unmeasured; its joint phase projects to 1.075-1.13 x
  (possibly under the 1.10 floor) and its whole call to about 2.2 x. Follow-up (after 0.2.11,
  under the save-usage rule): a residual term in width x rows, a new calibration with large-n
  wide cells including that corner, then fresh held-out cells.
