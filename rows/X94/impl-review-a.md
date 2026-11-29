# X94 part (a) implementation review

Diff: `git -C /home/user/x94 diff 305c37ce3..HEAD` (4 commits, 583b917e1 at head), against
`plan.md` rev 2.2 sections 1 (a), 3.1, 3.2, 3.3, 3.6, 4 (part (a), torch sweep kinds), 6.1 and 7.

**Verdict: fix then merge.** Counts: **1 B, 1 M, 9 m, 5 N.**

What I ran (targeted only):

- `CLEVERLY_REQUIRE_TORCH=1 pytest -q tests/unit/test_torch_mlp.py tests/unit/test_torch_support_labels.py -n 4`: 31 passed.
- `CLEVERLY_REQUIRE_TORCH=1 pytest -q -m torch` on `test_capability_row_sweep.py`,
  `test_plotting_result_matrix.py`, `test_planned_fits_refit.py` and `test_documentation_api.py`:
  5 passed (the three sweep kinds and the two docstring examples).
- `pytest -q tests/unit/test_documentation_prose.py`: 25 passed.
- `python -m tests.docs_impact --base 305c37ce3 --worktree`: FAIL, one page MISSING (m7).
- Scratch probes in `/tmp/claude-0/-home-user/b5755697-08e8-5658-93d8-b000500cc36c/scratchpad/`
  (`zw.py`, `zw3.py`, `dr.py`). They are quoted below.

Not run: `nox -s docs` (the `-W` build), the fast suite, ruff and mypy.

## Blockers

### B1. A mini-batch whose weights are all zero makes the loss NaN and corrupts the network

`src/cleverly/learners/torch/_core.py:344`:
`(loss(module, batch) * w).sum() / w.sum().clamp_min(1e-300)`. The weights are a `float32`
tensor (`mlp.py:149`), and `1e-300` rounds to `0.0` in `float32`
(`torch.tensor([0.]).clamp_min(1e-300)` gives `tensor([0.])`). So a batch with zero total weight
computes `0/0 = NaN`. The backward pass and the AdamW step then write NaN into every parameter.
Zero weights are legal here. `_prepare` accepts them, `data/validate.py:568` allows
zero observation weights, and the package forwards weights to the learner through
`fit_learner`.

Failure scenario: a tail batch of one row is enough. Take n = 1601 rows, so the training split
has 1281 rows (10 × 128 + 1), with 30% zero weights and the default settings
(`scratchpad/zw3.py`). Over seeds 0 to 2:

- regressor seed 2: all predictions NaN (`n_epochs_ = best_epoch_ = 20`);
- classifier seed 1: all probabilities NaN;
- classifier seed 0: finite, but `best_epoch_ = 1` of 21. The network was poisoned after epoch 1.
  Every later validation loss was NaN and never "improved", so the fit silently returned
  epoch-1 weights.

So a weighted fit either crashes downstream on NaN or, worse, returns an under-trained nuisance
with no warning. Validation rows that all have zero weight make every validation loss NaN in the
same way (`zw.py`), and the fit stops after `patience` epochs.

Remediation:

- Normalize every batch by one fixed constant, not by the batch's own weight sum. For example,
  divide by `len(rows) * mean(weights[train_rows])`, or by the total training weight times
  `n_train / len(rows)`. A zero-weight batch then gives a zero gradient. This also removes m1.
- Skip a batch whose weight sum is 0.
- Give a validation split with zero total weight the no-validation path.
- Add tests:
  - a fit with about 30% zero weights and a one-row tail batch stays finite and equals the fit
    with those rows deleted, up to the RNG draw. A simpler control: full batch, no validation,
    zero-weight rows against deleted rows, `allclose`;
  - a mutation control: put the `clamp_min(1e-300)` denominator back and that test fails.

## Majors

### M1. The `in_sample_network` qualifier misses slots outside the adaptive-learner lists, so some in-sample network fits keep a row

`src/cleverly/_support.py:1407-1409` (point) and `:1621-1627` (longitudinal). `_network_qualifiers`
reads only `_point_nuisance_learners` and `_longitudinal_nuisance_learners`. Those lists were
built for the X54 few-cluster rule, and their docstring says the DR-TMLE reduced regressions
are deliberately not read (`_support.py:928-930`).

