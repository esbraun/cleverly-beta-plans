# X136 B3 implementation review 6 (branch x136-b3, 215e7cb4..22e78e0a on origin/main 85c8b395)

Reviewer scope: `git diff origin/main` in /home/user/x136-b3 against plan.md section 12.3 (rev 9) and
plan-review-7.md. I edited no repository file.

## Verdict: fix then merge

The placement of the guard is sound. The ContextVar turn, the once-per-outer-fit rule, no RNG use and
the place outside `_preflight_fit_configuration` all hold. The scope refusals and the longitudinal
move are clean. Two problems need fixing before merge. First, a whole composition the docs call
"guarded" (a continuous treatment with policies) is under-predicted by 3 to 6.5 times by arrays the
library itself allocates. Second, the always-on default can now refuse a fit that used to run, in a
common interactive pattern (repeated `n_jobs=-1` fits on a many-core, modest-memory host).

## What I ran

- `tests/unit/test_point_memory_guard.py`: 36 passed, 19 s wall, about 55 s CPU at `-n 3` (the
  slowest are the nine 20,000 x 400 traced cells, 3 to 6.5 s each).
- `test_longitudinal_memory_guard.py`, `test_continuous_msm_integral.py`,
  `test_method_engine_options.py`: 267 passed. The other modules that patch `available_memory` (`test_longitudinal_stream`,
  `test_continuous_survival_memory`, `test_survival_ctmle_memory_guard`, `test_available_memory`,
  `test_targeting_curve_memory`, `test_parallel_budget`, `test_density_bins_consistency`): 325 passed.
- Ad hoc `tracemalloc` cells at 20,000 x 400 with the L0 learner, using the generator's `traced()`
  harness (script: scratchpad `cells.py`). Each row gives the traced peak, the prediction and
  their ratio.

| cell | peak MiB | predicted MiB | pred/peak |
| --- | ---: | ---: | ---: |
| `targeting_scheme="fold"` | 67.7 | 84.0 | 1.24 |
| `estimands=["att","atc","ate"]` | 67.7 | 81.6 | 1.20 |
| five arms | 69.6 | 85.2 | 1.22 |
| `cv_evaluation=True` (ATE) | 67.7 | 80.3 | 1.19 |
| binary, `incremental=[2.0, 0.5]` | 69.2 | 82.6 | 1.19 |
| **continuous A, `Shift` x1, `ratio="classifier"`, L0-type learners** | **229.9** | **80.9** | **0.35** |
| **continuous A, `Shift` x3, `ratio="classifier"`** | **233.3** | **82.6** | **0.35** |
| **continuous A, `Shift`, binned density (`density_bins=5`)** | **523.2** | **80.9** | **0.15** |

## Findings

### 1. Major: the continuous-treatment and policy route is "guarded" but under-predicted by 3 to 6.5 times by the library's own arrays

- `src/cleverly/estimators/tmle.py` `_point_memory_scope` (about line 5389) admits a continuous
  treatment with `policies=`.
- `docs/technical-reference/point-treatment-tmle.md` ("What the check does not cover") marks it
  "runs for the gathers".
- The classifier density ratio (`src/cleverly/learners/density_ratio.py:225-233`) builds the
  observed and shifted parts and then `np.vstack`s them. That is about four training gathers per
  ratio fit, and the model counts one. The traced peak is 2.8 times the prediction with learners
  that hold no copy.
- On the binned-density route, the pooled hazard table makes the peak 6.5 times the prediction even
  at 5 bins. The density's own check reads only the available memory, and it does not add the
  guard's arrays. So the user's budget never sees the dominant term.
- The refusal and the docs state that the prediction "counts the arrays the fit holds" and "can
  exceed the arrays' true peak by up to 2 times". That claim is false on this route; the rule
  "refuse, don't silently approximate" applies.
- No traced cell or record covers a continuous treatment, so the bound test cannot see it.

Fix, either:

- (a) Count the terms. Add the classifier stack (`4 * k * gather` per concurrent ratio fit, or the
  exact parts plus stack) to the nuisance phase. Add `cleverly.learners.density.hazard_design_bytes`
  (times the copies a fit holds) on the binned route, and thread the budget into the density check
  as plan 12.3 said. Add traced cells for both routes to `CELLS`/`traced.json` so the bound test
  covers them.
- (b) Put continuous-treatment fits (both ratio routes) out of scope: refuse an explicit budget by
  name and skip the always-on arm. Update the scope table, `scope-and-refusals.md`, `settings.md`,
  `run-time-and-memory.md` and the TMLE docstring.

(b) is the smaller change. Either way, add a witness: a continuous-shift traced cell that fails
when the term is missing.

### 2. Major: the always-on default refuses repeated parallel fits in a warm session (a regression for `budget=None`)

