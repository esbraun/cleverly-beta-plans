# Review of X112 part (d): trend lines on the longitudinal and survival pages

Branch `claude/x112-d-msm`, head `b925b72ee`, diffed against its merge-base with `origin/main`
(`02e5581b0`). Worktree `/home/user/wt-x112-d`. I did not edit the branch. My probes are in
`/tmp/claude-0/x112d/` (`ex1.py` to `ex4.py`, `r.py`).

## Verdict: approve with changes

Both examples run and match the text to the printed digit. The truth numbers are right, and every
label the text claims is the label the fit returns. The build is clean and the runtime test
passes. Two small accuracy fixes block: the survival refusal paragraph leaves out the refusal a
reader of the section just before it is most likely to hit (H29), and the longitudinal page says
"Variations" lists every refusal when it does not. Each fix is one sentence.

## What I checked

| check | result |
| --- | --- |
| longitudinal example (n = 2,000, seed 11) | intercept 0.451 (0.403 to 0.498), slope 0.171 (0.139 to 0.203), both `supported`. Fit about 0.5 s |
| longitudinal truth | plan means 0.4189, 0.6441, 0.7804. Least-squares line through (0, 1, 2): slope 0.1808, intercept 0.4337. Text says 0.181 and 0.434, inside both intervals: correct |
| survival example (n = 1,000, seed 4, five times) | time 0.117 (0.104 to 0.130), arm1 x time -0.029 (-0.047 to -0.012), all four `supported`. Fit 0.26 s |
| survival truth | `np.polyfit` over t = 1..5: arm0 slope 0.1062, arm1 slope 0.0820, difference -0.0242. Text says 0.106 and 0.024 less: correct, both inside their intervals |
| "four check times reads `experimental`" | grid (1,2,3,4) on `n_times=4` data: all four `experimental`. Also `experimental` on a six-time grid and when cross-fitted. Four horizons on the five-time grid stay `supported` (the row keys on the grid, not `horizons=`) |
| `link="logit"`, `coefficients(scale="ratio")` | runs, `supported`, ratio scale reads `odds ratio` with intercept on `baseline`: correct |
| refusals, longitudinal | no `design_kind`: `CapabilityError` whose message gives the standard-error reason the page paraphrases. `MSM.linear()`: `DataError`, "a plan is a sequence of decisions". Two constant columns: `DataError`, "collinear across the regimens". All match the page |
| refusals, survival | hazard + default targeting: `MethodConfigurationError` (H14). `isotonic=True` under either model: `CapabilityError` (H5). H19 from the scope table and `hazard_backward.py`. The "default model takes a trend line on every design" sentence is the H5 message's own claim |
| rows | `G20` (`_support_rows.py:5005-5011`, cross-fitted, the example's route) and `G19` (in sample). `G60.survival` (`:6626-6639`): five visits, held two-level treatment, hazard + one-step, one fold |
| equal plan weights | `MSM(weights=None)` is uniform (`msm.py:576`, "uniform weights are known"). The design here ignores the covariates, so the projection is the equally weighted least-squares line through the three plan means. The longitudinal definition is accurate |
| sphinx `-W --keep-going -j 8` | exit 0, no warnings (2 m 49 s) |
| `test_documentation_runtime.py -k "user-guide/longitudinal.md or user-guide/survival.md"` | 2 passed (76 s) |
| `pytest tests/unit -k prose` | 33 passed. `python -m tests.prose` has no gated finding on either page. The advisory 44-word "sentence" at `longitudinal.md:952` is two sentences joined by the `.` in `MSM.linear()`; ignore it |
| anchors | `#summarize-several-plans-with-a-trend-line`, `#summarize-the-risk-curves-with-a-trend-line`, `#keep-the-risk-curve-from-dipping`, `estimands.md#marginal-structural-models`, `msm-projections.md#the-longitudinal-projection` and `#variations`, `longitudinal-tmle.md#hazard-based-survival-targeting`, `scope-and-refusals.md#hazard-and-isotonic-survival-refusals` all exist in the build. "A working model over the hazard curve" is an H4, deeper than `myst_heading_anchors = 3`, so naming it in prose under its H3 parent is right and matches `msm-projections.md:168` |
| old anchor | no remaining reference to `longitudinal-msm-projections` anywhere in `docs/`, `src/`, `tests/` or `README.md` |
| page namespace | the new names (`trend_frame`, `trend_truth`, `trend_study`, `treated_points`, `duration`, `line`, `trend`; `visits`, `visit_design`, `risk_line`, `risk_model`, `risk_trend`) are not bound earlier and not read later on either page. `np`, `make_point_survival`, `TimeToEvent`, `CausalStudy` and `LogisticRegression` are bound by earlier survival fences |
| em dashes | none in either section |

## Author deviations (item 4)

- **No `variance="policy_weighted"` refusal on the longitudinal page: fine.** That option is a
  variance choice for a plan that changes each person's dose. The section's example has no such
  plan, and the writing guide says to link the owner rather than copy refusal lists.
- **No `isotonic=True` refusal on the longitudinal page: fine.** The longitudinal example has an
  end-of-study outcome, where `isotonic=True` is refused anyway (H3), so the MSM-specific refusal
  could not be reached from this section. The survival page, where it can, states it.

## Blocking

1. **`survival.md:882-887`: the refusal list leaves out H29, the one this page sets the reader up
   for.** The subsection just before, "Covariates measured after baseline" (`:719-727`), and the
   table at `:670` teach that the hazard model takes a covariate measured after baseline under
   `targeting="one_step"`. A trend line on that design is refused (H29,
   `scope-and-refusals.md:667`, message in `longitudinal/hazard_backward.py:215`). As written, the
   paragraph names two hazard refusals and closes with "(H5, H14 and H19)", which reads as the
   whole list. Replacement:

   > The hazard model refuses a trend line under the default `targeting="iterative"`, beside a
   > plan that changes each person's dose, and on a design with a covariate measured after
   > baseline. `isotonic=True` refuses any trend line. The default model,
   > `survival_model="iterated_mean"`, takes a trend line on every design, including those two.
   > [The hazard refusals](../technical-reference/scope-and-refusals.md#hazard-and-isotonic-survival-refusals)
   > give each message (H5, H14, H19 and H29).

2. **`longitudinal.md:957-959`: "Variations" does not list every refusal.** The `## Variations`
   table in `msm-projections.md:205-219` lists the options and the `MSM.linear` refusal. It has
   no collinearity, `isotonic` or `policy_weighted` refusal, and the scope page has no single MSM
   section to point to instead. The heading has an anchor (H2; `estimands.md:741` already links
   it), so the "section "Variations"" prose is not needed either. Replacement for the end of the
   paragraph:

   > A design whose columns repeat each other across the plans, such as two constant columns, is
   > refused too. [MSM projections](../technical-reference/msm-projections.md#variations) lists the
   > other options.

   This also removes the semicolon join that makes the paragraph's last sentence run long.

## Non-blocking

3. **`longitudinal.md:902-903` and `survival.md:828-829`: the working model is `MSM`, not
   `MSMProjection`.** In the code the line's form is `MSM(design=..., terms=...)`, and
   `MSMProjection` is the question that asks for its coefficients. A reader who looks up
   `MSMProjection` to change the line's form finds the wrong object. Replacements:

   - longitudinal: "You choose the line's form, called a working model (`MSM`), and ask for its
     coefficients with `MSMProjection`."
   - survival: "you choose the line's form (a working model, `MSM`) and pass it to
     `MSMProjection`."

4. **`survival.md:829-830`: say what a misfit line means.** The longitudinal page says the slope is
   an effect only when the means fall on the line. The survival page keeps only "whether or not the
   risks fall on one", and here they do not: the true untreated risks (0.13, 0.25, 0.37, 0.47, 0.56)
   bend. So 0.117 is an average rise over the five times, not the rise between any two of them.
   Replacement for the sentence:

   > Its coefficients estimate the best line through the true risks, with each plan and check time
   > weighted equally, whether or not the risks fall on one; when they bend, as here, the slope is
   > the average rise over the check times.

5. **`survival.md:866-867`: give the printed sign.** The row prints -0.029 (-0.047 to -0.012), and
   the text flips it to 0.029 (0.012 to 0.047) without saying so, so a reader checking the output
   sees numbers that do not appear. Replacement:

   > The `msm_regimen[arm1 x time]` row reads -0.029 (-0.047 to -0.012): treating everyone slows
   > that rise by about 0.029 per unit.

6. **`survival.md:874-875`: "four check times" is narrower than the rule.** Six check times and a
   cross-fitted fit also read `experimental` (probe `ex4.py`, and `G60.survival` keys five visits
   and one fold). Replacement: "...carry the `supported` label, and the same fit on any other number
   of check times, or with cross-fitting, reads `experimental`."

7. **`survival.md:837` and `:867`: the truth is discarded.** The fence binds `visits, _ =`, so the
   reader cannot see where 0.106 and 0.024 come from, while the longitudinal page names
   `trend_truth`. Either bind `visits, visit_truth = ...` and write "the best line through the true
   risks in `visit_truth`", or keep `_` and say "the true risks, which `make_point_survival` returns
   second". The first matches the longitudinal page. Rerunning the runtime test is enough; no output
   changes.

8. **`longitudinal.md:947`: "raises the chance of the outcome by about 0.17"** is clearer for this
   reader as "by about 17 percentage points" (the outcome is binary and the coefficient is on the
   identity scale).

9. **`longitudinal.md:962-963`: the algorithm sentence can go.** "Each fold works backward in time
   for every plan, and one correction step per time point then updates all the plans together"
   describes the construction, which the next sentence links. The data scientist gains nothing
   from it, and "correction step" is this package's targeting under another name. Keep the
   cross-fitting sentence before it, which tells the reader something they can act on.

10. **`survival.md:883-885`, optional:** a reader who switches this example to the default model
    with the same learners gets `ValueError: Unknown label type: continuous`, because the default
    model reuses `outcome_learner` as `pseudo_learner`. The page already says this at `:726-727`,
    so a short "(pass a regression as `pseudo_learner=`)" after "takes a trend line on every
    design" is enough, or leave it.

## Persona read (data scientist, from the card in writing-for-readers.md)

**Longitudinal section.** The first sentence gives the answer and a concrete line (mean outcome
against treated time points). "Working model" is defined in place. "True plan means" and "plan"
come from earlier on the page. The sentence on when the slope is an effect is the right single
caveat, with no stacked qualifiers. After the code, the reader learns what the three plans are, how
to read the slope, and that simulated truth sits inside the intervals. The design-function
paragraph says what each argument is and why `design_kind="known"` exists, in plain words. The
only stumbles are the `MSMProjection` naming (item 3) and the implementation sentence (item 9).
Every paragraph is at most five sentences.

**Survival section.** The opening says what the line is for ("how fast the risk climbs and how
much treatment slows it"), which is the right lead. The reader is sent back to the hazard model's
section rather than having it re-explained, which is good. The reading of the two rows is concrete.
The weak spots are the sign flip (item 5), the bent-curve meaning of the slope (item 4), and the
refusal paragraph, which should name the case the reader was just taught (item 1). "A plan that
changes each person's dose" matches the page's own wording at `:670` and `:791`. Every paragraph is
at most five sentences.
