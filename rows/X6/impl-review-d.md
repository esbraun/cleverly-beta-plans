# X6 PR D implementation review: the full-refit bootstrap

Reviewed: `claude/x6-part-d` at `c9991130`, diff `961d28f8...HEAD` (21 files, +2,797/-26), in
`/home/user/x6-d`, read-only. Against plan sections 1, 2.4, 3.4, 4.4, 5.5, 7.3, 8.4, 8.9 and the
decisions recorded in `progress.md` (11-19 21:52Z, 11-20). The combined-jump bound (option B,
`review-jump-bound.md`) is out of scope; this review checks only that PR D's behaviour and text are
right under the current refusal.

## Verdict

**Merge after fixes.** No blocking item. The core is right: a replicate is exactly a fit of the
shipped estimator on its resample and unit-level fold plan, copies share both the outer and the
learner folds, the draws are bit-identical across `n_jobs`, C6 withholds at more than 1% with a
`ConvergenceWarning`, BCa uses the library's infinitesimal-jackknife acceleration from the
estimate's own influence curve, every bootstrap kind is experimental with the decided reasons, and
the declared run is refused while the pilot is short or failing. The should-fix items are small
code and text corrections; S1 and S2 are user-visible and should land before merge.

## Checks run

| check | result |
| --- | --- |
| `ruff check .`, `ruff format --check .` | pass (2,582 files formatted) |
| `mypy` on `survival/engine.py`, `result.py`, `_memory.py`, `data.py` | no issues |
| targeted tests (`test_continuous_survival*.py`, `test_bootstrap*.py`, `test_support_rows.py`, `test_summary_coverage.py`, `test_documentation_prose.py`, `test_study_provenance.py`, `test_documentation_api.py`) | 1,616 passed |
| `test_method_evidence.py -k "continuous or bootstrap"` | 284 passed, 57 skipped |
| determinism: same fit, `cross_fit=True`, `n_bootstrap=4`, `n_jobs=1` against `n_jobs=2` (process pool) | every draw and replicate SE bit-identical |
| mutation A: learner folds drawn on rows in `replicate_plan` | caught by both T-d1 tests (`inner[copies]` has 3 labels; in-sample 2) |
| mutation B: BCa acceleration forced to 0 | caught by `test_the_bca_interval_is_the_shared_bca_of_the_stored_draws` |
| mutation C: C6 `>` changed to `>=` | caught by `test_the_share_of_failed_refits_decides_the_withholding` |
| mutation E: replicate refitted without its plan | caught by `test_a_replicate_is_the_fit_of_its_resampled_frame` |
| mutation F: outer folds of `replicate_plan` not stratified on the event | **survives** the whole bootstrap test file (S5) |
| memory figures in the reference (0.18 GB at one worker, 0.72 GB at four, n = 1,000, M about 720) | reproduced: 0.169 GiB and 0.668 GiB |
| pilot readings quoted in `regenerate.py` and the roadmap (120 and 12 draws, 2 withheld at 7 and 3 of 200, 27 of 24,000 refits, 1.34 s and 3.68 s per fit, about 600 + 1,640 CPU-h) | reproduced from the committed CSV |
| `nox -s docs` | not run (reviewer budget); the implementer must run it before hand-off |

Mutations ran in a throwaway `git worktree` under the reviewer's scratchpad.

## What is right (spot-verified)

- **Unit-level folds** (`engine.py:2164-2221`, `replicate_plan`). Units come from
  `np.unique(index, return_inverse=True)`. Outer folds are drawn on units stratified by the unit's
  event code (the copies share it), then broadcast to rows. Inner folds are drawn per outer fold on
  the training *units*, stratified, and broadcast to the training rows in row order, which is the
  order `_initial` reads (`engine.py:1279-1290`, `plan.inner[position]`, shape-checked). In sample
  there is one outer label and one inner vector over all rows. All three selectors (`select_hazard`
  for each cause and censoring, `_fit_propensity`'s logistic and lasso selection) take that inner
  vector, and no default member nests its own CV (`_logistic_candidates`, `engine.py:228-255`).
- **A replicate is the shipped estimator** (T-d2). `_replicate` (`engine.py:2252-2275`) runs
  `estimator._copy(seed)._fit_data(sample, plan=plan)` on the `_replica`, which differs from the
  user's estimator only in `n_bootstrap=0`, `simultaneous=False`, `n_jobs=1` (the walk is
  bit-identical at any thread count), the fit's causes pinned, the frozen folds cleared and a
  per-replicate memory budget. The test refits the resampled frame with `refit(_frozen_plan=...)`
  and matches every draw and SE exactly, and checks the row index against
  `run_index_bootstrap`'s for the same seed. So the own loop is a faithful replacement of
  `run_index_bootstrap` (accepted departure: the plan must ride in the payload).
