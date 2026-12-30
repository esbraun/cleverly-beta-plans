# X366 build report

## Open questions

1. **Should section 2a narrow its missing-outcome statement to fold targeting?** The review’s `missing.py` sets `targeting_scheme="fold"` both times. With pooled targeting and `cv_evaluation=True`, a fold with positive weight but no observed outcomes ran on both trees. Both returned 0.8132338503, SE 0.1447244351. I kept the existing route and counted weight as R1 specifies.
2. **Does T3 require a new public field on the contrast summary?** Section 3 adds `n_weightless` only to `BootstrapResult`. A contrast exposes `BootstrapSummary`. The derived result receives the count and the contrast retains the reason, including the count, before and after loading. I did not add a separate field to the summary.

Run this from either worktree with that tree first on `PYTHONPATH`. The first four output lines reproduce both questions.

```python
import runpy
runpy.run_path("../plans/rows/X366/evidence/build/replay.py", run_name="__main__")
```

## Result and departures

Implemented R1–R6 on `codex/x366` at BASE `fcae02df915bfdb07c1e94d8c87d6d709453331f`. The plan and scripts matched rev 3 at `9d4a174251d469c482affecc4abd68e51245f6e4`. **No existing test failed only on the build.** No threshold, support label, split law, seed, floor or study changed. No commit or push.

- The trial ran only on a scratch copy. It duplicated the projection clause. The build shares `weightless_folds` through a local import in `_projection_rank.py` to avoid an import cycle.
- T3 checks the public count on the saved and original fit and the reason on the contrast, as described above. I also removed the obsolete conditioning-arm example from the generic omission warning.
- I ran all 380 simulations on both trees by selecting the script’s full loop after importing and verifying the intended library. The BASE comparison used only failures because the search exceeded 150 files. I used the installed offline docs tools with scoped Git paths. No network or study run.

## BASE mapping and pre-code evidence

Line numbers refer to `src/cleverly`. The section 3 sites kept their meanings and order.

| Site | Plan → BASE |
|---|---|
| `exceptions.py` projection exception | 171 → 171 |
| `estimators/tmle.py` helper before `_fold_centring` | 13054 → 13164 |
| `_repeat_draws` and new validation method | 8722 → 8802, after cluster, jackknife and strata checks |
| `_retarget_detailed` after cluster refusal | 9938 → 10018 |
| Same method’s report loop | 10327–30 → 10411–14 |
| `_submodel` fold shares | 10936 → 11022 |
| `_average_over_folds` warning | cited 13235, actual 13215 → 13325 |
| `_projection_rank.py` projection check and clause | 394 and 437 unchanged |
| `ctmle.py` parent draw call | 3255 → 3258 |
| `inference/bootstrap.py` result and draw runner | 164 and 995 unchanged |
| `inference/results.py` derived count | 2523 unchanged |
| `_validation_weights` and `_strata.py` invariant errors | 11136 → 11222 and 876 unchanged |

BASE extended constant-cell detection to continuous outcomes and numerical equality. Existing withheld status still precedes constant cell, then out of range. Fold estimates still inherit whole-sample status. The trial applied with offsets only.

The search found 146 study modules. All 33 weight checks, including extra sample sizes and support fixtures, had positive minima. The lowest was 1/18 in the registered-size cluster-average draw. `canonical_known_mechanism.py` mentions a learned rule in commentary and accepts a bootstrap count, without combining a fold setting and bootstrap. No gated study hash required a revision. See `scratch/weights.txt` and `evidence/build/weights.txt`.

## Files changed

| Library path under `src/cleverly/` | Functions, classes or fields touched |
|---|---|
| `estimators/tmle.py` | `TMLE` option documentation, `_repeat_draws`, `_refuse_folds_without_a_value`, `_retarget_detailed`, `_fold_estimates`, `_submodel`, `weightless_folds`, `_average_over_folds` |
| `estimators/ctmle.py` | `CTMLE._repeat_draws` |
| `inference/bootstrap.py` | `_Weightless`, `BootstrapResult.n_weightless`, `BootstrapResult.withheld_reason`, `_run_draws` and its nested `replicate` |
| `inference/results.py` | `derived_bootstrap` |
| `estimators/_projection_rank.py` | `folds_without_projection` |
| `estimators/base.py` | `CVTargeting` docstring |
| `exceptions.py` | `_WeightlessFoldError` |

Added `tests/unit/test_weightless_fold.py`. In `tests/unit/test_projection_fold_rank.py` only `test_the_unscaled_rule_of_the_model_leaves_a_fold_out` changed its expected warning from “no reliable coefficients” to “no usable estimate” for R2. No assertion was removed.

Updated `docs/technical-reference/{cv-tmle,msm-projections,collaborative-tmle,inference,scope-and-refusals}.md`. Added this report and `evidence/build/` and appended the check results to `plans/rows/X366/progress.md`.

## Section 4 tests and mutations

**33 tests passed. All 24 temporary mutations failed their tests and were restored.** See `tmle-mutations.txt` in the evidence directory.

