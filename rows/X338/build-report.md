# X338 build report

## Open questions and release holds

**Which status should win if an estimated-weight estimate ever reaches this rule?** Section 3 puts estimated weight ahead of truncation and also requires registry precedence. BASE treats estimated weight as a shown status. Run this on BASE or the change.

```python
from cleverly._inference_status import precedent_status, status_record
s = "estimated_weight_plugin"
print(status_record(s).interval, precedent_status((s, "truncated_cumulative_plugin")))
# shown truncated_cumulative_plugin
```

The longitudinal producer of that status is on a baseline-engine branch outside eligible LTMLE and SDR. I left the registry order alone. I found no admitted coefficient needing that choice.

**Release remains open.** The owner accepted the two named default-bound costs. The full probes, registered verdicts, separate X54 regeneration, pilot and design review are pending. The smoke run changed a few-event study row and displaced an attempt. It cannot clear the gate. No study was registered or declared, and no pilot numbers were frozen.

## Change and departures

Built in `tmle` on `codex/x338` against `ef521ad4a5b4994f250d3e0d64f8c72775d721a7`. No commit or push. The coefficient decision uses unrounded **R < .95 and H ≥ .65**, including automatic bounds. There is no coefficient T2. It uses the first-order curve and sampling mass, keeps the fit's variance calculation, and separates the inner decision from the status passed to the blip. No threshold, support label definition, seed or study law changed.

- The [anchor inventory](evidence/build/anchors.txt) maps the cited lines on BASE. Relative to the earlier investigation, `_msm_estimates` now checks constant final outcomes by the cells read. Replay restores held contrast levels, labels and few-event reasons and checks component copies. Fit completion includes constant warnings. I preserved those paths and X380's variance choices. The section 3 source anchors still had their described roles on BASE, with two qualifications. `blip.py:2439` is an accessor, and `_slim` at 2396 carries the retained result. `_refit_bound` did not request the inner fold-first predictions needed for exact cross-fitted replay. I restored that request for a stored prefix pair without relaxing equality. The registry has 249 entries, up from 248.
- The study reader initially took C9's status before sparse labelling. I moved it after labelling. Since a refusal can remove the previous reference, the study now records the prior plug-in limits separately and uses them for the bounded counterfactual. Both changes were checked against BASE.
- For retry-dependent readers, certain multi-fit hazard comparisons and the three-visit comparison, the audit runs the driver through the fits needed to observe selection or comparisons. This costs more than a mechanism-only screen. It pairs clipped requests and leaves changed verdicts unresolved where common contributions cannot establish a decision. It does not automate every primary verdict, margin or displaced-sample reconciliation.
- The independent tests cover the hand cases and the mutations listed below. They do not exhaust every requested cross of real status, feature, slot, missingness and resampling conditions. Some status and failure witnesses are controlled inputs. I used the existing plotting, assessment and sensitivity paths. I did not independently exercise every withheld sensitivity and refutation example in section 6.

## Files and shared functions

Under `tmle/src/cleverly` the files are `_inference_status.py`, `longitudinal/{_omission,_prefix,msm,blip,estimator}.py` and `inference/{influence,results}.py`.

| Shared file | Functions and records touched |
|---|---|
| `longitudinal/estimator.py` | `_coefficient_reading`, `_coefficient_status`, `_finish_inner`, `_msm_estimates`, `_SequentialEstimator._fit_preflighted`, `_fit_draw`, `_refit_template`, `_truncation_mode`, `_refit_bound`. Fields on `_LongitudinalReplayRecipe`, `LongitudinalResult` and `_SequentialEstimator`. LTMLE and SDR docstrings. |
| `inference/influence.py` | `ParameterEstimate` fields and documentation, `make_estimate`, `median_estimates` |
| `inference/results.py` | `_decided`, `_derived_omission`, `transform_estimate` |
| `longitudinal/sequential.py` and `hazard.py` | Unchanged |

Under `tmle/tests` I changed `tiers.py`, `studies/{_msm_cumulative_bound_law,msm_cumulative_bound,working_model_few_events}.py` and `unit/test_{coefficient_bound,msm_cumulative_bound_design,working_model_few_events_design,blip_projection_exact,longitudinal_bounds,cumulative_bound_omission,serialization}.py`. The two old blanket MSM exclusions now check the applicable diagnostics and decisions. The serialization field inventory includes the private status snapshot. Exact blip and few-event checks were extended.

Under `tmle/docs` I changed `technical-reference/{blip-projections,inference,longitudinal-tmle,msm-projections}.md`, `technical-reference/method-evidence/{few-cluster-longitudinal-msm,validation-grid}.md` and `user-guide/{longitudinal-estimators,longitudinal-plans,longitudinal,results-assessment}.md`. The existing evidence notes date the earlier result. The new `method-evidence/msm-cumulative-bound.md`, grid entries, evidence manifest, index, navigation, release notes and Recorded before updates await the study.

## Section 4 checks

