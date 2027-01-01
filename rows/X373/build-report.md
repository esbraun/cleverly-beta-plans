# X373 build

## Open questions and limits

**Timing block. Do not ship.** The final no-torch lower endpoint was +39.31%, above the 2% gate. The first run before moving worker creation cleared at −11.82%. Both used the prescribed probe alone. The measurements disagree, and the cause is unresolved. Does the slowdown persist on quiet dedicated hardware? Reproduce with `python probes/wheel.py base tmle` from the row with both checkout roots supplied. Keep the gate unchanged. No further implementation changes after the block.

**Google check outstanding.** See runner-brief-memory.md. The continuous-survival memory module was still tracing fits after ten minutes in its group. Eight deterministic shards cover the complete module. A build-only failure blocks acceptance. No study is requested. Independent review remains due.
A loaded outer block cost 2.126 ms here, well above the review's 0.65 ms.

## Scope and departures

- Library ab7b9df6ae9d323ca24831803b1a2ad1e06a211b is exactly the rev 2 anchor. Plans 978f7b92b8522493ec5b774d5251f36a03acfe9d includes the second review. No intervening merged rows or unexplained counts.
- Rule 6 agrees with the review. Read torch on the owner before native writes, reset it on divergence, always apply native targets. Otherwise an equal nested request hides an explicit MKL count.
- No change to estimators, seeds, floors, labels, studies, interval rules, warning policy, serialization, CatBoost or LightGBM. A learner that uses the count can change predictions and downstream inference.
- No new test module or tier. Existing learner area and 1,500-second unit budget apply. Release bullet drafted separately because published notes require a merged pull request.
- An initial unpinned torch install resolved GPU dependencies. I stopped it and installed the CPU wheel explicitly. A scoped plans status also triggered a 193-byte lazy Git fetch from the clone origin after checkout.
- Used the locked docs extra after the development environment lacked myst-nb. Ran Sphinx directly offline with warnings fatal. Scoped docs impact to the changed trees. No installation of the library, publication, push or CI run.
- The three ordered pairs ran with one pytest process each. Joblib starts its own trackers and workers. During the comparison two comparison processes overlapped the torch run while its loky pool was still resident, exceeding three resident processes. The timing run was isolated.

## Files

- src/cleverly/learners/_threads.py:157,173,219,249 sample completed torch, pin ordered handles, defer refresh and reset child state under both locks.
- src/cleverly/learners/_threads.py:314,357,403,455 sample and repair the fresh-thread default, stage native and torch counts by scope, roll back entry, retry restoration and retire entries on failure.
- src/cleverly/utils/parallel.py:30 owns the fresh worker. The first implementation created it in the limiter, which failed the static worker-routing guard. Moved creation to the existing worker module without changing the guard. Only torch getter and setter calls run there. Routing them as fit tasks would re-enter the locked limiter.
- src/cleverly/learners/torch/_core.py:190 delegates the existing adapter to the inherited block. Training and random generators unchanged.
- docs/user-guide/run-time-and-memory.md:273 and docs/architecture-invariants.md:1144 describe import timing, worker reuse, shared conflicts and restoration limits. Both library docstrings updated.
- tests/canonical/recorded-before.md:223 and docs/technical-reference/method-evidence/deep-ltmle-stack.md:8 preserve X337 and add X373.

## Tests and mutations

Tests below are under tests/unit. The mutations ran separately in memory and were removed after each assertion. Other checks are direct controls.

