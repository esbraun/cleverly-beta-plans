# X416 and X405 join

JOIN f5deb749b596a89ef9f1d75e6c558134f4ed80ea merged main fc3b85b91 into 2ec9914f3.
Git merged both shared files cleanly. Verified that tests/tiers.py kept both
once-only registrations and tests/docs_map.py kept the study tools area and guards
alongside main's entries. No manual conflict resolution was needed.

The two learned-rule studies now use binary_pairs for shown statistics and
withheld loss completions. X405 imputes every lost interval as shown (v=0).
X416 can enumerate further withheld intervals. With none originally shown,
X405 still fails every split. Zero hits and all hits retain exact binomial bounds.
coverage_upper reads stored endpoints without rounding or recomputing them.
Control gates still use < and the band still includes both endpoints.

## Comparison

cmp found byte-identical output for 3,856 cases across both studies.
21 test decisions and 55 saved gated rows were checked, plus 864 count cases
and 2,916 endpoint cases at and adjacent to 0.92 and 0.98.
The count cases include all candidate labels, slacks, decisions and worst witnesses.
Changing the shown denominator to total deliveries in memory failed X416's
test_withheld and eight X405 accounting cases (9 failed, 20 passed in 0.77s).

## Checks

- Seven touched files — 570 passed, 1 skipped, 70 warnings in 522.75s (0:08:42)
- Three runner smoke cases — 3 passed in 48.65s
- Static tier — 2 failed, 12424 passed, 1 skipped in 123.31s (0:02:03)
- Main rerun — 2 failed in 21.78s
- Ruff check — All checks passed!
- Ruff format check — 4151 files already formatted
- mypy — Success: no issues found in 418 source files

The same two continuous-time ledger tests failed on main and the join.
Both need continuous_time_longitudinal/longitudinal-rows.csv.gz, outside the
permitted study data. These two ledger checks remain unverified.
The lean size check skipped, as did the optional PyTorch case (torch absent).
Only thin_node_supplement (property-replicates.parquet and replicates.parquet)
and static_arm_rr_interval (rows.parquet) were added to the sparse patterns.
No registered study was rerun. Scripts and results are in evidence/join/.
