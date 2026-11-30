# X94 PR C implementation review

Reviewed: cleverly-tmle branch `x94-c`, commit 416d7d09e (one commit on origin/main 7ed98ccdb),
against plan rev 3.7 sections 1, 2.2-2.4, 3.3-3.5, 4 and 7, CLAUDE.md "Scientific changes", and
the draft PR body `/tmp/claude-0/x94-pathb/pr-c-body.md`. The branch was not modified. Probes and
mutations ran on a scratch copy (`.../scratchpad/c/`, harness `mutate.sh`, probes `p_*.py`) with
`/home/user/x94/.venv/bin/python`, torch CPU. Targeted tests only: `test_joint_seam.py` and
`test_torch_joint_learner.py` pass (60 tests) at the head.

## Verdict

**Not ready: 2 blocking findings**, 9 should-fix, 6 nits. The construction itself is right:
I found no leakage in the token layout or read positions, the TD target is followers-only,
detached, per-horizon seeded and read from the regimen pass, out-of-fold stitching is correct,
factor orientation is correct, and the seam reproduces the shipped fit exactly under weights,
clusters and deterministic rules as well as the committed cases. Both blockers are about
**test strength**. The regimen pass's `A = d` and `C = 1` overwrites and the loss's three read
positions can each be deleted or moved with every test still green. Moving them is the
wrong-arm bias of plan 2.2 and a head reading its own target. CLAUDE.md requires a witness or
a mutation control for exactly these components.

## What I verified correct (no finding)

- **Token layout and visibility** (`joint.py:132-240`). The `L_t`, `A_t` and `C_t` tokens are
  visible iff the unit enters `t`. `Y_t` is visible iff it enters and is uncensored at `t`. The
  visibility of any key at or before position `s` depends only on data at or before `s`, so the
  attention mask carries no later outcome. Reads are treatment at `L_t`, censoring at `A_t`
  and `Q` at `C_t`, both in the loss (`transformer.py:892-894`) and in `predict_panel`. The
  default module intersects `attention` with a causal tril (`_transformer_module.py:152-153`).
  Treatment codes are internal 0/1 even for levels {3, 5} (`p_codes.py`).
- **TD loss** (`transformer.py:899-931`). `Z_k = Y_k` (survival) or `final` at the horizon.
  Below it, `Y_t + (1 - Y_t) V_{t+1}` or `V_{t+1}`, with `V` read at node `t+1`'s `C` token
  (`later[:, t, h]`) in the regimen pass under `no_grad`. The loss runs on followers only,
  using `masks.following(t)`, which is uncensored through `t`, followed through `t` and
  event-free before `t`. The mechanism terms run on units at risk.
- **Stitching** (`joint.py:389-394`, `_stitch_cell`). Each fold's predictions go to its own
  `test` rows. The regimen-pass `Q` goes into `initial` on `at_risk` rows, with 0.5 elsewhere.
  `regression_target` is composed from the stitched `initial[t+1]`.
- **Factor orientation.** The censoring head is trained on `1 - C_t`, and the mechanism gets
  `1 - ĉ` (`joint.py:521,524`). The treatment by-plan value is `P(A = d)` (`joint.py:490`). The
  observed matrix is `[1 - p, p]`, in code order.
- **Seam equality** with the stub at psi and influence-curve gap 0.0. This holds beyond the
  committed cases, under `weights=`, under `id=` clusters, and with a `DynamicRegimen` rule
  (`p_wt.py`, `p_rule.py`). It also holds on panels that exercise the constant-fold branches:
  a node-1 constant `(1, 2, 3)` (`p_const.py`), and a per-fold no-censoring fold
  `{2: (1,)}` (`p_nocens.py`). Both match the shipped `constant_folds` and
  `no_censoring_folds`.
- **Out-of-fold.** A held-out change leaves the fold's network bitwise unchanged
  (`test_a_held_out_change_moves_no_fold_network`). Mutation J4 (training on `test`) fails it.
- **RNG.** A seeded LTMLE joint fit leaves torch, NumPy and Python global state unchanged
  (`p_rng.py`). Mutation S1 (an embedding without `skip_init`) fails
  `test_one_seed_gives_bitwise_equal_fits...`, so the plan's skip_init control exists in effect.
