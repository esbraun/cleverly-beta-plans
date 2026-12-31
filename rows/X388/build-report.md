# X388 build report

## Open question

**Should §2a’s JK1 example say that the interval moves by about 6.91e-12 per endpoint?** The stated exact interval did not reproduce. The parent passes raw and keeps its slope of −0.03923007440532007. All 40 refits succeed. Only columns 3, 13, 23, 24 and 29 fail the raw check on their own weighted solve matrices. Exactly those five change. Disabling just those refinements in memory restored the entire BASE matrix and both endpoints.

I followed §2 and `decision.md` for each solve. I made no JK1 exception. The discrepancy concerns the example. No other rule question remains.

Run this from the shared parent to reproduce it. The script checks the imported worktree, computes the weighted Grams and compares the refit bytes.

```powershell
$check = "./plans/rows/X388/evidence/build/check.ps1"
& $check -Tree base -Name jk1
& $check -Tree tmle -Name jk1
```

## Result and departures

Implemented rev 2 in `tmle` on `codex/x388` at `0f6148ebcd62b9615b0c5da8c463ae10797f7b71`, the supplied BASE. **No test failed only on the change.** All 30 deliberate mutations failed their controls and were removed. BASE remained clean. No commit, push, study rerun, recount or ledger edit.

- Used the supplied BASE in place of the earlier revision printed in the plan. Applied both final amendments, the 3% SE and .005 curve limits at 45000.13 and the per-column relative constancy test.
- Kept prefix restoration in `longitudinal/blip.py` using the existing at-risk mask. No change was needed in `_prefix.py` or its fold regressions. The real prefix path passed first, before the other route checks.
- For the new deletion test, the library refuses a single two-fold split outside designated fixtures. I used five folds. I kept the unsupported Pipeline refit as a refusal control, then varied the declared design with supported learners. The repeated-outcome fixture uses its existing cell-means learners.
- Applied the requested search cutoff. Of 338 matches, 105 nearest files ran, including memory guards and reviewed-function checks. Only failures ran on BASE. The static tier ran separately. I used two pytest workers and one numerical thread per worker.
- Scoped the docs-impact Git diffs to `src`, `docs` and `tests/unit`. Used installed Sphinx offline because the nox session installs dependencies. Docs impact passed with five page-specific waivers in `body.md`. The HTML build is unverified.

## Files changed

Library paths below start at `tmle/src/cleverly/`.

| File | Change |
| --- | --- |
| `msm.py` | Raw then scaled rank check, stable refusal, two row-score corrections, simultaneous curvature scaling, relative design constancy and docstrings |
| `effect_modification.py` | Imported the shared correction, called it once for differences before reusing the weighted array, updated the solve docstring. This is the only edit in the three overlap files. |
| `estimators/_projection_rank.py` | Updated the subset comment and fold explanation |
| `longitudinal/blip.py` | Observed regressions, scaling before prefix products, mask-based restoration and Cholesky on fallback for estimated moments |
| `validation/refute.py` | Shared weighted QR diagnostic for point and per-horizon placebo references |
| `inference/bootstrap.py` | Resample-count docstring |

No edits to `estimators/reduced.py` or `effect_curves.py`. No new public option, saved field, support label or change to the positive-weight or update-span thresholds.

Under `tmle/tests/unit/` I added `test_projection_units.py` and `test_longitudinal_projection_units.py`. Three shared files changed.

- `test_projection_fold_rank.py` now requires the recovered stratum and contrast intervals and fold evaluation on fit and retarget. Genuine rank-loss controls remain.
- `test_blip_projection_exact.py` applies the wrong reference weight through its moment change because the old source line moved into the regression helper.
- `test_blip_projection_stack.py` passes pooled targets to the actual prefix stage because the feature array now depends on the observed Gram. Both existing mutation thresholds are unchanged.

Updated `msm-projections.md`, `blip-projections.md` and `inference.md` under `tmle/docs/technical-reference/`. The report is `plans/rows/X388/build-report.md`. Scripts, output, search lists and the draft review body are in `plans/rows/X388/evidence/build/`.

## Section 4 checks and mutations

Each mutation ran in memory after its unmodified control passed. The script checked restoration after each case. `mutations.txt` records individual failures.

| Check | Result | Mutations caught |
| --- | --- | --- |
| T1 | Both sample sizes and both tile layouts passed. At 60,000 rows and 45000.13, one tile gave maximum coefficient error 6.415e-8, curve error .00068462 and relative SE error .685%. | Force raw, subtract the stored moment, omit intercept translation, transpose the curve map |
| T2 | All 25 integer powers of ten, copy and noise cases, centering, empty and invalid matrices, inclusive raw and strict preflight boundaries, 49999/50001 and weighted variation passed. | Skip Cholesky, ignore zero weights |
| T3 | At seed 388 all three origins recovered the standardized difference slope .126930 [.075798, .178061] and logit interaction .645568 [.380532, .910603], experimental without warning. Extreme units, known links and a treated-arm perturbation passed. | Reverse the ratio score, omit the total from its derivative |
| T4 | Both quadrature vectors and their difference matched independent stacks. Continuous fits at 128 KiB and large tiles, short final tiles, broadcast and row designs, iteration limits, stratified log ratio, DR, CTMLE and one-step checks passed. | Skip first tile, remove fine mass, evaluate residual at zero, reuse the first solve’s residual |
| T5 | The fold report returned on fit and retarget. Stratum failures fell from 42 to 18 of 60, all 18 unidentified and warned. Both the slope and selecting contrast recovered [.537127, 1.276503]. Rare-level, repeated-fold, weightless, half-loss, all-lost, constant-outcome and clustered small-stratum controls passed. | Reinstate raw-only admission separately for the stratum and fold |
| T6 | P and Q passed with one, two and three folds, first-order and corrected curves. Checked declared features, multiple slots and levels, prefix-only rescue, singular prefix, held-out training, genuine .5 and fillers, saved fields, pooled regimens, SDR, IPSI, weighted cells and hazards. Wrong-hazard targeting took 16 steps with mapped gap 9.312e-12. One- and two-cause replays matched. | Drop κ, reverse the reference, lose off-risk terms, use subpanel mass, change packed order, substitute observed Gram, feed coded features to declared loadings |
| T7 | The spy counted zero correction scores in seven raw passes and exactly two in each of 46 raw failures across MSM, differences and blip. The weighted admission-pass/solve-fail case passed. | Remove the second correction |
| T8 | Point flags were false/true/false/true and slope .5388144594 per SD. Longitudinal flags were false/true/false. Verified both extreme scales, horizon cancellation, cause selection, direct weighted operators, no public verdict for V, saved contrasts, covariance, plots, truncation, tilt, deletion, JK1 and bootstrap. | Remove row scaling in each reader at each extreme, drop a recovered draw, pool horizons, use absolute tolerance, use exact equality |

