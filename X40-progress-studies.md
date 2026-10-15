# X40 progress: studies S1 and S2

## Step J scaffold (2026-10-15)

Worktree `/home/claude/x40-studies`, branch `x40-studies-local` (base 77e0e6d), not pushed.

| commit | content |
| --- | --- |
| 610fa347 | `tests/studies/mtp_study_tools.py`: the arm-pooled rule, the screens, the necessity power, `run_in_parts` |
| 1e83b5e3 | S1 `mtp-boundaries`: laws B and B', plans p1 to p5, 4 primary scenarios, 7 calibration arms, 4 necessity pairs, pilots, R runner (lmtp pending), design test (37 pass) |
| fea9f05e | WIP of S2, saved by the coordinator across a container restart |
| 1b0cecfe | S2 completed: `mtp-pricing` (law P, lmtp pending) and `mtp-tuning` (law Q, no comparator, `truth_varies_by_replicate`) |
| d13e8e75 | `tests/unit/test_mtp_pricing_design.py` (22 pass), including the review m3 derivative check |

### Smoke, one warm process, n = 2,000

| phase | seconds per fit | CPU-h at R = 6,400 |
| --- | --- | ---: |
| S1 primary (4 scenarios) | 3.4 | 0.9 |
| S1 calibration (7 arms) | 0.77 to 0.86 | 10.1 |
| S1 necessity pairs | 0.9 to 1.6 | 1.5 |
| S1 pilots | | 4.8 |
| **S1 Python total** | peak 0.57 GiB | **17.4** |
| S2 law P primary (6 scenarios) | 0.71 | 0.2 |
| S2 law P oracle / density / classifier at tau 2, 3, 5 | 0.06-0.16 / 4.3-20.2 / 0.55-2.78 | |
| S2 law P cross-fitted LTMLE, SDR at tau 3 | 6.2, 11.8 | |
| S2 law P calibration (12 arms) | 58.9 per replicate | 104.7 |
| S2 law P screen, pilots, pairs | | 42.8 |
| **S2 pricing Python total** | peak 0.72 GiB | **147.6** |
| **S2 tuning Python total** (6 arms, 11.1 s per replicate) | peak 0.27 GiB | **26.0** |

The plan estimated 429 CPU-h for S2. The smoke gives 174.

### Deviations from the plan, for review

- S2 is two records: `mtp-pricing` (law P) and `mtp-tuning` (law Q). A record that reads a
  per-replicate truth cannot declare a pending comparator. The 18-arm pooled rule spans both
  (`mtp_pricing_properties.pooled_replicates`).
- Publication policy is `reporting` for all three, with the red-cell reading declared in each
  module docstring as the merge gate (the vector-mtp pattern), not `gated`.
- Labels: calibration labels cannot hold `__`, so `p4__sdr` is `p4_sdr`. The S2 plans are
  `natural_prices`, `price_up`, `price_down` and `tuned_cap`, because regimen descriptions are
  keyed across studies.
- `reporting/default_density__tau2` is a diagnostic entry point (`default_density` pilot), not a
  registered family.
- Law P's oracle is the exact ratio on the classifier route (`OracleRatio`). The library has no
  oracle-ratio input.
- Noise-control scales are pinned sizing values from the smoke (no closed-form bound on law P
  or law Q).
- The law Q classifier cell declares `boosted(2)` provisionally. Its pilot is its screen.

### Findings from one smoke draw (each needs its pilot)

- The 320-bin `SplineHazard` reports twice the oracle SE (0.030 against 0.0155 at tau 2,
  0.078 against 0.035 at tau 5). The default 26 bins report 0.019. The density cells may go
  to `reporting` under the screen rule. A hazard position relative to the declared support
  could fix it.
- The S1 jacobian control moved little (-0.0062 against -0.0069), and the S1 unit-ratio
  control reported SE 0.0006. The necessity pilot decides both.
- The `classifier_split` control barely moved with the quadratic logistic (0.0048 against
  -0.0011). The rule's depth-4 alternative is declared.

### Library changes needed

None.

### Pilot commands (`--jobs` is the worker count; every pilot saves in parts and resumes)

```text
PYTHONPATH=src:. python -m tests.studies.mtp_boundaries_properties calibration --parts P/s1 --jobs J
PYTHONPATH=src:. python -m tests.studies.mtp_boundaries_properties necessity --parts P/s1 --jobs J
PYTHONPATH=src:. python -m tests.studies.mtp_pricing_properties screen --parts P/s2 --jobs J
PYTHONPATH=src:. python -m tests.studies.mtp_pricing_properties calibration --parts P/s2 --jobs J
PYTHONPATH=src:. python -m tests.studies.mtp_pricing_properties classifier_split --parts P/s2 --jobs J
PYTHONPATH=src:. python -m tests.studies.mtp_pricing_properties default_density --parts P/s2 --jobs J
PYTHONPATH=src:. python -m tests.studies.mtp_tuning_properties calibration --parts P/s2q --jobs J
```

Run the S2 screen before the S2 calibration pilot. Then record the winners in
`SCREENED_CLASSIFIER`. Feed the 12 law P and 6 law Q SE ratios to `pooled_replicates`.

### Known failing tests (expected until step K)

- The artefact-reading tests of `test_method_evidence` for the three new slugs, the grid row
  test, and `test_study_provenance` manifest tests: no artefacts, page or grid row exist yet.
- The runner-manifest parity rows for `mtp_boundaries_runner.R` and `mtp_pricing_runner.R`.
- Present at base: `test_harness_failures[lmtp_vector_adapter.R]` and the vector-mtp manifest
  and provenance-revision tests.
