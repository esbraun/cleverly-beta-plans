VERDICT: not clear — 0 open blockers, 4 open majors, 2 open minors (including partial closures and one new minor).

`d1813ba0` against `87f12b08`, plans `a4a422b6`. **Entries remain 9 in sample and 10 stacked.** All 308 positives from entry up pass. No study verdict, entry, gate, seed, result row or library code changed. The manifest restores primary attribution and 12 module hashes. The repair adds a separate diagnostic stream and 128 aggregate rows.

## Twelve findings

| ID | Status | Evidence |
|---|---|---|
| B1 | Closed | `few_cluster_point_estimands.py:1879–1956,2323–2325`, `test_method_evidence.py:525–528`. Rejected changes to the selection, either source revision and an inherited timing row. All six baseline digests match. |
| B2 | Closed | `manifest.json:99`, `run.log:28,37`, `recorded-before.md:64`. All 49,562 bounds are 0.01. Removing the field fails both checks. Verified `f5fa239f…` → `fa51040a…` and all ten artifact hashes. |
| M1 | Partly closed | `x392_withheld_intervals/run.py:101–105,124–147`, `study-reading.md:47–51`. All 16 designs and 48 reds appear. The three-way join excludes failed fits, leaving six estimated comparisons out. No skew, solver, clustering or harness checks are shown. Maximum coverage upper bound 0.915662. The existing below-floor owner does not resolve the defect review required by `plan.md:332–339`. |
| M2 | Partly closed | `few-cluster-point-estimands.md:182–184,193–202,220–227`. Known probabilities lose 84 intervals and regain 65, with 94 fewer hits. All 2,949 newly withheld since the earlier run have the stated status. For estimated probabilities the diagnostic checks availability, SEs, points and hit totals, but never compares interval endpoints. Unchanged endpoints are unproved. |
| M3 | Partly closed | `few-cluster-point-estimands.md:297,478–479,541` and `validation-grid.md:85`. Assignment, nominal size and grid corrected. Equal clusters need not give J−2. All 100 shown `equal10` fold-evaluated known ATE rows at J=10 use 5, consistent with J−V in `inference/cluster.py:2654–2663`. |
| M4 | Partly closed | `test_few_cluster_point_estimands_record.py:382–404` rejects 423→424, upper limit 0.99 and the two J=9 verdicts swapped. `test_method_evidence.py:5542–5572` rejects 48→47 (17→16 with 31 unchanged) and a changed header. It accepts 0.905→0.906 and both prose edits at `few-cluster-point-estimands.md:205–206`, passes→fails and stacked→fold-evaluated. |
| m1 | Closed | `test_few_cluster_point_estimands_record.py:19–24`. Recovered 107 log and 37 logit exceptions including 38 intercepts, maximum kurtosis 218.86. |
| m2 | Partly closed | `few-cluster-point-estimands.md:463,481–485`. The table gives the bootstrap upper bound. Prose still says “fail to show” and uses the point ratio. 155 failing controls have ratios below 0.80 but upper bounds at least 0.80. |
| m3 | Closed | `few-cluster-point-estimands.md:509–515`. 2,864 fit losses plus 1,966 missing fractions. 525 failing arms across 429 estimates, 134 over bound. |
| m4 | Closed | `few-cluster-point-estimands.md:238–239,254` and `recorded-before.md:64`. Historical 1,719 cells and 38/215,600 losses, retained 1,411 and 8/154,000. |
| m5 | Closed | `few-cluster-point-estimands.md:187–190,516`. Stacked known slope at ten is 0.950429, earlier 0.954482. CPU-hours 1,227.91 and 25.71. |
| m6 | Closed | `roadmap.md:517–521,635` includes this study, per-kind floors and pilot licensing. |

## New finding

Minor — `few_cluster_point_estimands.py:1931–1949` accepts a contradictory `analysis.source` revision or a bogus replacement module digest. Compare the duplicate source records and verify the module hashes. The committed copies agree.

## Commands and last lines

- `git show d1813ba0` by path and `python audit.py`, `python retained.py`, `python mutate.py` in `evidence/registration-repair/` — 504 moment checks, six digests matched, three requested page edits survived. The changed numbers reproduce at printed precision, including 38,928/45,360 passes and primary coverage 2,878/3,000.
- `pytest -q` on the record module, both formerly red tests and the new table test — 27 passed. Both changed modules with `-k 'few-cluster-point-estimands or few_cluster_point_estimands_record or partial_rerun_tables'` — 73 passed, 25 skipped, 18,413 deselected.
- `python observe.py -q --tb=no` on both modules — 3,308 failed, 9,832 passed, 2,359 skipped, 1 warning, 3,012 errors. Missing files, absent replicate keys and lean-checkout refusals account for 6,280 failures/errors. The other 40 assertions concern other studies.
- `CLEVERLY_TEST_TIER=static pytest -q` — 15 failed, 12,311 passed, 1 skipped. Thirteen Bash access denials and two missing `continuous_time_longitudinal` file failures are outside this repair.

No study fits or study seed draws repeated. Raw diagnostic pairs, omitted fit histories and other studies’ absent artifacts were unavailable.
