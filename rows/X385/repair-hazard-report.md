# X385 repair

**Open questions** — None.

## Changes and controls

1. **Hazard cells.** In `src/cleverly/longitudinal/hazard.py`, `constant_nodes`, `boundary_cells` and `_multinode_boundary_cells` now require positive observation weight and positive regimen probability for levels, slot keys and visit-specific prefixes. In `tests/unit/test_positive_weight_nodes.py`, switching only zero-weight people to the constant arm failed both layouts before the fix. All six cases now pass. Both layouts show **0.34494, SE 0.03165** with `influence_curve`. Switching positive-weight people still gives `constant_node_plugin`. In both repeats, `cells.py` found no boundary cells in the first case and visits 1 and 2 in the second.

   I left `_held_cells` and `follows` unchanged because they already require positive weight. `_reported_cells` delegates selection and filters by horizon. `_weighed` checks followers within the selected positive-weight rows and weights mass and order. `hazard_floors` weights each at-risk visit before forming groups. Slot enumeration, score and working-model calculations use probabilities to construct paths or weights, not to select constant cells.

2. **Projection.** `tests/unit/test_projection_guard.py` checks public SEs for 33547 and 5193 and the plug-in SE for withheld draw 33467. It reconstructs the latter’s cluster reference at 7.028496657 df. In `mutations.py`, setting 5193’s public SE to zero and returning 7 df for 33467 each failed the intended assertion.

3. **Documentation.** `docs/technical-reference/scope-and-refusals.md`, `docs/technical-reference/longitudinal-tmle.md` and `docs/architecture-invariants.md` now give the endpoint rule. Risk 0 or 1 has no interval and takes `out_of_range_plugin` unless an earlier status already withholds inference. `endpoints.py` verified both endpoints with and without prior withholding. Scope distinguishes a zero hazard from an iterated mean carrying later events. The hazard description now requires positive observation weight.

4. **Mixed policies.** Applied `mixed.patch` to `_observed_course` in `src/cleverly/longitudinal/estimator.py`. In `tests/unit/test_fitted_policy.py`, checking every fold on everyone failed the training-only mixed case. All four cases pass with held-out rows. Moving held-out people still withholds inference. Fixed mixed plans matched with one and two splits. The categorical empty-fold control retained scored counts 0, 15, 12, 17, 12. In an extra mixed empty-fold case, SDR matched exactly and LTMLE stopped before the check in both versions because the fluctuation had no outcomes.

## Comparison and checks

Against `f502a4526fe10417bea70ea606877b373c987405`, **all 72 estimates, plug-in SEs and statuses matched exactly** across six positive-weight fits. These covered empty and full cells under one-step and iterative targeting and two multinode regimen sets. Scripts and outputs are in `plans/rows/X385/evidence/repair-hazard/`, including `before.log`, `after.log` and `targets.txt`.

| Command or probe | Result |
| --- | --- |
| `pytest -q -k hazard_reads` and `-k observed_course` in their respective files | 2 failed, 4 passed → 6 passed. 1 failed, 3 passed → 4 passed |
| `python compare.py`, `cells.py`, `mutations.py`, `endpoints.py`, `controls.py`, `empty.py` | Comparisons matched, both mutations caught, controls passed |
| `pytest -q -n 0 --dist loadgroup` on 30 files | 1 failed, 1573 passed |
| `python golden.py` with both original modules | Same failure in `test_hazard_walk_blocks.py::test_the_one_block_fits_are_the_golden_fits`, absolute difference 1.33059203e-10 |
| `CLEVERLY_TEST_TIER=static pytest -q -n 0 --dist loadgroup tests/unit` | 15 failed, 12251 passed, 1 skipped |
| `ruff check .`, `ruff format --check .`, `mypy` | All checks passed. 4089 files already formatted. No issues in 414 source files |
| `python -m tests.prose --path` on each page | All three exited 0. Advisory findings reviewed |
| `python impact.py --body-file body.md` | PASS with six page-specific waivers, excluding `tests/canonical` from Git diffs |
| `python tools/plans_check.py` in `plans` | 0 errors, 5 warnings for missing archive commits |

**Limits.** Bash could not start for 13 CI scope tests. Missing `tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz` blocked two red-cell ledger tests. The offline Sphinx build (`python site.py`) stopped at missing `myst_nb`. I did not run the full fast suite or any study replay. No commits or pushes.
