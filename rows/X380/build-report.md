# X380 build report

## Open questions and merge follow-up

**X310’s two-fold study is absent from BASE.** After it reaches main, add the `BlipProjection` entry to `tests/canonical/recorded-before.md` and the note to its evidence page. The local source at `feec0717` supplied the row witness. There is no registration in BASE to pin.

No open question about the statistical rule. X54 still needs the owner’s decision on the twelve designs left at 40 and reconciliation of 4,738 timing entries with 4,680 configurations. Wait for X380, X353 and X385 on one main and share X385’s queue. Expect about 700 CPU-hours and reserve 850. No study or study replay started. No commit or push.

## Result

Implemented rev 3 on `codex/x380` at `fcae02df915bfdb07c1e94d8c87d6d709453331f`. **Every observed test failure reproduced on BASE.** Ruff and mypy passed. The offline documentation build could not load `myst_nb`.

The guard acts once per existing coefficient system. It returns the original corrected record at weight one or undefined covariance. Otherwise it mixes the complete matched curve with the scaled first-order curve and updates the covariance used for silent shares when present. The estimate, deciding design, working reference law, thresholds and support rules stay in place.

| Witness | BASE SE | Build SE |
| --- | ---: | ---: |
| 33547, q | 31.30426 | 0.08633 |
| 5193, t | 1.96742 | 0.03457 |
| 33467, r | 1.50510 | 0.17939 |
| 227, A2 on L2, independent rows | 4518.83237 | 0.33965 |
| 51468, t, last iterate | 0.76913 | 0.02351 |

On 33467 the reference df changed from 8.72706 to 7.02850. The interval was [−0.46266, 0.38504], as planned. Holding the old critical value would give [−0.44657, 0.36895]. On 51468 all six coefficients retained their estimates, deciding records, intervals, `sparse_arm_plugin` status and experimental labels. Both runs emitted `QuasiBinomialSeparationWarning`. The SE for W1_s rose from 0.02804 to 0.03735, an example of the cost of sharing a weight.

## Source audit and departures

The 36 spans in `evidence/build/locations.out` match the text at `3447345d`. In `inference/influence.py`, 3617–3696 moved to 3636–3715 and 7206–7245 to 7225–7264. In `longitudinal/estimator.py`, 7546–7555 moved to 7597–7606. All other section 3 locations stayed put, including the earlier influence spans, correction, cluster covariance, outcome shares, score assessment, MSM, hazard, blip, results, joint reference and memory code.

X345 expanded constant-outcome detection to numerically equal values, including costs, and extended the check to final outcomes among followers. The cited projection tests and precedence did not change. The separate unestimable threshold stays above .01. Silent shares use missing variance divided by missing plus reported variance, with labelling above .01 and withholding above .10.

- Rev 3 incorporates A1–A8 in `plan.md` and `studies.md`. The selection timing disclosure is in the plan because `progress.md` was outside the allowed edits. Section 2’s rule is unchanged.
- The memory forecast also needed the point fit’s replicate count and the separate blip preflight. These live outside the plan’s cited memory file. The guard peak includes the larger of reporting scratch and the temporary mixture, even with few units or replicate columns. No fitted array was added to saved results.
- The two dated studies already had manifest-pinned rows. I extended those rows and notes to preserve the pins. The existing panel rerun remains pending.
- The search found 871 candidates. Under the requested cutoff I selected 67 files, including memory and reviewed-function checks, and ran only failing tests on BASE. The static tier, two memory files and 64-file batch covered the selection. I excluded study-running shard tests and `test_method_evidence.py`.
- The offline documentation check used path-limited Git diffs and disabled external inventories. Four routing waivers in `offline.py` cover unchanged CI procedures and user workflows. The point and blip memory references were updated alongside the planned pages.

## Changed files

Paths below are relative to the library.

