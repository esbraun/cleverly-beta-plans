# X136 plan review 7: section 12.3, B3 (point-fit memory preflight, A4)

Reviewed: `rows/X136/plan.md` rev 7, section 12.3. I also read sections 1, 2, 11 and 12.2 for
context. Code: worktree `/home/user/x136-b2`, main `85c8b395`. Records:
`rows/X136/A4-calibration/*.json`. I added two small tracemalloc probes of my own (scratch, not
kept), run on `TMLE.fit` with prepared `CausalData`, L0-like learners on five columns, and
`n_jobs=1`.

## Verdict: amend, then implement

The gap is real and worth closing. The plan reuses `check_memory_budget` and keeps learner memory
out of the count, and both are sound starting points. The amendments below are still needed
before implementation:

- **Where the guard runs.** As written it would run inside nested refits. Those refits catch
  exceptions, so a refusal there would silently change results (finding 1).
- **The formula.** One training gather per job misses several terms that set the measured peak:
  the missingness and intermediate designs, the band buffer, the n-vectors, the `/dev/shm`
  copies, and the bootstrap and jackknife workers (findings 2 and 3).
- **Scope.** Scope by "shares `fit_nuisances`" covers engines whose peak lies elsewhere. Removing
  the base-class refusal would also un-refuse those engines without guarding them (finding 4).

None of this needs a rework: each amendment is concrete, and the longitudinal guard already has
most of the pieces (`band_bytes`, `training_rows`, `WORKER_BYTES`, the outermost-only gate, its
own error class, and a preview).

## Findings

### 1. Blocker: the guard must run once, at the outermost fit, never in a nested refit

The plan says "every point fit runs `check_memory_budget` … before any learner" but names no
call site. It puts the formula in `_nuisance.py`, and the refusal it replaces sits in
`TMLE._resolve_estimands_for_data` (`tmle.py:5514`), which runs from
`_preflight_fit_configuration`. Each obvious site causes a problem:

- **Jackknife refits.** `_preflight_fit_configuration` runs on every `refit`, because `refit`
  calls `_fit_single`, which calls `_single_preflight`. The cluster jackknife (`tmle.py:5146-5163`)
  runs `refitter.refit(data.subset(keep))` under `map_parallel(..., n_jobs=self.n_jobs)` and
  catches `except Exception`. An available-memory refusal in one worker, made while its siblings
  hold memory, becomes a failed refit. The estimate then withholds its interval (status
  `jackknife_refit_plugin`). The replicate refit variance (`tmle.py:~5265`) works the same way,
  and so do the refuters (`validation/refute.py:3986-3992`, `6753-6756`, `7426-7441`) and the
  learner-assessment refits.
- **Bootstrap replicates.** If the check sits in `fit_nuisances` or `_nuisances`, it also runs
  in every bootstrap replicate (`_bootstrap_point_estimates` calls `_nuisances`). `_run_draws`
  (`inference/bootstrap.py:879-885`) turns any exception into a dropped replicate.
- **Machine-dependent answers.** `_refit_configuration_refusal` (`tmle.py:5632`) feeds
  `assessment.replayability` (`assessment.py:2720`) and `_learner_assessment.py:1286`, `1904`.
  `planned_fits` also runs the preflight. With budget `None`, the replay slot and planned fits
  would depend on how much memory is free at assessment time.

