# X413 switch texts

## Estimate tables

Two single-estimate fits from the same continuous-outcome data. Spacing follows the renderer.

Before, with a caution

    estimate   std. error         95% CI   p-value      df   support
ate     1.62         0.11   [1.40, 1.83]   <0.0001   151.2   experimental

After

    estimate   std. error          95% CI   p-value      df
ate     1.62         0.11   [1.40, 1.83]†   <0.0001   151.2

† Read the caution for this interval.
ate (thin_data, few_rows) — ate arm measured 152.2. Too few rows decide this estimate. Its interval can be too narrow. Compare with an estimate decided by more rows.
Assumptions — No outcome bounds were declared. Unseen extreme values can make the interval miss.

Before, without a caution

    estimate   std. error         95% CI   p-value      df   support
att     1.61         0.11   [1.40, 1.82]   <0.0001   223.5   experimental

After

    estimate   std. error         95% CI   p-value      df
att     1.61         0.11   [1.40, 1.82]   <0.0001   223.5

Assumptions — No outcome bounds were declared. Unseen extreme values can make the interval miss.

## Lines below the table

Use `† Read the caution for this interval.` only for marked intervals. Keep `*` for withheld inference. Give each estimate one line per code. Put all affected places on that line. The pattern is `estimate (name, code) — place measured number. Consequence. Advice.` Use four significant digits. Without a count use `place.` Without a reading for a required comparison use `place could not be checked.` A missing check alone gets no dagger. Use “limits over follow-up” for the stored omission reading.

- thin_data, few_rows — ate arm measured 152.2. Too few rows decide this estimate. Its interval can be too narrow. Compare with an estimate decided by more rows.
- thin_data, few_events — arm 1 measured 9. Rare outcomes can make this interval too narrow. Check the counts of events and non-events.
- thin_data, poor_overlap — arm 0 measured 6.281. Few followers carry half the expected squared weight. The interval can miss. Compare with an estimate for the people who could get either treatment.
- thin_data, poor_overlap — arm 1 measured 1.2. Only one follower is expected in this group (4.0% of the target). If the effect differs there, the interval can miss. Compare with an estimate for the people who could get either treatment.
- thin_data, few_clusters — effective clusters measured 10. Too few independent groups can make the interval too narrow. Use CoverageStudy to examine the cluster design.
- thin_data, heavy_tail — ate measured 3.308. A few observations carry the variance. The interval can be too narrow. Use CoverageStudy to examine rare large outcomes.
- fit_setting, same_rows — in-sample learner. Fitting and evaluating on the same rows can make the interval too narrow. Try cross-fitting.
- fit_setting, limits_bind — limits over follow-up measured 1.08. Limits on weights or chances can shift the estimate beyond its interval. Compare estimates across limits.
- fit_setting, fixed_weights — estimated weights. The interval omits uncertainty in estimated weights and can be too narrow. Use CoverageStudy to examine the effect of estimating weights.
- not_solved, not_solved — targeting step measured 0.02. The interval can miss because the calculation was incomplete. Check the affected step before using this interval.
- experimental, experimental — Benjamini-Hochberg. The theory does not establish the stated error rate here. Treat the reported uncertainty as exploratory.

For a restored level use “Nobody among the 30 treated had the outcome. The interval allows for that, and it can still be too narrow. Check the counts of events and non-events.” Substitute Everybody, the actual number and the group. The count is zero. Otherwise retain “Variance for unseen outcomes was added.” or “Variance for unseen outcomes was flagged.” as applicable. Append the actual `result.check_interval()` or `result.check_interval("ate")` call only when eligible for the six codes in plan 3.1.

Use one “Assumptions — ” note with distinct applicable sentences, including any unperformed checks.

## Three texts

- DR-TMLE when a mechanism is estimated — The interval needs both the outcome model and the treatment, missingness or censoring model to be close to right.
- Fully known mechanisms — With all mechanisms known, the outcome model can be wrong.
- Continuous outcomes without bounds — No outcome bounds were declared. Unseen extreme values can make the interval miss.
- Benjamini-Hochberg — Mark the adjusted p-value with † and use the experimental line above. For Max-T below 4,000 rows use “Max-T family-wise error was 0.08 at 2,000 rows.”

## Fields and other displays

- Estimate objects hold `cautions: tuple[Caution, ...]` and `assumptions: tuple[str, ...]`. In `to_dict()` use lists of records and strings. Each record holds `name`, `code`, `where`, `sentence`, `advice` (strings), `count`, `line`, `share` (numbers or null) and `level_outcome` (two integers as a list or null). Empty lists mean none.
- In `to_frame()` use JSON strings for both lists across backends. Use the same pairs with prefixes `bootstrap_`, `band_`, `simultaneous_`, `adjusted_`, `fold_evaluated_` and `pooled_` where those columns occur. A band exported on its own uses unprefixed names. A nonmember has null band fields.
- Repr, plots and `assess()` show text, with no new numeric fields or verdicts. Use hollow markers and name the caution in the legend or caption. Keep bootstrap, joint and adjusted findings with their own columns. Simulation and refutation tables use `cautions` and `assumptions`.
- Remove the label columns and keys `support`, `support_reason`, `support_evidence`, `support_limits` and their prefixed forms above. Remove `OutcomeTailWarning`. The internal label attributes and readers remain hidden. Keep overlap diagnostics, outcome bounds, diagnostic spreads and withholding statuses. Shown intervals report `influence_curve` where a status is exported.
- `available_methods()` keeps fit availability, settings and refusals. State the DR-TMLE condition and name theory gaps for learned or optimal rule values and their contrasts, adaptive TMLE with external data, cross-fitted bootstrap intervals, continuous-time in-sample bootstrap intervals and Benjamini-Hochberg adjustments where the method determines them.

## Five examples for prose

1. TMLE estimates the average treatment effect for a binary treatment.
2. Ten effective clusters contribute to this interval. Too few independent groups can make it too narrow.
3. Few rows in this dose window determine the estimate. Compare it with a wider window.
4. The study measured coverage for this design. Check how closely your sample matches it.
5. The interval for the value of a learned treatment rule is experimental. Treat its uncertainty as exploratory.
