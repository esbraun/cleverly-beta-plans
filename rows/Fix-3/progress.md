# Fix-3 progress

## 2026-11-12: PR 1 implementation (plan rev 4, section 7 item 5)

Branch `claude/project-thread-ehxpx0` in cleverly-tmle, base `1702164`, commit `8a94b61`
(pushed). Scope is PR 1's code
and study modules. The design re-review of the held-out laws, the declaration commit, the runner
brief, the run and registration are not done; they come next, in that order.

### What landed

- `cleverly.inference`: `kish_count(curve, *, rows=None, centered=True)` (no floor; neither
  origin/main nor a branch had it in `src`, so PR 1 adds it and Fix-2 reads it),
  `satterthwaite_df`, `constant_outcome_cells`; `ParameterEstimate.outcome_family`,
  `small_sample_df` (init=False, set in `__post_init__`), `effective_df`, `interval_scale`;
  `make_estimate(outcome_family=...)`; float `df` through `delta.py` (`inf` is the normal; NaN
  and `df < 1` refused).
- `longitudinal/structural.py`: the one-split branch of `_satterthwaite_df` reads
  `satterthwaite_df` per column (T11 pins it against the old formula at rel 1e-12).
- `tests/studies/evidence/simultaneous.py` imports the shared `kish_count` (arithmetic
  unchanged).
- Row columns: `SMALL_SAMPLE_COLUMNS`, `WITHHELD_TRIGGERS` and `small_sample_columns` in
  `tests/studies/evidence/properties.py`.
- Tests: `tests/unit/test_small_sample_reference.py` (T1, T3, T5, T11, T13, T14, T16, T19 and
  the helpers), `tests/unit/test_small_sample_wald_design.py` (every number of
  `heldout_design.out` parts 1 and 2 except the parquet column, `rev3_sizing.out`,
  `rev4_sizing.out`, `empty_cell_prob.out`, review 3's `design_checks.py` and
  `rev4_checks.py`; the rule and its vector twin; triggers; CellMeans; fit plumbing).
- Study modules, not registered (score-assessment precedent): `tests/studies/small_sample_laws.py`,
  `tests/studies/small_sample_wald.py`, `tests/studies/small_sample_wald_properties.py`,
  `tests/canonical/small_sample_wald/regenerate.py` (declared red-cell reading).

### Validation

- `ruff format .` and `ruff check .`: clean. `mypy`: no issues in 231 files.
- `pytest -q -n 4 --dist loadgroup` over the two new test files, `test_study_provenance`,
  `test_canonical_runner_parity`, `test_canonical_line_endings`, `test_canonical_regenerate`,
  `test_inference`, `test_sparse_influence`, `test_documentation_api`, `test_serialization`,
  `test_assessment_cache_keys`, `test_cluster_status`, `test_derived_scale_and_bootstrap`,
  `test_few_cluster_reference`, `test_simultaneous_cells`, `test_structural_model_check`,
  `test_band_scale`, `test_contrast_conveniences`, `test_summary_coverage`,
  `test_refusal_codes`: 2295 passed. After completing `STUDY.modules` (the provenance walk
  found 7 transitive modules missing): provenance and design tests, 185 passed.
- `sphinx-build -W --keep-going -b html docs <scratch>` from the project venv (what `nox -s
  docs` runs, without its fresh install): build succeeded. No doc source changed, so
  `python -m tests.prose` was not needed.

### Declaration smoke

2 replicates of each of the 16 non-held-out groups through `generate_property_artifacts`
(budget 2, group filter), 27.7 s on 4 workers, no failure, every declared non-held-out cell and
control present; summary, witness row, falsifier table and the property rules' clauses and
candidates ran; `property_accounting` with no record returned empty. Primary: 2 replicates
through `draw_and_fit`, and `extra_artifacts` on a 1-replicate n = 500 primary. **No estimator
was fitted on H1, H2 or H3.** The fit plumbing test fits `h1_fit` and `h2_fit` on an L1 frame.
H3's fit is `fit_msm`, the same function as `logit_msm`, which the smoke ran.