So "Study moved: none (a refusal before fitting moves no result)" is true only if the guard never
runs in a nested fit. The docs promise this too ("The limit changes how a fit runs, never the
number it returns").

**Amendment.**

- Call the guard from one place: `TMLE._fit_prepared` (the single entry of `fit` and
  `_fit_levels`).
  - Run it after the configuration refusals and the fold draw: pass a flag into the first
    `_fit_single` (or `_prepare_shared` with an intermediate), and make it the last preflight step
    before `_nuisances`, as the longitudinal `_preflight` does (`longitudinal/estimator.py:8584`).
  - `refit`, `_bootstrap_point_estimates`, jackknife and replicate refits, the design passes of
    `two_phase`, and `_refit_configuration_refusal` never run it.
- Keep the memory check out of `_preflight_fit_configuration`, so replay and assessment stay
  machine-independent.
- Make the prediction a whole-call figure that includes the nested concurrency instead
  (finding 3).
- `planned_fits` shows the prediction as a preview line, the way `_memory_guard.preview_note`
  does. It does not refuse.

### 2. Major: the formula misses terms that set the measured peak, and it sits below every record

**One gather sits below every record.** One gather of the largest training fold is
`8 * fold_rows * width`. At 100k it is 256 MB, or 0.90 designs. The `n_jobs=1` records read 0.913
to 0.929 (30k), 1.046 to 1.068 (100k, two records) and 0.943 to 0.946 (300k). So the bare
prediction is 2-15% *below* every record, not "within 1.5 above". My tracemalloc probe of a
20,000 x 400 binary fit reads 1.08 to 1.11 designs against 0.90.

Terms that are missing, each checked in code or measured:

| term | evidence | size |
| --- | --- | --- |
| Missingness design: with `delta=`, `data.missingness_design()` / `treatment_design(missing_as=)` is a whole `[A, W]` ndarray, held through its fold loop (`_nuisance.py:3212-3232`). The intermediate step does the same (`:3250-3265`). | probe at 20,000 x 400, `delta`: **1.97 designs** (base 1.08) | +1 design |
| Simultaneous band: `multiplier._two_point_statistics` allocates `block x n` (`multiplier.py:783`) plus multiplier bits | probe: the peak is about 61 MB at n = 20,000 for p = 10, 60 and 200 alike (34, 6.2 and 1.9 "designs"), and 72 MB at 60,000 x 60. The snapshot puts 33 MB in the buffer and 17 MB in the multiplier words. The longitudinal guard already counts this as `band_bytes = 2 * _block_size(n, B) * 8n` (`_memory_guard.py:1752`). | about 64 MiB for 16k ≤ n ≤ 1M, `64 n` bytes above that |
| In-sample (`cross_fit=False`): the training gather is n rows, and each predict design is built whole (`_design_rows(design, None)`) | probe: 1.14 designs | 1.0 instead of 0.9 |
| Per-key n-vectors: `results` holds every fold's predictions, and then `out` is filled (`_nuisance.py:1625-1650`), so 2 x keys x 8n. The kept per-repeat estimates and nuisances add repeats x estimates x 8n (the guide's "5 splits, 5 estimates, 100,000 rows take 20 MB"). | dominate when p is small, or with many arms, policies or MSM doses | `c x 8n`, with c counted from keys and repeats |
| Vector treatment: `counterfactual_rows` and `_mechanism_designs` return *whole* designs (`causal_data.py:1783`, `_nuisance.py:2523-2525`) | code | +1 design per key |
| Learned rule / EP: `data.subset(rows)` per fold (`interventions/_rule_learners.py:387`, `657`) | code | +0.9 design |
| Continuous treatment: the binned density's long table (`learners/density.py:_density_checks`) | already guarded, see finding 5 | n_train x bins records |

**Amendment.** Write the prediction as the max over phases, not as one term:

- `nuisance phase = held + k x gather + shared + workers + c_vec x 8n`
  - `held` is 1 design while a whole-`[A, W]` mechanism design is live (delta or intermediate).
  - `gather = 8 x train_rows x width`. `train_rows` comes from the longitudinal
    `training_rows` (n(F-1)/F), or is `n` in sample or with clusters, whose folds are unequal.
    `width` is the larger of the outcome width (`[A | (Z) | W]`, or `W` with `outcome_by_arm`)
    and the `mechanism_covariates` width.
  - `shared` and `workers` are defined in finding 3.
- `band phase = band_bytes + c_vec x 8n`
- `MARGIN x max(...)`, with `MARGIN` and `FACTOR` read off the records the way the longitudinal
  guard does (`MARGIN = 1.35`, `FACTOR` = the largest margined ratio).