[Mutation script](evidence/build/mutate.py) and [results](evidence/build/mutations.txt). **All 60 mutations failed their checks** and the script restored each function in a finally block. The Gram mutation initially survived a saturated witness. The added nonlinear prefix witness caught it.

| Test | Reading and mutations rejected |
|---|---|
| T1 | Seed 83 R = .881492, .792523, .793743. Cell-score perturbations and partial loadings. Sign, double observation weight, log and logit derivative, projection mass, double range, held rows. |
| T2 | Draw 137 R = .894629, H = 10.63235. Removing mass gives 1.127341 and independent rows .972312. Both inequalities, OR, omitted mean square, clustering, mass, automatic T2 and inflated curve. Ordinary draw 2 kept .992752/.032608. |
| T3 | Policy mass, four RMS readings, unknowns and hazard walks. Numerator, observed arm, normalization, suffix, absolute loading, final horizon reuse, missing horizon and cause reversal. |
| T4 | Products .8, .32, .16, death, loss, unequal masses, C6 and C7. Active mask, death, suffix, early and second terms, denominator, Gram derivative, reference, terminal k and r, loaded RMS. |
| T5 | Inner normal equations and failed solve. Original derivative, missing weight, missing r, scaling only O and deleting each of B, Z and S. |
| T6 | Q and K, inner status, table and warnings. Exposed limits, missing retention warning, propagation in either direction and shared support. |
| T7 | 39 and 40 clusters and status combinations. Forced precedence and removal of the measured-floor exclusion. |
| T8 | The second split decides at .94/.8. Difference R = .5, H = 2. Minimum alone, corrected curve, signed error cancellation, zero times infinity, dropped slope, transform, pooling and restoring a withheld parent. |
| T9 | Mixed automatic family, explicit refusal, summary, export and forest. Withheld joint member and automatic band membership. |
| T10 | Direct and changed bounds, repeats, SDR, hazard, blip, inner, saved results, bootstrap and one withheld replicate or jackknife refit. Lost recipe pair and missing fold-first replay. |

## Bit comparison and interval losses

The [engine comparison](evidence/build/comparison.txt) had 136 rows and 32 losses. The [option matrix](evidence/build/options.txt) had 336 rows and 120 losses. These files list every losing fit and term with full R and H. Across both comparisons **all 472 points, reported curve byte digests and plug-in spreads matched BASE**. Every non-hit retained its status, support label, availability and plug-in limits. Eleven newly withheld stratified LTMLE terms had different diagnostic limits, flagged `LIMITS`. Their spreads were unchanged.

The comparison includes LTMLE, SDR, iterated and hazard fits, three links, competing causes, policies, repeats, blips, node fits, replicate routes, IPSI controls, unprojected means and plan contrasts. The option bits are baseline strata, clusters, weights and missing outcomes in that order. All 16 combinations used saved results, fitted and changed bounds, and longitudinal bootstrap fits. The existing frequency shortcut excludes projections, weights and clusters. Those cases use the materialized route. I did not separately instrument shortcut dispatch.

The [pinned check](evidence/build/pinned-change.txt) matched all 4,400 term readings from IDs 0–19 in 21 streams at both bounds, including prior status, availability, label, point, spread and plug-in limits. The [1,215 losses](evidence/build/pinned-losses.csv) are indexed by stream, ID, side and term with R and H. Counts include inner and draw records where applicable. These are build checks, not prevalence estimates.

## Commands and results

Run from the workspace root in PowerShell. `$ev` is `plans/rows/X338/evidence/build`. The session used this environment and checked the import on each worktree switch.

```powershell
$root = (Get-Location).Path
$py = "$root/env/Scripts/python.exe"
$ev = "$root/plans/rows/X338/evidence/build"
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:OPENBLAS_NUM_THREADS = $env:OMP_NUM_THREADS = $env:MKL_NUM_THREADS = "1"
$env:PYTEST_ADDOPTS = "-p no:cacheprovider"
$env:RUFF_CACHE_DIR = "$root/tmp/ruff"
$env:MYPY_CACHE_DIR = "$root/tmp/mypy"
function Select-X338Tree($tree) {
    Set-Location "$root/$tree"
    $env:PYTHONPATH = "$root/$tree/src;$root/$tree"
    & $py -c "import cleverly,pathlib;print(cleverly.__file__);assert pathlib.Path(cleverly.__file__).is_relative_to(pathlib.Path.cwd()/'src')"
    if ($LASTEXITCODE) { throw $tree }
}
Select-X338Tree base
& $py "$ev/anchors.py"
& $py "$ev/compare.py" "$ev/base.json"
& $py "$ev/options.py" "$ev/options-base.json"
& $py "$ev/pinned.py" ../scratch/pinned-limits --law-root ../tmle --stop 20
Select-X338Tree tmle
& $py "$ev/compare.py" "$ev/change.json" "$ev/base.json"
& $py "$ev/options.py" "$ev/options-change.json" "$ev/options-base.json"
& $py "$ev/pinned.py" ../scratch/pinned-limits --stop 20
& $py "$ev/losses.py" ../scratch/pinned-limits ../scratch/audit6
& $py "$ev/mutate.py"
& $py "$ev/select_tests.py"
```

