# X429 — Ready for review

**S3 confirmed.** No Google run pending. No library edits, commits or pushes.

**Rule.** Divide each AdaptiveIPTW tilt column by its weighted mean absolute value, using one for zero mass in the column. Divide the resulting coefficient by the same factor before recording or replaying it. Keep the bounded update and judge convergence after the usual refit in original units.

**User impact.** At multipliers 1, .01, .002, .0001 and 1e6, BASE warned on 0, 0, 6, 20 and 0 of 20 samples for each mechanism. The prototype cleared all 200 fits. Declared probabilities kept intervals, estimated probabilities kept points only. Genuine failures still warn. No label work.

**Evidence.** At .0001 the largest ATE discrepancy from an independent clipped root fell from 6.86e-8 to 3.56e-13 SE. At ordinary scale the largest ATE change was 3.54e-13 SE. Three influential rows and a direction of 1e-100 both solved. An impossible bounded score stayed at .1. All four applicable X415 pairs passed.

**Studies.** Four registered studies can read changes. Retain all four with provenance notes, 0 CPU-hours of reruns. The attack check used .00771 CPU-hours. Keep the repair local because the other callers already work on stable scales.

**Limits.** No individual replicate counts from the lean checkout, external paper verification, full suite or independent challenge. X396's plan was absent, so I checked its branch. The frequency describes the paired design only.

## Commands and last results

- Starting date -u returned Fri Jan  1 21:57:39 UTC 2027.
- git clone --filter=blob:none --no-checkout for both repositories, sparse-checkout set --no-cone --stdin, checkout and rev-parse returned 948ca9026 and 2f0915562.
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project ended with wcwidth==0.9.4. cleverly.__file__ resolved to the pinned source.
- git show origin/codex/x415:tests/unit/test_estimator_invariances.py supplied battery.py, 1357 lines. Use Python 3.13 with tmle/src, tmle and the battery module on PYTHONPATH, one numerical thread.
- python check.py and python norm.py ended at estimated 1e6 with 20 tolerance stops each.
- python oracle.py ended at 1e6 with zero misses and maximum component error 3.86e-13 SE.
- python callers.py ended at missing 1e6 with 20 observation and 10 treatment solves.
- python battery_run.py ended with norm atmle 2.220446049250313e-16.
- python attack.py ended with tiny norm 7.401486830834377e-17.
- python count.py ended with adaptive_iptw_repeats failed_replicates 0.0.
- Network destinations were github.com/esbraun/cleverly-tmle, github.com/esbraun/cleverly-beta-plans and the Python package index distribution service.
- Ending date -u returned Fri Jan  1 22:07:08 UTC 2027.