Move `band_bytes`, `training_rows` and `WORKER_BYTES` to a shared module (for example
`utils/memory.py` or `estimators/_memory.py`) rather than copy them. Compositions with a
design-sized term the formula does not model stay out of scope (finding 4): vector treatment,
learned rule, CTMLE, Riesz, and DRTMLE with `evaluation=` or the foldwise inner designs.

### 3. Major: `n_jobs > 1`, bootstrap and jackknife terms; calibrate on more than one cell

**What explains 7.74 designs at `n_jobs=4`** (`point_tmle-R0-j4.json`, tree PSS, 2,205 MB above
data):

| part | MB | designs |
| --- | ---: | ---: |
| 4 concurrent gathers, 4 x 0.9 x 284.8 | 1,025 | 3.6 |
| W memory-mapped once in `/dev/shm` (`shm_peak_growth` 284.0 MB) | 284 | 1.0 |
| 4 loky worker interpreters (cleverly, numpy, scikit-learn imported), 224 MB each | 896 | 3.1 |

The worker figure matches the longitudinal `WORKER_BYTES = 251,658,240` (240 MiB) to within 10%.
With `WORKER_BYTES` the prediction is 2,316 MB, about 1.05 x the measurement.

So "one gather per concurrent job" bounds the gather part. It does not bound the cell without the
per-worker constant, and that constant is byte-sized, not design-sized. The plan's "per-worker
constant (measured …) with its source cell" would be fitted to this same single cell, which is
circular.

Other parallel terms the plan does not have:

- **Shared copies are not always one design.** With `delta=` (or an intermediate), the parent
  holds the whole `[A, W]` ndarray. joblib dumps it to `/dev/shm` (one more design), and dumps W
  again through the counterfactual `RowDesign`s of `_mechanism_designs`. That makes 3 designs
  where the plan has 1.
- **Bootstrap.** `run_bootstrap` maps replicates with `n_jobs` (`bootstrap.py:891`). Each
  replicate builds a resampled `CausalData` (about 1 design of covariates) and refits. Inside a
  loky worker, joblib's nested backend is threading at the first level
  (`joblib/_parallel_backends.py:208-219`). So each replicate's fold fits can run
  `min(j, F)` gathers at once. The term is `min(j, B) x (data copy + min(j, F) x gather)` plus
  workers. This mirrors `refuse_continuous_msm_memory`'s `concurrent_replicates`.
- **Cluster jackknife.** `min(j, G) x (data.subset copy + one gather)`; the refitter sets
  `n_jobs=1`.
- **Effective jobs.** `k = min(effective_n_jobs(resolve_n_jobs(n_jobs)), n_folds)`, and 1 in
  sample.
- **Threading backend.** Under `joblib.parallel_config(backend="threading")`, which A3's docs
  recommend for memory, `shared` and `workers` are zero. Read the active backend instead of
  assuming loky.

**Amendment.** Add the shared, bootstrap and jackknife terms. Reuse `WORKER_BYTES` (and
`HELPER_BYTES` if it applies). Calibrate against at least: the six existing records, a 300k
`n_jobs=4` cell, an `n_jobs=2` cell, a delta cell at `n_jobs=1` and `n_jobs=4`, and one bootstrap
cell (B = 4, `n_jobs=4`). Generate the constants from the records with a script, and have a test
check the literals, as `tests/diagnostics/x106_j2d_memory/generate.py` does.

### 4. Major: scope, named from the registry and the code

Every point engine reaches `_nuisance.fit_nuisances` through `TMLE._fit_nuisances`
(`tmle.py:7421`): `TMLE`, and its subclasses `DRTMLE`, `CTMLE`, `AdaptiveIPTW` and `RieszTMLE`
(`study._point_engine`, `study.py:9263-9320`). So does `DoseResponseTMLE` (`dose_response.py:1642`).
Mediation uses its own `_mediation_nuisance.fit_nuisances`.