- `src/cleverly/inference/_projection_leverage.py` — `correct`, `_linear_correct`, `_guard_fraction`, `_guard_curve`, module and `ReplicateForm` documentation.
- `src/cleverly/estimators/_memory.py` — `guard_workspace`, `_Projection.workspace`, `PointCounts.replicate_columns`, `predict`.
- `src/cleverly/estimators/tmle.py` — `TMLE._point_memory_prediction`.
- `src/cleverly/longitudinal/_blip_memory.py` — `BlipCounts.replicate_columns`, `blip_counts`, `BlipPrediction.largest`, `blip_prediction`.
- No functions changed in `inference/influence.py`, `inference/results.py`, `longitudinal/hazard.py` or `longitudinal/estimator.py`.
- `tests/unit/test_projection_guard.py` and `tests/tiers.py` add and classify the new tests. In `tests/unit/test_projection_leverage.py` and `tests/unit/test_replicate_projection_leverage.py`, the impulse and expectation oracles use the linear stage because their matrix products assume linearity. Their tolerances stand.
- `tests/canonical/recorded-before.md`. Under `docs/technical-reference/`, changed `inference.md`, `replicate-weights.md`, `msm-projections.md`, `point-treatment-tmle.md`, `blip-projections.md`, `method-evidence/projection-thin-cells.md` and `method-evidence/few-cluster-point-estimands.md`.

In plans, `rows/X380/` contains the revised plan and studies, `build-report.md` and the scripts, lists and outputs in `evidence/build/`. The frozen prototype is a pre-build copy of `probes/guard.py`, SHA-256 `4822e38bf6c88a8aedc3a9438751a50a4bf3e124c5484260448feb4a1dfb452b`.

## Section 4 and mutations

All 28 guard tests passed. All **44 mutations** failed their checks. `mutate.py` changed one function in memory at a time and restored it in `finally`. Individual results are in `mutations.out`.

| Test | Witness and mutations detected |
| --- | --- |
| T1 | Linear moment oracles at 1e−10 and 256 sign assignments. Reversed root, missing cross term, linear final curve, returning X. |
| T2 | Joint weight 0.3867295402, equality ±1e−7, singular and null ranges, rotated and rescaled bases. Diagonal-only check, wrong sign, squared weight, missing bisection, dropped range. |
| T3 | Direct unit totals, nonuniform and zero weights, crossed folds, permutation, offsets and df. Double factor, wrong n, altered fraction, independent fold units, scale dependence. |
| T4 | Named draws, independent rows and a joint two-cause hazard. Missing last score, skipped clustered calls, omitted or separately corrected cause, stale reference, changed estimate. |
| T5 | Fixed, free and solved pieces, point and dose, conditional effects, calibration, SDR, IPSI, blips, contrasts, multiplier and Wald. Lost fixed or free term, missing score shift, wrong loading, mask or piece offset, second guard on a subset. |
| T6 | JK1, JKn, BRR, bootstrap, unequal and zero factors, varying multipliers and refits. Missing T weights, second match, corrected refit curve, unit means in F or B. |
| T7 | Two splits with one active, nonlinear contrast, saved curves, support and band. Missing split correction, combining coefficients first, rebuilding on load. |
| T8 | Silent boundaries, undefined covariance, empty and constant cells, separation, refusal and convergence checks. Stale denominator, inclusive withholding or label, manufactured eligibility, lost zero mask. |
| T9 | Large-p and small-block forecasts, identity return and paired snapshots. Missing buffer, retained copy, skipped row calls, undercounted mixture with few replicates. |

Some tests deliberately amplified a linear column to guarantee activation. The named public draws used unmodified fits. The initial band fixture selected a point with a t reference and correctly refused a normal band. The revised fixture uses a dense modifier. Existing refusal tests remain intact.

## Bit comparisons and probes