- **Default-path neutrality.** I read every shared edit (`fit_mechanism` branch order,
  `fit_regimen`, `_fit_regimen_crossfit`, `longitudinal_key`, `_longitudinal_nuisance_learners`,
  `_interpretation`, `_plan_learners`, `_plan_mechanism`, `_plan_outcomes`, `_refit_bound`).
  Each is guarded by `joint_learner`/`supplied`/`stitched is not None`. This is consistent with
  the reported A/B equality at rtol 0.
- **Result operations on a joint fit** run: `summary`, `plot`, `nuisance_models`, `weights=`,
  `id=`, `repeats=2` (networks per draw, reported draw only), `n_bootstrap`, `n_jobs=2` (equal
  to `n_jobs=1`). Simulated confounding refits through the template, fits a network for the
  non-zero cell, and its zero cell equals the fit (`p_sc.py`). `save()`/`load()` of a default
  joint result works with torch hidden. A hooked one raises an `ImportError` naming torch
  (`p_save.py`, `p_load.py`).
- **Refusals** in the code all fire before `fit_networks` (the tests patch it to raise).

## Findings

### 1. Blocking: the regimen pass's treatment and censoring overwrites have no witness

`src/cleverly/learners/torch/transformer.py:1219` and `:1220` (`regimen_values`).
`tests/unit/test_torch_joint_learner.py:518` (`test_the_target_reads_the_regimen_pass`).

**Failure scenario.** Delete line 1219, so the regimen pass keeps each unit's observed `A_t`
(mutation M2). All 60 tests pass. Delete line 1220 instead, keeping the observed `C_t` (M1).
All 60 pass.

The only control replaces both overwrites at once: it compares the regimen pass against
"counterfactual = observed". Either single deletion still leaves the two loss vectors
different, so the control passes. The seam stub bypasses `predict_panel`, so it cannot see
this either.

M2 is the wrong-arm stitching bug of plan 2.2. In `predict_panel` it puts `Q̂` at the
*observed* arm into `initial` on deviators. In the loss it trains `V̂_{t+1}` at the observed
`A_{t+1}`. On a 1,000-unit S-c-law panel (`p_m2.py`, `d_model=16`, 40 epochs) it moves
`risk[never @ 3]` from 0.401 to 0.635, about 7 SE at SE 0.033, and the ATE from 0.007 to
0.161, about 3 SE at SE 0.047. No test sees it.

Plan section 4 asks for exactly this: "on a panel where the regimen differs from the observed
arm at node `t+1` and some followers are censored at `t+1`, `V̂_{t+1}` equals `Q̂_{t+1}` read
with `A_{t+1} = d` and `C_{t+1} = 1` (nonzero witness); mutation controls: reading the observed
`C` token, or the observed `A` token, changes the loss on that panel". The PR body's claim
"reading the observed pass as the TD target … fail[s] a test" is true only for the joint
mutation.

**Fix.** Add two tests.

- **Each overwrite on its own.** Build the expected regimen-pass tokens by hand: observed
  values with only `A_s := d_s`, and observed values with only `C_s := 1`. Assert that
  `to_tensor(tokens, regimen_pass=arms[r]).values` equals the fully overwritten form. Then
  witness that each half-overwritten form gives a different loss (or `predict_panel.q_regimen`)
  on rows with `A_{t+1} ≠ d_{t+1}` and on rows with `C_{t+1} = 0`.
- **The predict path.** On held-out rows with `A_t ≠ d_t`, `predict_panel(...).q_regimen`
  must equal `predict_heads(tokens, regimen_pass=arms[r]).q` at `C_t`, and must differ from
  the observed-pass head there. Then run M1 and M2 and confirm each fails.

### 2. Blocking: the loss's read positions have no witness (`_Constant` hides them)

`src/cleverly/learners/torch/transformer.py:892-894`.
`tests/unit/test_torch_joint_learner.py:449-516` (`_Constant`, `TestLoss`).

**Failure scenario.** Each of these mutations of the training loss passes all 60 tests:

- M22: `c_at = censoring_position(t) + 1`. The `Q_t` loss is read at `Y_t`, so the head
  trains on a position that sees its own target, and the `C_t` reading used for prediction is
  left untrained.
- M23: `l_at = treatment_position(t)`. The treatment head is trained where it sees `A_t`.
- M24: `a_at = censoring_position(t)`. The censoring head is trained where it sees `C_t`.

`_Constant` returns the same logit at every token, so the exact hand computation in
`test_the_targets_are_the_joint_construction` and `test_the_mechanism_terms_read_the_units_at_risk`
cannot tell positions apart. This is the blind spot CLAUDE.md names: a term that vanishes at
the chosen truth.