- **Seeds.** Replicate indices and seeds come from `_bootstrap_design(random_state=seed)` with the
  fit's resolved seed (`engine.py:930-945`), so a stored estimator's `refit` reproduces the
  bootstrap. Payloads are built in the parent; each worker is deterministic. Verified
  bit-identical at `n_jobs` 1 and 2.
- **C6** (`result.py:606-617`): `failed > 0.01 * B` withholds every interval and the band, sets
  `bootstrap_status="bootstrap_unstable"`, keeps the Wald intervals, and the warning's text is the
  plan's C6 text with the interval named. Failures are counted with reasons
  (`_failure_reasons`, most frequent first). T-d3 has a real nonzero witness (resamples that miss
  both early cause-2 units, counted independently from the seeds).
- **BCa** (`result.py:622-631`): `bca_acceleration(estimate.influence_curve)` is
  $\sum D^3 / 6(\sum D^2)^{3/2}$, the infinitesimal-jackknife acceleration (Efron 1987), the same
  route LTMLE uses. It is not a delete-one jackknife of the full refit, and it need not be: the
  jackknife acceleration approximates exactly this functional of the empirical influence curve,
  and the TMLE's influence curve is its first-order term. It is invariant to a positive multiple
  of the curve, so the ratio estimates and their log-scale curves agree. Not silently approximate;
  the reference says where the acceleration comes from (`continuous-time-survival.md:226-228`).
- **Natural-scale percentile.** `np.quantile` interpolates linearly between the same two order
  statistics on any monotone scale, so the natural-scale and range-logit percentile limits share
  their bracketing order statistics and differ only inside that gap. The claim at
  `continuous-time-survival.md:228-230` is accurate. BCa is equally scale-free here (z0 is
  rank-based, the acceleration is multiple-invariant).
- **Labels** (`result.py:449-506`): every kind experimental, in-sample reason starting with the
  plan 8.9 sentence, cross-fitted reason citing Cai and van der Laan, band reason adding that no
  study measures the band. All tagged X6. Matches the decision.
- **Refits that read estimates only** (`_continuous_survival_refute.py:299`,
  `_simulated_confounding_continuous.py:1210`) call `_without_bootstrap()`, which keeps the plan
  and fold overrides through `copy.copy`. Good; otherwise each refutation refit would cost B + 1
  fits.
- **Memory** (`_memory.py:81-131, 513-547`): the `bootstrap` phase is the held result and draws
  plus W replicate peaks at `train_size=n`, one thread, no band, both with and without the
  switched pass; the fit refuses before any learner when that phase exceeds the budget, and the
  refusal suggests a smaller `n_jobs`. The figures in the reference reproduce.
- **Study scaffolding.** `SEED` 2026611661 and `RESAMPLING_SEED` 2026611662 occur nowhere else in
  `tests/` or `src/` (grep, including every `PILOT_SEED`); the pilot draws from
  `stream_seed(STUDY, "pilot", kind, r)` and `test_the_streams_are_disjoint` checks primary and
  pilot streams. `regenerate.pilot_refusals` reads the declared constants (`PILOT_REPLICATES`,
  `PRIMARY_REPLICATES`, `REPLICATE_CAP`, `FAILURE_BOUND`, `PLUG_IN_PASS`) and today refuses on
  four lines: both pilots short, both failure predictions above 0.10, and 14 calibration rows
  with plug-in pass below 0.90. The declared run writes the record's standard files plus
  `calibration.csv` and `targeting-readings.csv`, both in `extra_artifacts`, so `declared_run`
  commits them. The study is not imported by the registry, so 7.3's registry, descriptions,
  `EXEMPT_STUDIES` and `UNCOMMITTED_MODULES` edits are correctly absent until registration.
- **Compatibility.** New `ContinuousSurvivalResult` fields have defaults and no migration code; the
  `_READ` and refusal-text change in `data.py` is a straight edit.

## Blocking

None.

## Should fix

**S1. `plot(band="bootstrap")` refuses a fit that holds a bootstrap band, with a false message.**
`plotting/_continuous_curve.py:177-181` raises "this fit holds no bootstrap band: a continuous-time
survival fit computes the multiplier band" unconditionally. A fit with `n_bootstrap` and
`simultaneous=True` now carries `result.bootstrap_band`. Either draw it (the discrete path at
`plotting/_curves.py:666-673` shows how) or, if that is left for later, refuse only when
`result.bootstrap_band is None` and otherwise say plainly that the continuous plot does not yet
draw the bootstrap band. The `ContinuousSurvivalResult.plot` docstring (`result.py:1927`) uses
`band="bootstrap"` as its example of a value that never fits; update it too.