Sharing the function does not bound the peak, because several engines allocate whole designs
outside it:

- **CTMLE.** The outcome-adaptive path builds `treatment_design()` plus one
  `counterfactual_design` per arm (`ctmle.py:3980-3981`). The selection base builds
  `treatment_design()` per selection fold (`:5346`). Each candidate builds a covariate-subset
  design (`:4554`).
- **RieszTMLE direct.** Builds `np.hstack([covariates, dose])` per level, all held in a dict
  (`riesz/direct.py:125`, `:180`).
- **DRTMLE.** With `evaluation=` it builds whole companion designs (`_nuisance.py:3339-3342`).
  The foldwise route adds `fit_inner_designs`.
- **AdaptiveIPTW.** `fit_outcome=False` keeps it within the formula, but it refuses the keyword
  at method and engine level (`methods.py:2723`, `iptw.py:390`).
- **The base-class refusal.** The refusal the plan replaces is in the *base*
  `_resolve_estimands_for_data`, which CTMLE (`ctmle.py:4326`), DRTMLE (`drtmle.py:1719`) and
  Riesz (`riesz/engine.py:272`) call through `super()`. Deleting it un-refuses those engines at
  engine level. `CollaborativeTMLEMethod` has no method-level refusal, so through the study a
  CTMLE fit would accept `max_memory_bytes=` and guard nothing. That breaks "refuse what you do
  not do".

Point routes and what each should do:

| route (study method name / engine) | after B3 |
| --- | --- |
| `tmle` / `TMLE`, scalar binary or categorical treatment, cross-fitted or in-sample, `repeats`, fold targeting / CV-TMLE, strata, clusters, `delta=`, `intermediate=`, `n_bootstrap`, jackknife | guarded, with the terms of findings 2 and 3 |
| `tmle` with a continuous-dose MSM | guarded: the MSM term plus this one (finding 5) |
| `tmle` with a continuous treatment (density route) or a policy | guarded for the gathers. The density table keeps its own check, which must read the budget (finding 5). |
| `tmle` with a vector treatment, or `learned_rule=` | refuse an explicit budget, naming the composition. The always-on arm is skipped. |
| `drtmle` / `DRTMLE` without `evaluation=` and not foldwise | guarded once one measured cell confirms it. Otherwise it keeps refusing. |
| `collaborative_tmle` / `CTMLE` | keeps refusing. Update the oat-table text at `ctmle.py:875-878`. |
| `riesz_tmle` / `RieszTMLE`, `ep` / EP, `adaptive_iptw` / `AdaptiveIPTW`, `atmle` (runtime field unread, `ATMLE_FIELDS`) | keep refusing, unchanged |
| `DoseResponseTMLE` (own guard, fixed `NODE_MEMORY_BUDGET` default, `DataError`), mediation (no keyword) | unchanged. Do not put the new check inside `fit_nuisances`, or the dose-response fit would get two guards with different defaults. |

**Amendment.**

- Put a class attribute on `TMLE`, for example `_point_memory_guard: ClassVar[bool] = True`,
  set to `False` on `CTMLE`, `RieszTMLE` and `AdaptiveIPTW`, as the longitudinal
  `_check_memory` does.
- `_resolve_estimands_for_data` keeps refusing an explicit budget when the flag is false or the
  composition is out of scope, with `memory_budget_refusal(<that engine or composition>)`.
- Replace the plan's scope sentence with the table above.

### 5. Major: composing with the continuous-MSM guard and the density table check

"A continuous-MSM fit runs both checks (the larger binds)" undercounts. The outcome fold loop
fills the MSM's per-dose predictions (the `results` list, then `out`) while later folds still
hold their training gather. At `n_jobs > 1`, workers and gathers are live while the parent
receives predictions. So the phases overlap, and the safe composition is the sum within the
nuisance phase.

Two refusals with different texts, from two predictions of one fit, also read badly.