`TestReadPositions` and `test_predict_panel_reads_the_heads_at_their_positions` pin only the
**prediction** reads; M4 and M5 fail there as they should. The PR body's "reading the treatment
head at `A_t` … fail[s] a test" holds for `predict_panel` only. Plan section 4's token test,
"a mutation that moves the `Q_t` head one token later reads `Y_t` and is caught", is not
written for the loss. The nuisance-learners "checks" row ("the loss, the read positions … have
a witness and a control") is therefore not true yet.

**Fix.** Replace or augment `_Constant` with a module whose logits depend on the position:
for example `q[:, s] = s / 10`, `treatment[:, s] = -s / 7`, `censoring[:, s] = s / 13`. Make
the hand computation read `C_t`, `L_t` and `A_t` explicitly, so the expected values differ by
position. Then confirm M22, M23 and M24 each fail.

### 3. Should-fix: the semi-gradient (detached target) has no control

`transformer.py:906` (`with torch.no_grad():` around the regimen pass).

**Failure scenario.** Replace it with `if True:` (M3). All tests pass, because every loss test
compares values and no test reads gradients. Plan 2.3 states the target is detached, as in
`dltmle`. Without detaching, the network can move `V̂_{t+1}` toward `Q̂_t`, which is a
different fixed point.

**Fix.** Add a test that `loss(module, batch).sum().backward()` gives the same parameter
gradients as the same loss with the targets precomputed as constants. Removing `no_grad` must
make them differ.

### 4. Should-fix (deviation 2, in part): the causality probe's regimen passes, strata and permuted-batch check are untested

`transformer.py:1401` (`passes`), `:1294-1313` (`_probe_units`), `:1489-1498`.
`tests/unit/test_torch_joint_learner.py:392-405`.

**Failure scenarios.** Each of these passes all tests:

- M18 sets `passes = [probe.values]`, so the probe never runs a regimen pass.
- P4 deletes the strata loop, leaving 16 random units. `test_the_probe_batch_holds_every_stratum`
  still passes, because on 400 units 16 random draws cover each stratum anyway.
- P3 drops the permuted-batch row-independence candidate. The alone-versus-together check
  still catches the `rows` module.

Plan 3.5.12 rests "a hooked joint fit keeps the S-c row" on the probe's "masks, strata, both
passes, other units". Plan 3.5.10's row asks for "a module whose dependence on a later token
appears only when `A_s` is overwritten … refused by the regimen-pass probe".

**Fix.** Add the regimen-pass-only module from plan 3.5.10. For example, a module that adds
`(values[:, s+1:] != observed_copy).any()` to `q`, with the observed values captured on the
first call. Add a strata test on a panel where events or censoring are rare (two or three
units in 400), so random draws miss them. Optionally add a module that reads only the
permuted batch layout.

**Deviation 2 overall.** Must fix the regimen-pass probe test (this finding) and the related
findings 1 and 2. The other three items:

- *load() with torch hidden.* Its premise changed: no fitted network is kept until K2, and I
  confirmed a default joint result loads without torch. Acceptable to defer to the `file_fit`
  change, with plan 3.5.10 amended.
- *skip_init mutation.* Already covered in effect (S1 fails the RNG test). Acceptable.
- *Simulated-confounding replay.* It works (`p_sc.py`) but should get its test (finding 8).

### 5. Should-fix: the constant-fold and per-fold no-censoring branches are vacuous in the tests

`src/cleverly/longitudinal/joint.py:446-459` and `:511-519`.
`tests/unit/test_joint_seam.py:155-165`.

**Failure scenario.** Each of these passes all tests:

- J1 deletes `constant_folds[time] = …`.
- J2 makes `_censoring_factors` never mark a constant fold.

The seam panel (seed 4, N = 1500) has no constant fold and no per-fold no-censoring node, with
or without censoring (`p_const2.py`). The `constant_folds == reference.constant_folds`
assertion is therefore `() == ()`. `test_a_node_with_no_censored_unit_has_factor_one` covers
only the whole-sample branch in `fit_mechanism`.

The code is correct: on panels I built, it matches the shipped fit exactly (`p_const.py`, with
node-1 events reduced to two units; `p_nocens.py`, with one unit censored at node 2). Plan
section 4 asks for the pinned constant-node test and the X0 boundary witness.

**Fix.** Add both panels as seam tests, with a nonempty-witness assertion
(`constant_folds != ()`, `no_censoring_folds == {2: (…)}`). Add the plan's X0 control
(horizon target composed from `Q̂_k`) against `constant_nodes`/`boundary_cells`.

### 6. Should-fix: `hazard_pooling="pooled"` fits a censoring Super Learner and throws it away, and the preview misses it

`src/cleverly/longitudinal/sequential.py:1522-1525`, then the supplied branch at `:1663`.
`joint.py:548` (`refuse_joint_settings`).

**Failure scenario.** Fit `LTMLE(joint_learner=TDTransformer(), hazard_pooling="pooled")` on a
censored T = 1 panel. Larger T is refused by `refuse_pooled_designs`, because every joint
design has a decision at every node. `fit_mechanism` builds `_pooled_censoring` with the
resolved default library before the node loop. The supplied-censoring branch then wins, so
that fit is discarded.

`_planned_fits` reports `[('joint_learner', 2)]`, 2 fits, `exact=True`, but the fit makes
more (`p_pool3.py`: pooled censoring was fitted with a `SuperLearner`). The preview's exact
claim is false, and the work is wasted.

**Fix.** Refuse `hazard_pooling="pooled"` in `refuse_joint_settings` with the `_ONLY_RECURSION`
text, or skip `_pooled_censoring` when `supplied` carries censoring. Add it to
scope-and-refusals.

### 7. Should-fix (deviation 5): SDR, IPSI and the baselines raise a bare `TypeError` for `joint_learner=`

`src/cleverly/longitudinal/estimator.py:10785` (SDR) and `:11086` (IPSI), where `node_bounds`
gets its refusal.

**Failure scenario.** `SDR(regimens, joint_learner=TDTransformer())` raises "SDR got an
unexpected keyword argument 'joint_learner'; see docs/…". The same LTMLE-only `node_bounds=`
gets a `MethodConfigurationError` that explains what SDR lacks (`p_sdr.py`).

Plan section 1 lists SDR, IPSI and the baselines under the `_ONLY_RECURSION` refusal. CLAUDE.md
says to refuse a well-posed composition explicitly and say what is missing. A joint learner for
SDR is well-posed.

**Fix.** Add `if "joint_learner" in refused:` beside the `node_bounds` branch in SDR, IPSI and
`_Baseline`, raising `_only_recursion("`SDR`", …)` or the plan's text. Add a row to
scope-and-refusals. Not acceptable as is: the repository already has the explicit pattern for
the sibling option.

### 8. Should-fix: the jackknife refusal on a joint fit names the wrong learner and gives wrong advice

`estimator.py:6124`.

**Failure scenario.** Fit `LTMLE(joint_learner=…, treatment_learner=GLM(), censoring_learner=GLM(), cluster_variance="jackknife")`
with `id=` (`p_jk.py`). It is refused, which is correct, but with "…the outcome learner the
default library… or pass GLM learners". Passing an outcome GLM beside `joint_learner` is
itself refused.

**Fix.** In `_jackknife_data_refusal`, or in `_jackknife_configuration_refusal`, add a
joint-specific `jackknife_learner_refusal("the Deep LTMLE joint learner, a network that no
leave-one-cluster-out refit linearizes")` when `self.joint_learner is not None`. Also add the
plan's simulated-confounding replay test (item 4 of deviation 2), since that path refits
through the template.

### 9. Should-fix: the estimator predicts from the live trained module, not one rebuilt from `state_`

`transformer.py:823` (`self._module = module`) and `_fitted_module` at `:1049`.

**Failure scenario.** Use a user `module=` with state outside `state_dict`. My example is a
non-persistent buffer that training changes (`p_cache.py`). The in-fit `predict_panel`, which
fills the stitched initials, differs by 0.45 in logits from `build_module()` and from the
unpickled learner.

So the numbers that enter the estimate are not reproducible from the stored fit. Under K2's
keep_learners, they will not be reproducible from a kept fold network either. A factory that
kept a reference to the module it built can also mutate it after the fit. Plan 3.5.4 says
prediction "rebuilds the module once per learner object (factory, then
`load_state_dict(strict=True)`)".