**S2. State that below the 1% threshold the intervals read only the refits that ran, and keep the
counts when every refit fails.**
C6 refuses conditioning above 1%; at or below it the percentile, BCa and band are computed on the
successful replicates (`result.py:588-604`, `BootstrapResult.interval` on `finite` draws). That is
the decided rule, and it is acceptable, but it happens often: in the committed pilot 13 of the 118
kept in-sample fits lost 1 or 2 of 200 refits (17 of the 27 failures), with no warning. The
reference (`continuous-time-survival.md:236-240`) and the user guide (`survival.md:707-708`) say
only what happens above 1%. Add one sentence to each: below the threshold the interval reads the
refits that fit, and `estimate.bootstrap.n_failed` / `result.bootstrap_failures` say how many did
not. Separately, when every refit fails `bootstrap` is `None` and `to_dict()["bootstrap"]` reports
`n_requested` and `n_failed` as `None` (`result.py:1862-1863`): record the counts without draws
(an empty-draws `BootstrapResult`, or two plain fields) so the record always says "B of B failed".

**S3. Narrow the replicate's `except Exception`.**
`engine.py:2267` turns every exception into a counted failure, including a programming error
(`TypeError`, `IndexError`) and `ContinuousSurvivalMemoryError`. Plan C6 counts replicates that
raise `DataError`. Below 1% a bug in a refit would be dropped silently and the interval would read
the rest. Catch `CleverlyError` (the data refusals, a lost cause, a memory refusal, a
non-convergent selector) and the numerical errors a fit can legitimately raise on a resample
(`numpy.linalg.LinAlgError`, `FloatingPointError` if raised), and let anything else propagate.
If the implementer has a reason to catch everything, write it next to the clause and in the
reference.

**S4. The per-replicate budget double-counts the result when `max_memory_bytes=None`, so "never
refuses inside a replicate" holds only for an explicit budget.**
`_replicate_budget` (`engine.py:905-917`) reads `available_memory()` *after* the fit, when the
result is already resident, and then subtracts `bootstrap_held` again. With a tight default
budget a replicate can refuse with `ContinuousSurvivalMemoryError`; every replicate then fails and
C6 withholds the bootstrap with a warning whose reason is a memory refusal. Either keep the budget
the fit's own check read (store it on the shape) or skip the subtraction when the budget was read
from the machine, and soften the sentence at `continuous-time-survival.md:471-473` and the
docstring at `engine.py:907-911` to the explicit-budget case. Two smaller omissions to state
or fix in the same edit: the payload list holds all B row indices at once (`engine.py:940-948`,
$8nB$ bytes, 0.4 GB at n = 100,000 and B = 500), which `bootstrap_held` does not count (passing
the `SeedSequence` and drawing the index in the worker removes it), and each worker process's
interpreter and imports are outside the prediction (a note suffices).

**S5. No test sees the event stratification of the replicate folds.**
Mutation F (outer folds drawn with the event code ignored, `engine.py:2208`) passes all 16 tests
of `test_continuous_survival_bootstrap.py`. The reference states the stratification
(`continuous-time-survival.md:222-223`). Add a direct `replicate_plan` check on a small index:
per event code, the unit counts across outer folds differ by at most one, and the same within each
outer fold's training units for the inner folds; confirm it fails under the mutation.

**S6. Say which scale the bootstrap band is on.**
The band is $\hat\psi \pm c^*\,\widehat{SE}$ on the identity scale (`bootstrap_band`,
`result.py:633-641`), studentized by each replicate's own (switched) SE, while this engine's
multiplier band defaults to `band_scale="logit"` and stays inside the range. The identity form
matches LTMLE's bootstrap band (`longitudinal/estimator.py:7581-7592`) and is defensible, but a
small risk's bootstrap band can cross 0 and `band_scale` does not apply to it. Add that sentence
to the reference (after `continuous-time-survival.md:231-234`); the band_scale docstring need not
change.

**S7. The summary is silent about the bootstrap.**
`_summary/_continuous_survival.py` has no bootstrap line: a bootstrap fit's `summary()` shows
neither the interval, nor its experimental label, nor a withheld status. The user guide's
preceding paragraph (`survival.md:696-697`) says a note under the summary marks the bootstrap as
experimental, and a reader will expect the same here. Either add the note (status, B, failed
refits, the label reason), or say in the new paragraph (`survival.md:701-714`) that the continuous
fit reports its bootstrap in `to_frame()` and `estimate.bootstrap` only. Check
`test_summary_coverage.py` still passes if the summary changes.

