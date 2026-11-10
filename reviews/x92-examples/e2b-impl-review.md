# E2b implementation review (branch e2b-local, 44dda2ec)

Reviewer: Opus medium, 2026-11-07. Scope: `git show 44dda2ec` (three notebooks, three callbacks),
the three stored PNGs extracted from the committed notebooks (final titles), plan
`X92-examples-plan.md` sections 2 and 4, `example-notebooks.md`, `writing-for-readers.md`.

**Verdict: REVISE (small).** Every quoted number is printed and every new claim is true against
the stored figures and text. Rule 5 holds on all three pages: msm `truth=population` is the
per-schedule true means (printed as `true mean`), weekly `truth={key: truth[key] for key in
result.estimates}` uses exactly the six plotted contrast keys (printed in the `against_truth`
table), point-treatment `truth=truth["ate"]` is printed as `population ATE: 0.163`. Figures are
bound to names, no cell ends in a bare expression, msm and point-treatment use
`from cleverly import plotting`, weekly uses `result.plot`, each page states the
`cleverly[plot]` install once in setup. Titles are plain-word questions, accurate, and asserted in
`check` (none of the three cells is a refit cell). `pytest -q tests/unit/test_documentation_runtime.py
-k "msm or weekly or point_treatment"`: 12 passed. The fixes are about reading and verbosity.

## Findings

### 1. Medium: msm-projections, the new sentence teaches the wrong test

Evidence: the claim is true (line 0.1620 vs low CI -0.0754 to 0.0678; 0.4307 vs medium CI 0.5641
to 0.7156; 1.5057 inside high CI 1.3877 to 1.5408). But comparing the line's point to each mean's
pointwise interval is not the test; the paragraph just said the `contrast` interval is. A reader
will copy "line outside the interval" as a fit check. The claim is also not asserted in the
callback.

Replace the two added sentences with:

> In the figure the fitted line (diamonds) sits above the average at `low` and below it at
> `medium`, the gap the contrast above tests; the crosses mark the true averages.

Callback (in `check`, next to the residual asserts): `line_minus_mean = namespace["in_fits"]["line
minus mean"]` then `assert line_minus_mean.iloc[0] > 0 > line_minus_mean.iloc[1]`.

### 2. Low: msm-projections, figure words

- The legend shows "95% simultaneous band (multiplier)" and the footnote's first line explains it;
  the page never reads a simultaneous band here. Pass `band="none"` (as in e2a finding 1).
- The axis reads "Mean Transition score" (`f"Mean {outcome}"`). Use
  `outcome_label="transition score"`.
- Move the `figure_title` assert above the comment `# The miss at medium is a fixed contrast ...`;
  it now splits that comment from the code it describes.

### 3. Medium: weekly-outcomes, sentence placement, narration, and the band

Evidence: the true statements hold (SE 0.0086, 0.0146, 0.0233 and 0.0066, 0.0111, 0.0174; the
count strip falls 5,922 to 1,623 etc.). But "The figure draws these differences by week with their
intervals" narrates; the sentence splits the summary-reading paragraph between "each plan keeps
every unit observed" and the weight-column sentence; its source lines exceed 100 characters; and
the figure's lighter shading and week-3 brackets are the simultaneous band the next paragraph
reads, which the reading does not name. "Widen" is not asserted.

Replace the inserted text (from "The figure draws" to "and tracked.") with:

> In the figure the crosses mark the true values, the darker shading is each 95% interval, and the
> lighter shading is the simultaneous band read below. Both widen toward week 3, as fewer customers
> stay on each plan and tracked (the counts under the figure).

Rewrap to 100 columns. Code: `outcome_label="order share"` (axis now reads "Difference in mean
Customers who order"). Callback in `_check_fits`: for each plan,
`assert result[_key(plan, 1)].std_error < result[_key(plan, 2)].std_error < result[_key(plan, 3)].std_error`.

### 4. Medium: point-treatment-tmle, cut the forest

Evidence: plan rule 2 cuts a plot that only redraws a 2 to 4 row table its cell prints, and
plan-review-1 kept V1 only "if wanted". The cell prints the three fits with CI and `miss`, and the
truth; the paragraph already says which intervals contain it, and the main fit's coverage is
printed and asserted in `estimate` (`covers(namespace["estimate"], ate)`). The figure adds nothing
the reader lacks. It also draws the axis from 0, so the four intervals sit in the right third and
the both-linear miss looks small, and its labels carry the Q/g shorthand. The new sentence
restates the paragraph. The page already has two other figures.

Fix: remove `wrong_model_fig = plotting.forest(...)`, the added sentence "In the figure the cross
marks ... which contains it.", and the `wrong_model_fig` assert (keep the import; `overlap_fig`
uses it).

If kept, replace the added sentence with:

> In the figure only the both-linear interval lies left of the cross that marks the true effect.

### 5. Low (report to build thread, no change here): weekly line styles

The weekly figure draws both plans in gray, told apart only by solid vs dashed lines, and the key's
"No difference" entry is the same dashed gray as `win_back`. Labels at the right edge resolve it,
but the key misleads. Library styling, not this commit.
