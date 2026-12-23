# X321 Bind the sensitivity limits of the bounds and the E-value to the measured confidence level

S1 fix, found while planning X286 (EFA-103). TRACKER.md, "Fixes first", gives a defect outside a fix
row's own cells its own row.

## Evidence

At cleverly-tmle `8777b6397e22`, three instruments ask the evidence registry about confidence limits
without giving the confidence level: `msm_bound_limit` (`sensitivity/marginal.py:1666`), `ovb_limit`
(`sensitivity/omitted_variable.py:1788`) and `evalue_limit` (`sensitivity/evalue.py:1391`). By that code
a licensed fit reads licensed at any level. This was read, not run. Coverage measured at one level does
not give coverage at another. No wrong number is claimed.

The studies measured different levels:

- `msm_bound_limit` (SH): the two-sided 95% multiplier (`tests/studies/marginal_bound_coverage.py:59`),
  the package default.
- `ovb_limit`, learned-rule rows: each one-sided limit at 0.975
  (`tests/studies/_learned_rule_ovb_limits_law.py:126`, `:1107`). The package default is one-sided 0.95,
  so binding these rows to what was measured makes the default output descriptive. Decide this first.
- `ovb_limit`, SG rows, and `evalue_limit`: not yet checked.

## First step

Reproduce each instrument at a level its study did not measure. Then record the level, and whether it is
one-sided, that each cited cell read.

## Acceptance criteria

- Each row names the levels its cells measured, on the `levels` axis X286 adds. Any other level reads
  descriptive in the object, both summaries, the figure notes and the combined report.
- The learned-rule rows get an explicit decision with its reason, not a silent change at the default.
- Measured positives stay licensed, and a mutation that drops the level fails a test. No number changes.
