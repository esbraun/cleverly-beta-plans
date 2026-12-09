# X176-F1 fix plan: license marginal-bound limits only up to the measured Gamma

Rev 2, 2026-12-07 (findings review: breakdown table, binary rows, interpolation). Finding: [X176-F1](../../../../external-review/library-audit-2026-12-06/findings/X176-F1.md).
Code at cleverly-tmle main `4e57880a`.

## Problem

Study SH measured the set-interval limits of the ATE bound at Gamma = 1.5 only. The
`msm_bound_limit` rows (`validation/_interpretation.py:2127`, `_sh_rows`) carry no bound on Gamma,
and `marginal.py:1366` (`_limit_reading`) resolves one reading for the whole grid with no Gamma in
the fit configuration. So a fit inside SH's scope prints licensed limits at Gamma 3 or 6.

## Rule

License the SH rows for Gamma in [1, 1.5]: 1.5 is the measured value; a smaller Gamma is a weaker
departure (the same rule the learned-rule omitted-variable rows use, `_LR_STRENGTH`: "A row covers
it and every weaker one"), and Gamma = 1 is the AIPW interval of the fit. Gamma in (1, 1.5) is
interpolation between the measured 1.5 and the fit's own interval at 1; the sentence says so. Every larger Gamma is
descriptive. The pointwise theory (validity at each fixed Gamma) is not read as licensing an
unmeasured Gamma: the quantile level tau = Gamma/(1+Gamma) moves into the tail, where the quantile
and tail regressions converge more slowly.

## Change

1. `_sh_rows`: `strength_max=1.5` in each SH `CalibrationScope`; the sentence states "Gamma up to
   1.5" in place of "at Gamma = 1.5" for the covered range, keeping the measured value.
2. `marginal.py`: `_limit_reading(result, outcome_kind, target, gamma)` sets
   `fit = replace(fit_configuration(...), strength=gamma)` (the `strength` field the registry
   already compares with `strength_max`, `_interpretation.py:915`), and is called once per grid
   row. `MarginalSensitivityRow` gains `limit_licensed: bool` (to_frame column) and
   `MarginalSensitivityBounds` keeps `limit_reading` as the reading of the largest Gamma of the
   grid plus `limit_readings` per row; `limit_descriptive` is true when any row is descriptive.
   (No backward compatibility: callers and tests update.)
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
  Deliberate mutation: dropping `strength_max` from `_sh_rows` makes Gamma 2 licensed and fails
  the test.
- `tests/unit/test_marginal_bound_limit_registry.py` updated for the new scope field.
- Targeted runs: `test_marginal_sensitivity*.py`, `test_sensitivity_summaries.py`,
  `test_marginal_bound_limit_registry.py`, `test_sensitivity_limit_coverage_registry.py`.

## Study

Study moved: none. The registry narrows; no registered number changes, and SH's verdicts (at 1.5)
stand.
