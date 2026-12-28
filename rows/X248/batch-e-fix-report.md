# Batch E: fix of the independent review findings

## Open questions

None. The repairs are complete in both worktrees. Nothing was committed or pushed.

All 11 findings reproduced. **501 tests passed** across the six changed test modules. The new cross-design test passed in 15.11 seconds in the combined run and 25.69 seconds independently, both in one process.

## Findings

| # | Reproduced | Repair | Regression coverage |
|---|---|---|---|
| 1 | Yes | Shared the sampling-design declaration checks with the listing, preserving engine validation order. | `test_crossed_catalog_matches_previews` |
| 2 | Yes | Shared the longitudinal replicate exclusion for all three baselines. Fixed doses with BRR now list no available method. | `test_catalog_design_exclusions`, `test_fixed_dose_gformula_control` |
| 3 | Yes | Asserted every design row’s availability and exact `only` value independently. The hint translator rejects unconsumed text. | `test_catalog_design_exclusions`, `test_unknown_alternative_is_not_an_advertised_plan` |
| 4 | Yes | Shared the OAT treatment-pool restriction. Excluded impossible projections and retained feasible in-sample alternatives. | `test_crossed_catalog_matches_previews` |
| 5 | Yes | Applied the composite-indicator restrictions, including in-sample fitting, per-arm OAT and incompatible clusters. | `test_crossed_catalog_matches_previews` |
| 6 | Yes | Weighted estimated declarations on difference projections now require `guard=()`, explicitly identified as ordinary TMLE. | `test_crossed_catalog_matches_previews` |
| 7 | Yes | Excluded continuous log ratios with negative observed outcomes. The reason identifies the difference scale as a different question. | `test_negative_outcome_precludes_log_ratio_even_in_sample` |
| 8 | Yes | Qualified clustered recommendations by target, family, projection and missing treatment. Preserved clusters and weights. | `test_cluster_alternatives_keep_the_declared_question` |
| 9 | Yes | Narrowed both API docstrings and the refusal guide. Updated the clustered advice in the technical reference. | Preview matrix and documentation review |
| 10 | Yes | Replaced the per-stratum scans with grouped live-PSU counts, preserving empty strata and fold resolution. | `test_live_psu_counts_and_fold_draws` |
| 11 | Yes | Restored exact settings, requested strategies and complete alternatives in the five shared test locations. | Shared assertions and focused M6 mutation test |

### Mutation results

| Mutation | Original tests | Repaired tests |
|---|---|---|
| Fabricated availability with `only="cross_fit=False"` | Passed fixed, case and phase | All three failed |
| Appended `or strategy='greedy'` to paired-BRR advice | Passed | Failed |

The independent four-fit g-formula control also passed.

## Further wrong rows found

- Restricted treatment adjustment also invalidated incremental-mean TMLE. The listing now shares the engine’s refusal.
- EP without a fixed projection model also advertised impossible zero-based bounds for negative outcomes. Fixed and tested.
- Fixed-dose designs with replicates reached the baseline replicate refusal before the fixed-dose refusal for g-computation and IPW. The listing now preserves that precedence.
- Missing treatment with a continuous risk ratio reached the outcome-family refusal before the clustered OAT refusal. The listing now reports that first refusal.

No known incorrect row from the exercised matrix remains unresolved.

## Shared tests changed

| File | Reason |
|---|---|
| `test_clustered_ctmle_methods.py` | Restore full hint equality and exact clustered advice. |
| `test_point_targeting_settings.py` | Restore equality for the complete scale hint. |
| `test_fold_policy_rules.py` | Require the actual greedy strategy and complete alternative. |
| `_capability_sweep_support.py` | Require the actual OAT strategy and complete refusal text. |
| `test_group_a_experimental_fits.py` | Restore the actionable clustered alternative check. |
| `test_replicate_weights.py` | Verify grouped counts, empty strata, fold caps and assignments. |

The main catalog regression coverage is in `test_causal_study.py`.

## Before-and-after comparison

Compared the repaired library with `635c98ff` using a temporary source archive.

| Check | Result |
|---|---|
| Seven TMLE fits | Identical result tables and captured warnings |
| 48 method previews | Identical counts or refusal types and codes |
| 256 randomized PSU layouts | 180 identical fold draws and 76 identical refusals |
| 247 profiled listings | Zero observed training, planning, fold draws or warnings. Python and NumPy random states unchanged |

The fit comparison covered ordinary, clustered, missing-outcome, two-phase, case-control, paired BRR and unpaired BRR designs. It included estimates, standard errors, confidence intervals and support labels.

The grouped counting probe at 16,000 PSUs took approximately 1.03 ms after repair, compared with approximately 30 ms in the initial reproduction.

## Commands and results

| Command | Last line or result |
|---|---|
| `python -m pytest -q --durations=8` on all six changed test modules | `501 passed, 971 warnings in 148.56s` |
| `python -m pytest -q tests/unit/test_causal_study.py -k crossed_catalog --durations=1` | `1 passed, 178 deselected in 31.21s` |
| `python -m pytest -q tests/unit/test_capability_row_sweep.py -k 'M6 and reconfigured_ctmle_clustered'` | `1 passed, 3821 deselected in 7.78s` |
| `python -m pytest -q tests/unit/test_two_phase.py` with `MPLBACKEND=Agg` | `127 passed in 223.03s` |
| `ruff check .` | `All checks passed!` |
| `ruff format --check .` | `3954 files already formatted` |
| `mypy` | `Success: no issues found in 406 source files` |
| Scoped `tests.docs_impact` against `635c98ff` with the updated PR body | `PASS` |
| Scoped `git diff --check` in both worktrees | Clean |

Updated `plans/rows/X248/pr-body.md` with the corrected release notes and two additional documentation waivers for conditional-effects pages that already state the zero-bound requirement.

## What I could not check

- The offline Sphinx build stopped because `myst_nb` is missing. No network access was attempted.
- I stopped the additional full capability sweep at 17% after the changed modules and focused M6 mutation passed. The complete sweep has no verdict.
- The checkout is lean. I did not run the full repository suite or validation studies.
- The comparisons establish equivalence on the tested designs and settings, without establishing numerical identity for every possible fit.

No notebook output required regeneration. No threshold, seed, support label, study file, registry row or public option changed.