**Fix.** Set `self._module = None` at the end of `fit_panel`, so the first prediction rebuilds
from `state_`. Alternatively, run the probe and the predictions on `self.build_module()`. Add
a test that `predict_panel` after a fit equals that of a cloudpickle round trip, using a
module with a non-persistent buffer.

### 10. Should-fix: the docs omit most of plan 3.5.11's access contract and overstate the tests

`docs/technical-reference/longitudinal-tmle.md` ("Access to the network", "The causality
probe", "checks" table) and `docs/technical-reference/nuisance-learners.md:243`.

**The hook contract is undocumented.** The joint section says it takes "the hooks of the
training core (nuisance-learners.md#neural-network-learners)". That section no longer
describes any hook (#934 removed it). As a result, these are documented nowhere:

- the `TrainingData` fields and the `train_fn` responsibilities (3.5.5);
- the non-guarantees: thread races under `fork_rng`, NumPy and Python globals not seeded,
  user kernels, GPU untested (3.5.3);
- that the fresh-module check fires only where objects are shared;
- that a module pretrained on this fit's rows leaks undetectably;
- that a closure over an unpicklable object fails at `save()` and `n_jobs > 1` (3.5.2);
- unit independence (3.5.4);
- the GPU-inference route (3.5.7).

The owner requirement is low-level access. Its contract is the part the user needs written
down.

**The user guide example stops short.** Plan 3.5.11 asks for the low-level example to show
`build_module()` and `predict_heads` after the fit. The guide example stops at the fit, and an
LTMLE joint fit gives no way to reach a fold network (finding 11).

**Accuracy.**

- "the loss, the read positions, the causality probe and each hook have a witness and a
  control" is false until findings 1 to 4 are fixed.
- "flips every attention entry after it" should say it re-draws them at random. The code flips
  with probability 1/2.
- "Cross-fitting removes any Donsker condition" stands beside "`n_folds=1` trains one network
  on every row". Plan section 1 asks the docs to add that an in-sample joint fit fits and
  predicts the same rows (X91 d1). Say there that it has no Donsker argument and reads
  experimental.

**Fix.** Port the 3.5.2-3.5.5 and 3.5.7 contract into the joint section, or into a "training
core hooks" subsection it links. Correct the three sentences. Extend the guide example (see
finding 11).

### 11. Should-fix (deviation 1): no route from an LTMLE joint fit to its trained networks, and the docs do not say so

`estimator.py:8777` (`replace(joint, learners=())`); `joint.py:129` (`JointFit.learners`, always
emptied).

Deviation 1 is acceptable on the plan's sequencing: plan section 8 says "whichever of C and K2
merges second adds the joint site's `file_fit`", and K1 and K2 are not on main.

Until K2 lands, though, a user cannot reach the trained `nn.Module` of an `LTMLE` joint fit at
all. The owner's requirement includes "accessing the object". Only the result docstring of
`LongitudinalRepeat.joint` says the networks are not kept.

**Fix.**

- Say in the joint section and the user guide that fold networks arrive with
  `keep_learners=True` (X94 PR K). Until then, show the direct route: `panel_tokens(data)` →
  `TDTransformer.fit_panel(...)` → `build_module()` / `predict_heads`.
- Record the hand-off in `progress.md`, so that K2 or C adds `file_fit`.
- Drop the dead `JointFit.learners` field until it is filled, or keep it and file there.

### 12. Should-fix: attribute assignment bypasses `_validate_joint_learner`

`estimator.py:10486` (the validator runs only in `__init__`).

**Failure scenario.** Run `est = LTMLE(...); est.joint_learner = SubclassOfTDTransformer(); est.fit(...)`.
The fit runs and gets the `("joint_learner", "deep_ltmle")` key (`p_setp.py`). A live-module
hook set by attribute is still caught, by `fit_panel`. The type check is not.

Plan 3.5.6 and 3.5.12 rest the S-c row's coverage of hooked fits on "`_validate_joint_learner`
making sure the probe runs". A subclass that overrides the probe or `fit_panel` would reach the
row.

**Fix.** Call `_validate_joint_learner(self.joint_learner, self.outcome_learner,
self.pseudo_learner)` again in the fit preflight, next to `refuse_joint_settings`. The
refactors and templates use `copy.copy`, so they keep passing.

### 13. Nit (deviation 3): on the joint path, `censoring_learner=None` does not fall back to `treatment_learner`

`estimator.py:8605-8606`; `_support.py:1095-1097`.

This is acceptable. It follows plan 2.3 literally ("an explicit `treatment_learner=` or
`censoring_learner=` replaces the corresponding heads"). The preview, the support learners and
the interpretation list are consistent with it.

The technical reference's "an explicit `treatment_learner=` or `censoring_learner=` keep the
shipped factor" can be read either way. **Fix:** add one sentence saying that on a joint fit an
unset `censoring_learner` reads the censoring head, not the treatment learner.

### 14. Nit (deviation 6): every fold's network uses the same seed

`joint.py:312-317`.

This is acceptable. It matches the shipped `cross_fit_predictions`, which clones one seeded
learner per fold. The seed is not data-dependent, so it cannot leak a fold.

One side effect: on `LTMLE(random_state=None)`, `resolve_seed(None)` draws from NumPy's global
generator, so an unseeded joint fit moves the caller's NumPy state where the shipped unseeded
LTMLE does not (`p_rng.py`, `p_rng2.py`). This is the documented core semantic, and the docs'
"leaves the caller's … state untouched" is conditioned on a seed. No change needed beyond
perhaps saying so.

### 15. Nit (deviation 7): the non-numeric covariate refusal is unreachable

This is acceptable. `LongitudinalData.from_frame` already raises on a string or categorical
time-varying column, before any joint check (`p_str.py`). Amend plan section 1 to drop the row.
The docs correctly do not list it.

### 16. Nit (deviation 8): `n_folds=1` runs the pooled targeting on one fold

`sequential.py` `fit_regimen` (`or stitched is not None`).

This is acceptable. Plan section 1 allows an in-sample joint fit. It reads experimental by the
nearest-row reason, and I confirmed it shows experimental with an interval (`p_fold1.py`).

The pooled per-node fluctuation with the network's `Q̂_t` as a fixed offset is the source's
Algorithm 3, which is a fair reading of plan 3.3's "in-sample fluctuation … runs from its
`Q̂_t` instead of regressing". The policy point (no Donsker argument in-sample) is a docs point,
covered in finding 10.

### 17. Nits, small

- **Dead recipe field.** `_LongitudinalReplayRecipe.joint_learner` (`estimator.py:1710`, set at
  `:8610`) is never read. Drop it, or read it in the random-state audit as plan 3.3 says.
- **Star import without torch.** `cleverly.learners.torch.__all__` lists `TDTransformerModule`
  (resolved by `__getattr__`), so `from cleverly.learners.torch import *` without torch raises
  `ImportError`. `CausalEncoder` is exported by `__getattr__` but not listed.
- **Prediction memory.** `predict_heads` builds the full `(n, S, S)` attention tensor and the
  standardized values for all `n` before chunking (`transformer.py:1063`), so
  `predict_batch_size` bounds the forward pass but not the input tensors. The run-time page
  says it "caps how many people one prediction pass holds in memory". Chunk `to_tensor`, or
  reword.
- **Survival interior constant.** In `_stitch_cell` (`joint.py:440-443`), a survival interior
  node where every training follower had the event is treated as a constant fold. The shipped
  pseudo-outcome regression records no `constant_folds` there. This is harmless but differs
  from "as the shipped recursion computes them". Either note it, or drop the branch.
- **Duplicated factors.** `JointFit.supplied` duplicates the mechanism factors on every saved
  result. Consider dropping `supplied` from the stored copy, as `learners` is dropped.
- **PR body.** It does not list the shared-test plan items left out: the
  `TORCH_KINDS = ("ltmle_joint",)` capability-sweep, plot-matrix and planned-fits
  parametrisations of plan section 4. It also does not list the deviations themselves. Name
  them, or add them.

## Mutation record (scratch copy, `test_torch_joint_learner.py` + `test_joint_seam.py`)

| mutation | result |
| --- | --- |
| M1 regimen pass keeps observed `C` | survives (finding 1) |
| M2 regimen pass keeps observed `A` | survives (finding 1); moves the ATE about 3 SE |
| M3 TD target not detached | survives (finding 3) |
| M18 probe skips regimen passes | survives (finding 4) |
| P3 no permuted-batch row check | survives (finding 4) |
| P4 probe strata dropped | survives (finding 4) |
| P5 no non-finite parameter check | survives (nit; core-tested) |
| M22 / M23 / M24 loss reads `Q`/treatment/censoring one token late | survive (finding 2) |
| J1 constant folds dropped | survives (finding 5) |
| J2 per-fold no-censoring dropped | survives (finding 5) |
| J5 / J6 / J7 (C token value 1, `Y_t` visible when censored, observed-pass treatment for by-plan) | survive; I judged each result-neutral on the rows read |
| M21 TD target at node `t` | caught (`test_the_target_reads_the_regimen_pass`) |
| M4 / M5 `predict_panel` reads late | caught (`test_predict_panel_reads_the_heads_at_their_positions`) |
| J3 regression target from `t+2` | caught (seam `regression_target` equality) |
| J4 train on held-out rows | caught (held-out test) |
| P1 / P2 probe without value perturbation / without attention flips | caught |
| P6 no fresh-module check | caught |
| S1 embedding without `skip_init` | caught (RNG test) |
| S2 module drops causal tril | caught (probe refuses) |

## Re-review (commit 174541ed9)

I re-reviewed the fix commit on `x94-c`; the branch was not modified. I reran my mutation harness on a fresh scratch copy of 174541ed9 (with `docs/`) and reran the probes. Only the targeted tests ran: `test_joint_seam.py` and `test_torch_joint_learner.py`, 81 passed at the head.

**Note on the implementer's results file.** In `/tmp/claude-0/x94-pathb/mut/results.txt`, `test_the_user_guide_examples_run` fails in every row, including the unmutated `[NONE]` row. That failure comes from their scratch setup: it passes in the repository and in my copy. Their other rows agree with mine.

### Verdict

**Ready for the S-c study step and the PR. 0 open blocking findings.** Both blockers are fixed, and each fix has a mutation that now fails a test. Every should-fix item is fixed. The fixes introduce no regression. Three small test gaps remain (R-1 to R-3 below). Each is a should-fix to close in this PR before merge; none blocks the S-c step, because none can change a number S-c measures.

### Status of each finding

| # | finding | status | evidence |
| --- | --- | --- | --- |
| 1 | regimen pass `A`/`C` overwrites have no witness | **fixed** | M1 fails 3 tests, M2 fails 4, including `test_the_regimen_pass_sets_each_treatment_and_censoring_token` and `test_the_target_reads_both_overwrites[arms only / observed only]` |
| 2 | loss read positions have no witness | **fixed** | M22, M23 and M24 each fail `test_every_term_reads_its_head_at_its_position`, which uses the position-dependent module |
| 3 | detached target has no control | **fixed** | M3 fails `test_the_target_is_detached` |
| 4 | probe regimen passes, strata and permuted batch untested | **fixed** | M18, P4 and P3 each fail their new test (`test_a_leak_seen_only_on_the_regimen_pass_is_refused`, `test_rare_strata_reach_the_probe_batch`, `test_a_module_that_reads_replaced_units_is_refused`) |
| 5 | constant-fold and per-fold no-censoring branches vacuous | **fixed** | J1 and J2 now fail. The remaining gap J8 is listed as R-2 below |
| 6 | `hazard_pooling="pooled"` fits a discarded Super Learner | **fixed in code** | `p_pool3.py` now raises the `_ONLY_RECURSION` refusal. The test does not pin it; see R-1 |
| 7 | SDR, IPSI and the baselines raise a bare `TypeError` | **fixed** | `p_sdr.py`: each raises `CapabilityError`/API_REDIRECTION, and R3 fails a test. `SurvivalCTMLE` and `SurvivalDRTMLE` are refused too |
| 8 | jackknife refusal names the wrong learner | **fixed** | the refusal now names "the Deep LTMLE joint learner's network" and advises only the default cluster variance. R4 fails a test |
| 9 | predictions read the live module, not one rebuilt from `state_` | **fixed** | `p_cache.py`: the in-fit prediction, `build_module()` and the unpickled learner differ by 0.0 (was 0.45). M9 fails 2 tests |
| 10 | docs omit the hook contract and overstate the tests | **fixed** | the joint section now states the 3.5.2-3.5.5 and 3.5.7 contract (pretrained-on-same-rows caveat, races under threads, globals not seeded, GPU, `train_fn` duties, unit independence), the `n_folds=1` Donsker caveat, the random attention flips and the rebuild. The "witness and a control" claims are now true, except for the pooled refusal (R-1) and the claim "every refusal" in the seam row |
| 11 | no route to the trained networks | **fixed** (deviation 1 stays acceptable) | `panel_inputs()` plus `fit_panel`/`build_module` is documented and runs (`p_re.py`). The dead `JointFit.learners` field is removed, and a note says `keep_learners` will file the networks |
| 12 | attribute assignment bypasses the validator | **fixed** | `p_setp.py`: the fit raises the `TypeError`. R2 fails a test |
| 13-16 | deviations 3, 6, 7 and 8 | acceptable, as before | deviation 3 is now stated in the docs. On deviation 6, an unseeded fit now draws its seed from `SeedSequence()`, and `p_rng.py` shows NumPy's global state unchanged |
| 17 | nits | **fixed**, except the survival-interior constant nit, which is unchanged and harmless | dead recipe field removed; star import fixed (`TDTransformerModule` left out of `__all__`); `predict_heads` builds inputs per chunk; `supplied` dropped from the stored `JointFit`; the PR body now explains the `TORCH_KINDS` omission |

### New findings

**R-1. Should-fix (test gap): the pooled-hazard refusal test is vacuous.** The test is `tests/unit/test_joint_seam.py:501` (`test_hazard_pooling_is_refused`). Mutation R1 deletes the new `hazard_pooling` branch in `refuse_joint_settings` (`joint.py`), and all 81 tests still pass. The test fits a T = 3 panel, where `refuse_pooled_designs` already raises a text that contains `hazard_pooling='pooled'`. The only design that reaches the new refusal is T = 1. Fix: use a T = 1 panel (`simulate(..., n_nodes=1)`), or match on "`joint_learner` replaces the untargeted". The docs' "every refusal" claim depends on this fix.

**R-2. Should-fix (test gap): the constant value at held-out rows is not witnessed.** Mutation J8 replaces `values = np.where(held & at_risk, value, values)` with `values = values` in `_stitch_cell`, and all tests pass. The seam stub already returns the shipped constant on those rows, so overwriting them is invisible. With a real network, a constant fold would keep the network's non-constant prediction. Fix: in `test_a_fold_with_a_constant_target_takes_the_constant`, have the stub return a non-constant value (for example 0.3) on the constant fold's held-out at-risk rows. Then assert that the stitched `initial` holds the constant and that the fit still equals the shipped one.

**R-3. Nit (test gap): the chunked regimen pass is untested.** Mutation N1 replaces `arms[rows]` with `arms[: len(rows)]` in the chunked `predict_heads`, and all tests pass. The batch-size test compares only the observed pass, and the default batch of 4,096 is larger than the test panel, so every other test runs one chunk. The code itself is correct: `p_re.py` shows `q_regimen` and `treatment_regimen` at `predict_batch_size=7` equal to the one-chunk values. Fix: extend `test_the_predict_batch_size_does_not_change_the_predictions` to `predict_panel` with batch size 7.

**R-4. Nit: the refusal text is wrong for LTMLE subclasses.** `joint_learner_refusal` says "{estimator} fits its own sequence of regressions or models". That is accurate for SDR, IPSI and the baselines. For `SurvivalCTMLE`, `SurvivalDRTMLE` or a user subclass of `LTMLE` it is only roughly right. A user's thin subclass of `LTMLE`, say one that adds logging, is refused outright. That is conservative and defensible, since the support row rests on the package's own fit path, but the docs should say "`LTMLE` itself, not a subclass", as they do for `TDTransformer`.

### The factory now runs twice per fold

This deviation is **acceptable**. The rebuild is what makes the in-fit predictions, `build_module()` and a pickled learner agree, which is plan 3.5.4's own rule. The plan's "rebuilds once per learner object" already implied a second factory call.

The rebuild runs under the same `user_random` seed and a fresh `generator_for(seed)`. A factory that draws from either generator therefore draws the same way, and `load_state_dict` overwrites the weights anyway. The fresh-module check is unaffected. A caching factory is still refused at fold 2. Its rebuild at fold 1 returns the trained object itself, so its predictions are unchanged. The docs state the double call (`longitudinal-tmle.md`, the hook table and "every prediction … reads a module rebuilt from `state_`, so a `module=` factory runs twice per fold"). The PR body names it as a deviation.

It has two costs:
- A factory with side effects, or an expensive one (it downloads, logs or counts), runs twice.
- A factory that is not a pure function of `(spec, generator)` meets a bare torch `RuntimeError` from `load_state_dict(strict=True)` on the rebuild. `p_re.py` shows this with a factory that returns a different width on its second call.

**Nit:** catch that `RuntimeError` in `build_module` and re-raise it with a sentence. For example: "`module=` must build the same architecture on every call with the same `spec` and `generator`; the rebuild from the fitted weights did not match." The docs could say the same in the hook row.

### Mutation record at 174541ed9

| mutation | result |
| --- | --- |
| M1, M2, M3, M18, M22, M23, M24, P3, P4, M9, J1, J2, R2, R3, R4 | each caught |
| R1 (no pooled refusal) | survives (R-1) |
| J8 (constant value not applied at held-out rows) | survives (R-2) |
| N1 (chunk reads the wrong arms) | survives (R-3); the code is verified correct by probe |
