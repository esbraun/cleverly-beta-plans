# E2a implementation review (branch e2-local, e064bdb8)

Reviewer: Opus medium, 2026-11-07. Scope: `git show e064bdb8` (three notebooks, three callbacks),
the four rendered PNGs, plan `X92-examples-plan.md` sections 2 and 4, `example-notebooks.md`
(omitted-variable reading rule), `writing-for-readers.md`.

**Verdict: REVISE (small).** The contour and the overlap figure earn their place and are read
almost correctly. The discharge reading misdescribes the count strip and ignores the band the
figure draws. I recommend cutting the sequential-pricing figure. Tests: callbacks assert each
title in the right tier (`assessment`, `curve` and `support` are not refit cells, so `check`;
`sensitivity` is in `point_treatment_tmle.REFIT_CELLS`, so `check_refits`). `pytest -q
tests/unit/test_documentation_runtime.py -k "discharge or sequential_pricing or point_treatment"`:
18 passed. `python -m tests.prose` shows no gated finding on the three pages. Every figure is bound
to a name, no cell ends in a bare expression, nothing is drawn over a library figure, and each page
states the `cleverly[plot]` install once in its setup prose.

## Findings

### 1. Medium: discharge-to-readmission, the count strip is misdescribed and the band is not named

Evidence: the strip is captioned "Following the regimen, uncensored" and reads 800/663/515
(offered). `_counts` reads `n_followed` from the stagewise table. `estimate-reading` already says
the 515 are patients "still in follow-up and not yet readmitted when the last interval ... began".
The new sentence says only "still in follow-up", which suggests the drop is dropout. Most of it is
readmission (risk 0.437 by day 90). The figure also draws the experimental multiplier band (outer
ticks) and a two-line footnote about it. The reading calls it all "its 95% interval". The figure
sentences also sit between the difference sentence and the truth sentence, which breaks the flow.

Fix, code: `risk_fig = result.plot(time_label="Days since discharge", band="none")`. The band
is already explained in `estimate-reading`. `band="none"` drops the band and its "covers a subset
of the parameters of the fit's own band" note (`_curves._band_choice` returns no notes for it).

Fix, prose: replace the two added sentences with this one, placed after "no interval comes near
zero.":

> In the figure the two plans' risks pull apart over time; the numbers under it are the patients
> still followed and not yet readmitted, the 515 of the plan table at day 90.

If the band stays, use instead: "The figure draws each plan's risk with its 95% interval (inner
bar) and the wider band of the plan table (outer ticks); the numbers under it are the patients
still followed and not yet readmitted, the 515 of the plan table at day 90."

### 2. Medium: sequential-pricing, cut the weights figure

- The section asks a comparison across rise sizes, and the month-3 table answers it. The figure can
  show only one of four regimens: `plotting.weights` draws all regimens only up to three, and
  `regimen=` takes one label. The reading is honest that it shows the 25% rise. The figure's own
  question, at which month the weights grow, is the `assessment` section's topic, which prints
  weight and effective sample size by month for `price_up` and `price_down`.
- The lower panel's month-3 value restates the printed 1977.153 (plan rule 2, partly).
- Readability: the log axis runs from 5e-06 to 20 with about 25 tick labels in mixed notation.
  Below 0.01 the axis holds near-zero weights that the reading never explains, and the largest
  weight sits in a thin band at the top. The footnote carries "kind mtp" and "in-sample
  probabilities", which this reader cannot use.
- The new sentence restates 20.0 from the paragraph above, and "most subscribers carry weights
  below 1" is not tied to the question.

Fix: remove `from cleverly import plotting`, the `weights_fig = ...` line, the callback assertion,
the new reading paragraph, and the install sentence in `setup-heading` (the page then has no
figure). If the figure is kept, replace the new paragraph with this text (each value is printed or
read from the figure: crosses about 3.5, 9 and 20, effective n about 5,600, 3,300 and 1,977):

> The figure follows the 25% rise month by month. The largest weight and the gap between the
> effective sample size and the 10,000 subscribers both grow at each month, so the support thins
> over all three price changes, not at one.

### 3. Medium: point-treatment-tmle `sensitivity-reading`, the bound's name and the sides

