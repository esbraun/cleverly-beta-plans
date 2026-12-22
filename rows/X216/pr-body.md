## X216 · Match point shift support to each density study

Start with `src/cleverly/_support_rows.py` for the two policy grids and `src/cleverly/_support.py` for the fit-wide decision. A known density qualifies on T21 for +0.25 uncapped or +0.5 capped at 3. The learned-density row covers +0.5 and +1 uncapped or +0.5 capped at 5, with its existing 40-bin and splitting conditions. These are the policies measured in the studies. They do not set universal dose thresholds.

Each measured mean and the natural mean can qualify. A supported difference needs one natural and one measured active policy, in either order. An unmeasured policy or comparison leaves the estimates and intervals available and marks the fit experimental. Extrapolation warnings remain independent.

## Evidence and shared tests

On the base, 17 public cases exposed nine incorrect labels and eight stale limits. All 17 passed after the change. The three edited modules passed 151 tests. The tests check both routes, bounds, measured comparisons, reversals, warnings, and numerical equality on retargeting.

- `test_policy_map_label.py` replaces unrestricted shift assumptions on these two rows with exact grid checks. It substitutes identity references to avoid accidentally requesting identity against identity, and keeps the map mutation test.
- `test_point_shift_learned_density_design.py` checks the new limit alongside the original study declaration and verdicts.
- `test_point_tuned_cap_support.py` uses the measured known cap 3 for the fixed positive and retains the tuned negative. No threshold or exemption changes.

## Validation

The separate support, shift, sweep, plotting, band, serialization and tier checks passed 2,691 tests. Ruff lint and formatting, mypy, prose, docs impact and the strict nox docs build passed. Both identity constructor examples ran after the review correction.

The Windows fast suite at 8c56abdf06c had 81,727 passes, 2,827 skips, 11 expected failures and one failure. The T21 page listed seven limitations while the grid required eight. Restoring the targeting limitation and naming the oracle SE ratio brought both pages into agreement with the grid. The two studies' method-evidence tests then passed (125 passed, 21 skipped). The count test and thresholds are unchanged.

After merging the main repair through #1249, 3,244 tests passed across the policy, support, bootstrap, sweep, plot and related modules. Ruff lint and formatting, mypy, prose and the strict docs build passed on 62ae6e3fb06.

## Study classification

The studies `shift-policies`, `point-shift-learned-density`, `mtp-density-tails` and `policy-point-mtp` are unaffected. The calculations, inputs and verdicts stay unchanged. The uncapped wrong-policy control reads the estimates and standard errors. It does not establish interval coverage for that shift. The learned primary study used 1,200 draws for means and contrasts, and the 19,600-draw checks covered contrasts only. No additional support is claimed, no evidence artifact changed and no rerun is indicated.

Docs-waiver: docs/user-guide/results-assessment.md: Reclassification uses the requested estimands for shift comparisons. The result fields, export instructions, saving and loading behavior are unchanged.
