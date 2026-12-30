# X359 build report, rev 6

## Open questions

None for the two decisions. The four exact-law tests pass unchanged. The full study gates remain open.

## Decisions and departures

On 2026-12-30, **both the reference measure in section 2a.4 and the numerical zero rule were settled after seeing numbers**. The reference gate remains 1e-8 for point gaps in reference SEs and RMS curve gaps in reference SDs. The largest individual row gap in SEs remains diagnostic.

The estimated projection now removes a column before normalization when its weighted RMS is at most 1e-12 of its natural size. For (9) that size is the RMS of the term over the initial bounded arm probability. **(10) has two divisors**. Its treatment residual already divides by the current probability at the reduced fit's bounds. The observed column also carries the arm indicator and divides by the reduced probability at the targeting bounds. Equation (8) uses its own observed RMS. The 1e-9 singular-value cutoff stays. No new setting, label or study change.

Both BASE refusals stay. `simulated_confounding` refuses a projection coefficient and `cluster_variance="jackknife"` refuses this fit. Replicate-weight JK1 remains separate. The plan and technical reference now require the weighted fold sum in `rows/X356/plan.md` rev 5, section 2, to vanish in probability for the shared coefficients. Mean-square convergence alone is insufficient because the coefficients use held-out treatments and outcomes.

## Exact laws

Maximum absolute curve gaps from `evidence/build/laws.py` follow. BASE is `fcae02df915bfdb07c1e94d8c87d6d709453331f`.

| Law | 75e8b766 | Rev 6 | BASE |
|---|---:|---:|---:|
| Correct outcome, both guards | 0.22115024 | 1.51e-14 | 1.51e-14 |
| Correct outcome, Q alone | 0.35063752 | 1.24e-14 | 1.24e-14 |
| Correct mechanism | 0.28527487 | 3.33e-15 | 3.33e-15 |
| Three arms | 0.50701443 | 2.40e-14 | 2.40e-14 |

On the outcome law the tilt rank fell from three to zero and the largest probability move from 0.05 to zero. The four relative column sizes ranged from 1.07e-16 to 5.50e-16. On the mechanism law the joint rank fell from six to two and the first plug-in SE went from 0.0408402321 to the oracle 0.0408415670. On the three-arm law the joint rank fell from seven to two. Both sets of six original scores passed.

## Comparisons and smoke

All 84 draw hashes matched `75e8b766` for points, influence curves, plug-in SEs and inference statuses. No column dropped in 68 span calls. The no-drop branch retains the original arithmetic and array layout. All 121 unaffected records in `bits.py` matched both trees byte for byte, including supplied SEs and intervals. The records cover arm means, both update orders, all guards, strata, missingness, empty-guard projections and ordinary TMLE.

| Reference | Counted | Max point | Max RMS | Max row |
|---|---:|---:|---:|---:|
| Ordinary | 25 | 4.39e-11 | 2.71e-12 | 6.58e-10 |
| Declared | 25 | 4.41e-11 | 2.71e-12 | 6.54e-10 |
| Estimated | 25 | 7.75e-11 | 8.02e-11 | 3.19e-8 |
| Estimated two, 300 rows | 5 | 1.22e-12 | 6.83e-12 | 2.02e-9 |

All 80 converged draws passed. Both tilt solvers failed on 300-row seeds 0, 2, 5 and 6, excluded as planned. BASE failed both measures on all 50 guarded main draws. The prior 48-digit check of strata seed 0 located the largest discrepancy in rounding of the fitted column spaces.

Two draws per projection group gave unchanged row counts. `dr_known_4k` had 18, `dr_known_three_4k` and `dr_both_4k` had 8 each, the three slow groups and `dr_glm_4k` had 4 each, `ctmle_points_4k` had 8 and primary had 2. The six finite probe modes gave 24 rows. The equal10 smoke gave 8 rows at each of 20, 30 and 39 clusters. All 48 probe and cluster rows matched `75e8b766` excluding CPU time. The runner brief is byte-identical to the scratch copy and unchanged in plans.