**S8. Roadmap row (d) understates why the declared run is refused.**
`docs/roadmap.md:711` names only the failure line. Today `pilot_refusals()` also refuses because
both pilots are short (120 of 400, 12 of 50) and because 14 of 18 `b1` rows pass the calibration
rule at 3,200 with plug-in probability below 0.90 (pilot bootstrap SE ratio 0.856 to 1.040, mean
0.953, tracking the Wald ratio on the same fits). At 118 fits each ratio has a Monte Carlo SD of
about 0.065, so this is not yet a finding, but the row should say the extension must settle the
calibration line as well, and `cross_fitted`'s failure refusal is an artifact of 12 draws.

## Decisions for the owner (not merge conditions)

**D1. Gate 12 rows, not 18.** The implementer reads plan 5.5's "12 rows" as a miscount of 2 arms ×
2 causes × 3 times + 6 differences. The more likely reading is the sibling convention: every
continuous-time study gates the median and upper quartile and publishes the first quartile as
measured (`continuous_survival_law.py:238-246`, `GATED` excludes `EARLY_TIME`), because the first
quartile is experimental under the share floor of 0.40 and its Wald interval under-covers. Gating
the three first-quartile rows makes a red more likely without informing any label (every bootstrap
label is experimental regardless). The first-quartile rows remain the readings (a2) wants, as
reported rows. The count does not change: `at_target_count(12) == 3_200`
(`test_continuous_survival_bootstrap_design.py:100`). Recommend 12 gated, 6 reported, in this PR
since the declaration is cheap to edit before any run.

**D2. `b2` at 3,200 rather than 1,000.** One count per record puts the reported cross-fitted cell at
3,200 replicates, about 1,640 CPU-h of the 2,240 (`regenerate.py` budget paragraph), against plan
5.5's 1,000 (about 510 CPU-h). It runs at idle priority, so this is a scheduling question: accept
the extra 1,130 CPU-h for a cell whose label cannot move, or split `b2` into its own record in the
registration follow-up.

**D3. The declared run's predicted outcome.** On the current pilot most gated rows would fail the
calibration rule (S8). If the 400-draw extension confirms ratios near 0.95 (as the Wald ratio on
the same in-sample fits suggests), the run is about 2,240 CPU-h for a red record whose labels were
experimental anyway. Worth deciding before queueing whether the extension alone (about 280 more
fits of 201, roughly 100 CPU-h) is the next step and the full run waits on its reading.

## Notes

- **N1. Accepted departures.** Own replicate loop (verified equal to `run_index_bootstrap`'s
  draws), natural-scale percentile (equal up to interpolation), identity-scale band (S6),
  `PILOT_BOOTSTRAP = 200` (the comment at `continuous_survival_bootstrap.py:73-76` is right that it
  inflates each fit's SE noise by about 5% and the mean ratio negligibly; note it does change the
  C6 threshold, 2 failures at B = 200 against 5 at B = 500, so the pilot's withheld rate is not the
  declared run's; failures cluster by sample, so the direction is unclear).
- **N2. Seeds shared between the data and the fit.** Replicate `r` draws its data with
  `default_rng(seed)` (`continuous_survival_law.py:138`) and the fit uses `random_state=seed`
  (`continuous_survival_bootstrap.py:186`), so the fit's first fold permutation reads the same
  stream as the data generator (and the pilot does the same, `..._pilot.py:4`). The bootstrap
  indices come from spawned children and are unaffected; the in-sample cell draws no fold. Harmless
  in practice, but a `stream_seed(STUDY, "fit", cell, r)` would remove the question, and the
  registered sibling uses a fixed `random_state=0`.
- **N3. Study-route settings.** `Inference(bootstrap_resampling="iid")`, which is what the engine
  does, is refused on the continuous route because it differs from `"auto"`; and there is no
  study-route `bootstrap_interval`. The user guide says BCa is on `ContinuousSurvivalTMLE`, which
  is accurate.
- **N4. A user `treatment_learner` with its own internal CV** (for example `LogisticRegressionCV`)
  splits rows, not units, inside a replicate. The default library avoids this by design; one
  sentence in the reference would close it.
- **N5. Replicate warnings are suppressed** (`engine.py:949-952`), including a non-converged walk;
  such replicates are kept. Reasonable, and the reference could say so.
- **N6. `_planned_refit`** notes that bootstrap refits are not counted (`engine.py:1084-1090`);
  fine.
- **N7. Docs text checked.** The reference section, the refusal table rows, the evidence note and
  the variance-page correction read accurately against code and `pilot-diagnosis.md` (the "140 to
  350 units at risk" range spans the variance study's 141 to 148 and the pilot's 255 to 353 rows).
  The combined-jump message and reference text are right under the current refusal and do not
  presume option B. Paragraph lengths look within six sentences, and `test_documentation_prose.py` passes on the
  committed ledger, so no prose finding is unjudged; the S2, S6, S7 and S8 edits need a ledger
  refresh (`python -m tests.prose --update`).
