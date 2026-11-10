# X92 examples plan: the new plots in the existing example notebooks

Rev 2, 2026-11-07 (review 1: REVISE, all findings applied). Owner: cloud thread "Add new plots to the examples" (4kufof). Parent plan:
`X92-plan.md` section 7 ("each tutorial notebook gets the plots that answer a question it already
asks"). This plan covers the seventeen existing notebooks under `docs/examples/`. The new tutorial
`docs/examples/plots.ipynb` (X92 PR-6) stays with the X92 build thread.

## 1. The ask

Eric, 2026-11-07 16:05Z: update the examples with the new plots; keep them from becoming overly
verbose; integrate the plots into the existing content rather than adding new material, accepting
that the pages get somewhat longer. Audience: the data scientist of
`docs/development/writing-for-readers.md`, new to causal inference; limit jargon.

## 2. Rules for every placement

1. **One question, already asked.** A plot goes into a section only when that section already
   asks the question the plot answers (`X92-plan.md` 3.2, "title (the question)"). No new
   headings, except where a plot replaces a hand-drawn figure. A page gets no plot that does not
   answer one of its questions, and a page may get none.
2. **No restated tables.** A plot that only redraws a 2 to 4 row table its cell already prints is
   cut. The same plot type appears on several pages only when each page's data make it tell a
   different story.
3. **Same cell as its numbers.** The plot call goes at the end of the cell that already prints
   the plotted values, so the printed table is the figure's text companion and nothing is printed
   twice. The figure is bound to a name (`overlap_fig = ...`); no plot cell ends in a bare
   expression. Cell ids the callbacks read do not change. Audit each touched callback for reads of
   a cell's last line or exact text.
4. **Short readings.** Each plot adds two to four sentences to the reading that follows: what to
   look at, what it shows here, and the condition the reading needs. Where the figure makes an
   existing sentence redundant (a walk through a printed table row by row), that sentence goes.
   Quote a number only when a stored text output prints it; a number the reading needs from a
   figure's subtitle is printed in the same cell. An overlap or calibration reading names the
   fitted model it comes from and what that model cannot see (`example-notebooks.md`).
5. **No overlays from the notebook.** A notebook draws nothing on top of a library figure: a
   later `ax.axvline` looks like the "No effect" line and never enters the key. Where a page wants
   the simulation's true value on a figure, it waits for a `truth=` argument from the build
   thread (requested), which draws it in its own style and puts it in the key, labelled "true
   value (simulated data only)", and only where the page already prints that true value.
6. **Call names.** Pages bind `curve`, `calibration`, `sensitivity` and `overlap` as data names.
   Use the object's `.plot()` method where one exists, else `from cleverly import plotting` and
   `plotting.overlap(...)`; never import the plot functions by bare name.
7. **Words on the figure.** Pass `outcome_label=`, `treatment_label=`, `labels=`, `units=`,
   `time_label=` where the default would show a column name or key the page has not explained.
8. **Tests.** The notebook's callback asserts each figure's title (the fast tier runs the cells and
   keeps the closed figures readable). A plot in a refit cell is asserted in `check_refits`.
9. **Budget and install.** Plot calls only read the fit. Non-refit cells stay under 60 seconds,
   refit cells under 5 minutes in total. Each page that gains a plot says once, in its setup
   reading, that the figures need `pip install "cleverly[plot]"`.

## 3. Shared change (first PR only)

- `test_every_published_figure_has_a_non_image_companion` also treats `<Axes` and `<matplotlib.`
  reprs as no companion (`X92-plan.md` section 6).
- A new test: no stored `text/plain` output matches `<matplotlib\..* at 0x` (a memory address
  that moves on every run and breaks `execute_notebook.py --check`).
- `_output_text` in `tests/unit/tutorial_semantics/__init__.py` skips a `text/plain` matplotlib
  figure repr when the same output carries an image, so a figure never becomes a cell's "last
  line" for a callback.

The build thread is told; if its PR-6 lands the same change first, the first examples PR takes it
from main.

## 4. Placements

Status: **A** = works on main (checked in review 1). **F** = needs a plotting-layer fix from the
build thread (reported). **B** = X92 PR-3b #567 (weights V10). **C** = PR-4 #568 (contour V13).
**D** = PR-5 (targeting V7).

| notebook | section (cell) | plot | why it earns its place | status |
| --- | --- | --- | --- | --- |
| conditional-effects | Estimate how the effect changes with age (`estimate`) | V6 `curve.plot(modifier="age")` | the shape of the effect over age and where ages thin out; the printed table gives seven ages only. The note says an EP curve carries no interval | A |
| conditional-effects | Decide who gets a coupon (`targeting`) | V7 | how much targeting by the curve gains at each budget | D |
| survey-nonresponse | What if non-responders differ (`sensitivity`) | V12 `missingness_curve.plot()` | where the conclusion tips as gamma grows | A |
| cross-fitting | Does the random fold split change the answer? (`repeated-folds`) | V17 `plotting.repeats(repeated)` | the split-to-split spread against the reported interval | A |
| collaborative-tmle | What staffing does to each treatment model | V9 `plotting.overlap(tmle)`, the standard fit | the page's point: a strong predictor of treatment pushes predicted chances to 0 and 1; the reading points to the collaborative model's printed numbers | A |
| longitudinal-survival | Estimate readmission and death risk (`estimate` or `contrasts`) | V2 `result.plot(cause="readmission")` | the readmission risk per schedule over follow-up, with the count still followed | A |
| discharge-to-readmission | Estimate readmission risk by day 30, 60 and 90 (`curve`) | V2 `result.plot(time_label="Days since discharge")` | risk per plan at the three horizons and where follow-up thins; levels only, no difference panel | A |
| discharge-to-readmission | Check the weights behind the estimate (`assessment`) | V10 | the time point where the weights grow | B |
| sequential-pricing | Is there enough data for a bigger price rise? | V10 | that section's question | B |
| point-treatment-tmle | Check the fit (`assessment`) | V9 `plotting.overlap(result)` | home of the overlap plot | A |
| point-treatment-tmle | What happens when a model is wrong (`failure-mode`) | V1 `plotting.forest(result, dr_points, truth=...)` | which intervals miss the truth | F (`truth=`) |
| point-treatment-tmle | What if a confounder is missing? (`sensitivity`) | V13 with the two benchmarks | the tipping line and where the benchmarks sit, which the printed bisection only states | C; confirm the contour is built inside the existing refit cell |
| msm-projections | Does a straight line fit the three schedules? | V4 `curve(trend_result, means=arm_result, levels=CONTACTS_30D)` | the per-schedule means against the fitted line | F (arm axis; `levels=` on the working model) |
| weekly-outcomes | Estimate the weekly order curve (`ltmle`) | V2, the difference panel | the weekly effect per policy | F (IndexError on a contrast-only fit) |
| twins-causal-inference | Check the fit, overlap (`overlap`) | V9 replaces the hand-drawn histogram | parent plan names this replacement; the truncation table stays as its companion | A |
| twins-causal-inference | What if a confounder is missing? (`sensitivity`) | V13 | real data: the benchmarks are measured confounders a reader can judge | C |

Cut after review 1 (reasons in `reviews/x92-examples/plan-review-1.md`): interventions V1 (invites
comparing separate intervals where the section teaches the paired contrast), randomized-pilot,
cross-fitting V1, survey V1, treatment-rules V1, model-based V1, schedules-and-intensity (the tilts
are mappings, so no policy axis), population-impact V9 (shows the treatment model, not the binding
chance of an option and of answering), collaborative V15 (an `oat` fit has no candidate sequence),
twins V15, conditional-effects V8 (redraws five printed bins), point-treatment V11, V12 and V14
(six figures is too many for one page; their homes are PR-6's `plots.ipynb`), longitudinal-survival
V10, sequential-offers (V2 refuses, the forest restates the summary; its note bug is reported).
V5 and V18 have no home among these pages and stay with PR-6.

## 5. Parts and PRs

| PR | content | starts when |
| --- | --- | --- |
| E1 | section 3's test changes; conditional-effects V6, survey V12, cross-fitting V17, collaborative V9, longitudinal-survival V2 | now |
| E2 | discharge-to-readmission (V2, V10), sequential-pricing V10, point-treatment (V9, V1, V13), msm V4, weekly V2 | after #567 and #568 merge and the F fixes land; a page whose blocker is still open moves to a later PR rather than holding E2 |
| E3 | twins (V9, V13); static-only, re-execution downloads the data (about 80 minutes) | after #568; check first that the cloud can fetch the data, else route it to the local thread |
| E4 | conditional-effects V7 | after PR-5 merges |

The groups touch disjoint notebooks; the examples rows of `tests/prose-report.md` are empty today.
This departs from `X92-plan.md` section 7's "one notebook per PR" to cut CI runs from seventeen to
four.

## 6. Procedure per PR

1. Edit the code cells (rule 3), `ruff format` and `ruff check` the notebooks, then execute each
   with `scripts/execute_notebook.py` (stamps the outputs).
2. Render each new figure at 2x to the scratchpad and run the X92 visual checklist (title states a
   question, labels in words with units, no overlap or clipping, legend complete, intervals named,
   reference line present, readable in grey scale). Fix layout problems in the plotting layer only
   through the build thread; a notebook never patches a figure beyond rule 5.
3. Write the readings (rule 4) and update the callbacks (rule 7).
4. Checks: `pytest -q tests/unit/test_documentation_runtime.py -k <stem>` for each stem, and
   the same with `-m slow` for every touched stem with refit cells (CLAUDE.md); `test_the_derived_refit_cells_are_the_reviewed_ones`;
   `tests/unit/test_documentation_links.py`; `python -m tests.prose` (+ `--update`, judge
   findings); `nox -s docs`. Never the full fast suite in the cloud; CI runs it on the PR.
5. Review on the branch before the PR: one Opus medium review per PR covering accuracy of each
   reading against the figure and the stored outputs, the rules in section 2, and verbosity
   (flag every sentence that restates the figure or a printed table). One reader-persona pass
   (`docs/development/writing-for-readers.md` reader review) on each figure's reading. Fix
   findings, then open the PR, wait for green CI, admin-merge, tell the coordinator.

Implementation: Sonnet medium per notebook group for the cell edits and execution; Opus medium
writes the readings' review and any judgment call (a "verify" placement kept or dropped).

## 7. Definition of done

Every placement in section 4 is merged or dropped with a reason in its PR body; E5 is merged after
PR-5; TRACKER row 41 records this plan's PRs; the thread tells the coordinator after each merge.
