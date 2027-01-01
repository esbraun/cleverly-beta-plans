# X423 — Ready for review

**S3. No Google run pending.** Both defects reproduced. No library code changed.

## Rule

Count positive observations for DR stopping and bounded tilt decisions. Build each direct Riesz dictionary and penalty search on positive training moment rows and restrict diagnostic checks to positive mass. Keep every row in the design, prediction arrays and variance calculation.

## User impact and evidence

Adding 60 zero-weight rows moved 6/20 DR estimates and 20/20 direct estimates beyond one millionth of an SE. Both examples still showed experimental intervals. DR stored a warning about flexible reduced regressions. The trial kept the intervals and matched the known original sample after mapping uncertainty to full n, within 2.21e-9 SE across 40 pairs.

The hardest cases were a three-fold fit taking 22 instead of 13 rounds, a single row changing 17 columns to 26 and a false tail warning at Kish share .09990. Keep outer splits and unweighted ranks among eligible rows. Recheck inference losses with the owner.

**Studies.** Zero demonstrated movers or required reruns among 253 registrations. Budget 0 study CPU-hours. The paired smoke used .02152 CPU-hours. Missing draw files prevent an exact count. The X396 plan was absent, so its overlap rests on the branch log. X421 integration, full guards, all-positive byte checks and the complete X415 battery remain build checks.

## Commands and last results

Start date -u reported Fri Jan  1 21:32:15 UTC 2027.
Sites used were GitHub for the two repositories and the Python package index for locked dependencies.

- git clone --filter=blob:none --no-checkout for both repositories, sparse-checkout set --no-cone and checkout at the pins. rev-parse HEAD returned f53face3e2e2b3bfe2810f4562e5e466f2764da6 and 87ca9e1f80b792e5a1107f621a97bfcad816bb55.
- git -C tmle fetch origin codex/x415 ended with codex/x415 -> FETCH_HEAD. git show supplied test_estimator_invariances.py as inv.
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project ended with wcwidth==0.9.4. cleverly.__file__ resolved to the pinned source.
- With PYTHONPATH=tmle/src:tmle and one numerical thread, run python on each probe except trial.py and studies.py with inv as argument, then repeat with TRIAL=1. check.py restored .14418303 at unchanged penalty. sample.py ended with 20 direct comparisons and zero misses. limits.py gave 1.72e-15 SE after the carry fix. stops.py restored [.00825115 .00823405]. routes.py ended with (False,) for the positive-only history.
- python on studies.py returned [[253, 4260, 421129, 260, 253], [37, 542, 120770, 38, 37], [9, 262, 373, 9, 9]].
End date -u reported Fri Jan  1 21:45:30 UTC 2027.

