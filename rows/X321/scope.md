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

## Second fault: the width of an in-sample outcome model

Added on 2026-12-23 from the review of cleverly-tmle PR 1285, because the same instruments and resolver are at fault.
X237 made an in-sample estimate experimental when its outcome model has too many columns for its rows. The five
`ovb_limit` rows O1 to O5 and the `stratum` row of `evalue_limit` (`_sg_rows` in `validation/_interpretation.py`) cover
in-sample fits and bound covariates per row, not fitted columns. A polynomial or spline basis therefore passes, and
the limit stays licensed. Run at `ce21a555907`, an earlier commit of PR 1285:

- Missing outcomes, 2 covariates, a degree-7 polynomial, n = 4,000: `ate` is experimental for its width (0.021 columns
  per row) and `ovb_limit` reads L2. At 0.108 columns per row the printed bounds summary does not mention the width.
- `rr[V=1]` at 0.062 columns per row: experimental for its width, and `evalue_limit` reads L2. That summary does print
  the width, from the estimate's label.

**Harm is not shown.** At about 0.10 columns per row in an arm (n = 2,000, 400 draws) the standard error over the
sampling SD was 0.955 for the lower bound, with Monte Carlo error of about 0.035. The direction is the one X237 predicts.
The tilt intervals had the same fault, and there coverage was about 0.90; PR 1285 fixed them in `cap_tilt`.
`msm_bound_limit`, the learned-rule `ovb_limit` rows and `reassignment` are cross-fitted, so no width applies. The
`time_to_event` row and in-sample `LTMLE` wait for the longitudinal part of X237.

## First step

Reproduce each instrument at a level its study did not measure. Then record the level, and whether it is
one-sided, that each cited cell read.

## Acceptance criteria

- A fit whose estimate is experimental for its width, or whose width could not be read, licenses no `ovb_limit` or
  `evalue_limit`. The object, both summaries, the figure notes and the combined report give the width as the reason.
  Share the width half of `cap_tilt` rather than copy it. Fits inside the limit and cross-fitted fits keep their
  licence, and a mutation control for each instrument fails without the rule. The sentence in `inference.md`, "Other
  intervals", that says these limits do not read the width then goes.
- Each row names the levels its cells measured, on the `levels` axis X286 adds. Any other level reads
  descriptive in the object, both summaries, the figure notes and the combined report.
- The learned-rule rows get an explicit decision with its reason, not a silent change at the default.
- Measured positives stay licensed, and a mutation that drops the level fails a test. No number changes.