- `_memory.predict` (`_memory.py`, `started = jobs * WORKER_BYTES + HELPER_BYTES` whenever
  `k > 1`) counts all `j` loky workers (240 MiB each) on every outer fit.
- loky's reusable executor keeps them alive (300 s idle timeout) after the first fit. `MemAvailable`
  already excludes them on the second fit, so they are counted twice.
- Plan review 7 accepted this as a "conservative nit". With `j` workers rather than the plan's `k`,
  it is not a nit. Example: on a 16-core, 16 GB laptop with about 7 GB free, a tiny fit with
  `n_jobs=-1` predicts 1.35 x (16 x 240 + 64) MiB = 5.2 GiB. The first fit passes. The 16 warm
  workers then take about 3.5 GiB, and the identical second fit is refused with
  `PointMemoryError`. On origin/main the same notebook ran.
- A 64-core host predicts 20 GiB of workers for any fit with `n_jobs=-1` and five folds, whatever
  `n`.

Fix: subtract the workers already running. Read
`joblib.externals.loky.reusable_executor._executor` and count only
`max(0, jobs - len(executor._processes))` new workers (and no helpers) when it is alive and not
broken. Or apply the worker term only against an explicit budget. Add a test that monkeypatches a
warm executor of `j` processes and asserts `workers == 0`. Also correct the docs sentence "errs on
the side of refusing" (point-treatment-tmle.md, last paragraph of Memory): it should say that a
warm session's second fit is not double counted, or, if this is not fixed, state the consequence
plainly.

### 3. Minor: the MSM term is margined twice over

- `continuous_msm_memory` is already an upper bound; the old refusal stated it "may exceed the true
  peak by up to a factor of 1.7".
- `predict` puts `msm` inside every phase and then multiplies by `MARGIN` = 1.35. An MSM-dominated
  fit is therefore predicted up to about 2.3 times its peak. That contradicts the refusal's "up to 2
  times" (`FACTOR`).
- It also tightens the always-on refusal for continuous-dose MSM fits that passed on main (35 % more
  predicted at the same budget). No traced or recorded cell holds an MSM.

Fix: margin the phases without `msm` and add `msm` afterwards
(`predicted = ceil(MARGIN * (peak - msm) + msm)`, with `msm` in each phase as now). Alternatively,
state 2.3 for MSM fits in the refusal and the docs.

The sum itself is right: copies = draws + `min(j, B)`, as on main. Adding the replicate copies into
the nuisance phase over-counts slightly but conservatively.

### 4. Minor: a refusal or "no learner was fitted" can be false after in-sample tuners

- `_fit_single` takes the turn, then runs `_single_preflight` and `_draw_preflight` before the check.
- Tuned-cap policies (`declares_tuned(...)` and `learner_backed_tuners`; see
  `_plan_in_sample_tuners`) fit their tuner on every row inside the preflight. A refusal then says
  "No learner was fitted" after one was.
- The tuner's training copy (n rows) is also uncounted.

Fix: run the check before the tuners, or make the scope refuse tuned learner-backed policies.
Alternatively, word the sentence "no nuisance learner was fitted" and document the exception.

### 5. Minor: the targeting-curve assessment's inner ATE fit runs the always-on check

- `_curve_assessment.py:1169` (`ate_estimator.fit(data.subset(evaluation))`) is an outer
  `TMLE.fit`, so it checks against the available memory.
