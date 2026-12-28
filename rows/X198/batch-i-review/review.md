# Batch I independent review

Head `185086dc61a5`, compared with main `f22542f3`.

| # | Severity | Row | Finding | Status |
| --- | --- | --- | --- | --- |
| 1 | major | X267 | In a panel that holds a built-in difference beside a custom function, `outcome_label="score"` now gives the axis `score`. On main it gave `Difference in score`. An effect then reads as a mean. | fixed in the patch: `Contrast in score` |
| 2 | major | X267 | A custom quotient with no scale and no transform reads `Contrast`, but its line at 0 is still called `No effect`. For a quotient of 1.48 [1.17, 1.78] the notes say "No effect (0) lies off the axis to the left, so its line is not drawn and no interval here reaches it". For a quotient, no effect is 1. Main has the same defect, so this is an incomplete fix and not a regression. | fixed in the patch: the line and the note say `Zero` |
| 3 | minor | X245, X267 | Eight parts of the change could be undone with all five edited test files still passing: the `SNMM` label, the omitted-scale handling in the longitudinal, structural, blip, mediation, survival and adaptive TMLE results, and the survival variance rebuild. | fixed in the patch: one test over seven result kinds, which fails for each of the eight |
| 4 | minor | X245 | A code comment and a test comment say that the exact-time survival and blip projection results record no method. Both classes set `fitted_method = "tmle"`. | fixed in the patch |
| 5 | minor | X267 | `plots.md` says how to label a ratio but not a difference. A plain subtraction of two means on a clustered fit now reads `Contrast`, and the remedy, `scale="difference"`, was not stated. | fixed in the patch |
| 6 | minor | X245 | Two fits split by an intermediate variable, drawn together, both give rows named `Z = 0: ate` and `Z = 1: ate`, with no method name. Main does the same. The `labels` text of `forest` promises the method name. | open, suitable for a later row |

There is no blocker.

## Each row

| Row | Real on main | Verdict |
| --- | --- | --- |
| X245 | yes | Fixed for every single fit. The names were checked on real fits: TMLE, C-TMLE, DR-TMLE, adaptive IPTW, Riesz TMLE, mediation, dose response, LTMLE (also repeated outcomes, competing risks and the working model), SDR, IPSI, g-computation, IPW, the parametric g-formula, survival C-TMLE and DR-TMLE, both exact-time survival results, the structural model, the blip projection and the adaptive TMLE of a trial with external data. Each fit that names a method in its summary title has the same name in the plot. Saved and loaded fits gave the same labels in every sweep fit. Finding 6 is the exception for result sets. |
| X246 | yes | Fixed. The two texts match the code: the one-step form uses the initial treatment model and the initial reduced regression, and the targeted form uses the last ones. The arm means and contrast are 0.595483, 0.541897 and 0.053587 for the targeted form, and 0.595446, 0.541757 and 0.053689 for the one-step form, as planned. |
| X267 | yes | Fixed apart from findings 1 and 2. An omitted scale reads `Contrast`, a stated difference reads `Difference` and a stated ratio reads `Ratio (log scale)`. This held for renamed estimates, on loaded fits, on repeated fits and after pickling. |
| X268 | yes | Fixed, and the statement is correct. |
| X282 | yes | Fixed. All four values were right in every row checked. |
| X198 | only in two docstring examples | Fixed. The README example gives 1.512865 [1.421863, 1.603894], which prints as 1.513 [1.422, 1.604]. No 1.603 limit is left in the pages or source. |
| X257 | no | Nothing is left. The stored rows give 1,519 covered of 1,600, or 94.94%, which is what the quickstart says. |
| X281 | no | Nothing is left. The function, its module, the assessment method and the guide separate the original interval, the re-targeted interval and the diagnostic spread. |

## The ratio statement (X268)

For h = x/y the gradient (1/y, -x/y^2) and the log slope 1/h are right. Both routes divide the same
curve by h and test log(h) - log(null) against the same standard error, so they agree at any common
positive null. Custom calls were compared at nulls 0.8, 1, 1.2 and 2 on one split, on 2, 3 and 4
repeated splits, on a bootstrap fit and on a clustered fit. Standard errors, intervals and p-values
agreed exactly, or to rounding with 4 splits. On the single split the p-value at 1 was 0.000323321
by both routes. The default test of the log contrast raises an error, and its table entry is
missing, as the text says.

## Interval status (X282)

Nine fits with missing outcomes were read at shifts -2, -1, 0, 0.5 and 1, with a repeated value and
a negative zero. In each row the status matched the kind of bounds that the row holds, and
`targeted_descriptive` matched the `descriptive` list exactly. Fits with no inference read
`diagnostic` at every shift, also at zero. Refused fits are still refused. The branch's own test
covers a fit that has both `targeted` and `targeted_descriptive` rows.

The new column is last. The assessment report, the summary, the plot and the study code read
columns by name, so the extra column does not affect them. The notebooks also select columns by name.

## Nothing else changed

Forty-one fits were run on main and on the branch. Every estimate, standard error, interval,
p-value, support label, exported dictionary, table and refusal message was identical, and so were
the custom contrasts on live and loaded fits. The only differences in summaries were the reworded
IPTW sentences. No recorded study result, container file or R runner is touched, so no gated hash
changes.

## Tests and documentation

- Twenty-one deliberate breaks were tried. Thirteen were caught by the branch's tests, and the patch
  catches the other eight.
- With the patch applied, 16,427 related tests passed, with none failed. Lint, format and type
  checks pass. The checkout held no study data, and the documentation site was not built.
- The documentation check asks for the 15 waivers. They are true: none of those pages states a
  forest label, a contrast axis or the exported columns of the tilt. The overview in
  `results-assessment.md` does not list those columns.
- No notebook source or printed output holds the old IPTW sentences. The forests in the notebooks
  use stated labels, mappings or built-in estimates, so no figure label changes.

## Recommendation

Merge after the patch is applied. The patch changes only plot labels, notes, documentation and
tests. Finding 6 can be a separate row.
