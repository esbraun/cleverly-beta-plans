# X131 PR 2 implementation review: longitudinal survival underflow

**Verdict: amend, then open the PR.**

Read: cleverly-tmle `claude/x131-longitudinal-underflow` at `89d5bae16` (4 commits on
`628f41347`); plans `aa3b4959` (plan rev 3, `replay-longitudinal/`,
`pr-body-underflow-longitudinal.md`). I worked in a throwaway worktree `/tmp/x131impl` at `89d5bae16`,
since removed. `/home/user/x131-longitudinal` was only read. Python:
`/home/user/cleverly-tmle/.venv/bin/python`. Scripts:
`/tmp/claude-0/-home-user/bb385749-af2c-5981-9eb2-5fbb5f6f7e19/scratchpad/impl/`
(`mut.py` mutations, `pk.py` the probe defect, `clone.py` the `_clone` cases).

Counts: **0 blocker, 2 major, 3 minor, 2 nit.**

The library change matches rev 3, and every mutation I ran is caught. The two majors are both
outside the recurrence:
1. The replay's probe silently measured 12 of 110 fits, and the PR body's description of it is
   false.
2. The new `cox._clone` drops a subclass's private constructor state, contrary to what the docs
   now promise.

## What holds

* **Recurrence and dispatch** (`_longitudinal_targeting.py`).
  * `underflow_cells` follows plan §4(b) exactly:
    * candidates from `survival[..., -1] < SURVIVAL_UNDERFLOW`, using the name the module imports, so
      E2's patch acts;
    * the factor gathered in order and subtracted from 1;
    * the accumulated `<= CERTAIN_EXIT` mask;
    * rows kept only with a deep cell.
  * `_recurrence` tiles the index over P targets and makes one `tail_ratio` call. It shifts so that
    Z(u_m) = G(u_{m+1}), with 0 at the last time.
  * `node_curves` writes `values[p][index] = np.where(deep, …)`: a view, then a fancy setitem.
  * `node_direction` does the same over `(c, U)` with a two-array index for the bins.
  * With no deep row, nothing after the old loop runs. Non-deep cells of deep rows, and every other
    row, keep the old `where(S > 0, z, v_v)`, so the non-deep cells are bit-identical. E1 checks
    this by `tobytes()`, with a sentinel on `tail_ratio`. W3 checks it on an engine node, for the
    rows that are not deep.
* **Infinite-jump refusal** (`longitudinal.py` `_node_base`).
  * After `bound_jumps`, every finite combined death jump of one or more is scaled below one, so
    `deaths.sum(axis=0) >= 1` is true only for an infinite sum. A NaN compares False and is still
    walked.
  * The visit is read before the `dV >= 1` clip. This matches the baseline engine
    (`engine.py:1608, 1633-1639`).
* **`_check_finite`** runs right after the initial pass, before the covariance. It is exempt when
  any node's initial exits or continuation hold a NaN, matching #986's fit-wide `nan_jump`. It
  counts node rows whose parts or start are not finite. `DataError` is a `ValueError`
  (`exceptions.py:165`). So `test_x70_agreement_needs_the_guard` still catches its mutation, now
  through the refusal.
* **Mutations run independently** (`mut.py`, the new module each time). Each is caught:

  | mutation | tests that fail |
  | --- | --- |
  | M1b, no shift | W1, W1s, W2, W1b, W3, E2 |
  | M1c, factor from the deaths only | W1, W1s, W2, E2 |
  | M2a, `f <= 0` | W1c, `underflow_cells` |
  | M2b, no certain mask | W1c, E1 ×6, E2, `underflow_cells` |
  | M2c, mask not accumulated | W1c, E1 ×6, E2, `underflow_cells` |
  | M3, bins' recurrence dropped | W1b |
  | M4, chained indexing | W1, W1s, W2, W3 |
  | M5, the next target's quotient written | W1, W1s, W2, W3, E2 |
  | M6, `_check_finite` call deleted | NaN-treatment and infinite-censoring tests |
  | M7, infinite raise disabled | infinite cause and infinite visit tests |
  | M7b, visit read deleted | infinite visit test |

  Each witness also asserts its own precondition, and that the frozen main copy misses the exact
  value by more than 0.01 (W1s: more than 1e-6 relative). So "fails on main" is checked inside the
  module.
* **Targeted tests** (all pass):
  * the new module and `test_cox_clone.py`: 25;
  * `test_continuous_longitudinal_exact.py`, `test_continuous_longitudinal.py`,
    `test_planned_fits_longitudinal.py`, `test_cox_blocks.py`, `test_cox_entry.py`: 178;
  * `test_test_tiers.py`, `test_study_provenance.py`, `test_docs_map.py`: 232.

  `ruff check` is clean on the changed files.