| Test | Result | Mutations detected |
|---|---|---|
| T1 | Supplied and last-repeat refusals preceded learners. Cluster and strata refusals retained priority | Late check, first draw only, omitted learned-rule check |
| T2 | Both schemes rechecked weights, including one missing stratum-arm cell. Original weights recovered the estimate. Stacked rule matched the row mean and tiny-weight limit | Removed cluster, strata or general replay check, applied learned-fit restriction to replay |
| T3 | 2/60 lost, 58 finite. All 30 lost retained analytic inference. Mixed loss counted 12 and 18. Unrelated total failure still raised. All 28 paired draws matched direct fits | Bypassed refit check, always raised, hid unrelated failure, required one cause, dropped derived count, undid rescue |
| T4 | Both bad folds and arm labels named for two and three arms. The tiny share failed early | Checked only ATT or ATC conditioning arms, only two arms, or only positivity |
| T5 | Largest absolute estimate difference 3.3e-9. Relative variance error after correction at most 3.2e-9 for ordinary targets and 1.5e-5 for the working model. Zero update, other updates nonzero, empty report, summary and frame checked | Computed empty-fold arm share, solved empty score, added empty rows to variance |
| T6 | Second repeat and declared selection split refused. Outer-only empty fold ran | Checked inside each draw, read outer split |
| T7 | 45 predicted refusals among 240 fits. All 60 in-sample fits succeeded | Disabled guard, refused stacked side-report cases |

## Comparisons with BASE

`bits.py` compared float64 bytes. Of 143 configurations, 97 fit and 46 had identical refusals. All 153 estimates, 142 available SEs and intervals, statuses, support labels, 58 side reports, 24 bootstrap draw/interval sets and 89 original-input replays matched. Saved estimates matched. Of 356 changed-weight replays, 262 matched, 54 changed exception, 24 nonfinite cases were refused, four ATT/ATC cases became finite and 12 finite stratum cases met R6. No other finite loss or movement appeared.

`options.py` exercised rows, strata, clusters, weights and missing outcomes at fit, bootstrap, load and replay, recording unsupported combinations. `indexed.py` matched attached, loaded, materialized and index-driven refits in eight cases. Index resampling refuses clusters. `empty_first.py` confirmed both runners preserve an empty first successful mapping’s band candidates.

| Control | BASE → build |
|---|---|
| `null_control.py` | 780 identical, 180 nonfinite or failed cases refused, zero finite losses or moves |
| `null_control2.py` | In sample 48 identical. Replay 128 identical, 62 refused, two rescued. Bootstrap 128 identical, 64 refused. Zero finite losses or moves |
| `rule.py` | Both 5.812116, SE 0.107195 |
| `allfail.py` | Both 5.379306, SE 0.036303. Zero finite draws on both. Failed count 0 → 30 |
| `later.py` | Learner error or division by zero → selection fold 0 of repeat 1 refused before learning |
| `reuse.py` and repeat `routes.py` | Empty stratum and one-cluster errors now match fit checks. R6 refused 0.762029, 1.028161 and 1.065877 |
| `change.py` | ATT limits [0.310744, 2.012465] → [0.312417, 2.004278]. Removing the rescue restored both limits |
| `cause.py` | RuntimeError → retained fit with 12 weightless and 18 other failures |
| `paired.py` | ATT and ATC each 27 → 28 draws. Maximum difference on the original 27 was zero |
| `sim.py` | All 380 intervals withheld on both trees under `few_deciding_units_plugin`. R7 remains excluded |

## Commands and limits

The interpreter was `env/Scripts/python.exe` with bytecode disabled, the chosen worktree’s `src` and root first on `PYTHONPATH`, and `cleverly.__file__` checked. Scripts and outputs are under `plans/rows/X366/evidence/build/`. Pytest used fresh `tmp/` directories.

| Command or script | Last result |
|---|---|
| `patch -p1 --batch` on copied source, then `probes/routes.py` | All hunks applied. Final bootstrap case raised `_WeightlessFoldError` |
| `weights.py`, `select_tests.py` | All positive. 923 hits, 116 selected |
| `mutations.py`, `compare.py`, `indexed.py` | `restored`, 12 finite R6 refusals and four rescues, `all matched` |
| `ruff check .` and `ruff format --check .` | All checks passed. 4043 files already formatted |
| `mypy` | Success, no issues in 412 source files |
| `docs.py` | Docs impact 0 with two waivers, five prose checks 0. Sphinx stopped at missing `myst_nb` |
| `CLEVERLY_TEST_TIER=static pytest -q -n 2 --dist loadgroup tests/unit` | 15 failed, 12,103 passed, one skipped |
| `pytest -q -n 2 --dist loadgroup` on `selected.txt` | 12 failed, 17,938 passed, five skipped, one expected failure |
| `pytest -q` on `base-cases.txt` in BASE | Same 23 existing failures |
| `pytest -q tests/unit/test_weightless_fold.py` | 33 passed after correcting four new assertions to accept equivalent integer and float arm labels |
| Focused rerun of that file, `test_bootstrap_resolved_estimands.py` and `test_ltmle_bootstrap.py` after preserving empty first mappings | 85 passed, one missing-data failure also on BASE |
| `git diff --check` scoped to edited areas | Clean |

**Environment failures.** Bash access failed in 13 `test_ci_scope_sites.py` cases on both trees. The other ten existing failures needed these absent files under `tests/canonical/`, all marked `S`.

- `continuous_time_longitudinal/longitudinal-rows.csv.gz` blocked two ledger checks.
- `ctmle_derivative/dr-pilot-replicates.csv` and `ctmle_derivative/replicates.parquet` blocked four pilot and parity checks.
- `drtmle_oat_per_arm_strata_missing/property-replicates.parquet` blocked the post-run gate.
- `ltmle/replicates.parquet` blocked the canonical bootstrap comparison.
- `ctmle_sequences/r_folds.csv.gz` blocked two support-row checks.

The HTML build, absent study rows, `test_method_evidence.py` and the rest of the suite remain unchecked. `waivers.md` records why the point-treatment overview and results guide needed no edit. `checks.txt` lists the failures and skips.