The last checks read `matched 336`, `Rare 20 200 0 []` on both sides and `T6.support AssertionError` for the final mutation. Search found 549 files, 188 closer matches and 73 nearest, plus six review or memory files. I used the large-list exception and ran only failures on BASE. [Test summaries](evidence/build/test-lines.txt) and [BASE failures](evidence/build/basefail-failures.txt) give the exact results.

- `python -m pytest -q -n 2 --dist loadgroup --tb=short --disable-warnings` with unique `--basetemp=../tmp/<run>`. With `CLEVERLY_TEST_TIER=static` on `tests/unit` the last line was 15 failed, 12,116 passed, 1 skipped. With the tier unset and `nearest.txt` it was 16 failed, 5,792 passed, 3 skipped.
- BASE on the 31 failing IDs returned 17 failed, 14 passed. The 14 comprised two obsolete contract checks and 12 source mutations affected by editing the module while workers held earlier source. The stable rerun of nine affected files returned 306 passed. The two final new test files returned 38 passed. The additional `reviewed.txt` run returned 626 passed. No BASE-passing failure remains in the tested set.
- `python -m ruff check .` returned `All checks passed!`. `python -m ruff format --check .` returned `4048 files already formatted`. `python -m mypy` returned `Success: no issues found in 412 source files`. `python -m tests.docs_impact --worktree --body-file "$ev/docs-body.md"` returned `PASS`. The two waivers concern assigning an existing test tier. `git diff --check -- src docs tests/unit tests/studies tests/tiers.py` was clean.
- Existing environment failures were 13 Bash cases in `test_ci_scope_sites.py` and the golden-value case in `test_hazard_walk_blocks.py`. Missing data caused two `test_red_cell_ledger.py` failures on `continuous_time_longitudinal/longitudinal-rows.csv.gz` and one `test_cumulative_bound_rate_design.py` failure on `cumulative_bound_rate/property-replicates.parquet` under `tests/canonical`. `python "$ev/offline_docs.py"` stopped at `No module named 'myst_nb'`. No network installs, full suite or `test_method_evidence.py` run.

## Other-machine runs

Use the environment above on frozen worktrees with a fresh output directory for each run. Repeat the same commands to resume. The scripts use one single-threaded worker. Run the two audit sides serially against one ledger.

```powershell
Select-X338Tree tmle
& $py "$ev/build_probes.py" ../scratch/x338-probes
& $py "$ev/registered_audit.py" ../scratch/x338-audit --side change --history
Select-X338Tree base
& $py "$ev/registered_audit.py" ../scratch/x338-audit --side base --history
```

- [Build probes](evidence/build/build_probes.py) run C4 first, then C2, C3, C9 and E2, phase 0, 2,000 pairs each. Here `--stop 2` and resume produced identical [summaries](evidence/build/probes.txt). Both C4 pairs were caught. The reference and bounded intervals each covered one. The script reports selected counts, paired coverage, spread, RMS SE, ratios and gate probabilities. The two-ID timing projects 7.54 CPU hours, about 9.8 with 30% reserve. Peak was 315,572,224 bytes. Allow 1 GB for a serial worker.
- [Registered audit](evidence/build/registered_audit.py) uses a SQLite ledger, checks the projected cost from 200 requests per family and meters the combined 100 CPU-hour cap. The plan estimate is 30–60 CPU hours plus about 0.3 for confounded pairs and additional clipped jobs. No 200-ID projection was run here. The smoke used `--stop 1` on each side and resumed with `--family three --family working_model_few_events --stop 6`, without historical aggregation. It used 0.1013 CPU hours and peaked at 810,045,440 bytes. Allow at least 2 GB for screening. Historical table memory was not measured.
- [Reader review](evidence/build/reader-review.md) covers 178 entries without a static call, 54 additional import matches, 16 ledger families and X54. The known long-horizon support minimum was .0005837843 over six paths, clearing 9,000 requests. [Audit results](evidence/build/audit-delta.json) and [loss ledger](evidence/build/pinned-losses.txt) show three-visit ID 4 W at .928724/.826925 and `loss_confounded` ID 0 intercept, d and V at .841905/1.175186, .862282/1.751052 and .861893/1.734810. All four losses were shared with a matched plan or contrast. Supported-label denominators were empty. The confounded draw took one attempt on BASE and two on the change.
- The ordinary stop applies above 1% chargeable loss on either denominator. Gross interval loss above 1% for any term in any other ordinary default-bound design needs owner review with paired coverage. The smoke does not clear those stops. The full audit and original verdicts remain unverified. The lean checkout lacks property replicate tables for `blip_projection_ladder`, `hazard_multinode`, `in_sample_design_width_longitudinal`, `long_horizon_ltmle`, `longitudinal_mtp`, `longitudinal_sdr` and `stochastic_categorical_ltmle`. X54 still needs the actual W/V keys and combined regeneration.
