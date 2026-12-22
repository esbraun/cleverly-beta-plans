# X237: labels that Part A moves

Read on 2026-12-22 on cleverly-tmle branch `claude/project-thread-ci8r2m`, by logging every width past its
limit while 132 test files that fit in sample ran. `d` is columns, `m` effective units.

## Registered studies

- **Moved:** the 40-cluster `unequal_crt` cell of `clustered-in-sample-tmle`, fitted for the ATE alone (3 columns on
  about 31 effective clusters treated whole). Section 4 of the plan names it. Its 60- and 100-cluster cells stay.
- **Gained the reason, already experimental:** `T59` replicate cells (4 columns per arm on 24 to 100 units).
- Every other study stays inside. One replicate of each of the 54 in-sample primaries was fitted and its largest ratio
  scaled to the smallest `n` in the study's committed property rows: at most .014, except `projection-compositions`
  (18 columns per arm), whose random units `test_design_width_studies.py` draws. Studies whose outcome learner is
  known read 0 columns.
- **Reporting record, not a gated cell:** `two-phase-tmle-small` at 1,000 rows. The case-cohort Kish size is under
  the 150 that 3 columns need in 0.7% of 1,000 draws. The gated study at 4,000 rows never is.

## Tests whose small fits moved, on a matched row

| row | d | m | unit |
| --- | --- | --- | --- |
| `C11.binary` | 3 and 5 | 122 and 240 | arm rows and rows |
| `C11.bounded`, `C11.weighted`, `C11.k_arms` | 5, 5, 8 | 240, 223, 240 | rows |
| `D10.tmle_outcome_treatment` | 2 | 98 | rows |
| `T-two-phase-tmle.shift` | 4 | about 100 (400 rows drawn) | rows |
| `T01.binary` | 3, 18 | 128, 400 | rows |
| `T01.continuous` | 5 | 150 to 210 | rows |
| `T06` | 28 | 463 | arm rows |
| `T11.in_sample` | 4 | 12 | clusters, equal shares |
| `T12` | 4 | 80 | clusters |
| `T18`, `T30`, `T53.in_sample.binary` | 5, 6, 2 | 75, 120, 48 | arm rows |
| `T25` | 4 | 152 | rows |
| `T43`, `T57.in_sample` | 3 to 6 | 40 to 1,200, or undeclared at 2,000 | learned rule |

Each test that asserted the old label now draws enough rows for its row, or asserts the new label. No limit was raised.

## Documentation examples

About 45 examples fit 5 columns on 200 rows in sample (`T01.continuous`, already experimental for undeclared
bounds) and now also carry the width reason. They are in the README, the quickstart, `estimands.md`, `refutation.md`,
`validation-methods.md`, `data-design.md`, `learned-rules.md`, `trial-with-external-data.md`,
`dr-tmle/supported-estimands.md` and the docstrings of plots and results. All still run. The docs phase decides which draw more rows.
