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

## Review 4 (default retune)

Scope: `git diff 6223c35ea~1 d3582cc4f`. 4214a84c7 reverts 6223c35ea exactly (the diff from
`6223c35ea~1` to `4214a84c7` is empty), so the range is d3582cc4f: `activation={"silu","relu"}`
(default `"silu"`), `lr=3e-3`, `patience=40`, the docstrings, `nuisance-learners.md`,
`references.md`, the study's recorded configuration, and two tests. The tuning evidence is
`rows/X94/mlp-tuning/`.

**Verdict: fix then merge.** Findings: 0 blockers, 0 majors, 7 minors, 6 nits. The code is
correct, and the evidence supports the choice. Every minor is a wrong or loose number in the
prose, a missing witness, or a stale record. None of them changes the defaults.

Checks run:
- `CLEVERLY_REQUIRE_TORCH=1 pytest -q -n 2 tests/unit/test_torch_mlp.py
  tests/unit/test_torch_support_labels.py tests/unit/test_documentation_api.py`: 381 passed.
  `tests/unit/test_documentation_prose.py`: 25 passed.
- `sphinx-build -W --keep-going -b html docs <scratch>` (the `nox -s docs` command, built into
  a scratch directory): build succeeded with no warnings.
- Mutants, each reverted with `git checkout` (the file is byte-identical afterwards):
  (1) numpy SiLU `x * expit(1.05 x)` fails `test_the_numpy_forward_pass_is_the_trained_module[silu-SiLU]`;
  (2) the torch module always ReLU fails that test and `test_it_learns_an_interaction_a_linear_model_misses`;
  (3) `_forward` reading `self.activation` instead of `self.activation_` survives (R4-m6).

### Checked and correct

- **Activation.** `torch.nn.SiLU` and `_activate`'s `x * expit(x)` agree to 3.6e-15 in float64
  on [-20, 20]. At ±1e308, ±1000, ±50 and ±1e-10 the numpy form raises no floating-point error
  under `np.errstate(all="raise")` and matches torch: `expit` is stable, and x * 0 gives -0.
  The forward test compares the fitted float32 module with the numpy pass for both
  activations, and it asserts the module's block types.
- **Fitted state.** `activation_` is set after training and is the only thing `_forward` reads.
  `set_params(activation="relu")` after a SiLU fit leaves the predictions bit-identical.
  `get_params` and `clone` carry `activation`, and a pickle round trip predicts identically.
  The same seed gives bitwise-equal fits, and ReLU and SiLU fits on one seed differ. The 12
  duplicated tuning rows (s1/s3 `base`, s2/s3 `silu`) give identical errors on rerun.
- **Refusal.** `"tanh"`, `"SiLU"`, `" silu"`, `None`, `["silu"]` and `1` each raise
  `ValueError: activation must be one of ('silu', 'relu'); got ...` at `fit`, including after
  `set_params`. `np.str_("silu")` is accepted, which is right.