- The diagnostic's own `max_memory_bytes=` is the curve budget, so the user cannot override this
  inner check from the diagnostic. The advice in the refusal ("Pass max_memory_bytes=... an argument
  of TMLE") does not apply to that call.
- The docs list "a refuter's or a learner check's refit" as unchecked, which is true. But
  "an assessment answers the same on any machine" is not true for this diagnostic.
- The risk is small, since it runs on half the rows.

Fix, either:
- Wrap the call so it finds the turn taken: an internal `point_memory.suppressed()` context that sets
  `_TURN` to `[]`.
- Pass the caller's budget through.
- Soften the docs claim.

### 6. Minor: the remaining compositions are uncalibrated, so the docs list should say so

These compositions are traced only by me (above): fold targeting, ATT/ATC, CV-TMLE, more arms and
incremental. All read 1.19 to 1.24, which is fine. Still not traced anywhere: `interventions=`
regimes, `natural_course`, effect modification, a missing treatment (`held` is set for it, but no
record), replicate-weight refits, and `n_jobs > 1` with an intermediate.

Fix: add two or three cheap 20,000 x 400 cells, for example fold targeting, `interventions=` and
effect modification. This is cheap at about 3 s each, but watch the time budget in finding 9. The
alternative is to state in the Memory section which compositions the bound was traced on.

### 7. Minor: the preflight allocates a covariate copy to read a width

`_point_memory_prediction` reads `data.mechanism_covariates.shape[1]`. With `treatment_covariates=`,
that property returns `self.covariates[:, keep]`, a fancy-indexed copy of n x |keep| doubles, just to
read its width. Use `len(data.treatment_covariate_names)`, or 1 when it is empty and
`n_covariates` when it is `None`.

### 8. Minor: estimates under an intermediate with shared nuisances

`_prepare_shared` calls `_check_point_memory(data, estimands, realized)` once, but both levels'
results are kept, so `estimates` (and the kept vectors and the band) count one level. This
under-counts vectors by `3 * estimates * repeats * 8n`. That is small, but it is an undercount, and
the intermediate traced cell passes only because the gathers dominate. Fix: multiply `estimates` by
`len(levels)` on the shared path.

### 9. Minor: CI cost of the traced cells

The nine 20,000 x 400 `tracemalloc` cells cost about 35 s of CPU per interpreter. They run on every
interpreter, since the module is not in `ONCE`. They check library behaviour, so the tier is right.
But each holds 70 to 140 MiB, and tracemalloc slows numpy allocations.

Fix: confirm against `tests/ci-budget.json` (`unit_seconds` 1500) that the shard total still fits.
Consider tracing at 10,000 x 400: the design terms still dominate the band and the vectors, and the
bound is scale-free. Each cell stays well under `tests/memory_budget.py` `LIMIT_MIB` (1536), so no
`HEAVY` entry is needed.

On flakiness, the bounds have 1.19 to 1.65 headroom on both sides, and the L0 learner holds no copy.
I see no numpy or sklearn version sensitivity beyond a few percent. The `available_memory` patches
target `cleverly.utils.memory`, which `_check_point_memory` reads through the module at call time,
so they take effect. They do not leak into the density module, which binds the name at import.

### 10. Nit: the no-shared-copy mutant is caught by golden values only

This is accepted as reported. The `delta j4` record (ratio 1.79) is the only reading where the shared
term matters, and it does not fall below the peak without it. That is fine, given that the golden
`delta, four workers` pins `3 * D`.

### 11. Nit: the docstring formula versus the plan

`_memory.py` and the docs correctly state `workers = j WORKER_BYTES + HELPER_BYTES`: loky starts all
`max_workers` eagerly, so the plan's `k` was wrong. Record this as a deviation in the PR body. The
implementer's list omits it, and it is what drives finding 2.

## Checks that passed

1. **Placement and RNG.** The single `outer_check()` sits in `_fit_prepared`, the only entry of
   `fit` and `_fit_levels`. `refit` goes to `_fit_single` directly and finds no turn, and the same
   holds for the jackknife refitter, bootstrap replicates and two-phase passes. The two-phase `take`
   happens first, so its passes find the turn taken. `_refit_configuration_refusal`, `planned_fits`
   and `_planned_refit` never check. The token is reset in `finally`.
   - Worker threads and loky processes start with no turn. With Python 3.14's
     `thread_inherit_context`, the copied context shares the already-cleared list, so the behaviour
     is the same.
   - A fit nested inside an outer fit's context finds the list cleared.
   - The bootstrap and jackknife "patched low after the check" test proves that no nested check runs
     at `n_jobs=1`, the case where swallowing would occur.
   - The check reads counts and `positive_mass_clusters` only, and draws nothing.
   - On CI, test fits are small: well under 10 MiB, plus about 1.4 GiB of workers at `n_jobs=-1` on
     a 4-core runner. I found no test that patches `cleverly.utils.memory.available_memory` low
     around a point fit other than the new and MSM tests. The targeted guard tests pass.
2. **Moving the MSM refusal.** No engine other than plain `TMLE` accepts a continuous-dose MSM:
   DRTMLE, CTMLE, AdaptiveIPTW, Riesz and two-phase all refuse `msm=`. So no MSM fit lost its check.
   The losses are the refusal in refits and replay, and `planned_fits` turning into a note. Plan
   12.3 intends both, and both are documented (`msm-projections.md`). The old
   `test_continuous_msm_integral` assertions were updated, not deleted. The removed function had no
   other references.
3. **Scope refusals.**
   - CTMLE refuses at its option table and through the method.
   - DRTMLE, Riesz and AdaptiveIPTW refuse through the class flag at
     `_resolve_estimands_for_data`, and through the method layer: AdaptiveIPTW and EP via
     `_refuse_unguarded_memory`, Riesz at `methods.py:4154`, DRTMLE at engine fit.
   - Vector treatments, `learned_rule=` and two-phase or case-control samples refuse by name.
   - Baselines still refuse.
   - Nothing accepts the keyword silently. The only exception is finding 1: the continuous
     treatment, where the keyword is accepted but its dominant term is not budgeted.
4. **Longitudinal guard.** `band_bytes` and `training_rows` delegate with identical arithmetic.
   `WORKER_BYTES` and `HELPER_BYTES` are the same objects, and a test checks them against
   `worker-share.json`. The x106 generator no longer prints them, which matches. The longitudinal
   tests pass.
5. **Docs numbers.** 240 and 64 MiB, 1.35, 2.0, and the band at about 64 MiB from 16,000 to 1M rows
   (block = 32 MiB / 8n, clamped to 4..256) match the constants. The calibration table ratios match
   `records.json`. Correct the claims named in findings 1 to 5.

## Remediation check (commits 2611ac40, 85aa4c08 on 22e78e0a)

Verdict: **merge**. I checked every finding against the diff (`git diff 22e78e0a`) and
`rows/X136/b3-deviations.md`, and ran targeted tests at `-n 3`:
- `test_point_memory_guard`, `test_continuous_msm_integral` and `test_method_engine_options`:
  154 passed in 69 s.
- `test_targeting_curves`: 87 passed.

| finding | status |
| --- | --- |
| 1 continuous treatment | Fixed by option (b). `_point_memory_scope` returns a named subject for every continuous-treatment fit except a continuous-dose MSM with no policy, `incremental=` or `interventions=` (`_continuous_msm_only`). An explicit budget is refused at `_resolve_estimands_for_data`, and the always-on arm predicts nothing. Both ratio routes are tested with the memory patched to 1 byte. This matches main for an explicit budget, since main refused it there too. The MSM fit's refusal and preview now say that the density's hazard table is not counted. |
| 2 warm workers | Fixed. `warm_workers()` only reads `joblib.externals.loky.reusable_executor._executor` (with `getattr`, plus the `_flags.broken`/`shutdown` check and `len(_processes)`). It never calls `get_reusable_executor`, so it starts no executor. `started_bytes` subtracts the warm workers and drops the helper while they run. Golden values cover 4 of 4 and 2 of 4 warm. A fake executor (cold, warm, one warm, broken) is tested, and one test reads a real executor after `Parallel(n_jobs=2)` and shuts it down. If a warm executor is larger than `j`, loky shrinks it, and the count stays 0. |
| 3 MSM margin | Fixed. `predicted = ceil(MARGIN (peak - msm) + msm)`, and the golden value was updated. `MSM_FACTOR` = 1.7 is stated in the refusal and the docs. |
| 4 tuner before the check | Resolved by scope. Tuned-cap policies exist only on continuous or vector treatments, and both are now out of scope. Not moving the check ahead of the fold draw was the right call: it keeps the RNG stream. |
| 5 targeting-curve ATE fit | Fixed. `_memory.suppressed()` sets the turn to `[]`, so `outer_check` adds no turn and `take_outer_check` returns `False`. The token is reset in `finally`. It wraps both the external (`study.py`) and split (`_curve_assessment.py`) ATE fits. The memory-patched test shows no check, and no fit result changes. |
| 6 untraced compositions | Partly addressed. Traced cells were added for `interventions=` (1.11), effect modification (1.08) and an in-sample missing treatment (1.28), and the remaining gaps are documented. |
| 7 copy for the width | Fixed. The width is read from `len(mechanism_covariate_names) or 1`, which matches the property's one zero column for an empty subset. |
| 8 shared levels | Fixed. `levels=len(levels)` is passed on the `_prepare_shared` path and tested (2x the estimates of a one-level fit). |
| 9 CI cost | Fixed. The cells are traced at 10,000 rows: 14 cells in about 16 s. |
| 10, 11 | Accepted. Recorded in the deviations file. |

**Results never change.** The new code reads module attributes and counts only. It draws no random
number and runs in the same place as before: after the draw, at the outer fit only.

**Remaining nits (none blocks the merge)**

- **N1.** Dropping `held` for a missing treatment also lowers the shared copies of a parallel
  missing-treatment fit from three designs to one. No process-tree record covers that case. Either
  add a `treatment_delta=` record at `n_jobs=4` when the next cloud calibration runs, or state the
  gap in the Memory section.
- **N2.** The `tmle.py` comment on `held` ("traced: an in-sample fit peaks at 1.24 designs") does
  not match the deviations file's 1.11 and 1.28 figures. Use one figure.
- **N3.** `test_the_warm_reading_finds_a_real_executor` replaces `_executor` with `None` while it
  runs. An executor already alive on that xdist worker is left running and restored by
  `monkeypatch` afterwards. That is harmless, but the test briefly holds two loky pools on one
  worker (about 0.5 GB). It is fine under `LIMIT_MIB`.
