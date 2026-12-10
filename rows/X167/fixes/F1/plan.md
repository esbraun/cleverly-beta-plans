# X167-F1 fix plan: a Deep LTMLE fit stores each token at its own width, builds padded batches on demand, and the memory guard sees it

Rev 1, 2026-12-10. One cleverly-tmle PR. Finding:
[X167-F1](../../../../external-review/library-audit-2026-12-06/findings/X167-F1.md) (blocker,
memory), with the `n_jobs` and time evidence of
[findings review 1](../../findings-review-1.md) items 1, 2 and 4. Pinned cleverly-tmle `4b50873d`;
line numbers are from that commit. Owner: the X167 fix thread (by default this audit thread's
implementation phase).

## Problem in one paragraph

`panel_tokens` (`longitudinal/joint.py:274-306`) stores every unit's `1 + 4T` tokens in one
float64 `(n, S, width)` array whose width is the widest token, the encoded baseline (355 columns
at p = 100), though a time-varying token uses 10 columns and a treatment, censoring or outcome
token one. At T = 5 the array is about 21 x 355 = 7,455 floats per unit where the data are
355 + 5 x 13 = 420: about 18 times padding. Every later step then copies that array whole, in
float64: each fold's `tokens.subset(train)` and `subset(test)` (`joint.py:390-413`), the scaling
statistics' temporaries (`learners/torch/transformer.py:1403-1411`), the standardized observed
array and one standardized counterfactual array per regimen (`_fit_tensors`, `:923-945`;
`regimen_values`, `:1414-1436`; `_standardized`, `:1076-1078`), their float32 copies, and each
epoch's unbatched full-set loss evaluation (`learners/torch/_core.py:1023-1028`, `:1069-1075`).
The result is about 120 designs above the data at one job (0.39 GB per 1,000 units, about 39 GB
at R0) and about 540 designs at `n_jobs=4` (5.33 GB above the data at n = 3,000,
`rows/X167/scale/njobs4-n3000.record.json`), because each fold worker builds its own copies.
The LTMLE memory guard (`longitudinal/_memory_guard.py`) has no joint term, so it predicts the
shipped fit's arrays (65.7 MiB against a measured 1,019 MiB at n = 2,000) and admits fits that
cannot finish.

## Target

Section 4 of the audit plan, at R0 and R1 with the default `TDTransformer()` and the default
estimator settings, one job and `n_jobs=4`: peak above the data at most 8 designs and at most
3 GB; no extrapolation above 8 GB at n = 1M. The memory guard's prediction for a joint fit lies
between the measured peak and twice it on every acceptance cell, so it neither admits a fit that
dies nor refuses one that fits (the plan's major definition).

## Options considered

1. **Per-token-type input projections** (a baseline `Linear(w_b, d)`, a time-varying
   `Linear(w_t, d)`, scalar tokens through `Linear(1, d)`), with compact storage. Removes the
   padding at the source but changes the network's parameterization, so every G63 and S-d
   (G68) number moves and both studies regenerate (S-d alone was about 950 CPU-h). It also moves
   away from the canonical dltmle embedding, which Eric asked to default toward (X94 note,
   2026-12-02). Rejected: result-changing with no statistical gain; the padding is a storage
   choice, not a modelling one.
2. **float32 storage of the padded array only.** Halves the memory; still about 60 designs and
   about 20 GB at R0. Rejected: does not meet the target.
3. **Compact storage, padded batches built on demand (chosen).** Store each token block at its
   own width; standardize and pad only the rows of one mini-batch, in the same float64 order of
   operations as today, then cast to float32. The network's input is bit-for-bit what it is at
   the pin, so no study result moves (verified, change 6). Every full-panel copy becomes a
   batch-sized one.

## Changes

1. **Compact `PanelTokens`** (`longitudinal/joint.py`). Replace `values (n, S, width)` with the
   blocks the panel already has: `baseline (n, w_b)`, `covariates (n, T, w_t)` (or one array per
   node when node widths differ), and `scalars (n, 3T)` for treatment, censoring and outcome
   tokens, each float64 as built today, plus the layout (`token_width`, each token's block and
   column count, positions). `visible`, `at_risk`, `treatment`, `uncensored`, `event`, `final`
   stay. `subset(rows)` is replaced by row views: the fold code passes index arrays
   (`train`, `test`) and the batch builder gathers only a batch's rows. A method
   `padded(rows, *, arm=None, scale=None) -> (len(rows), S, width)` builds the padded float64
   batch: zeros, then each block written at its token positions and columns, the visibility
   mask applied as line 306 does today, the regimen substitution of `regimen_values` (treatment
   tokens take the arm, censoring tokens 1.0) when `arm` is given, and standardization by
   `scale` when given. The public surface changes (no backward compatibility, CLAUDE.md):
   `values` goes; `fit_panel`, `predict_panel`, `build_module` and the second-level-access docs
   move to the new type in the same PR.
2. **Scaling statistics on blocks** (`_token_scale`). Compute the weighted centre and spread per
   block column on the compact arrays. A padded column has no observing unit and keeps centre 0
   and scale 1, as today. The reductions sum over axis 0 of arrays laid out row by row, the same
   order as the padded array's axis-0 sum, so the statistics are bit-identical; a unit test
   asserts equality with the pin's `_token_scale` on the seam law and on the harness law at
   n = 500. The `present`, `values * present` and squared-deviation temporaries become per-block
   and per-chunk (chunks of `predict_batch_size` rows), so they are batch-sized.
3. **Training tensors by batch** (`_fit_tensors`, `joint_loss`, `_core.py` training loop). The
   observed and counterfactual inputs are no longer materialized. `_fit_tensors` returns the
   compact blocks (as float64 NumPy arrays or torch views without copy) and the small per-unit
   tensors; the batch loss gathers its rows and calls `padded(...)` once for the observed pass
   and once per regimen, then casts to float32, exactly as `torch.as_tensor(..., float32)` does
   today on the whole array. The `(n, S, S)` attention mask is built per batch from `visible`.
   The per-epoch `weighted(index)` evaluation loops over chunks of `predict_batch_size` rows
   and accumulates `(loss * weights).sum()` in float64. Mini-batch draws, the RNG stream and
   the optimizer are untouched.
4. **Fold workers** (`fit_networks`, `joint.py`). Workers receive the compact panel and their
   index arrays, never a subset copy; with joblib's loky backend the compact arrays are
   memory-mapped once above its threshold rather than pickled per worker. Each worker's own
   memory is then the batch tensors, the network, its optimizer and one prediction batch.
5. **Memory guard joint term** (`longitudinal/_memory_guard.py`, `fit_counts` / `predict`).
   Add a joint-fit branch: the compact panel (8 x n x (w_b + T w_t + 3T) bytes, plus the
   per-unit vectors), plus per concurrent worker (`effective_jobs`) the batch working set
   (`batch_size` and `predict_batch_size` rows x S x width x (1 + R) x (8 + 4) bytes for the
   float64 build and float32 copy, plus the activations of one forward and backward pass at
   `d_model`, `n_heads`, `d_ff`, S), the network's parameters, the optimizer state (x 3 with
   `keep_optimizer_state`) and `n_networks` members held at once, plus the stack recursion's
   shipped arrays under `joint_initial="stack"`. Constants are calibrated on the acceptance
   ladder's measured peaks (change 7), with the shipped guard's existing safety factor; the
   refusal message names the joint fit and its levers (`batch_size`, `predict_batch_size`,
   `n_jobs`). A test pins prediction against measured peak at two sizes (n = 2,000 and 10,000,
   tiny network) within [1, 2] x, and the 1 MiB control refuses with the joint figure.