### Decisions to review

- D1. `replicate_row` is unchanged; the small-sample columns come from a separate
  `small_sample_columns`, because `replicate_row` feeds about 30 studies and `run_cells`.
- D2. In PR 1 `interval_scale` reports the scale of the shipped `ci`, and `effective_df` is
  documented as not read by `ci`. PR 2 flips both together.
- D3. H2's empty design cell is a `DataError` from `CellMeans`, so the harness records a failed
  fit with that reason. `empty_design_cell` is not a row trigger (no row exists), so
  `WITHHELD_TRIGGERS` holds `""`, `constant_cell`, `out_of_range`.
- D4. The primary rows hold the shipped interval (the baseline); the rule's reading of the same
  fits goes to `primary-rule.csv` (an `extra_artifacts` hook), because the driver drops extra
  primary columns. A red primary `ey[1][V=2]` is the owner's registered shortfall;
  `regenerate.py` says so.
- D5. Multi-estimand cells are split per estimand (`_ey1`, `_ate`, ...): a summary row reads one
  estimand.
- D6. Reported, control and witness rows take the diagnostic role (no accounting). Controls are
  real replicate rows (one per control per gated cell); the witness is a summary row, since its
  replicates are a data-chosen subset that `require_accounted` cannot hold.
- D7. Composite and MAR fits use `simultaneous=False`: the band changes no point estimate or SE.
- D8. H2 uses the default `g_bounds` (plan silent; H1 states the default).
- D9. `rare` truths stay Monte Carlo (4,000,000 draws) as the plan says; the design test checks
  them against 80-node quadrature (within 6e-5).
- D10. A leverage row's `passed` holds the declared red reading (both legs and the SE-ratio
  interval containing 1); it gates nothing.
- D11. The held-out family is named `heldout_coverage`.
- D12. The two parquet-based numbers (the median fitted df of part 1, the leverage smoke) are not
  recomputed: the parquets were not kept.
- D13. Legs through the shared accounting: the lower leg is the shared `coverage` interval with
  withheld fits as misses, and the accounting's worst case (lost fits as misses) is exactly the
  declared lower leg over all R; the upper leg's candidate set is the complete case, since lost
  fits are absent from the shown-only leg by declaration. The paired gain's candidates add lost
  fits to `c`. `lower_leg_ci_*` publish the declared lower leg over all R directly.
- D14. Rows use `plugin_std_error` as `std_error` (the rule's SE). A fit whose plug-in SE is 0
  would be an `invalid_result` failure under the harness's row rule, a lower-leg miss either way.
- D15. The witness's interval on a fit whose estimate sits on a bound is the point itself (the
  range-logit interval is undefined there); it never covers.
- D16. `non_h1` control reads the shared coverage upper end below 0.90 (withheld as misses,
  lost fits imputed by the shared S2 candidates).

### Plan discrepancies found

- Plan 5.4 says `rare_ate` "would pass with probability 0.49"; `rev3_sizing.out` and
  `rev4_sizing.out` print 0.8440 (at w = 0.0157, coverage 0.9556), and the design test pins
  0.8440. The exact share is 0.01558 (the script rounded it up to 0.0157). Either way it stays
  reported; the plan's number should read 0.84.
- Plan 5.2.2 gives H3's withheld share as 1.1e-8; `rev4_sizing.py` priced it at 0. Negligible;
  `DECLARED_WITHHELD` keeps the sizing's 0 and the test allows 1e-6.

### Still open

- Design re-review of H1-H3, then the declaration commit, runner brief, run, registration
  (`registry.py` entry, the evidence page, `KNOWN_GAPS` if any). The run's cost was not timed
  beyond the smoke: 32 non-held-out fits took 27.7 s on 4 workers.
- R4-1 and R4-2 (review 3) belong to PR 2.
