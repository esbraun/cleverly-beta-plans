# X167-F1 plan review 2 (rev 2)

Reviewer: Opus (medium), subagent. Code pinned at `4b50873d` (verified with `git log -1`). The
"Time class" section is a placeholder and is not reviewed. Scratch checks are in `/tmp/x167rev2/`
(`carry1.py`, `carry2.py`, `buildcost.py`), run with numpy 2.5.5 in the cleverly-tmle `.venv`.
Plan line numbers refer to `rows/X167/fixes/F1/plan.md` rev 2.

## Verdict

**Ready after listed fixes.** Rev 2 answers most of review 1 for real. The chunked epoch
evaluation, the byte-sized chunks, the dropped `hidden`, the `n_jobs=4` escalation path, the
split of the R1 phases, the guard pipeline, the witness law and the mutation list are all now
specified. The chosen option does not need rethinking.

Five items are still must-fix. Each is a gap in the plan's text that implementation would hit:

- the summation carry is still not exact for two layouts the real code produces;
- the A/B proof never exercises chunking;
- callers of the shared `TrainingData` and `train` contract are missing;
- the guard's calibration grid cannot identify the terms it names;
- the per-epoch rebuild cost is unmeasured.

Rev 3 needs a delta re-check of must-fix items 1, 4 and 5 only. Items 2 and 3 and the should-fix
items can be checked at implementation review.

## Review-1 closure

| item | closed? | note |
| --- | --- | --- |
| 1 summation order | partly | must-fix 1 below: `(n,1)` blocks and the F-ordered baseline |
| 2 float64 epoch accumulation | yes | change 4, plan:105-111. The forward invariance is empirical, not by construction (should-fix 9) |
| 3 chunk in bytes | yes, arithmetic short | should-fix 7: the R+1 float32 casts are not counted |
| 4 `hidden` and members | yes | should-fix 8: the ensemble-mean formula, and a combined cell |
| 5 `n_jobs=4` | yes | should-fix 6: the "3 GB binds" arithmetic is wrong |
| 6 R1 and stack | yes | should-fix 11: how a phase peak is measured |
| 7 guard pipeline | partly | must-fix 4 |
| 8 API and tests | partly | must-fix 3 |
| 9 regeneration rule | partly | must-fix 2; should-fix 10 (pin-vs-pin control) |
| 10, 11 witness, mutations | yes | extend per must-fix 1 and 2 |
| 12 zero-copy baseline | yes, with a caveat | should-fix 12 (finite check, F order) |
| 13 pickle-size witness | yes, flaky as written | should-fix 13 |
| 14, 15 | yes | |

## Must-fix

### 1. The sequential carry is still not exact for `(n,1)` blocks or an F-ordered baseline (change 2)

Plan:79-91 uses `np.concatenate([acc[None], chunk_terms]).sum(axis=0)` "for 2-D and wider terms"
and a carried `np.cumsum` "for any 1-D term". Two layouts the real code produces still break
exactness:

- **A 2-D block with one column** (`w_t = 1`, `w_b = 1`, or any `(chunk, 1)` term) is 2-D, so the
  plan sends it down the concatenate path. NumPy coalesces `(m, 1)` to 1-D and sums it pairwise.
  `carry1.py`, n = 10,007, chunks of 4,096: for `(n,1)` and `(n,1,1)` the concatenate carry is not
  equal to the sequential reference (`False`). For `(n,3)` it is equal. The carried cumsum on the
  raveled column is exact (`carry2.py`: `True`). Plan:82-84 names the `(n,1)` case as a problem,
  then plan:85 routes it by dimension, not by column count.
- **The baseline is F-ordered in practice.** `LongitudinalData.from_frame(...).baseline` is
  `f_contiguous=True, c_contiguous=False` (checked on `make_longitudinal_survival`). Change 1
  (plan:68-70) stores it without a copy. Then:
  - `baseline * present` inherits F order;
  - `.sum(axis=0)` on an F-ordered `(n,5)` array is not sequential (`carry1.py`: `False`);
  - a concatenate carry on an F-ordered product is not sequential either (`False`).
  The pin never sees this, because line 306's `values` is a fresh C-ordered `(n,S,W)` array.
  Row gathers from an F-ordered block are also strided and slow.