- **Tuning table, recomputed** from `s*.jsonl`. It is the paired geometric mean of
  err(`silu_lr3e-3_p40`) / err(`base`) on seeds 3 to 11, 9 per cell. `base` has 12 seeds per
  cell, so "9 to 12 seeds" is right. Every `base` row has `epochs − best = 20`, so it is the old
  defaults. The `base` rows equal `relu_p20` on seeds 0 to 2.

  | law | clf 500 | clf 2,000 | clf 10,000 | reg 500 | reg 2,000 | reg 10,000 | law (2-SE interval) |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Friedman | 0.815 | 0.830 | 0.813 | 0.459 | 0.391 | 0.429 | 0.590 (0.530, 0.657) |
  | Kang–Schafer | 0.997 | **1.136** | 0.908 | **1.106** | 0.784 | 0.915 | 0.967 (0.911, 1.026) |
  | sines | **1.131** | 0.699 | 0.840 | 0.778 | 0.949 | 0.653 | 0.827 (0.772, 0.887) |

  The 41%, 17% and 3% figures and the three worse cells (+10.6%, +13.6%, +13.1%, so "11% to
  14%") match. The docstring names the worse cells correctly. Among the configurations compared
  with `base`, the chosen one has the lowest overall ratio (0.779) and the fewest worse cells
  (3). `silu` at `1e-3`: 0.855 and 8 cells. `silu_lr3e-3`: 0.810 and 6. `silu_wd1e-1`: 0.835
  and 7. `silu_b256`: 0.879 and 12.
- **S-a was not used to choose.** `saq.jsonl` holds only `old` and `new` on pilot draws 0 to 49
  of the missing law. The outcome RMSE is 0.260 old and 0.214 new, and it is lower on all 50
  draws. `check.jsonl` holds two `old` draws, and `cpu.jsonl` holds old and new TMLE costs (1.37
  on the complete law, 1.45 on the missing law). No alternative configuration was run on the S-a
  law.
- **The patience-100 claim, apart from the count (R4-m1).** No error falls by more than 0.26%,
  and the six fits whose epoch moved are no better or are worse.
- **References.**
  - Elfwing, Uchibe and Doya: the authors, title, *Neural Networks* 107:3–11 (2018) and DOI
    10.1016/j.neunet.2017.12.012 are right. Sources: the arXiv abstract (1702.03118v3, "the
    sigmoid function multiplied by its input"), a library record giving 107, 3–11 and the DOI,
    and the DOI itself, which resolves to Elsevier PII S0893608017302976.
  - Kang and Schafer: the authors, *Statistical Science* 22(4):523–539 and DOI 10.1214/07-STS227
    are right. Sources: arXiv:0804.2958 and the journal PDF's title page. The title is cut short
    (R4-m5). The PDF's Section 1.4 confirms the transformed covariates the development law uses:
    $x_1 = e^{z_1/2}$, $x_2 = z_2/(1+e^{z_1}) + 10$, $x_3 = (z_1 z_3/25 + 0.6)^3$,
    $x_4 = (z_2 + z_4 + 20)^2$. It also confirms the propensity and the outcome's linear
    coefficients. The development law changes the noise SD from 1 to 10 and adds a treatment
    term; the docs claim only "transformed covariates", which is accurate.
  - Farrell, Liang and Misra: Theorem 1 is for "the deep MLP-ReLU network estimator"
    (`sources-farrell.md:43`, `:90`), so "the default SiLU activation is outside that class" is
    right.
- **Docs.** The defaults table in `nuisance-learners.md` states every default the code has.
  `tests/studies/torch_mlp_learners.py:124-128` records the new defaults. No other page states
  the old ones (`git grep`).

### Findings

**R4-m1 (minor): "14 of 18" is 13 of 18.** In `s7.jsonl`, `relu_p100` keeps the same
`best_epoch` as `relu_p20` in 13 fits. The other five are Kang–Schafer regression seeds 0, 1 and
2 and sines regression seeds 1 and 2. The count appears at `src/cleverly/learners/torch/mlp.py:21`,
at `docs/technical-reference/nuisance-learners.md:180` and in the commit message.
*Fix:* write 13 of 18 in all three places.

**R4-m2 (minor): the cost claim is too low.** `mlp.py:26-27` says "the cost per fit stays within
about 1.5 times". `nuisance-learners.md:184-185` says "a fit costs up to about 1.5 times as much".
On the development laws the paired CPU ratio is 1.53 overall, and per cell it ranges from 0.47 to
1.94: 1.94 for the Kang–Schafer classifier at n = 2,000, 1.84 for the Friedman classifier at
n = 10,000, and 1.6 to 1.8 for most cells at n = 10,000. The figure of about 1.4 is the
cross-fitted TMLE on S-a (`cpu.jsonl`: 1.37 and 1.45). *Fix:* "a single network fit costs about
1.5 times as much on average and up to about 2 times at n = 10,000; a cross-fitted TMLE fit with
three networks at n = 2,000 costs about 1.4 times as much."

**R4-m3 (minor): "lowered the mean held-out error on every development law" overstates the
Kang–Schafer result.** The law's ratio is 0.967, and its 2-SE interval (0.911, 1.026) contains
1. The page also says "mean" where the figure is a geometric mean of paired ratios; the module
docstring says so, but the page does not. The claim is at `mlp.py:24` and
`nuisance-learners.md:182`. *Fix:* "lowered the geometric-mean error ratio by about 41% on the
Friedman law and 17% on the law of sines, and left the Kang and Schafer law about level (0.97,
2-SE interval 0.91 to 1.03)."

**R4-m4 (minor): "a patience of 20 left errors up to 30% larger at n = 500" is 41%.** For
`silu_lr3e-3` against `silu_lr3e-3_p40` at n = 500, the ratio is 1.41 on the sines regression,
1.19 on the Kang–Schafer regression and 1.16 on the Friedman classifier (9 paired seeds). The
sentence is at `mlp.py:263-264` and `mlp.py:373-374`. *Fix:* write "up to about 40%".

**R4-m5 (minor): the Kang and Schafer title is cut short.** At `docs/references.md:2399`, the
title is *Demystifying Double Robustness: A Comparison of Alternative Strategies for Estimating a
Population Mean from Incomplete Data*. The other details are right. *Fix:* give the full title.
The agent can also read the open PDF (title page and Section 1.4), cite Section 1.4 for the
transformed covariates, and replace "not read first-hand". The Elfwing entry is right as written.

**R4-m6 (minor): no test witnesses that `predict` uses the fitted activation.** Mutant (3) above
survives: `_forward` reading `self.activation` passes all 37 tests. *Fix:* in `TestContract` (near
`tests/unit/test_torch_mlp.py:107`), fit with `activation="silu"`, call
`set_params(activation="relu")`, and assert the predictions are bit-identical and
`activation_ == "silu"`. Show that the test fails under the mutant.

**R4-m7 (minor): the committed S-a pilot and the plan describe the old defaults.**
- `tests/studies/torch_mlp_learners_pilot.csv`, its draws, and the R = 2,800 sizing pinned in
  `tests/unit/test_torch_mlp_learners_design.py` were measured with ReLU, `lr=1e-3` and
  `patience=20`. The study's `CONFIGURATION` now says SiLU, `3e-3` and 40, and nothing in
  `tests/studies/torch_mlp_learners_pilot.py:1-30` says that the pilot predates the change.
- Plan section 3.3 (`plan.md:302-317`) still gives the old signature, "ReLU layers" and
  "Adam's default rate".
- The commit says the pilot is re-run after review; `progress.md` does not record that.

*Fix:* revise the plan (section 3.3 and its rationale) and record the re-run as the next step in
`progress.md`. Re-run the pilot at the new defaults before the runner brief and re-check the
design test's pins. Until then, add one sentence to the pilot docstring naming the defaults it
ran at.

**Nits.**
1. `mlp.py:253`, `:363`: "With SiLU, `1e-3` doubled the error of the Friedman regression at
   n = 500". Against SiLU at `3e-3` (both at patience 20, 3 seeds), `1e-3` has 3.8 times the
   error; against the old ReLU defaults it has 2.1 times. Say which comparison is meant.
2. `nuisance-learners.md:172`: "a decay of `1e-1` nearly doubled the error on one development
   law". The doubling (1.87, 3 seeds) is the Kang–Schafer regression at n = 10,000. Across that
   law at n = 10,000 the ratio is 1.37. Name the cell, as the docstring does.
3. `mlp.py:246-247`, `:356-357` and the table's `hidden` row: (128, 128) was worse with SiLU at
   `3e-3` on every law (1.06 to 1.13, 9 seeds a cell). With ReLU it was 6.5% better on Friedman
   (2 seeds). (64, 64, 64) was tried only with ReLU. "Did no better" holds, but saying "with SiLU"
   for the wider network, and "with ReLU" for the deeper one, would be exact.
4. `mlp.py:424`: a one-class `TorchMLPClassifier` returns before any parameter check, so
   `activation="tanh"` is accepted silently there, as are a bad `hidden` and other bad
   parameters. This predates the change. *Fix (optional):* check the parameters before the
   one-class return.
5. `docs/references.md:2392-2394`: "The proof uses the minimizer's optimality, so it does not
   cover … nor the SiLU activation" gives the wrong reason for the SiLU case. SiLU is outside
   because Theorem 1's class is ReLU networks. *Fix:* split it, for example "…which is what
   `cleverly.learners.torch` fits. Its class is ReLU networks, so it does not cover the default
   SiLU activation either."
6. The quantified tuning claims in the docstring and the page cite no artifact in the repository;
   the evidence is only in `rows/X94/mlp-tuning/`. Name that directory and the recomputation
   (`an3.py`) in the PR body, or waive it with a reason.

## Remediation of review 4 (230e07b67)

| finding | outcome | note |
| --- | --- | --- |
| R4-m1 | adopted | 13 of 18 in the module docstring and on `nuisance-learners.md`; the commit message of d3582cc4f is not rewritten |
| R4-m2 | adopted | "about 1.5 times per network fit on average, up to about 2 at n = 10,000; about 1.4 per cross-fitted TMLE fit with three networks at n = 2,000", in both places |
| R4-m3 | adopted | the claim names the geometric mean of paired ratios, 41% (Friedman) and 17% (sines), and the Kang and Schafer law as about level (0.97, 2-SE interval 0.91 to 1.03); the page's paragraph is split in two to keep six sentences |
| R4-m4 | adopted | "up to about 40% larger" in both `patience` entries and in the page's table |
| R4-m5 | adopted | full title; read first-hand in arXiv:0804.2958v1 (title page and Section 1.4: $z \sim N(0, I_4)$, $y = 210 + 27.4 z_1 + 13.7(z_2 + z_3 + z_4) + \varepsilon$, $\pi = \mathrm{expit}(-z_1 + 0.5 z_2 - 0.25 z_3 - 0.1 z_4)$ and the four transformed covariates); the entry cites Section 1.4 and "not read first-hand" is gone |
| R4-m6 | adopted | `test_predictions_use_the_fitted_activation` (both learners): fit SiLU, `set_params(activation="relu")`, assert `activation_ == "silu"` and bit-identical predictions; mutant (3) fails both cases |
| R4-m7 | not in this pass | handled separately (the S-a re-pilot at the new defaults) |
| nit 1 | adopted | "a SiLU network at `1e-3` had 3.8 times the error of one at `3e-3` (both at a patience of 20)" |
| nit 2 | adopted | the page names the Kang and Schafer regression at n = 10,000 |
| nit 3 | adopted | "a wider (128, 128) SiLU network and a deeper (64, 64, 64) ReLU network did no better", in both docstrings and the table |
| nit 4 | adopted | `_checked_parameters` runs before the one-class return; `test_one_class_checks_the_settings` (activation, hidden, patience); with the check removed the three cases fail |
| nit 5 | adopted | Farrell et al.: "Its class is ReLU networks, so it does not cover the default SiLU activation of those perceptrons either." |
| nit 6 | not in this pass | for the PR body: name `rows/X94/mlp-tuning/` and `an3.py` as the evidence of the tuning figures |

Checks: `CLEVERLY_REQUIRE_TORCH=1 pytest -q -n 2 tests/unit/test_torch_mlp.py
tests/unit/test_documentation_api.py` 374 passed; `test_documentation_prose.py` 25 passed;
`ruff format` and `ruff check` over the tree clean; `mypy src/cleverly/learners/torch/mlp.py`
clean.

## Review 5 (merge of main and the policy removals, 0e49aed29..ad8376de2)

Scope: the merge 0834ed8ce (its resolutions in `.github/workflows/ci.yml`,
`docs/development/pull-requests.md`, `docs/development/testing-strategy.md` and the
`pyproject.toml` markers) and the five later commits 629b14a41, d8f5358cc, 13fe6743a, a8a6e229e
and ad8376de2, against the owner policy (Eric, 2026-11-30), `guide/decisions.md` Path B with B2,
and plan rev 3.1 sections 3.6, 5.1 and 8 item 1.

**Verdict: ready for the PR after the three minors below.** No blocker or major. The removals
are complete, `_support.py` is main's, the torch job runs and gates the verdict, and the torch
learners still pass every torch test against main's code.

### Minors

**R5-m1 (minor): the "Measured limits" paragraph drops two parts of the plan's text.**
- `nuisance-learners.md:220-225` omits the bias clause that section 5.1 quotes, "with a bias of
  0.0020 (95% interval 0.0003 to 0.0036, 0.06 SD)". At cab70c7e1, `properties.csv` row
  `interval_calibration,missing__mlp` gives bias 0.00196, interval 0.00033 to 0.00359 and
  standardized bias 0.0586, so the plan's figures are right. This is the only interval in the run
  that excludes zero, and the page leaves it out.
- "The extra spread came from the outcome and treatment fits, and no defect was found" drops the
  plan's "In the pilot diagnosis". As written, the page attributes the diagnosis to the declared
  run, and no artifact or commit is cited for it. The pilot ran at the old defaults (R4-m7).

*Fix:* use the plan's sentence with the bias clause. Name the pilot diagnosis and the defaults
it ran at, or drop the attribution sentence.

**R5-m2 (minor): "`n_folds` of 2 or more" is not the cross-fitting switch for `TMLE`.**
`nuisance-learners.md:214-215` and `methods-learners.md:376` call cross-fitting "`n_folds` of 2
or more". For `LTMLE` that is right. For `TMLE` and the other point estimators the switch is
`cross_fit=True` (the default), and `n_folds` defaults to 10 either way.
`TMLE(cross_fit=False)` fits in sample at `n_folds=10`: the probe key reads
`splitting=('in_sample',)`, row `T01.binary`. A reader who follows the parenthesis can fit in
sample while believing the fit is cross-fitted. Plan section 3.6 has the same wording.

*Fix:* "cross-fitting (`cross_fit=True`, the default, for point estimators; `n_folds` of 2 or more
for `LTMLE`)", or link the CV-TMLE page's statement, and correct section 3.6 of the plan to match.

**R5-m3 (minor): `pull-requests.md:162-163` no longer counts right after the merge.** "`nox` ...
runs the `lint`, `typecheck`, `docs`, `tests`, and `slow` sessions, which mirror the first five
jobs". The merge put `torch-tests` fifth in the table, so the first five jobs now include
`torch-tests`, which has no session, and leave out `slow-tests`, which has one. *Fix:* "which
mirror the `lint`, `typecheck`, `docs`, `tests` and `slow-tests` jobs".

### Nits

1. The job is named `torch-tests`, but `pyproject.toml:52-54` ("The `torch` CI job"), the marker
   text ("the CI torch job"), `tests/unit/test_documentation_api.py:383` and the checks table of
   `nuisance-learners.md` ("run by the CI torch job") use other names. Use the job's name.
2. `testing-strategy.md` "## The torch tier": since the merge, "tier" on that page means `every`
   or `once` ("CI tiers and the time budget"). The same page also says "Do not add another
   expensive pytest marker". Retitle the section "The torch tests". Add one clause saying the
   marker selects an optional-dependency job rather than an expensive tier.
3. "2,800 draws per law" (`nuisance-learners.md:221`) describes one law in two variants. "Per
   cell" is exact. The plan has the same wording.
4. `torch-tests` uploads no timings, so `tests/ci-budget.json` does not cover the torch tests. Its
   60-minute `timeout-minutes` is the only bound. This is acceptable, but the
   `testing-strategy.md` section could say so.
5. `tests/unit/test_torch_support_labels.py:30` calls the private `support_cases._build`. Other
   modules borrow it too, so this is optional.

### Checked and correct

- `git diff origin/main HEAD -- src/cleverly/_support.py` is empty (origin/main bee56c35e, which is
  the merge's second parent).
- A grep of `src`, `tests`, `docs`, `.github`, `pyproject.toml`, `README.md` and `noxfile.py` for
  `IN_SAMPLE_NETWORK`, `in_sample_network`, `is_network_learner`, `excluded_learners`,
  `torch_mlp_learners`, `_torch_mlp_law` and `torch-mlp-learners` finds nothing. Nothing is
  orphaned. The branch adds nothing under `tests/studies`, `tests/canonical` or `tests/conftest.py`
  relative to main. The only new marker, `torch`, has 47 users. `tests/docs_map.py` and
  `tests/ci-budget.json` name none of the deleted files. The four new references are each cited by
  the MLP docstrings or the page.
- Docs claim no label. The page says that the package labels no nuisance learner by name, that an
  in-sample adaptive fit has no Donsker argument, and that cross-fitting is the supported route
  (plan 3.6). The torch learners leave `cleverly_learner_family` unset. The SE ratios, their 99%
  intervals and the coverages match plan 5.1 and cab70c7e1's `properties.csv`. "Up to about 8%"
  is the upper end, 1.080.
- Merge resolutions. `ci.yml` keeps main's tiered shards, timing upload, partition and budget
  checks, and adds `torch-tests` to `needs` and the final step. A failed or skipped torch job
  fails the `tests` check. `pull-requests.md` keeps main's rows, and "nine jobs" counts the table.
  `testing-strategy.md` keeps main's sections around the new one. `pyproject.toml` keeps main's
  `verification` marker beside `torch`. `-m torch` on the job's command line replaces the addopts
  `-m "not slow"`. The job sets no `CLEVERLY_TEST_TIER`, so it runs both tiers.
- Interpreter 3.13 is right. `tests/tiers.py` names the newest interpreter as the default. The
  `once` row, `docs`, `slow-tests` and `property-differential` all run on 3.13, and the locked
  environment syncs there (`tests-once@3.13`). The local check ran on 3.13.14 with torch
  2.15.0+cpu, so the CPU index serves a cp313 wheel.
- Tier rules. `test_torch_support_labels` imports `tests.studies.support_cases`, checks library
  behavior and needs no torch, so `EVERY_WITH_STUDY_IMPORTS` is the right list. No other torch
  module imports study code. `learners/torch/*` falls under the "nuisance learners" area of
  `docs_map.py` (`S + "learners/*"`). `test_test_tiers.py` and `test_docs_map.py` pass.
- The new label tests have a nonzero witness. Every compared row is non-None: `T01.binary` and
  `T02.binary` (TMLE in sample and cross-fitted), `D07.estimated_g` (DR-TMLE reduced regression),
  and `G11` and `G12` (LTMLE censoring, `n_folds` 1 and 2). A reintroduced learner qualifier
  changes the key and fails them.
- Against main: `LTMLE(n_folds=2, treatment_learner=TorchMLPClassifier(...),
  censoring_learner=TorchMLPClassifier(...), ratio_trim=0.6)` fits. It withholds the interval with
  X80's trim note, and `ratio_trim=0.01` gives X80's refusal for zero ratios. The keys carry main's
  new options (`ratio_trim`, `density_learner_*`).

Checks (in `/home/user/x94/.venv`, all thread variables set to 1):
`CLEVERLY_REQUIRE_TORCH=1 pytest -q -n 4 -m torch tests/unit` 47 passed. These are `test_torch_mlp`
(42), the capability sweep, planned-fits refit, plot matrix and documentation-API cases.
`pytest -q -n 4` over `test_documentation_prose`, `test_documentation_links`,
`test_study_provenance`, `test_support_rows`, `test_torch_support_labels` and
`test_documentation_capability_map`: 6,737 passed. `test_test_tiers.py` and `test_docs_map.py`: 17
passed.

## Review 6 (roadmap acceptance and the MLP access hooks, 3e31e7524..1de876d5a)

Scope: d563795f8 (the roadmap acceptance wording for parts (a) and (b)) and 1de876d5a (the
PyTorch access hooks for `TorchMLPRegressor` and `TorchMLPClassifier`), against plan rev 3.3
section 3.7, Eric's access requirement of 2026-11-29 and the owner policy that the library tracks
no nuisance learner.

**Verdict: ready to merge after the three minors below.** No blocker or major. With no hook set
the fit is the shipped fit, bitwise. The factories, refusals, seeding, accessors and pickling do
what section 3.7 asks, and nothing labels or tracks a learner.

### Minors

**R6-m1 (minor): the neutrality proof of plan 3.7.9 is not recorded.** Part 1 is the A/B
`replay_committed --rtol 0` for the shared edit to `_validate_learner`, run once without torch
and once with `import torch` in every process through `sitecustomize`. No output of it appears in
the commit, `progress.md` or a PR body. Part 4 says `rows/X94/neutrality.py` is kept in the plans
repo, but it is not there. The commit message reports equal digests and gives no SHAs, no
`cleverly.__file__`, and no `git diff HEAD` hash. The code is neutral by construction, because the
walk only calls `_check_torch_hooks`, which raises or returns. Even so, the plan makes this record
a condition of merge. *Fix:* commit the script to the plans repo. Run both replay pairs. Put the
outputs and both SHAs in the #927 body and in `progress.md`.

**R6-m2 (minor): users cannot yet reach the networks of a cross-fitted fit, and no row tracks
it.** `build_module()` with `to_tensor` and `from_outputs` meets Eric's requirement for a
learner fitted directly. The tests confirm two points: `from_outputs(build_module()(to_tensor(X)))`
equals `predict` to float32 rounding on both paths, and each call returns a new module. Choosing
`build_module()` over `module_` is plan 3.7.7's own decision, and its reasons hold. The gap is in
estimators. They keep no fold learner, and the docs say so: "No estimator keeps its fitted fold
learners". Yet the estimator is where a network is meant to be used. Plan 3.7.12 sends
`keep_learners=` to a separate row, and `docs/roadmap.md` has no such row. *Fix:* open that row,
and link it from the sentence in "Reaching the network".

**R6-m3 (minor): one planned pickling control is missing.** Plan 3.7.10 lists "`cleverly.load()`
of a saved result with a hooked learner, with torch hidden, raises an `ImportError` that names
torch". `TestPickling` covers only a bare learner whose module class is pickled by reference.
*Fix:* add the result-level case with a factory whose `nn.Module` subclass cloudpickle stores by
value, or record in the plan why PR A's results hold no learner to load.

### Nits

1. Tolerances. The row-independence check moved from 1e-6 to 1e-5 of the output scale, and the
   `predict_batch_size` test moved from `rtol=1e-12` to `rtol=1e-5, atol=1e-6`. Both are
   justified. The outputs are float32. Measured gaps between a batched and a one-row forward pass
   were 6e-8 to 1.2e-7 at widths 8, 256 and 1024, and chunking at 7 rows gave relative gaps up to
   3.3e-7. 1e-12 cannot hold for float32. A batch-mixing module moves outputs by O(1), so 1e-5
   still refuses it. Amend plan 3.4 and 3.7.10 to the shipped values.
2. `_torch_reference.py` copies the shipped loop body and `_fit_network` verbatim; I compared them
   with `git show 3e31e7524`. It still imports `linear_layer`, `standardize`, `validation_split`,
   `mini_batch_loss`, `generator_for` and `resolve_seed` from the package. These are unchanged
   today, but a later edit to them would move both sides and pass. Pin them in the reference too,
   or state the limit in its docstring.
3. When `train_step` skips `optimizer.step()` under a per-step scheduler, PyTorch warns
   "Detected call of `lr_scheduler.step()` before `optimizer.step()`" (seen in a probe). The docs
   could say this.
4. `TrainingData.tensors` says "class codes for a classifier". For two classes the codes are a
   float `(n, 1)` tensor, and for more classes a long `(n,)` tensor. Say so.
5. `TestPredictBatchSize` refits the learner. It could set `predict_batch_size` on the fitted
   learner, so that the test compares prediction alone.
6. `_validate_learner` runs `_check_torch_hooks` only when torch is imported. A non-callable hook
   such as `optimizer="sgd"` is then refused only at fit time. That is acceptable, because no fit
   can succeed with it.
7. "The label rule ... Its label follows the same rows" in `nuisance-learners.md`: say "support
   row" rather than "label", so that the text never implies a learner label.

### Checked and correct

- Neutrality: the default branch keeps `AdamW(module.parameters())`, `randperm(generator=)`,
  `zero_grad(set_to_none=True)`, `backward` and `step` in order. The scheduler, `train_step` and
  snapshot branches are off by default. `TestNeutrality` uses `np.array_equal` on `coefs_` and
  `intercepts_` across six fixtures. It also covers the defaults written out, `get_params`, the
  `repr`, `keep_optimizer_state` and the support key.
- Refusals: live module, optimizer and scheduler objects (including `ReduceLROnPlateau`) raise a
  `TypeError` with the reason and an example. This happens from `_validate_learner` with zero
  fits, at the top level, in a `SuperLearner` and in a `Pipeline` (probe). A class passes. The
  factory is called once per fold (3 in a 3-fold `TMLE`) and 4 + 1 times in a `SuperLearner`. The
  fresh-tensor registry refuses a caching closure and a shared train-mode `BatchNorm`, and it
  allows a shared frozen layer. `restore_changed` leaves that layer unwritten.
- Seeding: the user factory, `train_step` and `train_fn` run in
  `fork_rng(devices=[])`, seeded from `SeedSequence(seed)`. The caller's state is restored. Two
  global seeds give equal fits and two fit seeds differ. The mutation control without the fork
  fails. `train_fn` receives the generator after the initialization's draws, and the package's
  split. `_rebuild` reseeds the same way.
- Contract: `train_fn(module, data, *, generator)`. The return is a `TrainingRecord` or `None`;
  anything else is refused. The module moves back to CPU float32. Non-finite state is refused. On
  the default network the NumPy-forward check catches a forward hook and a patched `forward`.
  `ModuleSpec`, `TrainStep` and `TrainingData` are frozen, exported and documented. `state_`,
  `spec_` and opt-in `optimizer_state_` work: the step count at the kept epoch is not the last
  epoch's, and the state loads into AdamW.
- Pickling and clone: the NumPy path unpickles and predicts without torch. On the torch path the
  cached module is dropped, a cloudpickled lambda round-trips bitwise, and prediction without torch
  raises an `ImportError` that names torch. Plain `pickle` of a lambda fails, as the docs say.
  `clone` deep-copies a `functools.partial`, and `get_params(deep=True)` works.
- `# Needs PyTorch` fences: the fast tier skips them. `test_the_pytorch_examples_run` runs each
  page whole, and `test_the_pytorch_fences_are_found` is the negative control. A fence that
  imports torch without the marker fails the fast tier, so the gate fails closed. Both pages' examples ran.
- No learner tracking: nothing in `src/` labels a torch learner. The hooked and default support
  keys equal those of a `LinearRegression`, alone and in a library. d563795f8 accepts (a) and (b)
  on tests and measured limits. It registers no learner study and keeps S-c for (c) only.

Checks (in `/home/user/x94/.venv`, all thread variables 1): `CLEVERLY_REQUIRE_TORCH=1 pytest -q
-n 4 tests/unit/test_torch_hooks.py tests/unit/test_torch_mlp.py`: 105 passed.
`test_documentation_runtime.py -k "pytorch or nuisance_learners or methods_learners"` with torch:
3 passed. Probes of the tolerances, clone, the `Pipeline` refusal and the scheduler warning are in
the scratchpad (`probe.py`, `probe2.py`).

## Remediation of review 6 (dc31df5d7)

| finding | outcome | note |
| --- | --- | --- |
| R6-m1 | not in this pass | the neutrality records come from a separate run after this commit |
| R6-m2 | not in this pass | the `keep_learners=` row is routed elsewhere |
| R6-m3 | adopted | the probe showed a bare `ModuleNotFoundError` ("import of torch.nn.modules.module halted") with the "truncated or corrupt" note, not plan 3.7.4's text. The learner now packs its set hooks into their own cloudpickle bytes on pickling (`_core.PackedHooks`), and a load without torch raises "TorchMLPRegressor was saved with `module=`, which builds PyTorch objects, so loading it needs PyTorch" with the install line. `test_a_saved_result_with_a_hooked_learner_needs_torch_to_load` saves a cross-fitted `TMLE` result whose factory's `nn.Module` subclass is defined in the test (stored by value), loads it with torch (control) and with every `torch*` module hidden; with the packing removed it fails. A deep copy does not pack (`test_a_deep_copy_keeps_the_hook_objects`); plain `pickle` of a lambda factory now round-trips, so the lambda test runs under both picklers and the docs and plan 3.7.2 say so. `__getstate__` now copies the inherited state, which on Python 3.11+ is the live `__dict__` |
| nit 1 | adopted | plan 3.7.4 reads `1e-5` and 3.7.10 `rtol=1e-5, atol=1e-6`, each with the reason; the review's "3.4" is read as 3.7.4, and the `1e-6` of part C's probe (3.7.8) is left |
| nit 2 | adopted | `_torch_reference.py` copies `resolve_seed`, `fit_threads`, `generator_for`, `linear_layer`, `standardize`, `validation_split` and `mini_batch_loss` from 3e31e7524 and returns the record as a tuple; its one package import is `get_thread_limit`, the setting both sides read, which the docstring states |
| nit 3 | adopted | the `train_step` row of "Reaching the network" names the warning and why it appears |
| nit 4 | adopted | `TrainingData.tensors`: `float32` `(n, 1)` for a regressor and for two classes, `long` `(n,)` for more |
| nit 5 | adopted | the test sets `predict_batch_size=7` on the fitted learner and compares the two predictions of one network |
| nit 6 | not adopted | no change asked: the review finds fit-time refusal of a non-callable hook acceptable, and an eager check would be another edit to the shared `_validate_learner` |
| nit 7 | adopted | "The support-row rule ... Its fit reads the same support rows" |

Checks: `CLEVERLY_REQUIRE_TORCH=1 pytest -q -n 4 tests/unit/test_torch_*.py` 114 passed;
`test_torch_hooks.py`, `test_torch_mlp.py`, `test_documentation_api.py` and
`test_documentation_prose.py` together 473 passed; `test_documentation_runtime.py -k "pytorch or
nuisance_learners or methods_learners"` 3 passed; `ruff format` and `ruff check` over the tree
clean; `mypy` clean (287 files); `nox -s docs` succeeded.