6. **Result invariance witness.** Before any study question arises, the PR shows the change is
   numerically neutral:
   - a unit test fits the seam law with the pin's code path kept as a private reference
     function in the test module (the padded build of 4b50873d, copied verbatim) and asserts the
     float32 input batches are identical, element for element, for the observed and every
     counterfactual pass;
   - a deliberate-mutation control: shifting one block's column offset by one in `padded`
     must fail that test (CLAUDE.md, nonzero witness), and so must dropping the censoring
     substitution;
   - the G63 and S-d regenerate scripts (`tests/canonical/deep_ltmle_*/regenerate.py`) are run
     on their first 4 draws each (cloud, small) and compared with the committed records at the
     project's refit tolerance (about 1e-15 relative on estimates, exact on epochs). If every
     draw matches, the PR body states `study moved: none`. If the chunked evaluation in change
     3 moves a validation loss enough to change a stopping epoch on any draw, the moved study is
     regenerated in this PR (statistical merit; the compute cost goes to Eric on a decision card
     before launch, since S-d is about 950 CPU-h), and the chunk accumulation is first made
     order-identical if that is possible.
7. **Acceptance scale cells** (the audit harness, `rows/X167/probes/deep_route.py`, run by a
   runner thread on Sonnet medium after an Opus medium design review of the brief): n ladder
   2k, 10k, 30k, R0 (100k) with the tiny and the default network; `n_jobs=4` at 10k and R0; R1
   (CatBoost on the stack recursion's learners, `joint_initial="stack"`); a p ladder (p = 20,
   100, 400) at 10k; a 1,000-level categorical at 10k (the widest baseline token); and the
   `full_path_ensemble` cell at 10k. Records go to `rows/X167/scale/after/` and the X137
   evidence table `rows/X137/audit-evidence-X167.md` gains an "after" block. Pass: the target
   above on every cell; the guard within [1, 2] x on every cell.
8. **Time class.** See "Time class" below; the result of the default-network ladder decides
   whether change 8 is a docs cost statement only or adds a pre-run note.
9. **Docs** (`docs/technical-reference/longitudinal-tmle.md` "Memory": the guard now covers the
   joint fit, with its formula; `docs/user-guide/run-time-and-memory.md` "The joint network":
   memory grows with n x (data width), the levers are `batch_size`, `predict_batch_size` and
   `n_jobs`, and the measured R0 time and memory; the second-level-access section of
   `docs/user-guide/methods-learners.md` for the new `PanelTokens`). Run
   `python -m tests.docs_impact --worktree` and `nox -s docs`.
10. **F2 in the same PR** (minors batch, audit plan section 5): the two docs sentences of
    X167-F2 and its label test (a non-constant static plan and a known rule read the G68 key).

## Tests (targeted, cloud)

`tests/unit/test_joint_seam.py` (37 today, all must pass unchanged), the new invariance and
mutation tests (change 6), the scaling-statistics equality test (change 2), the guard tests
(change 5), `tests/unit/test_memory_guard*.py`, the torch module tests, and the docs runtime
check for any touched notebook. The full suite runs in CI.

## Time class

To be filled from `rows/X167/scale/default-*` and `ensemble-n2k` (audit phase cells).

## Order and handoff

1. Implementation (Opus medium), changes 1 to 6 and 9 to 10, on `claude/x167-f1` from main.
2. Implementation review (fresh Opus medium) of the diff, including the shared-test edits.
3. Invariance smoke (change 6, 8 draws) and the acceptance cells (change 7) by runner threads.
4. Guard constants calibrated from the cells; docs carry the measured figures.
5. PR, green CI, admin merge; fix-table row X167-F1 closed with `study moved: ...`.
