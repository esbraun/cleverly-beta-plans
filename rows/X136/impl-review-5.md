# X136 B2a implementation review 5 (branch 1728c40e on main 5535a74b)

Reviewer: Opus, adversarial correctness review of `_ArmDesign` (plan section 12.1), its tests and
the `n_jobs` docs paragraph. No files of the worktree were edited.

## Verdict: fix then merge

With every learner the library ships, and with any learner that neither writes nor keeps the
array it predicts on, the change is exact. Each `at()` gives `arm_design`'s bytes, dtype and
strides. The rewrite order is right at every site, and no kept array aliases the buffer. Peak
memory falls: with the test's `_peak(8000, 400)` run against main's actual source tree, main is
3.49 designs and the branch is 2.40. Mediation cannot run fold jobs concurrently.

Finding 1 is the one real defect. A user learner that transforms its prediction input in place
corrupts the shared buffer's block columns, because `at()` rewrites only the treatment columns
(and the lead). Every later design is then wrong, and the estimate changes silently. I
reproduced it with a stock scikit-learn pipeline. The fix costs no memory and is a few lines.

## Findings

### 1. Major: a learner that writes its prediction input corrupts every later design

`src/cleverly/estimators/_mediation_nuisance.py:210-222` (`_ArmDesign.at`), and the docstring
contract at `:194-197`.

`predict_mean` and `predict_probabilities` pass a writable array through `owned()` unchanged
(`src/cleverly/learners/_fitting.py:594-605`, `:709`, `:780`). `owned()`'s own docstring says why
it exists: "A learner may write to its input (centring or scaling X in place)". One example is
`make_pipeline(StandardScaler(copy=False), LogisticRegression())`, which scales `X` in place in
`predict`. On the branch the first prediction scales the buffer's `M`/`W` columns. `at()` restores
only the treatment columns and the lead, so later predictions, and later training gathers
(`design.at(treatment)[train]` in `target_static`, and `fitted(design.at(treatment), ...)` in
`fit_incremental_pseudo`), read scaled-again columns.

Reproduction: scratch script `inplace.py`, n=600, `StandardScaler(copy=False)` pipelines as the
outcome, intermediate, mediated-intermediate and pseudo learners, `n_folds=3`.

| run | natural `nde` | interventional `ide` |
| --- | --- | --- |
| main 5535a74b | 0.10531650622359012 | 0.099425085924368162 |
| branch | 0.10751836838074624 | 0.12003980203877063 |
| branch with `_Fresh` (a fresh design per call) | 0.1052567107736142 | 0.099377693977340864 |
| branch with the fix below | 0.1052567107736142 | 0.099377693977340864 |

On the interventional run the branch moves `ide` by about 0.02, `ey_med[a=1,m=0]`'s std_err from
0.036 to 0.046, and `iie`'s p-value from 0.25 to 0.52. The change is silent.

Main itself is not clean here. `target_static` on main reuses one `observed_design` across folds
and blocks after predicting on it (main `_mediation_targeting.py:549,576`), so an in-place
learner already moves main's static result a little (main 0.10531650 against fresh 0.10525671).
"Bit-identical to main" therefore cannot be the target for such a learner. The right reference
is a fresh design per call, and the fix below matches it exactly. For every non-writing learner
it changes nothing, since rewriting a float64 column with the same float64 values is a no-op on
the bytes.

The docstring's contract ("No library learner keeps or writes its prediction input") holds for
the library's own learners. A user learner is outside the library's control, and the code does not
enforce or refuse anything, so a breach of the contract changes the estimate silently.

**Fix (no extra memory, about the time main spent in `column_stack`):** keep the source blocks
and rewrite every column on each `at()`.

```python
def __init__(self, data, *blocks):
    self._data = data
    self._parts = [np.asarray(block) for block in blocks]
    self._buffer = arm_design(data, np.zeros(data.n), *self._parts)
    self._width = data.treatment_block(np.zeros(1)).shape[1]

def at(self, codes, lead=None):
    n, start = self._data.n, self._width
    for i, part in enumerate(self._parts):
        source = np.asarray(lead if (i == 0 and lead is not None) else part).reshape(n, -1)
        self._buffer[:, start : start + source.shape[1]] = source
        start += source.shape[1]
    self._buffer[:, : self._width] = self._data.treatment_block(codes).reshape(n, self._width)
    return self._buffer
```