The binned-density check (`density.py:_density_checks`, `:245`) reads `available_memory()` and
ignores `max_memory_bytes`. On a continuous-treatment point fit, an explicit budget above the
free memory would pass the new guard and then be refused by the density check. That check never
mentions the keyword, and the new refusal's advice ("Pass max_memory_bytes=…") would not work.

**Amendment.**

- Add `continuous_msm_memory(...) x copies` to the point prediction as one term, and raise one
  refusal that names both parts. Keep `refuse_continuous_msm_memory` as the term's source, not as
  a second check.
- Thread the budget into `_density_checks`, as `retained` already is, or state in the refusal
  and the docs that the density table reads free memory only.

### 6. Major: the open questions

**(a) Always-on (budget = available memory).** Recommend **yes**, under three conditions:

1. Finding 1: outermost fit only.
2. Finding 2: the prediction is a margined upper bound of the library's own arrays. A refusal
   then means "even the library's arrays do not fit", and such a fit would swap or be killed
   anyway.
3. `max_memory_bytes=` stays the escape hatch, as the existing refusal says.

This matches the MSM, longitudinal and survival guards, and the guide's "they stop with an error
when that is more than the memory the machine has free". It also makes the point fit stop being
the one common route that refuses the keyword.

Residual risk: `MemAvailable` undercounts reclaimable memory on some hosts, such as a ZFS ARC.
State it in the guide paragraph.

**(b) A learner allowance.** Recommend **no** for user learners, as the plan says. That is
consistent with the guide's "A learner's own working memory is not counted"
(`run-time-and-memory.md:237-238`) and with the MSM guard.

The default library is different: the library builds it, and the longitudinal guard already
counts it on its density route (`LEARNER_ALLOWANCE`). Measure one default-library cell
(100k x 100, `n_jobs=1`). Report its ratio to the prediction in the PR body and in the technical
reference, and add an allowance only if that ratio exceeds 2. The default path's run time is
already flagged by the cost check, so this does not block the merge.

Is the guard useful while it excludes learner memory? Only partly. It refuses near-hopeless fits,
and it stops refusing `max_memory_bytes=` on the main route. Most of its value is in *stating*
the cost, so add the `planned_fits` preview line (finding 1).

### 7. Minor: error class and refusal text

`check_memory_budget`'s sentence says "The prediction may exceed the true peak by up to a factor
of …". With learners excluded, the prediction can also fall far *below* a fit's true peak. The
function has no slot for the learner sentence the plan says the refusal names.

Section 2's A4 note (review findings 5 and 7) asked for an own error class. 12.3 drops it without
a reason.

**Amendment.** Add `PointMemoryError(MethodConfigurationError)` with `predicted` and `budget`,
like `LongitudinalMemoryError`, or generalize one shared memory error. Give it a `LEARNERS`-style
sentence shared by the refusal and the preview: "counts the arrays the fit holds; a learner's own
working memory, the default library's included, is not counted, so a fit that passes can still
run out of memory". Keep `RefusalReason.INVALID_DECLARATION`, for consistency with the other
guards.

### 8. Major: tests

The proposed bound test fails as specified. At 20,000 x 50 the design is about 8 MB, while the
band phase alone traces about 61 MB (finding 2). A one-gather prediction is about 7 times below
the peak, not within 1.5 above it. Replace it with the following:

- **Bound, per composition, wide p.** Traced peak ≤ prediction ≤ `FACTOR` x traced peak on
  20,000 x 400 cells (design ≥ band): binary; three arms; in sample; `delta=`; `intermediate=`;
  `repeats=2`; strata; clusters. Add one narrow cell (20,000 x 10) where the band and n-vector
  terms set the peak.
- **Nonzero witness that the guard runs before any learner.** A counting learner as outcome,
  treatment *and* missingness learner sees zero fits when the budget is one byte below the
  prediction. The same fit at one byte above the prediction fits. The pair shows the comparison
  is the one the refusal states.
