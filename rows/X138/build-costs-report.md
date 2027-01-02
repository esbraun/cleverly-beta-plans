# X138 timing gate

**Open question.** Do the frozen prices still apply after X373 changed the work inside the timer? Step 0 stops here under the build brief.

The default learners and their fitting algorithms are unchanged. The timer in `probes/p02c_calibrate.py:783–787` starts inside the outer thread limit and encloses `fit_learner`. That call enters a second limit at `src/cleverly/learners/_fitting.py:826`. Cross-fitting is outside this measurement.

At 45645f68, `_threads.py:347,369` called `controller.limit` on entry and again on exit. Both calls took a snapshot. X373 (18d0c8cbc) replaced the second snapshot with direct restoration. At BASE, `_threads.py:380,446` reads each pool on entry and restores it without rereading it on exit.

The isolated nested block in `evidence/costs/check_threads.py` reproduced this with threadpoolctl 3.8.0 and no torch. Each of two OpenBLAS pools and one OpenMP pool went from two reads to one. Write counts stayed the same. The check establishes a change in timed overhead. It does not measure its size or establish that a price would fail.

No library changes, study draws or later steps.

## Repair after the review, on f0ab4206ab

**Timing question resolved.** The reviewer measured a whole no-op fit_learner call under follow_threads at 0.005–0.007 ms CPU on both 45645f68 and 283c6af0. The inner limit reads each pool once instead of twice. Overhead was at most 0.01 ms on both, against about 30 ms for the shortest calibration fit. The frozen prices still apply.

### Independent reading of b5160acf..f0ab4206

- Finding 1, arithmetic clear. At 1 and 2 threads both boosting tasks use the respective fits. At 3 and 8 both seconds equal the two-thread values and the flag is true. Lasso classification holds both at 1 and flags 2, 3 and 8. Lasso regression remains unpriced. None uses the OpenMP count capped by the CPU share for boosting and one for lasso. With eight available and two jobs the probe got 4 and 1. Only per-fit times stay fixed. The number of fits that can run together can still fall. See evidence/costs/thread_review.py and thread_review.txt.
- Finding 3, partial-price header clear. The point is an estimate of the priced part. A factor of three is no bound. The numeric tests kept their tolerances and interpolation checks. The four-thread expected values changed with the rule. The new header assertion in f0ab4206 adds a wording check. No test got weaker. One existing test name still says CPU scales.
- Text was not fully clear. The measured maximum need not be the last count that passed. Extra threads can increase CPU but that is no guarantee. The row and display docstrings called multi-thread CPU single-thread. A combined warning still treated a low estimate as a minimum.

### Finding 2 and fit routes

The added check must decide before it asks a learner for parameters. The plan needs the output of some callbacks to know the folds, columns or targets. Its count record cannot supply those outputs to the fit in call order. An unknown object can hide a hook even if the object itself is not callable. The screen therefore skips the extra plan for the entire call in these cases. It never copies a callback or rewinds it. A separate planned_fits request can still run it.

| Entry | User code and disposition |
| --- | --- |
| TMLE.fit and _fit_levels, including DRTMLE and AdaptiveIPTW | Screen rules, intervention densities, policy maps, fitted rules and tuners, MSM design and weights, bases, known mechanisms, split objects and all learners including reduced regressions. |
| RieszTMLE and RieszLTMLE via inherited fits | Also screen supplied representers and dictionary functions. |
| CTMLE via TMLE | Reuse the search plan present with empty prices, including candidates and their hooks. No second learner inspection. |
| EPEstimator.fit | Screen the inner TMLE settings, bases, sieve and final learner. |
| DoseResponseTMLE.fit and MediationTMLE.fit | Screen curve and data declarations and all outcome, density, treatment, intermediate, mediated and pseudo-outcome learners. |
| LTMLE, SDR and SurvivalDRTMLE via _SequentialEstimator.fit | Screen visit rules, intervention densities, shifts and tuners, MSM, mechanisms, node, joint and reduced learners. |
| IPSI.fit and its parent | Screen once on entry including incremental settings. The parent stays nested. |
| SequentialGComputation, SequentialIPW and ParametricGFormula via the sequential fit | Screen regimen functions and the applicable outcome, mechanism and covariate learners. |
| BlipProjection.fit | Screen weights by visit, features and learners. |
| StructuralNestedMean.fit | Static treatment coding is internal. An unset regression slot falls back to outcome. Screen all learner hooks. |
| SurvivalCTMLE via LTMLE | Reuse the serial selection plan including hazard learner inspection. |
| ContinuousSurvivalTMLE and ContinuousLongitudinalTMLE, fit and fit_data | Reuse the serial walk plan, including arm or visit rules and treatment, hazard, visit, censoring and continuation learners. |
| rank_exposures and fit_trial_effect | Screen the full arguments, including the candidate estimator, trial model settings, source learner, split and working basis. |

A split plan holds assignments and provenance. A learner can also contain its own splitter. The screen follows nested settings, library entries and pipelines before get_params, cloning or CV inspection. Ordinary data arrays and frames are leaves. Search and serial entries can already run user code with empty prices. This repair preserves those calls. Refits, worker tasks and nested calls keep the existing mark.