The sources are the data's own arrays (or `zt[:, None]`, a view), so keeping them costs nothing.
The fix also removes finding 2's stale-lead hazard. Reword the docstring to say that `at()`
rewrites every column, so a learner that writes its prediction input cannot reach a later
design.

**Witness test** (it must fail on 1728c40e): in `test_mediation_design_buffer.py`, fit
`natural-cross-fitted` and `interventional-confounder` with the outcome and pseudo learners
(and the intermediate learners for the confounder case) set to
`make_pipeline(StandardScaler(copy=False), ...)`. Assert `_outputs(buffered) ==
_outputs(_Fresh)`. I checked that the fix makes those equal.

A related problem exists on main and is out of scope for this change: `g`/`h`/`q2`/`ds` predict
directly on `np.asarray(data.covariates, dtype=float)` and `mw`. The covariates are the
`MediationData`'s own writable array, so an in-place learner in those roles mutates the user's
data object. Consider filing it, or passing a read-only view so that `owned()` copies.

### 2. Minor: `at(codes)` without `lead` leaves the last lead in place

`_mediation_nuisance.py:219-221`. On an outcome design built with a confounder block,
`at(codes)` without `lead` returns the z column from the previous call, which is not
`arm_design(data, codes, zt[:, None], ...)`. No caller does this today: the confounder branch
passes `lead=` on every call (`:315`, `:329`). The API invites the mistake, though, and the
exactness test (`tests/unit/test_mediation_design_buffer.py:157-166`) calls `at(codes)` on the
3-block design before any lead call, so it never exercises a no-lead call after a lead. The
finding 1 fix removes the hazard, because the first block is restored from its source when
`lead` is None. Add a case to the exactness test: `at(t, lead=ones)` then `at(t)` must equal
`arm_design(data, t, *blocks)`.

### 3. Minor: no test witnesses the aliasing assumptions

`tests/unit/test_mediation_design_buffer.py`. The bit-for-bit test uses `LogisticRegression` and
`LinearRegression`, which neither write nor keep their prediction input, so the in-session
`_Fresh` reference cannot tell the buffered and fresh paths apart on aliasing. Finding 1's
witness covers writes. The defensive copy at `_mediation_targeting.py:580-582`
(`np.array(predict_mean(...), copy=True)`) is correct but untested; removing it breaks no test.
That is acceptable for a defensive copy, but a one-line comment should say which learner it
guards against (one whose `predict` returns a view of `X`). Optionally add a toy regressor whose
`predict` returns `X[:, -1]` (a view) as the pseudo learner, and assert equality with `_Fresh`.
That witnesses the copy: without it, `v_observed` would read the control arm's buffer.

### 4. Minor: the peak test's second margin is thin, and it depends on prior-only sklearn learners not copying

`tests/unit/test_mediation_design_buffer.py:203-236`. Measured here: buffered 2.395. The fresh path
was about 3.28 per the plan, and main's real tree reads 3.49. The first bound (`< 2.85`) has
0.45 designs of headroom. The second (`fresh - buffered > 0.75`) has about 0.13. tracemalloc is
deterministic for a fixed set of library versions, but a scikit-learn release in which
`DummyClassifier`/`DummyRegressor` `fit` runs `check_array` with a copy, or adds an
`n_features_in_` validation that copies, shifts both paths by the same amount. The first bound
can then fail even though the change is still right. Libraries float under the repo's policy
("a test must tolerate rounding changes ... fail only on a real change"). Suggest keeping only
the relative assertion, with more headroom: `buffered < fresh - 0.5` (or
`buffered / fresh < 0.85`), and dropping or loosening the absolute 2.85, or deriving it from
`fresh`. The test does not game validation. The `_Fresh` reference in it includes the
`del mw` change, so the test isolates the buffer's own effect, which is the conservative
direction. Run time is 2.6 s, well inside `tests/ci-budget.json`.

### 5. Nit: the lead path of the exactness test skips dtype and strides

`tests/unit/test_mediation_design_buffer.py:163-166` compares only `tobytes(order="A")` for the
lead case. Add the same `dtype` and `strides` asserts as the loop above it. They pass today,
since the lead write cannot change the layout, but the test claims "value and layout".

### 6. Nit: docs paragraph wording, `docs/user-guide/run-time-and-memory.md:160-164`

Checked against `src/cleverly/utils/parallel.py:184-193`. `Parallel(n_jobs=jobs, ...)` uses
joblib's defaults (loky, `max_nbytes="1M"`, `mmap_mode="r"`), so large arrays in payloads,
including those nested in the data objects, reach the workers as shared read-only memmaps. "The
data itself is shared" is therefore right for arrays over 1 MB under the default process
backend.