- **Deliberate-mutation controls on the formula.** Hard-code golden predictions for a fixed set
  of counts, computed by hand in the test. Then monkeypatch mutants and assert that each one
  breaks a golden value *or* the wide-p bound:
  - drop the `held` (delta) term: the delta cell's traced 1.97 designs exceeds the prediction;
  - use `fold_rows` = n / F instead of the training rows;
  - drop the `k` multiplier;
  - drop `band_bytes`: the narrow cell fails;
  - drop the shared copy at `j > 1`.
- **Exactly once, outermost only.** Count calls of the check: one per `fit` (and one per
  `_fit_levels`). Zero from `refit`, `_bootstrap_point_estimates`, the jackknife and replicate
  refits, `_refit_configuration_refusal` and `planned_fits`. With `available_memory` patched
  low *after* the outer check, a jackknife or bootstrap fit returns the same intervals as
  unpatched, which catches the swallowed-refusal path.
- **Budget threading.** `max_memory_bytes=` above the free memory lets a continuous-treatment fit
  through the density check (or the documented refusal says it does not). A continuous-MSM fit
  raises one refusal whose prediction is the sum.
- **Scope.** Engine-level `CTMLE(max_memory_bytes=…)`, `RieszTMLE`, `AdaptiveIPTW`, a
  vector-treatment `TMLE` and a learned-rule `TMLE` still refuse, each by name.
  `CollaborativeTMLEMethod` through the study refuses.
- **Where available memory is unreadable.** With `available_memory()` patched to `None`, nothing
  is checked; with it patched low, the fit refuses. Both are in the plan; keep them.

Tier: library (`every`). The new module joins `tests/docs_map.py`. Use `tracemalloc`, not RSS, so
the test is stable across library versions.

### 9. Minor: docs and refusal text to update

- `docs/user-guide/run-time-and-memory.md`, "Set a memory limit":
  - it says "Three kinds of fit"; add the point-treatment fit;
  - add a table row stating what the check counts, the terms of finding 2, and that the density
    table and learners are outside it;
  - update "Every other fit refuses the keyword" to name the point engines that still refuse.
- `docs/user-guide/settings.md:159`. The `max_memory_bytes` row says that on a point treatment
  only a continuous-dose model reads it.
- `memory_budget_refusal` (`methods.py:1547-1556`) lists the guarded fits. Add "TMLE and DR-TMLE
  point fits (scalar treatments)". Check that every remaining caller's sentence still reads true:
  "The EP learner runs no memory guard", the CTMLE text at `ctmle.py:877`.
- A "Memory" section in the point-TMLE technical reference, matching
  `longitudinal-tmle.md#memory`: the formula, `MARGIN`, `FACTOR`, the calibration cells and the
  records' location (`rows/X136/A4-calibration/`). Section 12.3 still points to `/tmp/x136c/pt`.
- Run `python -m tests.docs_impact --worktree` and `nox -s docs`.

### 10. Minor: results and provenance

With finding 1's placement, no result moves. The check reads `available_memory()` and draws no
random number, so seeds and fold draws are unchanged. "Study moved: none" then holds, and no
`provenance-revisions.md` row is needed. State that the check consumes no RNG and that it sits
outside `_preflight_fit_configuration`, which is what keeps replayability deterministic.

### 11. Nit

- **Calibration table.** The 100k `n_jobs=1` figure is 1.05 to 1.07 designs across two records
  (`point_tmle-n100000`, `point_tmle-R0`), not one number. All `n_jobs=1` records are RSS, and
  the `n_jobs=4` record is PSS over the tree. Say so in the table.
- **Persistent loky workers.** In a warm session the workers from an earlier fit already lower
  `MemAvailable`, so the worker term counts them twice. This is conservative; state it.
- **Signature.** `point_fit_memory(n_rows, width, n_jobs, fold_rows)` needs more inputs: the
  key count, repeats, `n_bootstrap`, cluster count, delta and intermediate flags, the backend,
  and band on or off. Pass a small frozen counts record, like the longitudinal `FitCounts`.
