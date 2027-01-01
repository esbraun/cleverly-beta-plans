VERDICT: not clear — 0 blockers, 1 major, 0 minors

## Major — a mixed result loses its summary

At 58e9202d, `src/cleverly/_summary/_estimates.py:851-883` appends two notes coded `skew_widened`.
`src/cleverly/_summary/__init__.py:367-369` rejects the duplicate. Both parents summarize the same fit successfully.
`rows/X396/evidence/merge-reading/compare.py` reproduces this in `mixed()` with 2,000 binary observations, five folds and three repeats.

| Revision | ATE | Static RR | Summary |
| --- | --- | --- | --- |
| 36fb6893 | skew_t | log | OK |
| 30b94302 | identity | log_skew_t | OK |
| 58e9202d | skew_t | log_skew_t | `ValueError: two notes share a code` before and after reload |

**Smallest fix.** Join the applicable sentences in one `skew_widened` note, retaining each sentence’s own names. This worked in memory before and after reload. Add the mixed fit as a regression test.

## Answers

1. **Both calculations survive.** The mixed summary fails. `src/cleverly/estimators/iptw.py:2224-2226` preserves both adaptive records and the unclustered RR marker.
   Separate repeated AdaptiveIPTW fits retained positive policy allowances and widened static RRs overall and in both strata. Rebuilding the RR from saved repeated means reproduced its limits and p-value.
   A difference rebuilt from saved policy means took leverage while the native difference did not. Their SEs differed on 36fb6893 too. Each route matched its parent.
2. **All 13 single-row fits matched bit for bit** before and after reload. Compared float64 bytes for points, variances, SEs, limits and p-values, plus inference and support statuses, reasons, scales, variance sources and all summary notes.
   Against 30b94302 the seven fits covered single, odd and even repeats, weights, fold targeting with and without inference, and stratified AdaptiveIPTW. Withheld rows supplied points, variance, plug-in SE and status.
   Against 36fb6893 the six fits covered targeted, stratified, even one-step, weighted and stochastic policies plus repeated missing-outcome PAR/PAF.
3. **Each numerical rule applied once.** The mixed ATE and RR each matched their acting parent. `src/cleverly/inference/influence.py:6439-6464,6506-6521` pools complete split variances with displacement on the inference scale, using logs for RR.
   Lines 5111-5115 scale only the base by leverage. Lines 3386-3407 screen RR using final variance. Recomputed the medians and checked one-name covariance for PAR and PAF with positive additions and leverage above one.
   The raw notes correctly name RR for log skew and ATE for strong correlation, above .3 in every split. Neither reaches the reader.
4. **No other join defect found.** Checked callers, signature filters, field copies through strata, folds and medians, shared policy-ratio tests, fixtures, reader allow-list, tiers and docs map. The keyword-only `_static_rr` remains visible as on main.
   All seven changed entries in `tests/canonical/recorded-before.md` survived. The documented primary and repeated losses of 32 and 28 agree with `static_arm_rr_interval/verdicts.csv`.
5. **Tests and Ruff** are summarized below.

## Commands and limits

- `git show --cc 58e9202d -- src` showed three resolutions. `git diff --check` against each parent over src, tests/unit and docs gave no output.
- `python plans/rows/X396/evidence/merge-reading/run.py` checked each import against its tree. Last lines were `13 single-row fits identical before and after reload` and `one combined note renders before and after reload`.
- `python -m pytest -q -n 2 -p no:cacheprovider --basetemp <fresh> --tb=short` on the nine changed unit test files plus test_docs_map.py and test_test_tiers.py gave `1 failed, 320 passed, 80 warnings in 157.22s (0:02:37)`.
- Excluded seven registered-draw cases with `-k 'not (test_adaptive_iptw_pairing_design and (in_sample_targeting_defects or fold_defects or cross_fitted_targeted_loop or subject_rows_carry or package_tilts))'`.
- Only `test_static_arm_rr_interval_design.py::test_committed_verdicts` failed at line 134. `git ls-files -t` reports `S tests/canonical/static_arm_rr_interval/rows.parquet`. This lean checkout omission is left to CI.
- `python -m ruff check --no-cache` gave `All checks passed!` and `python -m ruff format --check --no-cache` gave `4136 files already formatted`.
- In plans, `python tools/plans_check.py` gave `plans-check: 0 error(s), 5 warning(s)` for unavailable archive commits.
- No full suite or study reruns. CI retains test_method_evidence.py and installed-package checks in test_package_metadata.py, test_plotting_diagnostics.py and test_refute_checkpoint.py.