- "So `n_jobs=4` needs roughly four times the memory of one fit, plus the workers" contradicts
  the sentence before it. The measurement (progress.md) is four times one fit's *working set*,
  with the data held once. Suggest: "So `n_jobs=4` holds about four times one fit's working set,
  plus the data once and the workers."
- "about 170 MB" depends on the environment. A bare `import cleverly` here reads a 224 MB peak
  RSS, which counts shared library pages, so the 170 MB figure is plausibly PSS or USS. "about
  150 to 250 MB, depending on the libraries installed" is safer. Alternatively, say that the
  figure is resident memory beyond what the processes share.
- Under `joblib.parallel_config(backend="threading")` there are no worker processes and no
  per-worker cost. The page could say so in half a sentence, which also serves plan section 7's
  docs item.
- Placement: the paragraph splits the `threads_per_fit` discussion. The paragraph before it and
  the one after it are both about threads. Moving it after the "The default learner library
  also gives ..." paragraph reads better.

## Checked and correct

- **Exactness.** The buffer is built by `arm_design` itself, so its dtype and memory order are
  main's (F-ordered with B1's covariates). `_width` is right for binary (1) and K-arm (K-1)
  designs. `_lead` is 1 for `zt[:, None]` and is written at `[width, width+1)`, the column
  `arm_design` puts `level[:, None]` in. Every site's rewrite sequence matches main's design per
  call: `fit_fold` q/r/b/u, `predict_u`, both `fit_incremental_pseudo` fits (re-`at(treatment)`
  after `at_arms` left the buffer at the last arm), and `target_static` (`at(treatment)[train]`,
  then `at(control)`, then `at(treatment)`). The confounder outcome design passes `lead` on every
  call. The 14 module tests pass (4.1 s).
- **Lifetimes.** Every training call gathers `design[rows]`, a copy, before the learner sees it.
  Every prediction is consumed before the next `at()`: `column_stack`, `np.clip`, and slice
  assignment into `b`/`out` all copy, and `observed_predictions` is copied explicitly. Nothing
  stores an `at()` result on `FoldModels`, `NuisanceView`, `MediationNuisance` or the result. The
  `observed_design`/`at_arm` names are deleted with `outcome_design`. The u design in `fit_fold`
  is a private buffer, used for gathers only. No learner caches by array identity (the screener
  caches by row bytes, `learners/screeners.py:303`; the torch registry tracks parameter tensors).
- **Concurrency.** `MediationTMLE` takes no `n_jobs`, and `mediation_estimator_kwargs`
  (`methods.py:3269-3299`) refuses a non-default `runtime.n_jobs` ("does not apply"), so folds run
  serially. Each fit builds its own buffers, so concurrent fits in user threads cannot share one.
  A learner's internal threads only read the buffer during its own call.
- **Mutation anchor.** `tests/unit/test_mediation_crossfit.py:135` replaces
  `"_fit(learners.pseudo, design, target, weights, train)"`. That text is still at
  `_mediation_nuisance.py:338`, so the anchor matches.
- **Tiering.** The new module imports no study code and so stays in the `every` tier by
  default, which is correct for a library test.

## Remediation (2026-12-15, cleverly-tmle commit after 1728c40e on `claude/project-thread-8jhxx3-b2`)

1. Fixed: `_ArmDesign.at` rewrites every column from the held blocks (no extra memory). Witness
   `test_a_learner_that_scales_its_input_in_place_reaches_no_later_design` (natural and
   interventional with a confounder, `StandardScaler(copy=False)` pipelines, against the fresh
   path); it fails with the indicator-only rewrite (checked with a scratch subclass). Docstring
   reworded. The in-place g/h/q2/ds predictions on the data's own covariates are on main and out
   of this row's scope.
2. Fixed by 1; the layout test now calls `at` without a level after calls with one.
3. Comment added at the copy in `target_static`; no test (a view-returning learner is not a
   supported learner shape and `predict_mean` sits between).
4. Peak test now asserts only the relative gap (`fresh - buffered > 0.6`; measured 0.89).
5. Fixed: the lead case checks dtype and strides.
6. The page already had an `n_jobs` memory paragraph (X150-F8); the new paragraph is removed and
   one sentence on the per-worker import cost (roughly 200 MB) joins the existing one.
