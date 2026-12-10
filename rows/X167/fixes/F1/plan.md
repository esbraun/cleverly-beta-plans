# X167-F1 fix plan: a Deep LTMLE fit stores each token at its own width, builds padded chunks on demand, and the memory guard sees it

Rev 2, 2026-12-10. Rev 2 answers [review 1](review-1.md); "Review-1 dispositions" at the end maps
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
   order of operations (raw, substitute, standardize, mask, float32 cast). The network's input,
   the scaling statistics, the losses that drive early stopping and the fitted weights are
   bit-for-bit those of the pin by construction, proved by a same-machine A/B (change 8).

## Changes

1. **Compact `PanelTokens`** (`longitudinal/joint.py`). Replace `values (n, S, W)` with the blocks
   the panel has: `baseline (n, w_b)`, the time-varying covariates (one `(n, w_t)` array per node,
   so node widths may differ), and `scalars (n, 3T)` for the treatment, censoring and outcome
   tokens, each float64, plus the layout (`token_width`, each token's block, column count and
   position). `visible`, `at_risk`, `treatment`, `uncensored`, `event`, `final` stay. The
   baseline is stored without a copy when `data.baseline` is already float64 and NaN-free (today
   `np.nan_to_num(np.asarray(...))` copies it; at n = 1M that copy is the difference between
   about 6.6 GB and about 3.8 GB). A method `padded(rows, *, arm=None, scale=None, out=None)`
   returns the padded `(len(rows), S, W)` float64 chunk in the pin's order: zeros, blocks written
   at their positions, the regimen substitution of `regimen_values` (treatment tokens take the
   unit's arm for that node, censoring tokens 1.0) when `arm` is given, in-place standardization
   (`-= centre`, `/= scale`) when `scale` is given, then the visibility mask applied as line 306
   does, into a reusable buffer `out`. `subset(rows)` stays as a cheap compact copy (row gather of
   the blocks, about one fortieth of today's), so its callers keep working; the fold code itself
   passes index arrays and never calls it on whole folds. `values` is removed, with its callers
   (change 7). No alias (CLAUDE.md).
2. **Scaling statistics on blocks, summed in the pin's order** (`_token_scale`). At the pin the
   statistics are axis-0 sums of `(n, S, W)` and `(n, S, 1)` arrays, which NumPy accumulates row
   by row. Per-block sums keep those bits only for blocks of two or more dimensions with more than
   one column; a 1-D sum, an `(n, 1)` block and a `w_b = 1` baseline switch NumPy to pairwise
   summation (about 3e-16 apart, review 1 item 1, `carry.py`), and a sum of chunk sums differs
   too. So the sums run chunk by chunk with a sequential carry:
   `acc = np.concatenate([acc[None], chunk_terms]).sum(axis=0)` for 2-D and wider terms, and a
   carried `np.cumsum` for any 1-D term; the totals come from the `(chunk, S)` visible x weights
   layout, never from a 1-D per-token present vector. Padded columns: their total is positive
   and their values are zero, so their centre is 0 and spread 0, hence scale 1, as at the pin.
   An exact-equality test (`np.array_equal`) against the pin's `_token_scale` (copied verbatim
   into the test module as the reference) covers `w_b = 1`, `w_t = 1`, an empty block, unequal
   node widths, T = 1, n not a multiple of the chunk rows, and nonzero centres in every block.
3. **Chunk rows from a byte budget.** One float64 chunk at 4,096 rows is 4,096 x 21 x 355 x 8 =
   244 MB (about 0.74 of a design at R0); with the out-of-place temporaries of `_standardized`,
   the `R + 1` passes and their float32 copies, the pin's sizing reaches about 3.3 designs per
   worker. Internal chunks are therefore sized in bytes: `rows = max(1, CHUNK_BYTES // (S * W * 8))`
   with `CHUNK_BYTES = 64 MiB` (a module constant, the guard reads it), one reusable float64
   buffer plus its float32 cast, regimen passes built one at a time into the same buffer.
   `predict_batch_size` stays the user's cap on prediction rows; the effective prediction chunk is
   the smaller of it and the byte-derived rows. Mini-batches of training (`batch_size=64`) are
   already small and keep their size and RNG stream.
4. **Training without full tensors** (`_fit_tensors`, `joint_loss`, `_core.train`). The observed
   and counterfactual inputs and the `(n, S, S)` attention mask are no longer materialized; each
   mini-batch gathers its rows and builds them through `padded(...)` (observed once, then each
   regimen), then casts to float32 exactly as `torch.as_tensor(..., float32)` does today. The
   per-epoch `weighted(rows)` evaluation runs the forward pass chunk by chunk under `no_grad`,
   concatenates the per-row float32 losses, and evaluates the unchanged
   `(loss * weights).sum() / total` once on the full vector. Review 1 measured per-row outputs
   of the default module bitwise equal for one batch of 12,000 rows and for chunks of 4,096 or 64
   (`batchinv.py`), so the losses, the early-stopping decisions, the loss histories in
   `NetworkDiagnostics` and the kept state are unchanged. The per-worker scaling statistics read
   the training rows by index from the panel (memory-mapped in a worker), never a gathered fold.
   **The `train_fn` hook:** `TrainingData` (`_core.py:432-470`, public) keeps its documented
   `loss(module, batch)` and `batch_loss(rows)` contract; `tensors` becomes a lazy batch view
   (`TrainingData.batch(rows)` returns the tensors of those rows) and `tensors` itself is removed.
   The API docs (`docs/api/learners.md`, `object-index.rst`) and the custom-training example move
   with it. `to_tensor` stays public and its docs say that on all rows it still materializes the
   full padded array.
5. **Prediction without `hidden` and member lists** (`predict_heads`, `predict_panel`). The
   internal prediction path drops `hidden` per chunk (the estimator reads only the heads), keeps
   no `observed` heads alive across regimen passes beyond the per-unit values it needs, and
   accumulates an ensemble's mean logits member by member rather than holding every member's
   heads. The public `predict_heads` keeps returning `hidden` when asked (documented as full
   size). Acceptance adds cells at `n_folds=1` and `n_folds=2`, where the held-out share is large.
6. **Fold workers** (`fit_networks`, `joint.py`). `map_parallel` already uses loky, which
   memory-maps arrays above 1 MB into `/dev/shm` (true at the pin; not a change). With compact
   blocks the shared panel is about one design in `/dev/shm` plus the parent's copy. No worker
   gathers whole-fold rows; each holds its chunk buffers, one mini-batch, the network, its
   optimizer and one prediction chunk. Before implementation the thread measures the per-worker
   fixed cost (a fresh worker importing torch and cleverly is about 400 MiB RSS; review 1
   estimates a 1 to 2 GB intercept at `n_jobs=4`) and writes the arithmetic into this plan's
   acceptance table: intercept + 2 designs + 4 x (chunk set + activations + model). At R0 a design
   is 0.33 GB, so 8 designs is 2.6 GB and the 3 GB line binds; if the intercept alone makes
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
   noted in the PR). `regimen_values` becomes a thin wrapper over `padded(rows=all, arm=...)` for
   tests only if a test needs the full array; otherwise it is removed with its callers.