Verified failure (`scratchpad/dr.py`): an in-sample
`DRTMLE(cross_fit=False, outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), reduced_outcome_learner=TorchMLPRegressor())`
classifies with no `in_sample_network` qualifier, still on row `D07.estimated_g`, the same row
as its parametric twin.

The same gap is likely for `ParametricGFormula`'s `covariate_learner` and `hazard_learner`. Those
are not in `_longitudinal_nuisance_learners`, and in-sample `parametric_gformula` rows exist. I
did not verify it, because my panel tripped the covariate-type refusal. The EP learner's
`final_learner` may have the same gap.

This contradicts the plan (3.6, "no row covers an in-sample network fit") and the new
technical-reference text (`nuisance-learners.md`: "An in-sample fit with a network in any slot
... carries the `in_sample_network` support qualifier"). The fit reports a covered interval for
a configuration no study measured.

Remediation:

- For the network check, read every learner slot the estimator holds, not the adaptive list:
  the X54 list plus `reduced_*_learner`, `covariate_learner`, `hazard_learner`, `final_learner`
  and `regression_learner`. A simpler option is to walk `estimator.get_params(deep=False)` for
  the `*_learner` names. Over-inclusion of an unused slot only makes the label more conservative.
  If that is unwanted, list the slots per estimator.
- Add the DR-TMLE case as a pinned test with its parametric witness.
- If you keep the narrower scope, correct the doc sentence and the plan claim instead.

## Minors

- **m1. Per-batch self-normalized weighting** (`_core.py:344`). Dividing each mini-batch by its
  own weight sum gives every batch equal influence, whatever its total weight. So the stochastic
  gradient is not unbiased for the weighted training risk, and with high-variance observation
  weights the stationary point drifts from the weighted minimizer. The duplication test cannot
  see it, because it uses a full batch. The B1 fix (one fixed normalizer) removes this. Add a
  mini-batch version of the weight test with a loose tolerance, or document the full-batch scope.
- **m2. A plan section 4 test is missing: "in a cross-fitted fit, flipping a held-out row's
  target leaves that fold's fitted weights bitwise equal".** `test_validation_rows_come_from_the_fit_rows`
  (`tests/unit/test_torch_mlp.py:171`) only unit-tests `validation_split` on `range(n)`. That
  cannot fail if an estimator passed held-out rows to `fit`. Add the end-to-end flip test through
  `cross_fit_predict` or a two-fold `TMLE`.
- **m3. A plan section 4 integration item is missing: "`LTMLE` with an MLP censoring learner
  runs".** `tmle_torch_mlp` covers the cross-fitted TMLE with both learners. No test fits an
  LTMLE with a torch learner. `test_torch_support_labels.py` only captures the key before any
  learner runs. Add one small LTMLE fit to `test_torch_mlp.py` (torch-marked).
- **m4. Nothing checks the numpy forward pass against the torch module.** Prediction is numpy
  only (`mlp.py:171-183`), and early stopping chose the weights on torch's `float32` forward
  pass. Only the interaction-learning test witnesses the two agree. A layer-order, transpose or
  missing-bias slip could still learn well enough to pass the 0.2× bound. Add a test that builds
  the torch `Sequential` from `coefs_`/`intercepts_`, or captures the module before conversion,
  and asserts `allclose(rtol=1e-5)` against `_forward`.
- **m5. The no-double-match test is weaker than the plan asks**
  (`test_torch_support_labels.py:190-205`). The plan asks that "no key in the support sweep
  matches both". The test compares only rows whose keys are exactly equal (`other.key != named.key`),
  but two rows can both match one fit through `is_covered_by` without equal keys. It is
  non-vacuous today: 16 registered rows name learners. Either iterate over the support-sweep keys
  (`support_cases`) and call `classify_key` with each named row's learner mapping, or drop the
  equal-key shortcut and test `is_covered_by` both ways.
- **m6. Subclasses are not detected** (`_support.py:901`). `type(value).__module__.startswith("cleverly.learners.torch")`
  misses a user subclass of `TorchMLPRegressor` defined in the user's own module, so that
  in-sample fit keeps its row. Check `any(c.__module__.startswith(...) for c in type(value).__mro__)`
  and add a witness.
- **m7. The docs-impact gate fails.** `docs/technical-reference/index.md` is MISSING. It is routed
  from `_support.py` (support labels). Update it (the new qualifier and reason) or waive it with a
  true reason in the PR body. "Worth a look", and I think they need a line:
  - `docs/development/testing-strategy.md`: its "two checks" table and the `-m` rules describe
    only the fast and slow tiers, and the torch tier is a third;
  - `docs/user-guide/reading-output.md`: the new experimental reason, if that page lists reasons.
- **m8. README.md is not updated** (plan 7: "`README.md`: the extra and the CPU wheel line").
  `README.md:47-48` lists `cleverly` and `cleverly[all]` only.
- **m9. Two citations are missing from `docs/references.md`.** "Kvamme and Borgan 2021" and
  "Farrell, Liang and Misra (2021)" (`nuisance-learners.md:173`, `:187`) have no entry there. The
  documentation rules ask for a source for each material claim. Add both entries, with the
  theorem and page numbers the plan cites (Theorem 1, p. 189; Theorem 3, p. 194), and link them.

## Nits

- **N1.** `_support.py:1623-1626`: the `competing` list is redundant.
  `_longitudinal_nuisance_learners` already appends `competing_learner` when
  `data.eliminated` (`_support.py:968-971`), so it is checked twice. Drop the extra list.
- **N2.** `_core.py`: `train` does not check `batch_size >= 1`, `patience >= 1` or
  `max_epochs >= 1`. `batch_size=0` raises a bare `range()` error, and `max_epochs=0` returns an
  untrained network with `best_epoch_ = 0`. Refuse them in `_fit_network` beside the
  `validation_fraction` check.
- **N3.** The improvement tolerance `1e-12` (`_core.py:369`) sits below `float32` resolution at
  loss scale. It is harmless, but `0.0` (strict) says what the code does.
- **N4.** `is_network_learner` relies on `getattr(value, "library"/"steps", None)`. A property
  that raises something other than `AttributeError` would crash classification. Wrap it as
  `get_params` is wrapped.
- **N5.** Docs: plan 7 puts the learners in the "Other learners" table. They got their own
  section, which is better. The theory sentence leaves out the plan's clause "and a registered
  study measures the configurations listed". That is right until S-a registers; add the clause
  then.

## Checked and correct

- **Seeding and global-RNG isolation.** Layers are built with `skip_init` and initialized from a
  local generator (`linear_layer`), batches come from `torch.randperm(generator=)`, and the split
  from `np.random.default_rng(seed)`. Nothing calls `torch.manual_seed`. The tests' mutation
  controls hold: the global torch reseed between fits, and the global stream compared after a fit.
  A `random_state=None` draw from numpy's global generator follows the plan.
- **Thread restore.** `fit_threads` sets and restores in a `finally` block and leaves torch alone
  with the limit `None`. The restore test is non-vacuous here: torch's default is 4 threads and
  the limit is 1.
- **Early stopping.** It keeps the first strict minimum and restores the best `state_dict`, and
  `n_epochs − best_epoch == patience` holds by construction and is tested. Standardization uses
  weighted moments of the rows passed to `fit`, and a constant column gets scale 1.
- **Classifier.** `classes_` comes from `np.unique` (sorted), with one logit for binary and
  softmax for more. A single class gives `predict_proba` an `(m, 1)` array, which
  `_fitting.py:306-308` reads as the constant class. The split is stratified and keeps each
  class in training.
- **Pickling.** The fitted state is numpy arrays and a frozen dataclass, and pickle and
  cloudpickle round-trip with equal predictions.
- **Support changes.** The qualifier is added only when a network is detected and the splitting
  is `in_sample`. `excluded_learners` defaults to `()`, so `matches` is unchanged for every
  registered row. No shipped fit's key or label changes without a torch learner. The new reason
  is appended only on the no-row branch.
- **CI and packaging.** The `torch-tests` job installs the CPU wheel through `setup-env`'s
  `packages` input, which runs after the locked sync, and gates `tests-verdict`.
  `CLEVERLY_REQUIRE_TORCH=1` turns a missing torch into a collection error (`_torch_support.py`)
  or a failing parameter (`torch_kind_params`). The extra is outside `all` and `dev`, and the
  marker is registered under `--strict-markers`. `pull-requests.md`'s "nine jobs" counts
  correctly: 11 jobs, less the two verdict jobs.

## Shared-test edits: confirmation

Confirmed correct, and none changes behaviour without torch:

- `tests/unit/_capability_sweep_support.py`: `KINDS` is unchanged. `TORCH_KINDS` and `ALL_KINDS`
  are new, and `torch_kind_params` gives skip-marked `torch` parameters when torch is absent and
  not required.
- `test_capability_row_sweep.py`, `test_plotting_result_matrix.py` and `test_planned_fits_refit.py`:
  each parametrisation is `[*KINDS, *torch_kind_params()]` with lookups through `ALL_KINDS`. The
  `KINDS` entries resolve identically.
- `_final_estimators` (`test_planned_fits_refit.py`) adds the torch classes only when torch is
  importable. Even then no `KINDS` entry fits one, so the base counts are unchanged.
- `test_documentation_api.py` marks the `cleverly.learners.torch.*` doctests `torch` and skips them
  through `import_torch()`. Every other example's id and behaviour are unchanged.
- Without torch, the fast suite gains only skipped parameters.
- With torch, all 5 torch-marked parameters pass.

## Remediation (commit 2133d2cf6)

| finding | outcome | where | note |
| --- | --- | --- | --- |
| B1 | adopted | `_core.py` `train` | one normalizer (mean training weight × batch rows) for every batch; all-zero batches skipped; history losses guard a zero sum. Tests: 1,601 rows, 30% zero weights, regressor and classifier, seeds 0 to 2, finite output and falling loss; control: zero-weight rows equal dropped rows on full batches |
| M1 | adopted | `_support.py` `_network_qualifiers` | walks every attribute the estimator holds (dataclass fields too), also on the structural key; DR-TMLE reduced-regression test |
| m1 | adopted | with B1 | mini-batch loss unbiased |
| m2 | adopted | `test_torch_mlp.py::TestHeldOutRows` | `cross_fit_predictions`: a held-out flip moves nothing in its fold, and moves the others |
| m3 | adopted | `test_ltmle_with_a_network_censoring_learner` | |
| m4 | adopted | `test_the_numpy_forward_pass_is_the_trained_module` | captured module against `predict_proba` |
| m5 | adopted | `test_torch_support_labels.py` | pairs compared by coverage either way |
| m6 | adopted | `is_network_learner` | MRO check; subclass test |
| m7 | adopted | `testing-strategy.md` "The torch tier"; index.md waived in the PR body | |
| m8 | adopted | `README.md` | |
| m9 | adopted | `docs/references.md` "Neural-network learners" | |
| N1 | moot | | the competing list is gone with M1 |
| N2 | adopted | `mlp.py` | `batch_size`, `max_epochs`, `patience` refused below 1, tested |
| N3 | adopted | `_core.py` | strict `<` |
| N4 | adopted | `is_network_learner` | attribute reads suppressed |
| N5 | deferred | docs | the "registered study measures" clause lands with S-a's registration |

## Repeat review

Scope: `git diff 583b917e1..2133d2cf6` (the fixes) only.

**Verdict: fix then merge.** New findings: 0 blockers, 1 major, 2 minors, 2 nits. Of the 17
first-review findings, 15 are resolved, 1 is moot (N1) and 1 is deferred as agreed (N5). No fix
introduces a regression. The new major is a gap the B1 fix left: the zero-weight cases at the
level of the split, rather than the batch.

Checks run: `CLEVERLY_REQUIRE_TORCH=1 pytest -q -n 4 tests/unit/test_torch_mlp.py
tests/unit/test_torch_support_labels.py tests/unit/test_support_rows.py` gave 625 passed. I also
ran probes that called `train` directly, instrumented `_network_qualifiers` during real TMLE, SNM
and LTMLE fits (each fitted twice on the same object), and called `classify` on DRTMLE and CTMLE.

### Findings

| finding | outcome | note |
| --- | --- | --- |
| B1 | resolved | `batch_loss` = Σ w·ℓ / (w̄_train · |batch|). Its expectation over a uniformly drawn batch is the weighted mean training loss, and the one-row last batch is unbiased too. All-zero batches are skipped before `zero_grad`, so no NaN and no AdamW decay-only step. The new test fails on the old code: `clamp_min(1e-300)` underflows to 0 in float32, giving 0/0. |
| M1 | resolved | `vars(estimator)` is walked on the point, longitudinal and structural keys. The DR-TMLE reduced-regression witness passes. See the performance and false-positive notes below. |
| m1 | resolved | Same change as B1. |
| m2 | resolved | The held-out flip leaves its fold's held-out predictions unchanged, and the witness moves the other folds. |
| m3 | resolved | |
| m4 | resolved | The captured module's softmax matches `predict_proba` to 1e-5. |
| m5 | resolved | Pairs are compared by coverage in both directions. |
| m6 | resolved | MRO check. The subclass test renames `__module__`, so it tests the MRO path and not the module-name path. |
| m7 | resolved | `testing-strategy.md` "The torch tier". |
| m8 | resolved | |
| m9 | resolved | Farrell–Liang–Misra is correctly scoped to the exact ERM, not to Adam with early stopping. |
| N1 | moot | |
| N2 | resolved | `bool` is refused, and `np.integer` is accepted. |
| N3 | resolved | Strict `<`. Ties count as stale. |
| N4 | resolved | |
| N5 | deferred | As recorded. |

**`_network_qualifiers` walk: performance, recursion, false positives.**
- At classification time every shipped estimator holds only its configuration: learners, tuples
  of interventions, policies and estimands, and scalars. It holds no data and no fitted state.
- I checked TMLE, DRTMLE, CTMLE (cross-fitted and in-sample), LTMLE and StructuralNestedMean.
  `vars()` keys are identical before and after a refit. Learners left at their default are still
  `None` at classification.
- Walks visited 4–8 nodes, and `_network_qualifiers` took under 0.1 ms. A whole `classify` call
  took 1.5–10 ms, with a Super Learner library included.
- numpy, pandas and polars objects stop the walk, so `split_plan` folds or `target_weights` arrays
  cost nothing.
- `seen` prevents cycles. Only nesting deeper than the recursion limit could raise, and then
  `classify_*_fit` swallows the error and the fit reads `UNCLASSIFIED` (nit 2).
- No shipped estimator attribute holds a `cleverly.learners.torch` class unless the user passed
  one, so there are no false positives on a shipped fit without torch. The plain witnesses keep
  their rows (D11, C01.greedy).
- One intended over-reach is documented: a held but unused network, such as a treatment learner
  beside known propensities or a `competing_learner` with no competing events, reads
  experimental.

### New findings

**R-M1 (major): an all-zero-weight validation or training split silently returns an
under-trained or untrained network.**

`validation_split` draws positions without regard to the weights, and `_prepare` only requires a
positive total.

- **Validation weights all zero.** `weighted(validation)` returns 0.0 every epoch. Epoch 1
  becomes the best, the fit stops at `1 + patience`, and the epoch-1 weights are restored. Probe:
  `n_epochs=11`, `best_epoch=1`, and the validation loss stayed (0, 0, …) while the training
  loss fell from 3.59 to 0.06.
- **Training weights all zero.** Every batch is skipped and the initial network is returned
  (training loss 0.0 throughout). No warning is raised in either case.
- **How likely.** When the weights are mostly zero, the validation case is plausible: with 95%
  zero weights and 20 validation rows, the chance is 0.95²⁰ ≈ 0.36. The old code behaved the same
  way for validation, so this is not a regression. But it falls under "do not silently return a
  convenient approximation", and the fix touched exactly this path.
- **Remediation.** Draw the validation rows from the positive-weight rows only (stratify the
  split on `weights > 0`, or on the class and `weights > 0` for the classifier). When the
  positive-weight rows are too few to hold `minimum` of them, hold none. If the training split's
  weight sum is still zero, raise `ValueError`.
- **Tests.** Add a weight vector that is zero on every row the current split would hold, and
  assert that the fit trains past `patience + 1` epochs with a falling validation loss. Add a
  mutation control that restores the weight-blind split and fails.

**R-m1 (minor): the B1 control cannot see the property B1 fixed.**
`test_an_all_zero_batch_adds_no_step` uses one full batch, so the normalizer is the same across
batches by construction. Adam is also nearly invariant to a constant rescaling of the loss.
Neither a per-batch Σw normalizer (when no batch is all zero) nor a wrong constant would fail
it. The finite-and-falling test catches only the NaN. Add a direct check that, over one
epoch's batches, the size-weighted mean of `batch_loss` equals `weighted(train_index)`. For
example, expose the normalizer, or monkeypatch `loss` to return constants and assert
Σ_batches |b|·batch_loss / n_train equals the weighted mean.

**R-m2 (minor): the subclass test does not cover the plain module-name path on its own.**
It renames `Mine.__module__`, which is right for the MRO. But no test pins a user class whose
module starts with `cleverly.learners.torch` without inheriting, or a non-learner class from
that package (for example `TrainingRecord`), which now counts as a network. That is harmless,
but undocumented. Either restrict the match to `BaseEstimator` subclasses, or state it in the
`is_network_learner` docstring.

**Nits.**
1. A network inside a numpy object array, such as `np.array([learner], dtype=object)`, is
   skipped by the numpy short-circuit. That is unlikely, so a docstring line is enough.
2. A `RecursionError`, or the aliasing of `id()` on transient values that a `library` or `steps`
   property returns (`seen` keeps ids, not references), would turn into `UNCLASSIFIED` or a
   missed network. Keep references alive by making `seen` a dict from id to object. This was
   already there before the fix.

## Remediation of the repeat review (commit 142443ccc)

| finding | outcome | note |
| --- | --- | --- |
| R-M1 | adopted | `validation_split(weights=)` holds only positive-weight rows, and holds none below the minimum; `train` refuses a training split with no weight. Tests: the split's rows all carry weight (control: the unweighted split holds zero-weight rows); a fit with 90% zero weights reads positive validation losses |
| R-m1 | adopted | `mini_batch_loss` is a tested function: the batches of an epoch average to the weighted mean exactly, and the per-batch-sum normalizer (control) does not |
| R-m2 | adopted | the module match requires a `fit` attribute, so `TrainingRecord` and other helpers do not count |
| nits | not adopted | an object array holding a network is not a learner slot any estimator has; `seen` holds ids only for the life of one walk, while the walked objects stay referenced by the estimator |

## Third review

Scope: `git diff 2133d2cf6..142443ccc`, limited to the remediation commit 142443ccc
(`src/cleverly/_support.py`, `learners/torch/_core.py`, `learners/torch/mlp.py`,
`tests/unit/test_torch_mlp.py`). The range also holds 70c035f93, the S-a study declaration for
design review (`tests/studies/*torch_mlp*`, `tests/unit/test_torch_mlp_learners_design.py`). I did
not review it here.

**Verdict: fix then merge.** New findings: 0 blockers, 0 majors, 2 minors, 3 nits. R-M1, R-m1
and R-m2 are resolved in the code, and no fix introduces a bug. The fix-before-merge item is R3-m1:
the end-to-end R-M1 test is vacuous, so nothing witnesses the `weights=weights` wiring in `mlp.py`.

Checks run: `CLEVERLY_REQUIRE_TORCH=1 pytest -q -n 2 tests/unit/test_torch_mlp.py
tests/unit/test_torch_support_labels.py` gave 46 passed. Probes called `validation_split` and the
two MLPs directly, and one patched `mlp.validation_split` to drop `weights` (a mutant).

| finding | outcome | note |
| --- | --- | --- |
| R-M1 | resolved (code) | Validation rows are drawn from the positive-weight rows only, and none are held when `floor(fraction · #positive) < minimum`. The unstratified path can always leave training weight, because `validation_fraction < 1` is enforced. The stratified path keeps at least one positive row of every class that has weight. So `train`'s new `ValueError` cannot be reached from the MLPs and is purely defensive. With unit weights the split is bit-identical to the old one (`rng.permutation(arange(n))` equals `rng.permutation(n)`; checked at n = 50 and 337, stratified and not). So unweighted fits and committed study results do not move. |
| R-m1 | resolved | `mini_batch_loss` is the one normalizer `train` uses. The test checks the size-weighted batch average against the weighted mean to 1e-12, and the per-batch Σw control differs. |
| R-m2 | resolved (code), untested | `hasattr(value, "fit")` excludes `TrainingRecord` and other helpers. The only network classes are `TorchMLPRegressor` and `TorchMLPClassifier`, and both define `fit`, so no torch learner is missed (`_MLPBase` has none, but it is never instantiated). Probe: a `TrainingRecord` reads False, and `TorchMLPRegressor()` reads True. See R3-m2. |

Edge cases checked:
- **Strata and weights together.** `np.unique(strata[positive])` and
  `positive[strata[positive] == label]` index correctly.
- **A class only on zero-weight rows.** It is absent from the unique labels, so it stays wholly in
  training. A probe with class 1 all zero-weight and class 2 with one positive row held 20 class-0
  rows. Every class kept its training weight (80 / 0 / 1), and the classifier fit with
  `classes_ = [0, 1, 2]` and positive validation losses.
- **The `members.size − 1` rule.** With `fraction < 1`, `floor(fraction · m) < m` for every
  m ≥ 1, so the guard never fires. A class with one positive row gets `count = 0` and stays in
  training. Restricting `members` to positive rows does not change that. The rule is correct, but
  dead (see nit 1).

### New findings

**R3-m1 (minor, fix before merge): `test_zero_weight_validation_rows_no_longer_stop_the_fit_at_once`
is vacuous.** It has 40 positive rows and the default `validation_fraction = 0.2`. That gives
`floor(0.2 · 40) = 8 < minimum = 10`, so the fixed code holds no validation rows.
`training_record.validation_loss` is empty, and `np.all(empty > 0)` is True. The old weight-blind
split also passes, because on this seed it holds 80 rows and 7 of them carry weight. Mutant probe:
with `mlp.validation_split` patched to drop `weights`, the test still passes (40 validation
losses, all positive). So no test fails if `weights=weights` is removed from `mlp.py`. The unit
test of `validation_split` and its control cover the function, not the wiring.
- **Fix.** Give at least 50 rows positive weight (for example `weights[:100] = 1`). Assert
  `len(validation_loss) > 0`. Assert also the property the old code broke: put zero weight on
  every row the weight-blind split would hold, and assert the fit runs past `patience + 1` epochs
  with nonzero validation losses. Show that test fails under the mutant.

**R3-m2 (minor): the R-m2 change has no test.** No test pins that a non-learner from
`cleverly.learners.torch` (`TrainingRecord`) reads False, or that a `fit`-bearing class whose
module starts with that prefix reads True without inheriting. Removing the `hasattr` would fail
nothing. Add one two-line test.

**Nits.**
1. The comment "a class seen once or twice stays in training" sits on a guard that cannot fire
   while `validation_fraction < 1`. A class seen once stays in training because `floor` gives 0,
   not because of the guard. Either reword the comment or drop the guard.
2. The `minimum` check reads `floor(fraction · #positive)`, but the stratified path holds the sum
   of per-class floors, which can fall below `minimum` when there are many small classes. This
   predates the fix and is harmless.
3. `hasattr(value, "fit")` now runs before the numpy/pandas/polars short-circuit. That is harmless:
   a DataFrame with a `fit` column still fails the MRO test. Testing the module first would be
   cheaper and would not call the attribute machinery on data objects. `train`'s new `ValueError`
   is unreachable from the shipped learners and untested, which is acceptable for a defensive
   guard.

## Remediation of the third review (03d9d0151)

| finding | outcome | note |
| --- | --- | --- |
| R3-m1 | adopted | 100 of 400 rows weighted; a spy on the fit's split asserts 20 held rows, all weighted, and non-empty positive validation losses; dropping `weights=` from `mlp.py` fails it |
| R3-m2 | adopted | `is_network_learner(TrainingRecord(...))` is False |
| nits | not adopted | the guard comment stands; the short stratified split predates this row |

Implementation review of part (a) is clean: no blocker or major remains.
