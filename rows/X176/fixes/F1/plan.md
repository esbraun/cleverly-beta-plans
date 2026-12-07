# X176-F1 fix plan: license marginal-bound limits only up to the measured Gamma

Rev 3, 2026-12-07 (findings review: breakdown table, binary rows, interpolation; plan review:
neutral strength wording, LR-style rule statement, study-read strength, per-row readings only,
boundary witness; finding now blocker). Finding: [X176-F1](../../../../external-review/library-audit-2026-12-06/findings/X176-F1.md).
Code at cleverly-tmle main `4e57880a`.

## Problem

Study SH measured the set-interval limits of the ATE bound at Gamma = 1.5 only. The
`msm_bound_limit` rows (`validation/_interpretation.py:2127`, `_sh_rows`) carry no bound on Gamma,
and `marginal.py:1366` (`_limit_reading`) resolves one reading for the whole grid with no Gamma in
the fit configuration. So a fit inside SH's scope prints licensed limits at Gamma 3 or 6.

## Rule

License the SH rows for Gamma in [1, 1.5], stated the way the learned-rule rows state theirs
(`_LR_STRENGTH`, `_interpretation.py:1944-1947`): Gamma = 1.5 is measured; Gamma = 1 is the fit's
own AIPW interval; the values in (1, 1.5) were not measured and are licensed by the pointwise
theory (validity at each fixed Gamma, DGK) together with those two anchors. Coverage need not be
monotone in Gamma, and the sentence says the in-between values rest on that argument, not on a
measurement. Every Gamma above 1.5 is descriptive: there the quantile level tau = Gamma/(1+Gamma)
moves into the tail, where the quantile and tail regressions converge more slowly, and no anchor
bounds it from above. The SH sentence and the user guide say the same.

## Change

1. `_sh_rows`: `strength_max` in each SH `CalibrationScope`, read from the study's recorded
   Gamma (the artifact's declared primary Gamma, not a literal 1.5); the sentence states "Gamma up
   to 1.5" for the covered range, keeping the measured value. `FitConfiguration.strength`'s
   docstring (`_interpretation.py:198`) and both scope-mismatch messages (`:915-922`,
   `:2800-2807`) become instrument-neutral ("a sensitivity strength above the studied one"), so a
   Gamma reading prints no confounder wording; the learned-rule rows' readings keep their meaning.
2. `marginal.py`: `_limit_reading(result, outcome_kind, target, gamma)` sets
   `fit = replace(fit_configuration(...), strength=gamma)` (the `strength` field the registry
   already compares with `strength_max`, `_interpretation.py:915`), and is called once per grid
   row. `MarginalSensitivityRow` gains `limit_licensed: bool` (to_frame column) and its own
   `limit_reading`; `MarginalSensitivityBounds.limit_reading` (one reading for the grid) is
   removed, leaving the per-row readings and `limit_descriptive` (true when any row is
   descriptive). No backward compatibility: callers and tests update.
3. Summary (`_summaries.py:1141-1166`): when some rows are licensed and others not, the warning
   names the descriptive Gammas ("No validation study licenses the interval for the range at gamma
   2; read it as descriptive"); all-licensed and all-descriptive keep their current text.
4. `limit_breakdown` and the summary's "Where the range reaches 0" table: a limit breakdown that
   lands on a Gamma above 1.5 is marked descriptive in the table, and `limit_breakdown_licensed`
   (property) says so; the point `breakdown` reads no interval and is unchanged.
5. Both SH rows take the cap, the binary one included: the closed form removes the quantile
   regression, but the 1/e correction weights still grow with Gamma, so sensitivity to near
   positivity violations rises.
6. Combined report (`assessment.py` `_marginal_item`) unchanged (it prints no limit).
7. Docs: user guide "Which fits the worst-case bounds cover" and validation-methods "Confidence
   limits" name the Gamma range; the method-evidence page for SH is generated and unchanged.

## Tests

- New unit test: the p06 fit (SH1 scope; small n is not possible, n = 8,000 with 20 columns and
  GLMs runs in about 2 s) licenses Gamma 1 and 1.5 and not 2; the summary names gamma 2.
  Boundary witness: Gamma 1.5 is licensed and 1.5 + 1e-6 is not, on both SH rows (continuous and
  binary fits). Deliberate mutation: dropping `strength_max` from `_sh_rows` makes Gamma 2 and
  1.5 + 1e-6 licensed and fails the test on both rows.
- `tests/unit/test_marginal_bound_limit_registry.py`: the cell configuration carries the strength
  read from the study's `cells.csv` Gamma, so scope containment stays a real check (a 1.25
  wrong-gamma control row stays inside the scope and keeps its role; a cell at a Gamma above the
  cap would fail containment).
- Targeted runs: `test_marginal_sensitivity*.py`, `test_sensitivity_summaries.py`,
  `test_marginal_bound_limit_registry.py`, `test_sensitivity_limit_coverage_registry.py`.

## Study

Study moved: none. The registry narrows; no registered number changes, and SH's verdicts (at 1.5)
stand.