8. **Result-identity proof: same-machine A/B.** Identity holds by construction (changes 2 to 5);
   the proof is an A/B on one machine, pin `4b50873d` against the branch, with exact equality
   (not a tolerance) of estimates, standard errors, every fold's `n_epochs`, `best_epoch`, both
   loss tuples, and the kept networks' `state_dict` bytes. It runs (a) as a unit test on a small
   witness law against the verbatim pin reference functions kept in the test module, and (b) as a
   runner job on the first 4 draws each of the G63 (`tests/canonical/deep_ltmle_crossfit`) and
   S-d (`tests/canonical/deep_ltmle_stack`) regenerate scripts, run once at the pin and once on
   the branch in the same venv. The committed records hold no epochs or losses, so they are not
   the comparison. The witness law has a known dynamic rule with per-unit arms (a row-gather bug
   shows), non-contiguous fold indices, unequal weights, censoring with masked tokens, and nonzero
   centres in every block (CLAUDE.md: exact-law checks are blind to terms that vanish). Mutation
   controls, each of which must make the witness fail: shift one block's column offset by one in
   `padded`; drop the censoring substitution; drop the treatment substitution; mask before
   standardizing; replace the sequential carry with a pairwise sum (fails on the `w_b = 1` case).
   **Rule:** if every comparison is exact, the PR body says `study moved: none` and needs no
   provenance declaration (src edits, CLAUDE.md). If any non-identity remains by construction,
   the change is result-determining and G63 and S-d regenerate whatever the smoke shows; the
   compute (S-d about 950 CPU-h) goes to Eric on a decision card before launch.
