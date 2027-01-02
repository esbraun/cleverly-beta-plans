# X413 switch texts

Rev 2, 2027-01-02. Changed: the sentences for users (no codes, no "measured", every number with its unit), and the export (`cautions` holds the codes, `caution_counts` the records). The rest stands. Where this page is silent, `plan.md` 3.1 to 3.4 holds.

## Estimate tables

Two single-estimate fits from the same continuous-outcome data. Spacing follows the renderer.

Before, with a caution

    estimate   std. error         95% CI   p-value      df   support
ate     1.62         0.11   [1.40, 1.83]   <0.0001   151.2   experimental

After

    estimate   std. error          95% CI   p-value      df
ate     1.62         0.11   [1.40, 1.83]†   <0.0001   151.2

† Read the caution for this interval.
ate: about 152 effective rows decide this estimate. Its interval can be too narrow. Compare with an estimate that more rows decide.
Assumptions: No outcome bounds were declared. Unseen extreme values can make the interval miss.

Before, without a caution

    estimate   std. error         95% CI   p-value      df   support
att     1.61         0.11   [1.40, 1.82]   <0.0001   223.5   experimental

After

    estimate   std. error         95% CI   p-value      df
att     1.61         0.11   [1.40, 1.82]   <0.0001   223.5

Assumptions: No outcome bounds were declared. Unseen extreme values can make the interval miss.

## Lines below the table

Use `† Read the caution for this interval.` only for marked intervals. Keep `*` for withheld inference. Under the table stands one line per caution and estimate. It starts with the name of the estimate and a colon, and then reads as plain sentences. The codes and the four names stay out of the text; they are in the export. Several places of one caution stand in one line, for example “ate: arm 0 has 9 events and arm 1 has 12 events.”

Every printed number has its unit and its subject. Counts of people, rows, events and clusters are rounded to whole numbers in print and exact in the export. Without a number for a required comparison write what could not be checked, for example “ate: the number of effective clusters could not be checked.” A missing check alone gets no dagger. Write “the limits over follow-up”, never an inner name.

| code | sentence after the name of the estimate |
| --- | --- |
| few_rows | about 152 effective rows decide this estimate. Its interval can be too narrow. Compare with an estimate that more rows decide. |
| few_events | arm 1 has 9 events (or “9 non-events”, whichever is rarer). With so few, the interval can be too narrow. Check the counts of events and non-events. |
| poor_overlap, first count | arm 0: about 6 followers carry half of the weight. The interval can miss. Compare with an estimate for the people who could get either treatment. |
| poor_overlap, second count | About 240 people (4%) were so unlikely to be treated that only one treated person is expected among them. If the effect differs there, this interval can miss. Compare with an estimate for the people who could get either treatment. |
| few_clusters | about 10 effective clusters decide this estimate. With so few, the interval can be too narrow. Use `CoverageStudy` to examine the cluster design. |
| heavy_tail | a few observations carry most of the variance. The interval can be too narrow. Use `CoverageStudy` to examine rare large outcomes. (Print a number only as a plain share, such as “3 observations carry half of the variance”, and only where the count is that. Otherwise the number stays in the export.) |
| same_rows | the models were fitted and evaluated on the same rows. The interval can be too narrow. Try cross-fitting. |
| limits_bind | the limits on the treatment chances can shift this estimate by about 1.1 standard errors. Compare estimates across limits. (Name what is limited: treatment chances, weights, or the limits over follow-up.) |
| fixed_weights | the interval treats the estimated weights as known and can be too narrow. Use `CoverageStudy` to examine the effect of estimating weights. |
| not_solved | the targeting step did not finish. The interval can miss. Check this step before you use the interval. (Name the step. Give a number only with what it is: “the remaining score is 0.02 standard errors”.) |
| experimental | the theory does not establish the error rate of this interval. Treat its uncertainty as exploratory. (Name what it is about: the adjusted p-values, the value of a learned rule. Only for the theory list of `guide/cautions.md`.) |

For a restored level use “Nobody among the 30 treated had the outcome. The interval allows for that, and it can still be too narrow. Check the counts of events and non-events.” Substitute Everybody, the actual number and the group. The count is zero. Otherwise retain “Variance for unseen outcomes was added.” or “Variance for unseen outcomes was flagged.” as applicable. Append the actual `result.check_interval()` or `result.check_interval("ate")` call only when eligible for the six codes in plan 3.1.

Use one “Assumptions: ” note with distinct applicable sentences, including any unperformed checks.

## Three texts

- DR-TMLE when a mechanism is estimated — The interval needs both the outcome model and the treatment, missingness or censoring model to be close to right.
- Fully known mechanisms — With all mechanisms known, the outcome model can be wrong.
- Continuous outcomes without bounds — No outcome bounds were declared. Unseen extreme values can make the interval miss.
- Benjamini-Hochberg: mark the adjusted p-value with † and use the sentence for `experimental`. For Max-T below 4,000 rows use “Max-T family-wise error was 0.08 at 2,000 rows.”

## Fields and other displays

- Estimate objects hold `cautions: tuple[Caution, ...]` and `assumptions: tuple[str, ...]`.
- Exports hold `cautions`, `caution_counts` and `assumptions`. `cautions` are the codes: a list of strings in `to_dict()`, and in `to_frame()` one plain string, joined by “, ” in a fixed order, so that a table can be filtered (empty string for none). `caution_counts` are the records with `code`, `count`, `line`, `where` and `share`: a list in `to_dict()`, a JSON string in `to_frame()`, `[]` for none. `assumptions` is a list of sentences in `to_dict()` and a JSON string in `to_frame()`.
- The same fields with the prefixes `bootstrap_`, `band_`, `simultaneous_`, `adjusted_`, `fold_evaluated_` and `pooled_` where those columns occur. A band exported on its own uses names without a prefix. A nonmember has null band fields.
- Repr, plots and `assess()` show text, with no new numeric fields or verdicts. Use hollow markers and name the caution in the legend or caption. Keep bootstrap, joint and adjusted findings with their own columns. Simulation and refutation tables use `cautions`, `caution_counts` and `assumptions`.
- Remove the label columns and keys `support`, `support_reason`, `support_evidence`, `support_limits` and their prefixed forms above. Remove `OutcomeTailWarning`. The internal label attributes and readers remain hidden. Keep overlap diagnostics, outcome bounds, diagnostic spreads and withholding statuses. Shown intervals report `influence_curve` where a status is exported.
- `available_methods()` keeps fit availability, settings and refusals. State the DR-TMLE condition and name theory gaps for learned or optimal rule values and their contrasts, adaptive TMLE with external data, cross-fitted bootstrap intervals, continuous-time in-sample bootstrap intervals and Benjamini-Hochberg adjustments where the method determines them.

## Five examples for prose

1. TMLE estimates the average treatment effect for a binary treatment.
2. Ten effective clusters contribute to this interval. Too few independent groups can make it too narrow.
3. Few rows in this dose window determine the estimate. Compare it with a wider window.
4. The study measured coverage for this design. Check how closely your sample matches it.
5. The interval for the value of a learned treatment rule is experimental. Treat its uncertainty as exploratory.
