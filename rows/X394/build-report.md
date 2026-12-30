# X394 build report

## Open question

**Should sevenfold interval scaling in T2 be required when changing the time unit also changes the interval method?** On BASE and the build, the unclustered two-node RMST difference is a difference of bounded risks at unit spacing. It gets correlated MOVER limits. At spacing seven the scaled contrast has no such component pair and gets Wald limits. Seven times the original interval is [−0.543230, 1.592272]. The actual interval is [−0.635044, 1.445116]. Both points are 0.405036 to six decimals. I preserved both methods. T2 checks all endpoints with clusters, where the method stays fixed. The unrestricted scaling claim remains unresolved.

Run this from `plans/rows/X394/probes` with either worktree on the import path. `controls.py` in the build evidence prints every row.

```python
from dataclasses import replace
from reproduce import make, f, cols

a = make("switch vs usual").fit(f, **cols)
b = make("switch vs usual", restricted_horizons=(14,)).fit(
    replace(a.data, time_grid=(7.0, 14.0))
)
k = "rmst_regimen[always vs never @ t=2]"
print([7 * v for v in a.estimates[k].ci], b.estimates[k].ci)
```

## Result and scope

Implemented X394 on `codex/x394` at `fcae02df915bfdb07c1e94d8c87d6d709453331f`. **No new test failure remained. All 100 paired reports, covering 1,956 estimates, matched bit for bit.** No commit, push, study rerun, threshold or support change.

Preview, fit and refit now raise `DataError` with `INVALID_DECLARATION` before learning when two coordinates claim the same restricted key. The witness reads

> Duplicate parameter 'rmst_regimen[always vs never @ t=2]' for level 'always vs never' and difference 'always' against 'never'. Rename one of these labels.

This includes **RegimeContrast with restricted horizons**, even though BASE retained all eight selected estimates, intervals and support labels in both orders. The raw fit had lost two levels. Without restriction times the names remain legal. The scale and fitted reference distinguish the owners.

Rev 2 preceded library edits and incorporates the three majors and two minors. X400 retains mediation, blips, exact time, point policies, strata, arm codes and T3. The silent AdaptiveIPTW loss and the direct arm-code assertion belong there.

## Audit and files changed

Paths below are relative to `tmle/src/cleverly` unless specified. Every cited BASE site was present. `audit.txt` records the original functions and lines. `checks.txt` maps them to the build.

- `targets/base.py` adds `_check_parameter_names` at 132. `parameter_name` moved from 131 to 144.
- Shared `longitudinal/estimator.py` changed `LongitudinalResult._risk_names`, `_longitudinal_centring_warning`, `_SequentialEstimator._preflight_policies` and `_SequentialEstimator._preflight`, added `_SequentialEstimator._check_grid_names` at 8872, and updated LTMLE and SDR class docstrings. Fit, preflight and preview anchors moved from 9170/9619/10097 to 9205/9654/10137. Untuned reference resolution moved from 9837 to 9872, tuned validation from 9882 to 9920, tuned resolution from 9896 to 9938 and placebo resolution from 8912 to 8946. Existing raw and fold-suffix errors remain. Preview keeps its earlier scale error for an already duplicated fold label.
- Shared `study.py` changed only `_longitudinal_parameter_keys` and the RegimeMean and RegimeContrast docstrings. The key loop moved from 10032 to 10038. Raw fitting still precedes narrowing. Shared `estimators/tmle.py` and `inference/results.py` were untouched.
- `longitudinal/_target_descriptors.py` adds `_regimen_roles` and uses it in `reported_targets`. The same forward map serves `longitudinal/_summary.py`, `longitudinal/_structural_summary.py`, `validation/refute.py`, `validation/_learner_longitudinal.py`, study keys, contrast-only errors and plots. The review reads at 2791/2868/268 moved to 2792–2794/2872–2875/265–270.
- Further role reads found by search were `sensitivity/evalue.py` and the replicate centring diagnostic, which now use `_levels()`, plus `plotting/_curves.py` for comparison selection and colours. BASE split text at estimator 3320, summaries 295 and 107, refute 2791 and 2868, and plots 1333 and 1346. IPSI used a suffix at 268. X400 still has `estimators/_estimand_kinds.py` partitions at 461, 472, 482, 492 and 505.
- The delimiter, grid, cause, separable, tuned, MSM, drift and Riesz checks remain in place. The distinct-term check is in `msm.py` at 822–828. Standalone derived reads, the structured restricted index, bands, serialization and the unnamed-description fallback retain their contracts.
- Updated `tmle/docs/user-guide/survival-fitting.md` and added `tmle/tests/unit/test_longitudinal_parameter_names.py`. Shared `tmle/tests/unit/test_plotting_curves.py` now passes declared sides to private selection and colour helpers. All original outcomes remain asserted.
- In `plans/rows/X394` the changes are `plan.md`, `build-report.md` and `evidence/build/`. Evidence paths below refer to that directory.

## Section 4 and mutations