| Witness | Fault | Result |
| --- | --- | --- |
| test_thread_limit.py:495 hidden_count | suppress outer setter at visible equality | failed, MKL 4 instead of 1 |
| first_use | sample raw OpenMP before initialization | failed, restored 6 instead of 4 |
| default_repaired | omit helper repair | failed, fresh thread 1 instead of 4 |
| writer | ignore divergence at equal nesting | failed, hidden count 4 instead of 1 |
| atomic_selection | drop state lock on acquire | failed at discovery |
| local_roots | treat OpenMP as shared | failed overlapping workers |
| readiness | admit partial torch | failed before import completed |
| test_thread_limit.py:587 onward | inject startup, read and setter failures, before and after writes, permanent startup failure | recovered transient counts, raised first error, retained secondary failure and body context |
| test_threads_per_fit.py:781,797 | process-only fake replaced, freeze discovery for negative control | BASE missed ATE .42256157 at .40833727. Build and refresh match forced 2 including variance, interval, full curve, support and warnings |
| test_threads_per_fit.py:837,873,934 | all handles by path, reused worker, nested fit, thrown learner, lazy import and writer | passed. First lazy fold 4, remaining folds 1. Preimport all 1 |
| test_torch_core.py:789 | real MKL, nesting, both overlap orders, fresh threads, five threaded fits and training bits | passed |

The shared controller spies now expose handles. The simulated child uses fake pools so inherited counts cannot leak into later tests. The ordinary adapter fake now models local OpenMP, hidden MKL and a default consumed on first use. Existing assertions on repeated native writes and restoration remain.

## Bit comparisons

- Five folds, seed 0, shift .04. BASE late torch at limit 1 gave .40833727 versus .46498072 with refresh. The build gave .46498072 both ways. The limit-2 witness above is separate.
- routes.py on BASE, build and late stub produced identical 4,321-byte outputs, SHA-256 45bdb2b4276efcef023c6c93932a6648748c3a4d8424ff0c70352282eb44abd2. These include first fits, saved round trips, doubled contrasts, loaded refits, selected retargets, labels, inference statuses, warning records and bootstrap summaries.
- Cases were plain, zero weights, clusters, repeated splits, constant and scaled outcomes, strata, missing outcomes, bootstrap and the three-fold refusal. The constant case retains withheld inference. No interval was imputed.
- matrix.py compared 728 constructed estimates across 20 tests on BASE, build and late CPU torch. Matching SHA-256 87404d1ca30248d0a7423b195e4728c4a56abdd6e5f0800f174233c228e94214. Compared point, variance, full curve, inference and label by test. Includes EP, adaptive trial refit, mediation, longitudinal and structural repeats, dose, blip, survival, policy replay and sensitivity. Pooled hazard had no estimate objects and relies on the test assertions.
- This is a sample. It does not establish every combination of options with every second path, or byte equality of warnings and intervals for the wider matrix.

## Registered cells

No confirmed numerical moves. Counted the 251-entry inventory and the two named additions. The 253 registrations have 4,260 summary, 421,129 property, 999 equivalence and 4,260 performance rows. No draws, reruns or simulation.
The only plausible exposure is deep_ltmle_stack, all 6 summary, 66 property and 6 performance rows. The harness and built-in learner already selected 1. Removing a lingering MKL limit can change runtime. Changed pool counts can change rounding. Prior verdicts and red cells stand. No historical import order checked.

## Wheel and timing

Linux, Python 3.13.5, torch 2.16.0+cpu with MKL, threadpoolctl 3.8.0. Five CPUs in affinity, quota four. Two pthreads OpenBLAS pools and two libgomp pools, all initially 1. Zero warm walks or helpers on covered equal nesting.

| Median | BASE | Build |
| --- | ---: | ---: |
| Bare explicit / inherited fit, ms | 77.194 / 72.746 | 129.479 / 126.296 |
| Bare outer / nested, µs | 25.725 / 33.008 | 49.204 / 44.861 |
| Loaded explicit / inherited fit, ms | 77.106 / 96.687 | 76.263 / 153.116 |
| Loaded outer / nested, µs | 30.678 / 39.330 | 2125.930 / 30.370 |