## Tests and mutations

The 66 original cases and 11 additional cases passed. The new cases separate rounding noise from signal at 0 ± 1 and 98.2 ± 0.9 with multipliers 1, −1e-6 and 1e6, exclude zero-weight rows from sizing, verify both divisors in actual fits, check the inclusive boundary, retain a 1e-6 relative signal in a three-arm tilt and require an all-noise tilt to report convergence in zero iterations with unchanged carried predictions. No real column was lost in these trials.

Omitting the size comparison retained a second direction and failed the rank assertion. Earlier mutations covered joint, point-only and curve-only omission, arm sign, outcome units, direct and range-clipped index reads, target clipping, skipping the span and restoring alternation. The original tests also cover ordinary stopping rules, guards, learner routing, foldwise carries, replays, sensitivity and replicate weights.

## Files changed

Relative to `75e8b766`, the library changes are in `src/cleverly/estimators/targeting.py`, `src/cleverly/fluctuation/_span.py`, `tests/unit/test_drtmle_projection_once.py`, `tests/unit/test_longitudinal_mixed_node_sites.py` and `docs/technical-reference/conditional-effects.md`. The static review list records that the new arm indicator reads point-treatment data. The four exact-law tests in `test_drtmle_projection.py` are untouched.

Relative to plans `41cc7dc8`, changes are confined to `rows/X359/plan.md`, `build-report.md` and `evidence/build/`. The evidence includes `compare.py`, `mutate.py`, `laws.py`, `small_runs.py`, `recheck.ps1`, `tiers.ps1`, before-tree records, draw hashes, `r6-*` outputs and the earlier implementation notes in `build-history.md`. No commit or push.

## Commands and last lines

Checks used Python 3.13.7 and NumPy 2.5.5 with the selected tree's source and root first, verified imports, bytecode off and fresh pytest temp folders. Run the evidence scripts from the workspace. `recheck.ps1` runs comparisons and smoke checks. `tiers.ps1 <fresh-tag>` runs the selections below.

| Command or selection | Last result |
|---|---|
| `laws.py` on before, tmle, base | Three-arm gaps 0.50701443, 2.40e-14, 2.40e-14 |
| `compare.py` on the three trees | PASS, 84 identical draw hashes, BASE negative control 50 PASS |
| `bits.py` on the three trees | 121 estimates, bitwise equal |
| `mutate.py` | Omit size raised the expected assertion on shape (5, 1) |
| `smoke.py`, `small_runs.py` | 1.0464 projected CPU hours, 8 matching rows at 39 clusters |
| `ruff check .`, `ruff format --check .`, `mypy` | All checks passed, 4,046 files formatted, no issues in 413 source files |
| `pytest -q tests/unit/test_drtmle_projection_once.py` | 77 passed, 42 warnings |
| `pytest -q -n 2 --dist loadgroup` on `r6-callers.txt` selections | 4 failed, 653 passed, 1 skipped, 4 warnings |
| `CLEVERLY_TEST_TIER=static pytest -q -n 2 --dist loadgroup tests/unit` | 16 failed, 12,110 passed, 1 skipped before registering the point-treatment read |
| `tiers.ps1 <fresh-tag> reader` | 1 passed. All 15 other failing IDs match BASE |
| `python -m tests.prose --path docs/technical-reference/conditional-effects.md` | Advisory findings outside the changed paragraph |

## What remains unchecked

- Bash startup blocked 13 static checks. Missing `tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz` blocked two ledger checks. The lean checkout size check skipped.
- Missing `tests/canonical/ctmle_sequences/r_folds.csv.gz` blocked the registered-label check and two support-row cases. The remaining caller failure requires both 200,000-row one-pass limit fits. The independent pilot summary check skipped.
- No full pilot, declaration, study, full suite or `test_method_evidence.py` run. The smoke cannot establish coverage, certify the runner budget or authorize a support change. Rendered docs remain unchecked because `myst_nb` is unavailable.