Fix: form each chunk's terms in one C-contiguous layout whose inner extent is always above 1, and
carry that. The simplest version computes the statistics on the padded `(chunk, S, W)` chunk that
`padded()` already builds (without `scale`). That is the pin's own layout: `carry2.py`, a C-ordered
copy of an F-ordered source, carried in `(S,W)`, gives `True`. It needs no new buffer. If per-block
terms are kept instead, route by inner extent (`np.ascontiguousarray`, and the cumsum path for any
single-column term), not by `ndim`.

Add to change 2's exact-equality test (plan:89-91) and to the change 8 witness (plan:156-158):

- an F-ordered baseline, built through `LongitudinalData.from_frame`, not a hand-made C array;
- a `(n,1)` time-varying block.

The plan:161 mutation control ("replace the sequential carry with a pairwise sum") should also run
on the `w_t = 1` cell.

### 2. The A/B proof never runs more than one chunk (change 8)

Change 3 sets `rows = CHUNK_BYTES // (S*W*8)` with `CHUNK_BYTES = 64 MiB` (plan:95-96). The A/B
laws are small:

- G63 has 3 baseline columns and one time-varying column per node
  (`tests/studies/deep_ltmle_crossfit.py:238-239`), at n = 2,000.
- S-d uses the same law.

So W = 3 and rows is about 64 MiB / (S x 3 x 8), around 10^5 to 10^6. That exceeds every fold.
Every chunked path then runs as one chunk:

- the scaling-statistic carry;
- the chunked epoch evaluation;
- the byte-capped prediction.

The 4-draw runner A/B (plan:152-155) and a "small witness law" unit test (plan:151-152) therefore
compare unchunked against unchunked. They prove change 1's storage and nothing about changes 2 to
5.

Fix: make the chunk budget overridable in tests and in the A/B runner. Either have the code read
the module constant at call time so `monkeypatch` reaches it, or add a private override. Run:

- the unit witness with a budget that gives about 7 to 50 rows per chunk, n not a multiple of it,
  and a last chunk of 1 row;
- the runner A/B on the branch once at the default budget and once at a forced small budget.

Both branch runs must equal the pin exactly. Add a mutation control: an off-by-one at the last
partial chunk must fail the witness.

### 3. Missing callers of the shared `TrainingData` and `train` contract, and of `values` in src (changes 4, 7)

Change 4 removes `TrainingData.tensors` and changes `_core.train` (plan:101, 112-117).
`TrainingData` and `train` are the shared torch core (`_core.py:432-470`, `:915`), not
TDTransformer's alone:

- `_core.py:437-441` documents `tensors` generically as "the `(n, p)` standardized `float32`
  inputs and the targets".
- `tests/unit/_torch_core_learner.py:18-30` imports `TrainingData`. It calls `train(` at about
  line 149 and builds `TrainingData(tensors=...)` at about lines 198-215.
- `tests/unit/test_torch_core.py:185-584` covers the `train_fn` contract against that core
  learner. One example: lines 543-560 assert on `data.weights`, `train_rows` and `validation_rows`.

None of these is named in change 7 (plan:138-147) or in the Tests section (plan:216-220). The plan
must say what `train` takes after the change. One option is a `batch(rows)` callable in place of
`tensors`, which the core test learner also adopts. It must also say what `TrainingData` documents
for a non-joint learner.

Other src and doc callers of the removed surface that the plan does not list:

- `causality_probe` (`transformer.py:1618-1623`) reads `probe.values` and calls `regimen_values`.
  Plan:146-147 says `regimen_values` is removed "with its callers" if no test needs it. It has a
  src caller.
- `fit_panel` reads `tokens.values.shape[2]` and `[1]` for `JointSpec` (`transformer.py:815-816`).
  `PanelTokens.n` reads `self.values.shape[0]` (`:375`).
- These docstrings describe `values`: the `PanelTokens` docstring (`transformer.py:340-341`), the
  module docstring (`:14`), and the `panel_tokens` doctest
  `panel_tokens(data).values.shape` (`joint.py:258`). A doctest fails the suite.