### Evidence

- tests/unit/test_cost_callbacks.py compares each entry with the same seeded fit under empty prices. The classifier logs parameter requests and array inputs across clones and uses the count to set its penalty. Tests compare call order, exact result frames including intervals and labels, emitted and recorded warnings, and Python and NumPy random state. Separate witnesses vary rules, a density, MSM design and weights and blip weights with call count.
- Restoring BASE by running the new module against its source gave 26 failures and four passes on the 30 cases selected. The 20 ordinary learner routes, MSM weight and design, LTMLE and SDR visit rules, blip weights and the CV cache exposed the mutation. Point rule and density and the two collaborative controls already agreed. Continuous-time entries use existing plans and were checked for parity on the repair. See mutation.txt.
- All 22 reported cases passed with their original assertions. The 17 traced peaks still include the whole call. The custom learners in those and the Riesz cache case skip the extra plan. Separate built-in cases require matching point counts and Riesz stage counts including the budget. No existing test was edited.
- No estimate, threshold, support rule, seed, study cell or price changed. No study was run.

Median CPU ms inside check / whole fit, one warmup then three fits per cell, five folds and explicit fast learners with optional slots unset. The check time includes the screen. The timings measure work inside the check directly. Machine load varied, so differences across runs do not establish a speedup. See fit_check_time.py, before.txt and after.txt.

| Rows | Engine | BASE | Repair |
| ---: | --- | ---: | ---: |
| 200 | TMLE | 11.276 / 112.293 | 9.484 / 71.047 |
| 200 | LTMLE | 14.019 / 165.532 | 11.092 / 128.367 |
| 200 | SDR | 13.071 / 277.405 | 11.71 / 181.625 |
| 200 | IPSI | 20.666 / 302.678 | 21.754 / 284.803 |
| 200 | BlipProjection | 29.769 / 367.877 | 26.134 / 374.416 |
| 10000 | TMLE | 12.328 / 800.093 | 18.944 / 801.846 |
| 10000 | LTMLE | 102.245 / 1215.057 | 69.949 / 778.295 |
| 10000 | SDR | 106.574 / 1543.068 | 75.461 / 1017.307 |
| 10000 | IPSI | 107.576 / 1617.496 | 64.519 / 1305.961 |
| 10000 | BlipProjection | 151.069 / 2568.098 | 130.189 / 2521.623 |

### Files and checks

- src/cleverly/_cost_check.py:285,355,384 screens inputs, isolates the preview and reuses existing checks. Both decorators supply arguments. src/cleverly/_planned_fits.py:807 keeps CV inspection local to the preview.
- tests/unit/test_cost_callbacks.py:214,242,346,371 covers entry points, declarations and two memory checks. No new wording test.
- docs/user-guide/run-time-and-memory.md:99, methods-learners.md:56 and longitudinal-estimators.md:41 explain silent routes. docs/technical-reference/nuisance-learners.md:234 and src/cleverly/learners/_cost.py:548,888,1078 clarify the cap and low estimate. No change to the warning threshold.
- pytest -q test_cost_callbacks.py gave 34 passed and the added Riesz budget case passed separately. The regression subset gave 51 passed including 13 default-warning and 16 learner cases. The broader run passed 59 tests before I stopped the worker bootstrap. The follow-up cost, search and deferred-array selection gave 73 passed, 20 deselected. Counts overlap.
- The search returned 368 unit files including incidental mentions. See evidence/costs/inventory.txt, nearest.txt and deferred.txt. I exceeded the approximate 20 CPU-minute allowance. I cut the broad run and did not complete the worker checks, continuous survival cost, ranking, planned fits or the full structural and memory modules.
- CLEVERLY_TEST_TIER=static pytest -q tests/unit reached 99%. The log and collection order identify two failures in test_red_cell_ledger.py for continuous-time-longitudinal. Both hook tests read longitudinal-rows.csv.gz and secondary-rows.csv.gz, absent here, at BASE and on main. One lean-size skip. Five further static cases passed on resumption. I stopped with 71 cases left in study_seed_roots, support_registry_layout, test_tiers and user_guide_navigation. No other observed failure in the final test selection needed a BASE comparison.
- ruff check and ruff format --check excluding tests/canonical passed, 3,492 files formatted. mypy reported success in 418 source files. After the documentation edits the changed files passed Ruff and git diff --check. The prose check ran on four pages. No full documentation build or repeat of the static tier after the text edits.
- python -m tests.docs_impact --worktree against origin/main also picked up the earlier assessment change and requested refutation.md. Against the requested --base f0ab4206ab it returned PASS.

### Checks on landing

Commit a87c14f0 on `codex/x138-costs`. 386 tests pass: the new module, the cost modules, and the files of the 22 old failures. Ruff and mypy are clean. Static tier on the lean Windows checkout: 12,466 passed and the 15 failures that this checkout always gives. Not run: the other files of the broad search.