9. **No panel in the fitted learner.** A test asserts that a fitted `TDTransformer` (and under
   `keep_learners=True`, the kept fits) holds no reference to the panel or to an n-sized array,
   and that its pickle size does not grow with n (n = 500 against 2,000, within 1 KB).
10. **Memory guard joint family** (`longitudinal/_memory_guard.py`, generated by
    `tests/diagnostics/x106_j2d_memory/generate.py`). The joint term joins the existing pipeline:
    a new family in `CONSTANTS`, `FAMILIES` and `RANGES`, committed calibration records, the
    generated tables in `docs/technical-reference/longitudinal-tmle.md` "Memory" (which
    `tests/unit/test_longitudinal_memory_guard.py` already requires), and a `RANGE` for the joint
    learner with an explicit extrapolation clause for non-default `d_model`, `n_layers`, `d_ff`,
    `n_networks` and `batch_size` (outside the calibrated range the guard says it extrapolates,
    as the shipped families do). Terms: a fixed cost (process plus torch import) per worker; the
    compact panel and per-unit vectors (parent, plus one shared copy when `n_jobs > 1`); per
    concurrent worker (`effective_jobs`) the chunk set from `CHUNK_BYTES`, one mini-batch's
    activations forward and backward at `d_model`, `n_heads`, `d_ff`, `S`, the parameters, the
    optimizer state (x 3 with `keep_optimizer_state`), and one ensemble mean. The stacked fit's
    prediction is `max(joint phase, recursion phase)` (the phases do not overlap), with the
    recursion phase from the existing families. The refusal uses the module's existing factor
    (`FACTOR = 3.5` on the upper side, `MARGIN = 1.35`), not a new one; "within [1, 2] x" of rev 1
    is replaced by the module's existing acceptance rule. Calibration is on RSS peaks measured in
    a fresh subprocess per cell (tracemalloc does not see torch's native allocations), fitted on
    an n ladder (2k, 5k, 10k, 30k; tiny and default network), and checked on held-out cells (R0,
    `n_jobs=4`, the p ladder, the 1,000-level categorical, the ensemble, the stack, `n_folds=1`).
    Unit tests: the constants equal the committed calibration records; a traced witness on the
    NumPy part at small n; and a mutation control: with the joint term removed, the 1 MiB control
    refusal falls back to the shipped 65.7 MiB figure and the test fails. No live 10k fit in the
    unit suite (`tests/ci-budget.json`). Ownership: `_memory_guard.py` is the X163 module
    owner's (X137 and X168-F6, branch `claude/project-thread-xf4rn5`, have guard work in flight);
    the fix thread rebases onto whichever has merged and asks the owner thread for sign-off on
    the diff before merge.
11. **Acceptance scale cells** (audit harness, `rows/X167/probes/deep_route.py`, run by a runner
    thread on Sonnet medium after an Opus medium design review of the brief): calibration cells as
    in change 10; check cells R0 (tiny and default), `n_jobs=4` at 10k and R0, R1 (stack with
    CatBoost recursion), the p ladder (20, 100, 400) at 10k, a 1,000-level categorical at 10k,
    `full_path_ensemble` at 10k, `n_folds=1` and `2` at 10k. Records to `rows/X167/scale/after/`;
    the X137 evidence table `rows/X137/audit-evidence-X167.md` gains an "after" block with the
    joint and recursion phases in separate columns. Pass: the target on every check cell's joint
    phase; the guard's rule on every check cell; the 1M extrapolation (one job) at or under 8 GB.
12. **Time class.** See "Time class" below.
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
changes 2, 4, 8, 9 and 10. `tests/unit/test_joint_seam.py` (37 today) must stay green but stubs
`fit_networks`, so it is not evidence for this change. The full suite runs in CI.

## Time class

To be filled from `rows/X167/scale/default-*` and `ensemble-n2k` (audit phase cells, running).

## Order and handoff

1. Measure the per-worker intercept (change 6) and record it here.
2. Implementation (Opus medium), changes 1 to 10 and 13, on `claude/x167-f1` from main.
3. Implementation review (fresh Opus medium) of the diff, including the shared-test edits.
4. A/B identity job (change 8b, 4 draws each of G63 and S-d, pin and branch) and the calibration
   and check cells (changes 10, 11) by runner threads; briefs reviewed (Opus medium) first.
5. Guard constants generated from the calibration records; docs carry the measured figures.
6. PR, green CI, admin merge; fix-table row X167-F1 closed with `study moved: ...`.

## Review-1 dispositions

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