Evidence: the figure plots the "bias-adjusted lower bound, no sampling error", which is the low
end of the printed `range of the estimate`. The reading calls it "the effect's lower bound", and
the same paragraph uses "lower limit" for the one-sided 95% limit. A reader can confuse the two,
and the second paragraph's 0.24 is a lower-limit value. The edit also deleted "Both benchmarked
characteristics fall far below it on the weight side" and put "sit far from the line" in its
place, which no longer names the side the margin is on. The rule in `example-notebooks.md` asks
the reading to name it. `discharge_risk` sits at the maximum, 1, on the score side, so it is far
from the line only across. The axes read "Treatment-side"/"Outcome-side", while the page says
"weight side"/"score side".

Fix: replace "The figure maps the effect's lower bound over the two strengths: the bold line is
where it reaches zero, the diamond on it is the robustness value, and both benchmarked
characteristics sit far from the line." with:

> In the figure, across is the weight-side strength (`cf_d`) and up the score-side strength
> (`cf_y`). The bold line is where the low end of the estimate's range reaches zero, the diamond
> on it is the robustness value, and both benchmarked characteristics sit far to its left.

To keep the paragraph at six sentences, delete "`nu^2` and `gain` are inputs to the bound." The
printed label already says "nu^2, an input to the bound", and the Details dropdown explains
`gain`.

In paragraph 2, replace "The bold line is drawn for the estimate itself, so it lies a little
farther out than that 0.24." with:

> The bold line leaves out sampling error, so at the top edge it crosses a little to the right of
> 0.24.

The claim is correct. The RV gives sigma^2 nu^2 = 0.1666^2 x 0.555 / 0.445^2 = 0.078, so at
cf_y = 1 the point bound reaches zero at cf_d = 0.26. The figure shows about 0.27, and the
lower limit tips at the printed 0.24. The diamond at (0.445, 0.445) and the benchmark shift
sqrt(0.078 x 0.029) = 0.047 (printed 0.0474) check out. The triangles are drawn at rho = 1, which
matches the reading.

### 4. Low: contour code should use the facade's `.plot()` (plan rule 6)

`SensitivityContour.plot()` exists (`sensitivity/_objects.py:319`), and `result.sensitivity.contour`
forwards to `contour_data`. Replace the import and the last three lines with:

```python
confounding_fig = sensitivity.contour(grid_bounds=(0.5, 1.0)).plot(
    robustness=robustness, benchmarks=[strong, benchmark]
)
```

Widening the grid to (0.5, 1.0) is right. The default (0.15, 0.15) would leave out the
robustness value, the whole bold line and `discharge_risk` (cf_y = 1). At 0.5 by 1.0 the diamond
and both triangles are on the map, and the line meets the top edge near 0.27.

### 5. Low: overlap reading, keep it but wrap it

The two sentences are accurate. Both groups span about 0.07 to 0.87 with wide overlap, no bar is
near the dotted lines at 0.0114/0.9886, and the figure prints "0% below/above". The reading
names the fitted model ("shallow boosted treatment model", matching `shallow_booster`) and what
it cannot see, as rule 4 asks. Dropping "no patient reached the cap" from paragraph 1 is a fair
trade, because the figure sentence now says it. No wording change.

### 6. Low: unwrapped source lines

The added lines in `curve-reading`, `support-reading`, `assessment-reading`, the three setup
sentences, and the first line of `sensitivity-reading` run to 110 to 190 characters, while the
cells wrap at about 100 (precedent: E1 finding 5). Rewrap the source only.

### 7. Notes for the build thread (not this PR)

- `plotting.weights` drops zero and non-finite weights (`used > 0`, `_weights.py:225`) without
  saying so in the note. On a fit with exact zero weights, the boxes describe only the positive
  ones.
- `plotting.weights`: the log axis labels every 1-2-5 tick across seven decades. Thin the labels
  to powers of ten. The note's "kind mtp" is internal vocabulary.
- `plotting.weights` cannot draw a chosen subset of regimens (`regimen=` takes one label, and
  omitting it refuses more than three).
- The confounding axes say "Treatment-side"/"Outcome-side", with no `treatment_label=`/
  `outcome_label=` to match a page's words.