- `docs/technical-reference/longitudinal-tmle.md:3040-3046` documents what a `train_fn` receives
  ("the fold's tensors indexed by unit on axis 0 ..."), and the `train_fn` parameter docstring is
  at `transformer.py:589-593`. Change 13 (plan:204-209) and change 4's docs list (plan:115-116)
  name `docs/api/learners.md` and `object-index.rst`, but not these two.
- "The custom-training example" (plan:116) does not exist. A grep for `train_fn`, `TrainingData`
  and `.tensors` over `docs/` finds none. Name the real page or drop the phrase.

Also say how the fold code passes index arrays into `fit_panel` (plan:76-77, 110-111, 127):

- whether that is a new private `rows=` argument or a row-view object;
- that `validation_split(n, ...)` still receives the fold's row count;
- that `rng` and `_split_seed` see the same stream.

The A/B depends on it.

### 4. The guard's calibration grid cannot identify the terms the plan names (change 10)

Plan:176-187 lists terms in the fixed cost, compact width, `CHUNK_BYTES`, `d_model`, `n_heads`,
`d_ff`, `S`, parameters, optimizer state and ensemble. The fit cells are only an n ladder
(2k, 5k, 10k, 30k) on the tiny and default networks, at the harness law (p = 100, T = 5, R = 2).

- With p, T and R fixed, the fit identifies an intercept and an n slope per network, nothing more.
  The width, S, R and ensemble terms are either fixed by arithmetic or not identified.
- The plan does not say which coefficients are fitted and which are computed.
- The `RANGE` generated from this grid would be p = 100, T = 5, R = 2. Every user fit with another
  width or node count would then print "extrapolates" (plan:173-175). The held-out p ladder checks
  an assumption no cell fitted, and the plan has no fallback if that check fails.

The plan also does not state how the RSS-calibrated term meets the existing `MARGIN`:

- `MARGIN = 1.35` is "the largest cold resident set over the traced peak" (`_memory_guard.py:81-83`).
- `predict()` multiplies everything by it (`:1490`).
- Applying it on top of an RSS fit double-counts the resident excess.

The module already has a precedent for an RSS-checked term: the learner allowance. It is fitted
"so every one reads at least `MARGIN` times its traced peak and `LEARNER_RESIDENT_FLOOR` times its
largest resident rise" (`:96-108`), and the refusal uses `_factor()` (`:1715-1718`).

The per-worker fixed cost also overlaps the existing `started = jobs * WORKER_BYTES + HELPER_BYTES`
(`:1464`). `WORKER_BYTES` (240 MiB) is an idle loky worker without torch (`:307`).

Fix: write the joint term's functional form, as the module docstring does for the shipped families
(`_memory_guard.py:8-25`), and mark each coefficient fitted or computed. Then:

- Vary every fitted count in the fit grid: width (the p ladder or the categorical), T, R or
  horizons, `n_networks`, and `d_model` for the two networks.
- Keep held-out check cells for each.
- Take the joint `RANGE` from that grid.
- State that the joint constants follow the learner-allowance rule (a margined prediction at least
  a stated floor times the RSS rise) rather than a bare RSS fit times `MARGIN`.
- State that the torch import is added on top of `WORKER_BYTES`, not in place of it.
- State where the joint term enters `predict()`: inside `kept` beside `pooled` and `drift` for the
  stack's `max`, and in `whole` for the worker term.
- Give the network-only fit's composition (`joint_initial="network"`: the joint phase against the
  targeting step's arrays). Plan:180-181 gives only the stacked fit's.

### 5. The per-epoch input rebuild is a new time cost the plan neither measures nor bounds (change 4)

At the pin, the standardized float32 inputs are built once per fit (`_fit_tensors`,
`transformer.py:923-945`) and each step gathers from them (`_core.py:1018-1028`). Under change 4
(plan:101-104), every mini-batch and every epoch's full train and validation evaluation rebuild
the R+1 passes: zero fill, block writes, substitution, standardization, mask and cast. With
`max_epochs=300` (`transformer.py:648`), that is a full O(n·S·W·(R+1)) rebuild, twice per epoch,
for up to 300 epochs, per fold and per ensemble member.