`snapshot.py` compared hexadecimal floating-point values for estimates, diagnostic and supplied SEs and interval endpoints, plus status and support labels. All 44 cases matched the frozen prototype across 4,038 constructed estimate records. Five of 137 calls activated. All 3,880 records in the 40 cases without activation matched BASE bit for bit. Point estimates matched BASE throughout. The cases include arm-only and structural fits, point and longitudinal routes, hazard and competing risks, blips, dose, conditional effects, calibration, DR, CDE, jackknife and replicate refits.

`options.py` matched BASE on 32 combinations across point working and conditional fits, strata, clusters, weights and missing outcomes. It exercised saving, loading, truncation replay and bootstrap. Missing-outcome working fits used the supported in-sample route. The longitudinal frequency bootstrap requires no working model, so its own tests cover that path. These are finite checks, not a guarantee for all datasets.

The six probe outputs in `base.out` and `tmle.out` were byte-identical comparing BASE plus the frozen rule with the build. The adapter used local X310 source for the four named blip fits and capped counted loops at 200 per setting.

| Probe | Reading |
| --- | --- |
| `exact.py` | 64/256 active. Disjoint coefficient square rose from .250000 to .307444. |
| `bounds3.py` | Maximum weight change 6.66e−16 over 600 resolved bases. The 1e−7 recoding lost rank and returned one. |
| `attack.py` | At .01 noise, guarded SEs .195108, .064694, .063858 and .055485 for rows, clusters, crossed folds and JK1. |
| `blip.py` | Draw 227’s three A2 SEs became .34467, .33965 and .34507. Draws 2720, 2543 and 450 also matched. |
| `two.py` | Ten settings, activation from 0 to 31.5%. No observed coverage loss. |
| `attack2.py` | Seven settings. No activation for constant outcomes or the 200-cluster case. Constant-outcome SE ratios are undefined. |

## Commands and last lines

Each library run used the supplied interpreter with the selected worktree’s `src` and root first on `PYTHONPATH`, checked `cleverly.__file__`, disabled bytecode and used one numerical thread. Pytest ran serially with separate temporary directories. File lists and failure IDs are in `selected.txt`, `batch.txt` and `pytest.out`.

| Command or group | Last result |
| --- | --- |
| `python locations.py` on BASE | 36 spans, same text |
| `python probes.py` on both trees | 200 clusters, 2% group, active 0.0 |
| `python snapshot.py base`, `prototype`, `build` | matched 44 fits 4038 records 137 calls 5 active |
| `python options.py`, `python status.py` on both trees | 32 matched pairs and six retained last-iterate records |
| `python mutate.py` | T5 offset piece detected AssertionError |
| `python select_tests.py` | 67 selected |
| `python -m pytest -q` on initial leverage and guard files | 138 passed |
| `CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit` | 15 failed, 12,103 passed, 1 skipped |
| `python -m pytest -q` on `batch.txt` | 1 failed, 3,731 passed, 1 skipped |
| BASE pytest on the failure IDs | 16 failed |
| Final guard and point/blip memory rerun | 175 passed, 1 warning |
| `python -m ruff check .` | All checks passed! |
| `python -m ruff format --check .` | 4043 files already formatted |
| `python -m mypy` | Success, no issues found in 412 source files |
| `python -m tests.prose --path` on each edited page | Advisory findings reviewed |
| `python offline.py impact` | PASS |
| `python offline.py docs` | Could not import extension myst_nb |
| `python checks.py` | paired comparisons passed, files LF and below 1 MB |

## What remains unchecked

- **Missing study data.** Two `test_red_cell_ledger.py` checks could not read `tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz`. The lean checkout skipped the full-size check. No inference about unobserved study rows or new gate verdicts follows from this build.
- **Environment failures.** Bash returned access denied in 13 `test_ci_scope_sites.py` cases. The hazard golden fit differed by 1.62612535e−9 relative on both trees. The joint memory test skipped because Torch was unavailable.
- **Documentation and CI.** The missing Sphinx extension prevented a full warning-as-error build. No network installation was attempted. The broad suite, `test_method_evidence.py`, remaining transitive tests and cross-interpreter checks are left to CI.