All 48 combinations of three point projection types with strata, clusters, weights and missing outcomes on or off passed the fit, bootstrap, save/load and truncation checks. A longitudinal working model excludes the frequency shortcut. LTMLE and SDR took materialized refits and matched the explicitly materialized controls.

## Comparison with BASE

- **930 matching records** across estimates, predictions, scores, curves, covariance, limits, draws, counts, warnings, labels, folds, repeats, saved results and retargets. Arrays were compared by dtype, shape and byte digest. Another 29 direct byte records matched, including coarse rules beside refined fine rules.
- Of 3,771 admitted weighted cases, 2,866 solve Grams passed raw and matched exactly. For 905 refinements the largest mapped coefficient move was **1.21095861e-9**. The largest fine-rule move in the sibling check was 2.20848e-12.
- The stress solve outside BASE admission moved by .001368985 at 45000.13. Its BASE coefficient error was .001369049. This is separate from the admitted weighted panel.
- The five changed JK1 columns moved by at most 2.35635e-11 in standard coordinates. The interval moved from [−.175420861474583, .096960712663943] to [−.175420861481489, .096960712670849].

| Seed and origin | BASE draws retained exactly | Recovered | Endpoint change |
| --- | ---: | ---: | --- |
| 405 at 315 | 44 | 16 | Lower −.150471 to −.230999 |
| 398 at 305 | 31 | 29 | Upper −.003101 to .072555, now including zero |
| 388 at 305 | 60 | 0 | Both unchanged |

All three analytic parents matched. The changed reports kept all 60 draws. The `kept` indices in both report JSON files identify the BASE survivors used for comparison.

## Commands and last results

Commands used `env/Scripts/python.exe`, the selected worktree’s `src` and root first on `PYTHONPATH`, bytecode disabled and fresh test directories under `tmp`. `check.ps1` records the verification commands. The two new unit files are abbreviated below as the unit pair.

| Command or evidence script | Last result |
| --- | --- |
| `pytest -q` on the initial unit pair against unchanged code | 19 failed, 27 passed |
| Prefix first, then route subsets and the fold file | 3 passed first. Early fixture errors are in `routes1.txt`, `routes3.txt` and `refits.txt`. Corrected subsets passed 10, 5 and 6 checks. |
| Reader subset before and after the QR change | 5 failed, 4 passed, then 13 passed |
| `mutations.py`, `guard.py`, `options.py`, `routes.py` | 30 caught and restored, guard checks passed, 48 combinations passed, extra routes passed |
| `compare.py`, `siblings.py`, `public.py`, `jk1.py` on both trees | 0 unequal raw records, 29 additional matches, five JK1 refinements isolated |
| `selection.py` | 338 matches, 105 nearest in `selected.txt` |
| `CLEVERLY_TEST_TIER=static pytest -q -n 2 --dist loadgroup tests/unit` | 15 failed, 12,197 passed, 1 skipped in 249.10s |
| `pytest -q -n 2 --dist loadgroup` on `selected.txt` | 7 failed, 4,957 passed, 5 skipped, 1,692 warnings in 2,567.02s |
| BASE `failedstatic` and `failednear`, then `verify.py` | Same 15 and 7 failures. Both change-only lists empty. |
| `ruff check .`, `ruff format --check .`, `mypy` | All checks passed. 4,072 files formatted. No issues in 414 source files. |
| `python -m tests.prose --path` for each edited page, `impact.py` | All prose commands exited 0. Docs impact PASS after page review. |
| `docs.py` | Sphinx could not import `myst_nb`. |
| `git diff --check -- docs src tests/unit`, `verify.py` | No whitespace errors. Evidence uses LF and each file is below 1 MB. |

## What remains unverified

**Missing study data, identical failures on BASE.** Two static ledger checks need `tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz`. Four truth and table checks need `property-replicates.parquet` in `tests/canonical/projection_thin_cells/` and `tests/canonical/replicate_thin_projections/`. Two outcome-floor screen cases require the complete `tests/canonical/few_cluster_point_estimands/` record. Missing there are `pilot-cells.csv.gz`, `pilot-data-readings.csv.gz`, `property-audit-rows.parquet`, `property-moments.parquet` and `replicates.parquet`.

**Other BASE failures.** Bash could not start for 13 cases in `test_ci_scope_sites.py`. The hazard one-block golden test missed by 1.33059203e-10 absolute, 1.62612535e-9 relative, on both trees. No tolerance changed.

The skips concerned lean-checkout size, Torch, CatBoost, the calibration pilot and two platform memory facilities. The offline HTML build, the remaining CI files and integration with the unmerged X356 and X381 changes remain unchecked. No full suite or study was run.