* **CI tier and budget.**
  * Neither new test module imports `tests.studies`, so neither needs a `tests/tiers.py` entry, and
    `test_test_tiers` passes.
  * The new module ran in 28 s serially here (W3 takes 22 s), within `unit_seconds` 1500. It sets
    an `xdist_group`.
* **Removing the shared-test workaround is justified.** `keep_type` in
  `test_planned_fits_longitudinal.py` existed only because `_clone` rebuilt a plain `CoxHazard`.
  The counting class `_cox()` (`:473-486`) is a `CoxHazard` subclass with a `fit` override. The new
  `_clone` keeps the type, and the continuous-preview test passes without the patch.
* **Docs and docstrings.**
  * The module docstring, `CERTAIN_EXIT`'s comment, the `_Parts` comment and the record field
    docstring are updated.
  * The technical-reference section and its two refusal rows are updated.
  * The `index.md` evidence cell, the `continuous-time-survival.md` sentence and the user-guide
    sentence are updated.
  * The prose reads per the rules. The PR body reports that `docs_impact` passes and the `-W`
    Sphinx build succeeds, and I did not rerun either.
* **Point (c): the share excludes the bins.** This is acceptable and is stated in the field
  docstring. The bins need 18 or more target times, and the continuation is not on `base`.
* **The `_clone` change does not move a committed result.** For a plain `CoxHazard` or
  `StratifiedNelsonAalen` the copy holds the same settings, and library members are never fitted in
  place. The A/B identity below covers the longitudinal study.

## Majors

**1. The replay's probe measured 12 of the 110 fits (point (b)), and the PR body says otherwise.**
* **The data.** In `replay-longitudinal/{A,B}/probe.csv`:
  * 103 of 110 fits on A and 102 on B read `calls = 0`.
  * Only 12 fits are probed on either side, and 3 on both.
  * None of the 30 secondary fits (`mechanism_correct`, `outcome_correct`, `both_wrong`) is
    probed on either side.

  Where both sides probed a fit (`day_cf` r0, r82, r164), the readings agree exactly.
* **The cause.** `run` is started as `python -m tests.studies.continuous_longitudinal_underflow_replay`,
  so `refit` and `_install_probe` live in `__main__`. joblib's loky backend cloudpickles them
  *by value* to each worker, with a fresh copy of the module global `_PROBE` per task.
  * The first task in a worker installs the wrapper around `node_curves`, and that wrapper closes
    over the first task's `_PROBE`.
  * Every later task in that worker finds the wrapper already installed (`_replay_probe`), then
    resets and reads its own copy, which nothing increments.
  * So only the first fit per worker, plus fits after a worker restart, are counted.

  `pk.py` reproduces it in eight lines: one worker, eight tasks, counts `5, 0, 0, 0, 0, 0, 0, 0`.
* **What it weakens.** The result-neutrality evidence stands: 110 fits are identical in every
  estimate and standard error at `rtol 0`, and that comparison does not use the probe. What is
  missing is settlement 1's instrumentation, the recorded margin on every replayed fit. The PR
  body's "the probe read no evaluation in 9 fits on one side or the other, but every fit is probed
  on at least one side" is false. "0 deep cells … on both sides" covers 12 fits, not 110. The
  smallest survivals read (2.4e-12 at `cont_cf` r902, 7.9e-7 at `day_cf` r82) are valid for those
  fits and still about 238 orders of magnitude from the threshold.
* **Fix.**
  * Keep the counter where every task shares it. For example, `main` can call `run` on the module
    imported by name (`from tests.studies import continuous_longitudinal_underflow_replay as m`),
    so that loky pickles `refit` by reference. Or the wrapper can read its counts from an attribute
    on the targeting module.
  * Make `run` (or `compare`) fail when any fit reads `calls == 0`.
  * Rerun the probe. One side is enough: the two sides are bit-identical, so they evaluate the same
    states. That is about 30 minutes on 4 workers.
  * Correct the PR body's sentence and numbers.

**2. `cox._clone` drops a subclass's private constructor state (point (a)).**
* **What happens.** The new `_clone` copies the instance and deletes every attribute whose name
  starts or ends with `_`, treating all of them as fitted state. It never re-runs `__init__`.
  `clone.py` shows two outcomes:
  * A subclass that sets `self._scale = scale` in `__init__`, with a class default `_scale = 1.0`,
    clones to `_scale == 1.0`. That is a **silently wrong learner**.
  * Without the class default, the clone has no `_factor`, so its fit or prediction fails. A
    name-mangled `self.__k` is lost the same way.