`buildcost.py` (one core, S = 21, W = 355, 3 passes, chunks of 1,125 rows) takes 0.94 s per
10,000 rows. That is about 19 s per epoch at R0 for training plus evaluation, before the per-batch
Python overhead of 1,250 mini-batches. The total ranges from minutes to more than an hour per fold
depending on when early stopping fires. The plan says nothing about this. It bears directly on
section 4's overhead threshold and on the time class still to be filled.

The same bitwise inputs are available more cheaply:

- Standardization, masking and the float32 cast are elementwise, so the observed pass's
  standardized float32 compact blocks can be built once per fit and scattered into a float32 padded
  buffer per batch. That is bitwise the pin's `torch.as_tensor(_standardized(...), float32)`.
- A regimen pass differs only at the 2T treatment and censoring scalars, whose standardized float32
  values are computed per chunk.

The cost is about half a design per fitting process, since `centre_` and `scale_` are per fold.
That matters for the `n_jobs=4` arithmetic.

Fix: measure the branch's wall against the pin's in the A/B job (plan:148-155) and at one 10k and
one R0 cell. Either adopt the float32 cache, with its memory added to change 6's arithmetic and to
the guard, or state the measured overhead and show it is under section 4's overhead line.

## Should-fix

6. **The binding line at R0 is stated backwards.** Plan:131-132 says "At R0 a design is 0.33 GB,
   so 8 designs is 2.6 GB and the 3 GB line binds". 8 x 0.33 to 0.34 GB is 2.6 to 2.7 GB, which is
   under 3 GB, so the 8-design line binds. Correct the sentence and the table arithmetic. Also,
   plan:75-76 says `subset` is "about one fortieth of today's". Compact is 420 floats per unit
   against 7,455, about one eighteenth (plan:18 itself says 18 times padding).
7. **The chunk set undercounts the casts.** `joint_loss` takes the observed and all R
   counterfactual inputs of a batch together (`transformer.py:1004-1013`). Each evaluation chunk
   therefore holds R+1 float32 casts beside the one float64 build buffer. Plan:96-97 counts "one
   reusable float64 buffer plus its float32 cast". Size the rows as
   `CHUNK_BYTES // (S*W*(8 + 4*(R+1)))`, or count (R+1) x 4 bytes in change 6's arithmetic and in
   the guard. Many-regimen fits scale with it.
8. **Ensemble mean: pin the formula and add a combined cell.** The pin computes
   `np.mean([h.q for h in everyone], axis=0)` over float64 member heads (`transformer.py:1213-1218`).
   That is a sequential axis-0 sum in member order followed by one division by M. "Accumulates an
   ensemble's mean logits member by member" (plan:120-121) is exact only in that form, not as
   `acc += h / M`. Say so. Add `n_networks=2` to the unit witness. Review 1 item 4 named
   `n_folds=1` with `full_path_ensemble` (five members, `transformer.py:688`) as the worst cell, but
   plan:123 and plan:197-199 list `n_folds=1` and the ensemble only as separate cells. Add the
   combined cell at 10k.
9. **The forward-invariance claim is empirical, not "by construction".** Plan:57-59 and plan:148
   say identity holds "by construction". For the NumPy part it does. Chunked forward passes are
   bitwise equal only where torch's CPU kernels are batch-size invariant. Review 1 measured that
   for the default module on one machine (plan:107-109). A user `module=` is required only to
   predict each unit within 1e-5 (`longitudinal-tmle.md:3062-3063`). Reword the claim. Make the
   rule at plan:162-165 read "if the A/B, forced-chunk run included, is exact on the runner".
   State that a custom module's predictions may move in the last bits, which is acceptable under
   the compatibility policy.
10. **Add a pin-against-pin control to the A/B.** Plan:162-165 regenerates G63 and S-d on any
    non-identity. Run the pin twice in the same venv first: the S-d draws include the CatBoost
    recursion, and torch thread scheduling must be shown deterministic there. Without that control,
    a mismatch cannot be told apart from run-to-run nondeterminism, and the rule could start
    roughly 950 CPU-h of regeneration over noise.