| Check | Result |
|---|---|
| T1 direct and study preview/fit, both orders, default and explicit references, refits and placebo | Passed. Removing the guard made the early-error test fail. Regression spies recorded zero calls with the guard. |
| T1 separable, rendered cause duplicates, fitted sides and tuned cap | Passed. Removing the guard separately broke the separable, fold-label and tuner cases. The fitted callback and tuner did not run before refusal. |
| T1 look-alikes, self-pair, different reference, case and ordinary separator | Passed. Actual preview refused exactly 24/360 ordered declarations, with zero disagreements against exhaustive duplication. |
| T2 clean rename, restrictions 2 and 3, invalid 1 and 4, repeated draws, weights, clusters, bands, serialization, replay, bootstrap and support | Passed with the scaling qualification above. No separate numeric mutation was specified. |
| T2 keys and summaries without restrictions, both orders, structural reference, E-value risks and plot selection | Passed. Preferring the level over a same-text difference broke the study-key test. |
| Review validation | Both generated-outcome routes passed for all three names. Preferring a difference broke the truth and IPSI tests separately. |

`mutations.py` ran each case before, during and after its mutation. All seven mutations failed and were restored. `matrix.py` observed 349 early refusals across applicable combinations, including 25 missing outcome cells, complete and zero-event panels, zero weights, clustering, repeats, bootstrap and refit paths. Longitudinal data have no baseline strata. The separate BRR design-strata check retained five replicate records through saving and refitting. Restricted curves are ineligible for frequency bootstrap. Eligible LTMLE and SDR fits each retained nine estimates and their saved fast-bootstrap draws.

## BASE comparison and probes

`bits.py` compared keyed binary64 values, standard errors, interval endpoints, influence arrays, inference availability, labels and applicable bootstrap summaries and draws. It also checked saved reads and fitted-bound replay. Both `bits-*.txt` files have SHA-256 `d8dd560b4e4d57f285ec201f72b517ee744272b3da77c0419faea7414ddde44b`. These are finite witnesses. The guard reads declarations and the readers select existing coordinates. No estimation formula changed.

| Probe | BASE → build |
|---|---|
| `collision.py` and `reference.py` | 8/10 stored → early refusal. The safe rename stores 10/10. RMST level 1.858529 [1.782276, 1.934782], difference 0.057862 [−0.077604, 0.227467]. RMTL level 0.141471 [0.065218, 0.217724], difference −0.057862 [−0.227467, 0.077604]. All match the plan. |
| `attack.py` | 16/20 and 26 rows per draw → refusal. Weighted RMST 2.516878 had been replaced by 0.246758. Safe controls keep 20/20 and 30 rows per draw. Exact-time and mediation witnesses remain for X400. |
| `ordinary.py` and `oracle.py` | Eight safe study fits keep their results. BASE matched 8/10 stored oracle coordinates. The collision now stops before storage. |
| `contrast.py` | BASE misassigned two keys in one order. Both restricted orders now refuse. The four safe look-alikes store 10, 10, 6 and 10 rows. |
| `plasmode.py` | BASE gave 1, 2 or a KeyError for the third level. All three names now give **1.0, 1.0, 2.0** for level, its contrast and the always contrast. Public 20-draw plasmode bias is 0.1441 SE and coverage 0.90 for each. |
| `ipsi.py` | BASE read (2, 1) for the ambiguous level. The supplied stand-in lacks configured regimens and estimate scales and raises AttributeError on the build. `controls.py` uses real fits and verifies (0.5,) for the level, (0.5, 1) for its contrast and (2, 1) for the like-named difference. |

`compare.py` ran all seven supplied scripts unchanged on both trees. `controls.py` continued cases cut short by expected exceptions. Outputs are in `probes-*.txt`, `controls-*.txt` and `reference-*.txt`.

## Commands and limits

`run.ps1` sets the worktree import paths and checks `cleverly.__file__`. Runs used the supplied interpreter, bytecode disabled, separate temporary directories and at most two pytest workers. `select_tests.py` found 679 candidates and selected 115 files. `selected.txt` and `pending.txt` record the lists. Counts below overlap because of targeted repairs.

| Command or group | Last result |
|---|---|
| `pytest -q` new tests before library edits | 11 failed, 8 passed |
| First focused group | 3 failed, 384 passed. Restored existing preview error order and isolated the scaling issue. |
| Repair group | 1 failed, 356 passed. The new structural fixture requested an unsupported two-fold split. Used the existing five-fold setting. |
| New tests and plotting file | 146 passed |
| `CLEVERLY_TEST_TIER=static pytest -q tests/unit` | 15 failed, 12,103 passed, 1 skipped |
| `pytest -q -n 2 --dist loadgroup` on 94 remaining files | 1 failed, 7,411 passed, 30 skipped |
| `pytest -q` on the 16 failing node IDs on BASE | Same 16 failed |
| `ruff check .` and `ruff format --check .` | All checks passed. 4,043 files already formatted. |
| `mypy` | Success, no issues in 412 source files |
| `probes/studies.py` | 0 candidates across 249 registrations, no missing manifests |
| `tests.prose`, scoped `tests.docs_impact` and `git diff --check` | 23 long sentences on the page, impact PASS with `handoff.md`, clean diff check |

**Missing study data.** Two `test_red_cell_ledger.py` checks need `tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz`. Neither tree has it.

**Other BASE failures.** Bash could not start in 13 `test_ci_scope_sites.py` cases. `test_hazard_walk_blocks.py::test_the_one_block_fits_are_the_golden_fits` missed by the same 1.33059203e−10 absolute and 1.62612535e−9 relative on both trees.

**Unchecked.** The offline Sphinx build stopped at missing `myst_nb`. No network installation or inventory fetch was attempted. The full suite, `test_method_evidence.py`, optional or platform-specific skips and unrecorded dynamic study labels remain unchecked. The large-list limit restricted BASE pytest to failures. No library worktree other than `tmle` was edited.