* **How sklearn differs.** `sklearn.base.clone` rebuilds through `__init__` from the constructor's
  parameters (`get_params`), so state derived in `__init__` is recomputed, and a parameter that is
  not stored under its own name is an error, not a silent default.
* **The docs.** They now promise that "a subclass of either model … is fitted as that subclass"
  (user guide, `continuous-time-survival.md`). A non-sklearn-style learner is unaffected: it goes
  through `sklearn.clone` as on main, and fails where it failed before.
* **Fix.** Rebuild with the sklearn convention:
  `type(learner)(**{p: getattr(learner, p) for p in <signature of type(learner).__init__>})`.
  Raise a clear `TypeError` that names the rule (store each `__init__` argument under its own
  name) when an attribute is missing or the signature takes `*args`/`**kwargs`.
  * For `CoxHazard(terms, penalty)` and `StratifiedNelsonAalen(by)` this is exactly main's rebuild,
    so plain learners stay identical. The tests' `_DoubledCox(tag)`, `_WeightedCox` and
    `_DoubledNelsonAalen` all follow the convention.
  * Add a witness with a private attribute derived in `__init__`. It fails under the current
    copy-and-strip and passes under the rebuild.
  * This also removes two smaller issues of copy-and-strip. `copy.copy` shares mutable settings with
    the original. A fitted attribute named without an underscore (`_WeightedCox.weighted`) survives
    a clone of a fitted learner.

## Minors

1. **Point (d): the NaN-jump exemption is right but regime-wide.** A NaN in any node's initial
   exits or continuation disables the check for the whole regime. That matches #986 and keeps
   today's behaviour for that fit, so it never refuses a fit that should walk. Without a NaN input,
   a non-finite part or start can come only from a non-finite learner output reaching the slot
   weight or the continuation. With the recurrence, `values` is finite from finite exits. Say in
   `_check_finite`'s docstring that the exemption is regime-wide. The current text, "A NaN hazard
   jump … is walked", reads as per-node.
2. **The visit refusal is slightly broader than main's behaviour.** An infinite visit jump that
   appears only at the grid's last time used to be clipped to 1 or 1 − δ and walked finitely. It is
   now refused, because `np.isinf(dV)` is read before the clip. This is the baseline engine's rule
   and a learner overflow, and no committed result holds one (the replay is identical). Add one line
   to the "What is refused" row saying it applies to the visit hazard before the scheduled-visit
   bound.
3. **The PR body's runtime.** It says the new module's engine tests take about 85 s. Here they took
   about 27 s serially, and 37 s for the module under `-n 4` together with `test_cox_clone.py`. State
   the machine, or report the measured range.

## Nits

1. `test_x70_agreement_needs_the_guard` now catches its NaN mutation through the new `DataError`,
   since `DataError` subclasses `ValueError`, instead of through NaN outputs. The detection still
   holds. Its docstring could say that a NaN `Z` is now refused at the initial pass.
2. `compare` prints only the sums of the probe columns, which is how major 1 went unseen. Also
   print the count of fits with `calls == 0`.

## Remediation

All findings adopted. Code commits are on `claude/x131-longitudinal-underflow`.

| finding | change | evidence |
| --- | --- | --- |
| Major 1, the probe | `607dc6e2e`: the counts live on the targeting module (`_replay_counts`), which every task in a worker shares. `main` calls `run` on the module imported by name, so loky pickles `refit` by reference. `run` raises when any fit reads `calls == 0`. | Branch rerun `replay-longitudinal/C`: all 110 fits probed, 138,575 node evaluations (at least 289 per fit), 0 deep cells, 0 deep bins, smallest survival 9.3e-20 (`day_cf` r2297). Its fits are identical to A and B at rtol 0 (`compare-probe.txt`). The PR body's probe paragraph is rewritten with these numbers and says what went wrong in the first runs. |
| Major 2, `_clone` | `c9e6636d4`: rebuilds by the scikit-learn convention, `type(learner)(**{p: getattr(learner, p)})` over `__init__`'s signature, passing positional-only parameters positionally. Raises `TypeError` naming the rule when an attribute is missing or `__init__` takes `*args`/`**kwargs`. Docs (user guide, `continuous-time-survival.md`) state the convention. | New tests: `_ScaledCox` derives `_factor` in `__init__` and clones with it recomputed; an unmarked fitted attribute (`weighted`) is dropped; `_Unstored` and `_Variadic` are refused. Mutation M10 (copy-and-strip) fails 4 of 9; M8 (old rebuild) fails 7 of 9; M9 (`copy.copy`) fails 4 of 9. For plain learners the rebuild is main's. |
| Minor 1 | `f81e70e98`: `_check_finite`'s docstring says the exemption is regime-wide. | |
| Minor 2 | `f81e70e98`: the "What is refused" row says the visit hazard is read before the scheduled-visit bound, so an infinite visit jump at the grid's last time is refused too. | |
| Minor 3 | The PR body reports 28 s serially on a 4-core 2.3 GHz Xeon (W3: 20 s), and up to 85 s under load. | |
| Nit 1 | `f81e70e98`: `test_x70_agreement_needs_the_guard`'s docstring says the NaN `Z` is now refused at the initial pass. | |
| Nit 2 | `607dc6e2e`: `compare` prints the count of unprobed fits per side. | `compare-probe.txt`: B 102 unprobed, C 0. |