11. **Say how the joint phase's peak is measured.** Plan:42-44 and plan:200-201 report the joint
    and recursion phases separately. `ru_maxrss` is a high-water mark. The joint phase's peak is
    the high-water mark at the end of `fit_networks`. The recursion phase's peak needs sampled RSS,
    plus PSS over workers and `/dev/shm`, after a stage marker. Write this into the runner brief
    (plan:195-196) so the two columns of `rows/X137/audit-evidence-X167.md` can be measured.
12. **Zero-copy baseline conditions.** `np.nan_to_num` also maps ±inf (`joint.py:281`). The
    condition at plan:68-69 should be "float64 and finite" (`np.isfinite(...).all()`), not
    "NaN-free". Store without a copy only when the baseline is also C-contiguous (see must-fix 1),
    or say the statistics and the gathers read it through a C-ordered chunk. The baseline from
    `from_frame` is F-ordered, so with a C-contiguity condition the zero-copy path would rarely
    apply. If that happens, restate the 1M figure at plan:69-70 (6.6 against 3.8 GB).
13. **The pickle-size witness is flaky as written.** Plan:166-168 requires n = 500 and n = 2,000
    to pickle within 1 KB. `training_record` keeps both loss histories, one float per epoch
    (`_core.py:1105`), so a run that stops at epoch 40 against one that stops at epoch 150 differs
    by about 2 KB. Fix the epochs (for example `max_epochs=3`, `patience > max_epochs`), or compare
    sizes net of `training_record`.
14. **Order: guard constants and docs land after the only implementation review.** Order step 2
    (plan:229) implements changes 10 and 13. Steps 4 and 5 (plan:231-233) generate the constants
    and the measured figures after the step 3 review. Add a short review pass on the generated
    constants, the `RANGE` and the docs figures before the PR. Alternatively, run the calibration
    before the step 3 review.
15. **Acceptance cells against section 4's ladders.** Section 4 defines the n ladder as 10k, 30k,
    100k and 300k, the p ladder as 20, 100 and 300 at n = 100k, and R2 (n = 100k, p = 300, L1)
    "for routes whose cost grows with p" (README:325-331). The joint path's memory grows with the
    baseline width. Plan:197-199 runs the p ladder (20, 100, 400) at 10k and has no 300k cell and
    no R2. Either add the 300k tiny-network cell and R2 (or p = 300 at 100k), or state why the 10k
    p ladder and linearity in n stand in for them. The 1M line (plan:202) is a ladder
    extrapolation, so name the cells it is fitted on.
16. **New test modules.** If the A/B witness or the chunk-equality tests go into a new module,
    the module joins a tier in `tests/tiers.py` and an area of `tests/docs_map.py`, and stays
    inside `tests/ci-budget.json` (CLAUDE.md). The two-network A/B (pin reference and branch) is
    the costliest new test. Name the module and its expected time.

## Notes

- Plan:146-147: keeping `regimen_values` for `causality_probe` and `to_tensor` is the simplest
  answer to must-fix 3. Both run on probe-sized or user-chosen rows.
- Editing `tests/studies/deep_ltmle_crossfit.py` and `deep_ltmle_stack_screen.py` is free: Python
  module hashes are recorded, not gated. `deep_ltmle_crossfit.py` appears in
  `tests/canonical/deep_ltmle_stack/manifest.json:255`, and `provenance-revisions.md` gates only
  the reference sources. Plan:142-143 is right and needs no declaration.
- The ordering of the build matches the pin: raw, line-306 mask, substitution, standardization,
  mask. Starting from unmasked compact blocks (plan:71-74) is bitwise equal, because every masked
  position is finite after `nan_to_num`, multiplied by a zero weight in the statistics, and
  replaced by `np.where` after standardization. Keep `np.where` for the final mask, not a multiply,
  so `-0.0` and NaN behave as at the pin.
- `_DISPATCHING` (`tests/unit/test_longitudinal_mixed_node.py:509-530`) does list
  `PanelTokens.subset`, `TDTransformer.predict_panel` and `joint_loss.loss`, as plan:144-146 says.
