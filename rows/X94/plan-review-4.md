# X94 plan review 4 (draft section 3.7, user access to the networks)

**Verdict: implement after fixes.**

Draft read: `rows/X94/plan-torch-access-draft.md` (2026-11-29, the rev 2.6 candidate), against
`rows/X94/plan.md` rev 2.5. Code read: part A at cleverly-tmle `claude/project-thread-uaoq5d`
(`/home/user/x94`, HEAD `cab70c7e1`, whose `src/` equals the draft's `0e49aed29`);
`src/cleverly/learners/torch/_core.py`, `mlp.py`, `__init__.py`; `learners/library.py`,
`learners/super_learner.py:845-859`, `learners/_fitting.py`, `estimators/serialize.py`,
`learners/_threads.py`, `_support.py:875-930`, `tests/studies/torch_mlp_learners.py`,
`tests/canonical/replay_committed.py`, `tests/canonical/provenance-revisions.md`. Part B at
`x94-part-b` (`/home/user/x94-b`, `70ab4d766`): `learners/torch/hazard.py`,
`learners/_fitting.py:44-68`, `longitudinal/hazard.py:1672-1744`. Rules read: `CLAUDE.md`,
`docs/architecture-invariants.md` (in particular "Option defaults keep the shipped code path" and
"A seeded fit is a function of its data and seed"), `docs/development/method-benchmarking.md`
"What makes a study stale". No code was run for this review. Every finding below comes from
reading the code or the documented torch semantics, and the review says which is which.

Severity scale as in reviews 1 to 3: **B** blocker (blocks implementation), **M** major (must be
fixed in the plan before the PR that owns it is written), **m** minor (fix in the owning PR), **N**
nit.

Counts: 0 blockers, 4 majors, 10 minors, 9 nits.

Owner decisions taken as given: the hooks ship in PR A′ after PR A merges; no `device=`; fold
learners for point slots are a separate row; a hooked joint fit keeps the S-c row with the
causality check; `optimizer_state_` is opt-in; no loss options. None of them is unsound, and none
is reopened here. M1 lists the edits the first decision forces, and M2 is a condition the fourth
decision depends on.

## Summary against the seven questions

1. **Eric's requirement.** Both levels are met for all three learners. At the high level, the
   architecture and training are set through constructor parameters, factories for the module,
   optimizer and scheduler, and `predict_batch_size`. At the low level the user gets `train_step`,
   `train_fn`, `module_` with `to_tensor` and `from_outputs`, `optimizer_state_`, the fold
   networks on B and C results, and `TDTransformerModule`, `JointHeads` and `predict_heads`.
   Three gaps: optimizer parameter groups (m2), a scheduler stepped per batch (m3), and the
   transformer's architecture settings in `JointSpec` (m8). Continued training, GPU inference
   through `module_`, and export are possible but under-specified (N5, N6).
2. **Cross-fitting, seeding, weights, validation split.** The factory rule and the
   `train_fn` row contract are sound. The WeakSet registry is sound for the case it targets, but it
   refuses a legitimate frozen shared backbone and misses leakage through buffers (m1). No check
   stops a user module from mixing rows within a prediction batch, which breaks the out-of-fold
   property on every part (M3). The `fork_rng` design is sound if the seeding goes inside the fork
   (N1).
3. **Bitwise neutrality.** The argument holds, because every new path sits behind a parameter whose
   default is `None` and the default branch keeps the shipped body, as the invariant requires. The
   proof is not the one the invariants prescribe, and test 3 contradicts the floating-version
   policy (M4, m9).
4. **Labels and refusals.** Treating the hooks as non-default hyperparameters is consistent with
   section 3.3 and with the point and hazard rows. As drafted, the part C causality probe is not
   adequate, because a user module can read the future through the masks (M2).
5. **Pickling.** The NumPy path holds. On the torch path, the claim that unpickling needs no torch
   is optimistic (m7).
6. **Witnesses.** Most hooks have a real witness and a control. Four tests cannot run as written,
   or their control cannot fail (m4, m5, m6, N8).
7. **Scope.** Two items can be cut without failing the requirement: NumPy-path chunking (m9) and the
   permanent frozen copy of the training code (M4). The `train_fn` layer check on the NumPy path
   can be replaced by a simpler and stronger check (N9).

## Findings

### M1 (major). The staging must change to PR A′ throughout, and part B's staging is left undecided

Location: 3.7.9 (the table's PR A and PR B rows, the "S-a is running on 0e49aed29" paragraph, "How
the judgement is recorded", test 4), 3.7.10 header, 3.7.11 (edits to section 8), 3.7.12 Q1.

The draft puts the hooks in PR A "before merge, in parallel with the S-a run". Eric chose a
follow-up PR A′ after A merges. Every place that assumes the old staging:

- 3.7.9 table: the "PR A (before merge)" row becomes "PR A′ (after PR A merges, from main)". Drop
  "implementation review 5 of `impl-review-a.md`". A′ gets its own implementation review file or
  section.
- The "S-a is running on 0e49aed29" paragraph: S-a will have run and been registered by then.
  Neutrality is still required, now for a different reason. The registered S-a rows must keep
  describing the shipped default, so that A′ needs no regeneration (section 9 Q3 of the plan: "a
  later change of default regenerates the study"). Restate it on those terms.
- "How the judgement is recorded": the conclusion stays (no row in `provenance-revisions.md`; the
  `src/` hashes are recorded and not gated). The base commit changes from `0e49aed29` to the merge
  commit of PR A on main.
- Test 1 cites frozen copies "at 0e49aed29 and 70ab4d766". Part B's code is not on main when A′
  is written, so A′ cannot hold a reference copy of `hazard.py`. Split the test by PR.
- Test 4 compares "at 0e49aed29 and at the PR head". The base is PR A's merge commit (see M4).
- 3.7.11: section 8 gains a step 1′ (PR A′) between PR A and PR B, and section 1 "Ships" gains a
  line for A′.
- 3.7.12 Q1 is answered. Remove it, and record the decision (N3).

**Part B is not decided.** The draft's PR B row says "on `x94-part-b` after rebasing onto A's
head, before S-b is declared". The point of A′ is that a study whose code has finished should not
wait for the hooks. S-b is at exactly that stage: design review 1 is being fixed (`progress.md`).
The B hooks also need A′'s `_core.py` hook machinery. The plan must choose one:

- (recommended) **PR B′**: S-b is declared and run on B as it stands, and the hazard hooks,
  `HazardSpec` and the torch path ship in a B′ after both A′ and B merge. This mirrors A′, keeps S-b
  off A′'s critical path, and puts B under the same neutrality proof as A′.
- or B rebases onto A′ before S-b is declared. S-b's declaration then waits for A′'s review.

`InitialHazards.network_learners` does not depend on the hooks. It can stay in PR B, which gives
the fold networks of the default architecture to users from B's merge. It is result-neutral, since
it only adds a field.

Fix: rewrite 3.7.9 for A′, add B′ as the recommended row with `network_learners` left in B, and
make the corresponding edits to sections 1 and 8.

### M2 (major). The causality probe perturbs token values only, but the module also receives the masks, and the masks carry the future

Location: 3.7.8 "The causality probe"; 3.7.4 table, `TDTransformer` row ("a `TokenBatch` to
`JointHeads`"); 3.7.6 "Joint (C)".

The probe replaces every token after `s` with a draw and checks the outputs read at `s`. Per
section 3.5 (`fit_panel(tokens, masks, ...)`, `panel_tokens(data)` "builds the token tensor and
masks") and 3.7.5 ("transformer the `TokenBatch` fields"), the module receives the masks too.
Under section 2.3, a unit with an event at `t` is masked from node `t + 1` on. A unit censored at
`t` is masked from `Y_t` on. So for an uncensored unit, the mask entry at `L_{t+1}` equals `Y_t`.

Take a user module that has no causal attention but uses the padding mask, or one that reads
`masks[:, s + 1]` directly. Its `Q̂_t` head at the `C_t` token can learn `Y_t` from the mask. The
probe leaves every mask entry as observed, so the module passes. On held-out rows the stitched
initial is read from the regimen pass with the observed masks, so the leak reaches the estimator.
`Q̂` is then close to `Y` on every row, the fluctuation has nothing to correct, and the influence
curve collapses. The result is labelled S-c supported. This is the silent change CLAUDE.md
forbids, and it is the one hazard that Eric's decision to keep the S-c row makes the probe
responsible for.

Two smaller gaps in the same probe:

- 8 units "in a fixed order" may hold no unit with an event, or none censored, at a probed node.
  The leak above needs both kinds of unit to show.
- The probe runs on the observed tokens only. The values read for the estimator come from the
  regimen pass, where `A_s` and `C_s` are overwritten. A module whose dependence on the future
  appears only at counterfactual values (for example, one that gates on `A_s` against an observed
  copy that it carries itself) is not exercised.

Fix:

- (a) Have the probe perturb **every field of `TokenBatch` indexed by a position after `s`**: the
  token values, the masks (flip them at random, keeping the shape) and any length or type field.
  State this in 3.7.8.
- (b) Choose the probe units by stratum: at least two units with an event, two censored and two
  followed to the end, when the fold has them.
- (c) Run the probe on the regimen pass of each regimen as well as on the observed pass.
- (d) Add a 3.7.10 row. The witness is a module that reads `masks[:, s+1]` in its `q` head, which
  is refused. The control is `TDTransformerModule`, which passes with masks perturbed.
- Better still, and simpler: let `TDTransformerModule` and the contract give the module only the
  attention mask the package builds (causal plus padding), not the raw per-position follow
  indicators. Then a module can learn the future only by ignoring a mask it was given, which the
  probe catches as a value dependence. Either design works, but the plan must pick one.

### M3 (major). Nothing stops a user module from mixing rows within a batch, which breaks the out-of-fold property in all three parts

Location: 3.7.4 ("Prediction always runs in `eval()` mode, so a user module with dropout or batch
normalization predicts each row independently of its batch"); 3.7.8 probe; 3.7.10.

The sentence is true for dropout and batch normalization and false for a general module. A module
can mix rows within a batch at prediction: attention across the batch axis, a set or
transformer-over-units layer, `x - x.mean(0)`, or a normalization that reads the batch's
statistics in `eval()`. Its prediction for held-out row `i` then depends on the other held-out
rows of the same chunk, including their outcomes on part C (a unit's earlier `Y` tokens are in its
past). The nuisance is then no longer a fixed function of the training fold evaluated at row `i`.
Cross-fitting's argument fails, and the prediction depends on `predict_batch_size`. The
out-of-fold test of 3.7.10 (flipping a held-out *target*) does not see this on parts A and B,
because the leaking input is a covariate, not the target.

Fix: a row-independence probe, run after every fit with `module=` set, on all three learners. It
predicts a fixed set of 16 training rows once as one batch, once one row at a time, and once in a
permuted order, and refuses on a difference above `1e-6` (relative to the output scale): "The
module that `module=` built gives row {i} a different output when the other rows of its batch
change, so a held-out row's prediction would read other held-out rows. Make the module act on each
row separately." On C, fold it into the causality probe as a second perturbation, replacing
*other units'* tokens. The default architectures pass by construction: they are row-wise. Add the
3.7.10 row. The witness is a module with `x - x.mean(0, keepdim=True)` in `forward`, which is
refused. The control is a row-wise user module, which passes.

### M4 (major). The neutrality proof is not the one the invariants prescribe, and two of its tests do not fit the testing policy

Location: 3.7.9, "Tests that prove the defaults bitwise unchanged", items 1, 3 and 4.

`docs/architecture-invariants.md`, "Option defaults keep the shipped code path", says: "Prove a
default with the A/B replay". That means `python -m tests.canonical.replay_committed replay ...
--write A` at the base commit and at the branch under `OMP_NUM_THREADS=1`, then `compare A B
--rtol 0`. The tool takes `--studies` (`replay_committed.py:427`) and writes estimates and SEs per
replicate. The draft does not mention it. Instead it builds:

- **Item 4**, a bespoke cross-commit script on `_torch_mlp_law.fit`. It does the same job without
  the tool's source-tree guard (`compare` exits 2 when both sides are one tree, and `meta.json`
  records the commit and the diff hash). The `a2` rows the draft cites are the R-runner pattern,
  not the Python one.
- **Item 1**, a permanent verbatim copy of `_core.train` and the network builders in
  `tests/unit/_torch_reference.py`. That is about 150 lines of production code duplicated in tests
  for good. The default branch is untouched by construction, and the A/B replay proves that at the
  PR, so the copy guards only against later edits to the default branch. The next deliberate
  default change must regenerate S-a anyway (plan Q3), and the copy then has to be rewritten by
  hand. It is a golden file that is harder to read. Item 1 is also unbuildable as specified for A′,
  because it includes `hazard.py` at `70ab4d766` (M1).
- **Item 3**: "If the chunking does move bits on some build, the test fails there". This is a test
  designed to fail on a rounding change from a library version. CLAUDE.md's "Tests and tooling"
  forbids that. BLAS and oneDNN may choose a different kernel for a 7-row block than for a 4,096-row
  block, so chunked and unchunked NumPy or torch products can differ in the last bit on some builds.
  This is legitimate rounding, not a defect.

Fix:

- Make the A/B replay the proof of record. Run `replay --studies torch-mlp-learners --replicates 20
  --jobs 4 --write A` at PR A's merge commit and again at A′'s head, in the torch environment, then
  `compare A B --rtol 0`. The same goes for `torch-hazard-network` on B′. Paste the output into the
  PR body and `progress.md`. Check that the replay's torch study is not in `REPLAY_EXCLUDED`, and
  that the replay environment imports torch.
- Replace item 1 with the invariant's plumbing test (`TestPlumbing` style). Every new parameter
  written out at its default (`module=None, optimizer=None, ..., keep_optimizer_state=False,
  predict_batch_size=None`) gives an `np.array_equal` fit to the omitted form, on the regressor,
  binary, multiclass, zero-weight, `validation_fraction=0` and `relu` fixtures. Drop
  `_torch_reference.py`.
- Item 2 stays.
- Item 3 keeps `keep_optimizer_state=True` as `np.array_equal`. The snapshot is a copy and draws
  nothing. Chunking is compared with `np.allclose(rtol=1e-12)` on the NumPy path, or dropped from
  that path (m9).

### m1 (minor). The fresh-module registry refuses a frozen shared backbone and misses leakage through buffers

Location: 3.7.2 "Fresh-module check"; 3.7.10 "fresh-module registry".

"The parameter tensors that a package fit has trained" is not defined precisely enough to
implement, and the two obvious readings both fail:

- If every `module.parameters()` is registered, a user who shares a frozen pretrained encoder by
  reference across folds is refused at fold 2. Sharing frozen weights (`requires_grad=False`) by
  reference, so they are not copied per fold, is standard low-level PyTorch. Frozen weights carry
  nothing from the fold, so this is a false refusal of exactly the access Eric asked for.
- Buffers are not parameters. A shared submodule with `BatchNorm` running statistics, trained in
  `train()` mode in fold 1, carries fold 1's training rows into fold 2, and so fold 2's held-out
  rows. The registry does not see it.

Soundness otherwise: the registry is per process, and a leak through a shared object needs the
same Python object. So it fires exactly when the objects are shared: at `n_jobs=1`, on threads,
and within one loky batch. At `n_jobs>1` the same caching closure may run without refusal, because
each worker unpickles its own copy and no sharing happens. That is correct, but the docs should
say that the rule is "return a new module", whatever `n_jobs` does.

Tensors hash by `id`, so `weakref.WeakSet` membership never calls the elementwise `Tensor.__eq__`.
The data structure works.

Fix: register a tensor (parameter **or buffer**) only when the fit changed it. Compare a cheap
snapshot (`t._version`, or a copy taken at the start of the fit) after training. Refuse a module
that holds any registered tensor. Add a control to 3.7.10: a factory that shares one frozen
`nn.Linear` (`requires_grad_(False)`) across five folds fits all five. Add a witness: a shared
`BatchNorm1d` submodule left in train mode is refused at fold 2. State the `n_jobs` sentence in the
docs.

### m2 (minor). `optimizer(params)` with a flat list rules out parameter groups

Location: 3.7.1 `optimizer` row.

The factory receives `list(module.parameters())`. Per-layer learning rates, and no weight decay on
biases and norms, need groups built from `module.named_parameters()`. A user cannot build them from
an anonymous flat list. Both are routine low-level PyTorch, and without them the user must take
over the whole loop with `train_fn`, losing early stopping.

Fix: call the factory as `optimizer(params, module)`, or document that it may take `module` by
keyword, so that `functools.partial(SGD, lr=...)` still works with the first argument alone. Keep
the subset-by-identity check over every group. Add a 3.7.10 witness: two groups with different
`lr` move their layers by different amounts.

### m3 (minor). The scheduler can only step once per epoch, and `TrainStep` does not carry it

Location: 3.7.1 `lr_scheduler` and `train_step` rows.

Warm-up and `OneCycleLR` schedules step once per batch. With the epoch-only rule, and no scheduler
on `TrainStep`, these again need `train_fn`.

Fix: add `scheduler` to `TrainStep`. Its absence from the end-of-epoch step is then the user's
choice. Alternatively, add `lr_scheduler_interval: {"epoch", "step"} = "epoch"`, which is one more
parameter (prefer the first). Implementation note: in `_core.train` the no-validation branch is a
`continue` inside the `no_grad` block (`_core.py:412-413`). The per-epoch scheduler step and the
optimizer-state snapshot must be placed on that branch too, and only on the hook branch.

### m4 (minor). The device test cannot run as written

Location: 3.7.10, "device under `train_fn`".

A module moved to `"meta"` has no data. Moving it back with `.to("cpu")` raises (meta tensors
cannot be copied out), so the test either errors or tests nothing.

Fix: test the contract by its effects on CPU. One test: a `train_fn` that leaves the module in
`float64`, where the package restores `float32` in `state_` and the predictions agree to rounding.
Another: a spy on `torch.nn.Module.cpu` or `.to`, monkeypatched for the test, records that the
package moved the module before extracting. State in the docs that the GPU route is untested in
CI.

### m5 (minor). The out-of-fold test reads a fold learner's `state_`, which part A does not keep

Location: 3.7.10, "out-of-fold with a user module"; 3.7.7 "Part A ... PR A keeps no fold
learner".

In a cross-fitted `TMLE` the fold learners are dropped (3.7.7, and Eric's point-slot decision).
"That fold's `state_`" cannot be read.

Fix: record the state through a spy. A `train_fn`, or a `module` factory whose module copies its
`state_dict()` into a test-held list on `eval()`, keyed by call order. Alternatively, compare the
held-out rows' out-of-fold predictions read from the nuisance record. Apply the same check to the
plan's existing section 4 bullet for the default learner if it relies on the same access.

### m6 (minor). The hazard mask's mutation control cannot fail, because prediction reapplies the mask

Location: 3.7.10 "B: hazard hooks", control column; 3.7.4 `HazardNetwork` row ("the mask is
applied again at prediction").

The control is: "a module trained without the mask gives a positive held-out hazard there". The
torch path sets the empty cells' logits to `-inf` at prediction, as `predict_hazards` does
(`hazard.py:415`). So the held-out hazard is exactly zero whatever the training did. That is the
right design, since the structure is enforced at prediction, but this mutation does not test it.

Fix: two controls. (a) Removing the prediction-time mask (a deliberate mutation of the torch-path
predict) gives a positive hazard at the empty cell. (b) Removing the training-time mask from
`TrainingData.loss` changes the training loss on a fixture with a zero-weight event in an empty
cell, which is the only kind of event `hazard_nll` drops (`hazard.py:91-94`).

### m7 (minor). Loading a saved result whose learner holds a module factory almost always needs torch

Location: 3.7.4 table, "pickling" row, torch path ("Unpickling needs no torch unless the factory's
own module imports it"); 3.7.2 "Pickling".

A factory almost always builds an `nn.Module` subclass. Under cloudpickle, a class defined in
`__main__` or a notebook is pickled by value with base `torch.nn.Module`, so unpickling imports
torch. The learner *template* is kept on the result (replay recipe and config), and on B and C
the fold learners are kept too. So `cleverly.load()` of such a result fails without torch even
though every estimate is NumPy. Plain `pickle` (not cloudpickle) of a learner with a lambda
factory fails outright.

Fix: reword the claim. "A learner, or a result, whose `module=` builds a PyTorch module needs
PyTorch to unpickle. A NumPy-path learner needs it for neither." Add a 3.7.10 control: a
`cleverly.load()` of a hooked-learner result with torch hidden raises an `ImportError` that names
torch, not an opaque pickle error. The docs should recommend a module-level factory function for
use with stdlib `pickle`.

### m8 (minor). Part C: `JointSpec` lacks the architecture settings, the `encoder` contract is unstated, and the default module draws from the global generator

Location: 3.7.4 `TDTransformer` row; 3.7.8 "A public default module".

- `TDTransformerModule(spec, generator, *, encoder=None)` must know `d_model`, `n_heads`,
  `n_layers` and `d_ff`, which are learner parameters (3.5), not fields of `JointSpec`. A user
  `encoder=` must also know `d_model` to match the embeddings. Fix: `JointSpec` gains `d_model`,
  `n_heads`, `n_layers` and `d_ff` from the learner (or `TDTransformerModule` takes them as
  keywords, and the factory default passes them).
- State how `TDTransformerModule` calls `encoder`. For example,
  `encoder(x, mask=causal, src_key_padding_mask=pad, is_causal=True)`, which is
  `nn.TransformerEncoder`'s signature. A user encoder can then honour the mask, and M2's probe is
  the backstop.
- `nn.TransformerEncoderLayer` and `nn.MultiheadAttention` initialize from torch's **global**
  generator, and their `dropout` defaults to 0.1, which draws from the global generator in
  training. Section 3.2 says no fit reads the global generator. The draft must say which route
  C's default takes. Either (a) build with `skip_init` and re-initialize every submodule from
  `generator`, as `linear_layer` does, with `dropout=0.0`, or (b) run C's default fit inside the
  `fork_rng` branch and accept the thread caveat of 3.7.3. C is not measured yet, so either is
  free now, and (a) keeps 3.2's claim.

### m9 (minor, scope). Cut `predict_batch_size` from the NumPy path

Location: 3.7.1 `predict_batch_size` row; 3.7.9 test 3.

On the NumPy path the parameter is the only new behaviour that can move bits on some build (M4,
item 3), and it brings little. The forward pass of the default networks holds `n × 64` floats per
layer, which is about 0.5 KB per row. Make `predict_batch_size` apply to the torch path only (the
user module and the transformer), where memory is the user's architecture, and leave the NumPy
forward untouched. This also removes one witness and one docs sentence. Refuse a non-default value
on the NumPy path with a sentence, or ignore it and say so in the docstring (prefer the refusal).

### m10 (minor). "Bitwise on the torch path" for the accessor round-trip is too strong

Location: 3.7.7 `from_outputs` row; 3.7.10 "accessors".

`predict` runs under `fit_threads` in chunks of `predict_batch_size`. A user calling
`module_(to_tensor(X))` runs outside `fit_threads`, at torch's own thread count, in one block.
Either difference can change the last bit (`_core.py:17-23` says so for threads). The test passes
only because its `X` is smaller than one chunk and the CI thread count happens to match.

Fix: claim equality to `float32` rounding on both paths. Pin the bitwise case as "under
`fit_threads` and within one chunk" if the test wants it.

### N1 (nit). `fork_rng` and `manual_seed`: the order, and the shared stream

Location: 3.7.3, "global-generator users".

"inside `torch.random.fork_rng(devices=[])` after `torch.manual_seed(seed)`" can be read as
seeding before the fork, which would clobber the caller's state before `fork_rng` saves it. The
seeding must happen inside: `with fork_rng(devices=[]): torch.manual_seed(...)`. The draft's own
`get_rng_state` test would catch the wrong order. Also seed the global generator from a derived
value (for example `np.random.SeedSequence(seed).generate_state(1)[0]`), not from `seed` itself. As
drafted, the global generator and the fit's `generator` produce the same stream, so a user's
global-generator initialization is correlated with the package's batch order.

### N2 (nit). Live-instance refusal "before any fit" holds only at the top level

Location: 3.7.2, "Two places call the check".

`_validate_learner` is called with the slot's learner (`super_learner.py:856-858`), not with a
`SuperLearner`'s library members or a pipeline's steps. A live module on a nested `TorchMLP*` is
caught by the learner's own `fit` check, after the earlier candidates have fitted. Either walk
nested learners in the check (reuse `is_network_learner`'s walk at `_support.py:892-930`) or say
"before any fit of that learner". The 3.7.10 row tests only the top level.

### N3 (nit). Turn 3.7.12 into a record of the decisions, and disambiguate "Q2"

Location: 3.7.1 ("3.7.12 Q2"), 3.7.6 ("Learner-named rows (Q2)", meaning plan section 9 Q2),
3.7.11 last bullet, 3.7.12.

All six questions are answered. Replace 3.7.12 with "Decisions (Eric, 2026-11-29)", one line each,
and drop the edit "Q5 to Q10 join section 9". Refer to the plan's own questions as "plan Q2" so
that 3.7.1's "Q2" (device) and 3.7.6's "Q2" (shortfall rows) are not confused.

### N4 (nit). Line references

`mlp.py:430-437` (the single-class fit) is at `mlp.py:433-441`. `_core.py:417-422` (the best-state
snapshot) is at `:416-420`. The others checked hold: `_core.py:113`, `:139`, `:211`, `:268`, `:315`,
`:368`; `mlp.py:206-209`, `:233`; `hazard.py:78`, `:370-373`, `:421`;
`longitudinal/hazard.py:1712`, `:1721-1724`; `library.py:112-128`; `_support.py:875`.

### N5 (nit). Export: say where the input and output maps live

Location: 3.7.7.

A user exporting `module_` (`torch.save`, `torch.export`, ONNX) gets the network without the
standardization and output map. These are NumPy attributes that exist already (`x_centre_`,
`x_scale_`, `y_centre_`, `y_scale_`, `classes_`, `empty_cells_`). List them as public in the
docstrings, and give the docs example of folding them into an `nn.Sequential` for export. No new
API is needed.

### N6 (nit). Low-level inference on a GPU: let `from_outputs` take any tensor

Location: 3.7.7 `to_tensor` and `from_outputs` rows.

State that `from_outputs` accepts a tensor on any device and of any float dtype, or an array, and
moves it to CPU `float64`. Optionally give `to_tensor(X, *, device=None)`. The GPU inference route
(`m = learner.module_.to("cuda")`; `learner.from_outputs(m(learner.to_tensor(X, device="cuda")))`)
then works without the user knowing the internals. This is not a high-level `device=`, so it does
not touch Eric's decision.

### N7 (nit). `module_` as a property that rebuilds and can raise `ImportError`

Location: 3.7.7 `module_` row.

A property that builds a new module on each access, and raises `ImportError` without torch, breaks
`hasattr` and `getattr(x, name, default)` probes, which catch `AttributeError` only. Introspection
tools and walks of this kind evaluate it. A method (`build_module()`, or `get_module()`) says
"new object, may import torch" in its name. Keep `module_` only if it is wanted for sklearn
symmetry.

### N8 (nit). Controls that can be exact are stated as approximate

Location: 3.7.10 `train_step` control ("equals the default to `float32` rounding").

A step that calls `optimizer.step(step.closure)` with AdamW runs the default's operations in the
default's order: `zero_grad(set_to_none=True)`, the loss, `backward`, `step`, with the closure under
`enable_grad`. Assert `np.array_equal`. A looser control would pass a real reordering. The
`module` control (torch path against NumPy path) is rightly approximate.

### N9 (nit, scope). The NumPy-path `train_fn` check: compare outputs, not layer types

Location: 3.7.4, "A `train_fn` on the NumPy path ... checks that the module is still that
`nn.Sequential`".

A type-and-shape check misses a `register_forward_hook`, a monkeypatched `forward`, or a swapped
activation of the same class with other settings. The NumPy forward ignores all three, so
predictions silently differ from the network the user trained. Replacing the structural check with
one numeric check is simpler and stronger. Run the torch module and the NumPy forward on 16
training rows, and refuse if they differ beyond `float32` rounding.

## Not findings (checked and sound)

- The factory rule (3.7.2). `clone_learner` uses `sklearn.base.clone`, which deep-copies a
  parameter value without `get_params` (a `functools.partial` and its arguments included) and
  treats functions as atomic. So a closure is shared, as the draft says.
- `live_torch_object` reading `sys.modules.get("torch")`: no live torch object can exist without
  the import, and a class passes as a factory.
- `is_network_learner` on hook values (`_support.py:892-930`): a function, partial or class has no
  `fit` and no `get_params`, and the walk returns `False` without error. A hooked torch learner is
  still detected by its own class's module. No change is needed.
- `_fit_joint_hazards` runs its folds sequentially (`longitudinal/hazard.py` docstring), so
  retaining `model` per fold is a one-line change. It skips a `None` record
  (`getattr(model, "training_record", None)`).
- The `train_fn` row contract: every row passed to `fit` is in the training fold, and the split is
  passed from the package's seeded draw. A user `train_fn` cannot reach held-out rows except by
  closing over the user's own data, which the docs sentence on pretraining covers.
- Labels: hooks treated as non-default settings is consistent with section 3.3, `T02.continuous`
  and `G32.competing`. The in-sample qualifier still fires.
- `__getstate__` dropping a cache is not compatibility code.
- No `provenance-revisions.md` row for `src/` hashes: `method-benchmarking.md` confirms that Python
  module hashes are recorded and not gated, and the table gates reference sources.
- Two branches in `train` (the default body kept, a hook body beside it): required by the
  "Option defaults keep the shipped code path" invariant. The `partial(AdamW, ...)` equality
  control is the right witness that the two agree.

## Remediation table (plan rev 3.0)

The draft was folded into `plan.md` as section 3.7 at rev 3.0, and the draft file was deleted.
Rev 3.0 also applies Eric's learner-support policy (X129 Path B with B2), which removes S-a and
S-b as gates; where that changes a finding's premise, the note says so.

| finding | outcome | plan section | note |
| --- | --- | --- | --- |
| M1 | adopted, with B′ | 3.7.9, 3.7.12, 1, 8 | A′ from main after A merges, own review file `impl-review-a-prime.md`; B′ (the recommended option) from main after A′ and B merge, own review `impl-review-b-prime.md`; `InitialHazards.network_learners` stays in PR B (3.4, 3.7.7). Q1 removed and recorded in 3.7.12. Neutrality restated: the limits quote S-a and S-b at the shipped defaults, and the invariant requires it. Base commit is PR A's (or PR B's) merge commit. The frozen-copy test is dropped (M4), so nothing cites 70ab4d766 for A′ |
| M2 | adopted: package-built mask, plus (a) to (d) | 3.7.4, 3.7.8, 3.7.10 | The module receives only the package-built `attention` tensor (causal and padding), with no follow, event or censoring indicator. The probe still perturbs every later token value and every later attention entry (a), picks units by stratum (b), runs on the observed pass and each regimen pass (c); 3.7.10 has the `attention[:, s + 1]` witness and a counterfactual-only witness, with `TDTransformerModule` as control (d) |
| M3 | adopted | 3.7.4, 3.7.8, 3.7.10 | Row-independence probe after every `module=` fit (16 rows, one batch, one at a time, permuted; `1e-6` relative); on C a second probe perturbation replaces other units' tokens. Witness `x - x.mean(0)`, control a row-wise module; also on C |
| M4 | adopted, with a change forced by Path B | 3.7.9, 3.7.10 | No registered study fits an MLP or a hazard network under Path B, so a torch-study A/B replay is not available. Proof of record: `replay --all` A/B at rtol 0 for the shared `_validate_learner` edit (hazard-path studies for B′); the plumbing test replaces the frozen copy (`_torch_reference.py` dropped); item 2 kept; item 3 keeps `keep_optimizer_state` exact and drops chunking from the NumPy path (m9); item 4 kept as a PR-body witness, now with the replay tool's source-tree guard (records `cleverly.__file__`, commit, diff hash; refuses one tree) |
| m1 | adopted | 3.7.2, 3.7.10 | Register a parameter or buffer only when its version counter moved during the fit. Controls: shared frozen `nn.Linear` fits five folds; witness: shared `BatchNorm1d` refused at fold 2. The `n_jobs` sentence is in the docs text |
| m2 | adopted, as a separate factory | 3.7.1, 3.7.2, 3.7.10 | `param_groups(module) -> list[dict]` feeds `optimizer(params)`, so `partial(SGD, lr=...)` still works; the identity check covers every group; witness: two groups with different `lr` |
| m3 | adopted, both parts | 3.7.1, 3.7.10 | `TrainStep` gains `scheduler`, and `lr_scheduler_interval` (`"epoch"` or `"step"`) says when the package steps it. Chosen over `TrainStep` alone because detecting whether a user stepped the scheduler would be implicit; the interval is one explicit parameter with no double-step case. The epoch step runs on the no-validation branch too |
| m4 | adopted | 3.7.10, 3.7.1 | The `"meta"` test is replaced by a `float64` `train_fn` and a spy on `Module.to`; docs say the GPU route is untested in CI |
| m5 | adopted | 3.7.10, 4 | Hook test records fold states through a spy module; the section 4 default-learner bullet records `coefs_` through a test-only subclass |
| m6 | adopted | 3.7.10 | Two controls: removing the prediction-time mask (positive hazard at the empty cell) and removing the training-time mask from `TrainingData.loss` (loss changes on a zero-weight event) |
| m7 | adopted | 3.7.2, 3.7.4, 3.7.10 | Reworded: a learner or result whose `module=` builds a PyTorch module needs PyTorch to unpickle; `cleverly.load()` without torch raises an `ImportError` naming torch (test); docs recommend a module-level factory for stdlib `pickle` |
| m8 | adopted, route (a) | 3.7.4, 3.7.8, 3.7.10 | `JointSpec` gains `d_model`, `n_heads`, `n_layers`, `d_ff`; the encoder call is `encoder(x, mask=attention_mask, is_causal=True)`; the default builds with `skip_init`, re-initializes from `generator`, `dropout=0.0`, keeping section 3.2's claim (test with mutation control) |
| m9 | adopted, refusal | 3.7.1, 3.7.9, 3.7.10 | `predict_batch_size` applies to the torch path only; a non-`None` value on the NumPy path is refused; on the torch path the chunk test is `allclose(rtol=1e-12)` |
| m10 | adopted | 3.7.7, 3.7.10 | Equality to `float32` rounding on both paths |
| N1 | adopted | 3.7.3, 3.7.10 | Seeding inside `fork_rng`, from `SeedSequence(seed).generate_state(1)[0]`; test that the global and fit streams differ and that seeding before the fork fails |
| N2 | adopted, walk | 3.7.2, 3.7.10 | `_validate_learner` walks nested learners with `is_network_learner`'s walk; test inside a `SuperLearner` library |
| N3 | adopted | 3.7.12, 3.7.1, 3.7.6, 9 | 3.7.12 is now "Decisions (Eric, 2026-11-29)"; the plan's own questions are not cross-referenced from 3.7; the old section 9 Q2 (learner-named rows) is gone under Path B, so the ambiguity no longer arises |
| N4 | adopted | 3.7.4, 3.7.7 | `mlp.py:433-441`, `_core.py:416-420` |
| N5 | adopted | 3.7.7 | The scaler, class and empty-cell attributes are public, with an export example |
| N6 | adopted | 3.7.7, 3.7.12 | `from_outputs` takes any device and float dtype or an array; `to_tensor(X, *, device=None)`; GPU-inference example in the docs |
| N7 | adopted | 3.7.7, 3.7.10 | `build_module()` method in place of the `module_` property |
| N8 | adopted | 3.7.10 | The `train_step` closure control asserts `np.array_equal` |
| N9 | adopted | 3.7.4, 3.7.10 | The NumPy-path structural check is replaced by a numeric check on 16 rows; tests with a forward hook and a patched `forward` |
| draft 3.7.6 "Learner-named rows (Q2)" | removed by Path B | 3.6, 3.7.6 | Not a review finding: `excluded_learners` and learner-named shortfall rows are removed from the plan |

**Verdict: implement after fixes.** M1 and M4 are plan edits. M2 and M3 change the two probes that
the support decision relies on, and their fixes are specified above. The implementation review of
A′ (for M3 and the A parts of M4) and of C (for M2) should confirm them, rather than a further plan
review. The minors can be settled in the PR that owns each one.