Checks after remediation:
* `test_cox_clone.py`, `test_cox_entry.py`, `test_cox_blocks.py`, `test_continuous_survival_concrete.py`, `test_planned_fits_longitudinal.py`: 107 passed.
* The underflow module: 20 passed. The guard tests: 2 passed.
* `ruff format --check .` and `ruff check .`: clean. `mypy`: no issues in 329 files.
* `tests.prose --path` on the three changed pages: advisory only, no new sentence among the longest.
* `sphinx-build -W --keep-going`: succeeded.
* `docs_impact` on the updated body: PASS.

## Re-review (remediation)

**Verdict: open the PR.**

This is a narrow re-review of code commits `c9e6636d4`, `607dc6e2e` and `f81e70e98` on
`claude/x131-longitudinal-underflow`, and of plans `d7d92ad2` (the remediation table,
`replay-longitudinal/C/` and the PR body). I worked in a throwaway worktree, since removed.
Counts: **0 blocker, 0 major, 0 minor, 1 nit.**

| finding | resolved | checked |
| --- | --- | --- |
| Major 1, the probe | yes | The counts now live on the targeting module (`_replay_counts`), so every task in a worker shares them. `main` calls `run` on the module imported by name, so `refit` is pickled by reference; either change alone would fix the defect. `run` raises when any fit reads `calls == 0`, after writing its files, and `compare` prints the unprobed count. I read `C/probe.csv` myself: 110 fits, 0 unprobed, 138,575 node evaluations, at least 289 per fit. It holds 0 deep cells and 0 deep bins. The smallest survival is 9.3e-20 at `day_cf` r2297, which is still about 230 orders of magnitude from 1e-250. Where A had probed a fit (7 fits), C's calls and smallest survival agree exactly. `C/rows.csv` equals `A/rows.csv` in every estimate and standard error (2,280 rows, `array_equal`), so A, B and C are identical. The PR body says what went wrong in the first runs, and reports C's numbers |
| Major 2, `_clone` | yes | `_clone` now rebuilds as `type(learner)(...)` with each `__init__` parameter read from the attribute of the same name. Positional-only parameters are passed positionally. `*args`/`**kwargs`, or a missing attribute, raises a `TypeError` that names the rule. For `CoxHazard(terms, penalty)` and `StratifiedNelsonAalen(by)` this is main's rebuild, so plain learners are unchanged. `__init__` re-runs, so derived private state is recomputed. Fitted attributes, marked or not, and shared mutable settings no longer carry over. The repository's other subclasses (`_Spy` in `test_continuous_survival_memory.py`, `_AdaptiveNelsonAalen` in `test_continuous_survival_variance.py`, and `_cox()` in `test_planned_fits_longitudinal.py`) inherit or follow the convention, and their tests pass. `seed_unset` leaves these learners alone, since they have no `get_params`. One behaviour change is new: a subclass with a variadic `__init__` was silently fitted as the base class on main and is now refused. It is documented on both pages, and no study or library code is affected |
| Minor 1 | yes | `_check_finite`'s docstring says the exemption is regime-wide |
| Minor 2 | yes | The refusal row says the visit hazard is read before the scheduled-visit bound |
| Minor 3 | yes | The PR body gives 28 s serially on the named machine, and up to 85 s under load |
| Nits 1-2 | yes | the guard test's docstring; `compare`'s unprobed count |

**Mutation spot-checks** on the rebuilt `_clone`:
* Restoring copy-and-strip (M10) fails 4 of 9 clone tests: the derived-state, unmarked-fitted-state
  and both refusal tests.
* Disabling the variadic check fails the `*args` refusal test.

**Targeted tests** (all pass):
* the clone, underflow, Cox entry and blocks tests, the planned-fits continuous preview, and the
  longitudinal guard and X70 tests: 73;
* `test_a_refusal_fits_no_nuisance` and the `_AdaptiveNelsonAalen` engine test: 3.

**Nit.** The `compare` print line in the replay module is about 125 characters. E501 is waived
under `tests/**`, but the line could be split for consistency with the lines around it.