Three fresh process pairs per mode, five ABBA cycles, three fits per batch. Paired median percentile bootstrap, 10,000 resamples, seed 373. Bare lower endpoint +39.31%, above the 2% stop. Loaded lower endpoint -15.16%. The 31 inherited outer blocks cost about 65.90 ms on the build versus 0.95 ms on BASE. Timing is noisy and specific to this host.

## Commands and last lines

All paths below are repository relative. The library and BASE each used their own source and root on PYTHONPATH. One numerical thread initially. No published changes.

| Command or script | Last line or result |
| --- | --- |
| git clone --filter=blob:none --no-checkout, sparse checkout at both pinned commits, lean comparison worktree | both detached revisions verified |
| uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project | wcwidth 0.9.4 |
| uv pip install torch==2.16.0+cpu with the CPU index first | torch 2.16.0+cpu |
| probes/amend.py | default (1, 4, 1) |
| Red subset on original source | 6 failed, 2 passed, then 2 fit failures in the separate run |
| probes/real.py | BASE AssertionError, build .46498072434211557 with and without refresh |
| probes/wheel.py | passed |
| probes/wheel.py with comparison and build roots | loaded lower -0.15158570219530718 |
| pytest -q -n 0 dose_response_study then threads_per_fit | 174 passed |
| pytest -q -n 0 thread_limit then recorded_before | 670 passed, 5 skipped |
| CLEVERLY_REQUIRE_TORCH=1 pytest -q -n 0 -m torch torch_core then torch_joint_learner | 134 passed, 45 warnings |
| matrix.py, loaded.py | each 20 passed, 1 warning |
| pytest thread_limit, longitudinal_mixed_node_sites, recorded_before and jackknife covariance | 673 passed, 5 skipped |
| CLEVERLY_TEST_TIER=static pytest -q -n 0 tests/unit | 3 failed, 12409 passed, 1 skipped |
| Same three cases on BASE | 2 failed, 1 passed |
| pytest keep_learners_sites, thread_limit and targeted threads_per_fit after repair | 51 passed, 5 skipped, 54 deselected |
| mutate.py, pools.py and wheel.py after repair | seven failed as required, zero warm walks or covered helpers, passed |
| python -m tests.prose on the three pages | split the new long paragraph |
| Sphinx with external inventories disabled | 629 warnings including three section-order findings. Corrected and rebuilt four affected outputs, build succeeded |
| pytest six memory modules | stopped during continuous survival after 154 passed, 1 skipped in 604.51s |
| pytest longitudinal_memory_guard_joint in CPU environment | 29 passed |
| pytest point_memory_guard subset | 109 passed, 2 deselected |
| pytest threads_per_fit, parallel_routing, parallel_budget and two remaining point cases | 84 passed |
| docs impact with recorded waivers | PASS |
| Ruff lint and format, excluding the canonical tree | All checks passed, 3,470 files already formatted |
| mypy | Success, no issues found in 418 source files |


## Remaining verification

- The two red_cell_ledger failures also failed on BASE. Both need the absent continuous_time_longitudinal/longitudinal-rows.csv.gz. No other known failing test remains after the routing repair.
- The full static pass preceded the helper move. Reran the affected guard, focused tests, wheel, late import, mutations, docs impact, Ruff and mypy. The ordered pairs and byte comparisons predate that move.
- The full offline documentation build still needs external inventories. The remaining 626 warnings concern Python, NumPy and scikit-learn references. No full online build, all-platform CI or Windows or macOS validation.
- The search found 929 possible route modules before adding direct references and review guards. Used the 150-file cutoff. See evidence/build/scope.txt for individual omissions and samples. No extrapolation to every learner or parallel schedule.
- Numeric recovery assumes aligned initial counts, stable pool scopes and no competing outside writes. Shared conflicting limits cannot both hold. A first call in an unmanaged thread can take a temporary default. Restart after failed recovery.

The full library patch is 65,105 bytes. SHA-256 `17ad5d581d4c87f1f2fe3cdf13a5288f2c36bba925dc7e7f2433330c20a733d9`.
