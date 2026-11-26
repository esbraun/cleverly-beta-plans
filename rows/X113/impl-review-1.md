# X113 implementation review 1: PR 1, conditional effects (parts a and b), code fixes, X124

Branch `claude/project-thread-p970c8`, commits `241b90a4c`, `c76024f6c`, `b5c2885a6`, `b74586b12`
on `1e98b68c4`, against plan rev 2 (PR 1 sections) and `plan-review.md`. Line numbers are the
files at `b74586b12`.

## Verdict: fix then merge

No blocker. All five code fixes are correct, and each has a test that fails when the fix is
reverted. I checked this by mutation for fixes 3 and 5. The X124 move is clean. Every page claim
I ran holds on the page's own fit: support labels, the bootstrap column, strata naming, the
targeting band, the refusals, `refute` needing `estimand=`, the E-value on every curve, the
plot's band note, and the CE-N1 and CE-N2 additions.

Two majors remain, both on the page:

1. The new sensitivity and assess paragraphs describe a curve with a basis. The EP section then
   sends the EP reader to them ("as above"), but on an EP curve those calls work differently.
2. One sentence gives a wrong reason for why the plot's interval widens at the ends.

The page also grew 463 main-path words against a planned 90 to 260. Some of that can move into
a dropdown or a Go deeper section without a restructure (section 5).

## How it was checked

- Ran the page's prelude (`_CONDITIONAL`, `tests/unit/test_documentation_runtime.py:274`) with
  `.venv/bin/python`, `LogisticRegression(max_iter=1000)`, `outcome_by_arm=True`,
  `random_state=0`, with variants: log ratio, `strata=["W3"]`, `Constant()`, weights with a
  pooled model, `cross_fit=False` and cross-fitted `n_bootstrap=20`, `targeting_curve` with and
  without `grid=`, EP on both scales, `DRTMLEMethod`, and `CollaborativeTMLEMethod(strategy="oat")`.
  Scripts `r1.py` to `r12.py` are in the session scratchpad and are not committed.
- `pytest tests/unit/test_stratified_targets.py tests/unit/test_curve_assessment.py
  tests/unit/test_projection_refutations.py tests/unit/test_plotting_curves.py
  tests/unit/test_roadmap_layout.py`: 239 passed. `test_documentation_api.py`: 306 passed.
  Doctests of `bases.py`, `effect_curves.py` and `_summary/_effect_curve.py`: 7 passed.
  `test_documentation_runtime.py -k conditional-effects`, `test_documentation_links.py` and
  `test_documentation_prose.py`: 18 passed. `ruff check`, `ruff format --check` and `mypy` on the
  four changed modules are clean.
- `python -m tests.prose` raises no finding on `docs/user-guide/conditional-effects.md`. Its
  longest sentence, 54 words at `:298`, is older than this branch.
- Mutation runs on an archive copy of HEAD:
  - Fix 5: hard-coding the old "No registered study measures its joint coverage, so it is
    experimental." makes both new band-note tests fail.
  - Fix 3: restoring `'cate_projection[W1]'` in the projection branch of `_curve_refute_row`
    makes both `test_a_curve_s_refute_row_names_one_of_its_own_coefficients` cases and
    `test_a_curve_s_refute_row_redirects_to_its_fit` fail.
  - Removing the resolver branch also fails the EP witness, because the static alternative
    lacks `model=curve.model.basis`.
- I did not run `nox -s docs` or the full fast suite.

## 1. Code fixes

| fix | verdict | evidence |
| --- | --- | --- |
| 1 strata message (`causal_data.py:607-611`) | correct, complete | Only `PointTreatment` passes `strata=` to `CausalData.from_frame` (`study.py:808`). `TrialWithExternalData` refuses `strata=` before this point. The new test (`test_stratified_targets.py:230`) asserts `adjustment= on PointTreatment` and fails on the old text. The `match=` prefix used by `:224` is kept |
| 2 `UserBasis` (`bases.py:1476-1520`) | correct | `evaluate` passes `_values_for(...)`, a dict of arrays (`:557-582`). The doctest runs and returns `[[1.0, 40.0], [1.0, 0.0]]`. numpydoc passes |
| 3 per-curve `refute` row (`assessment.py:1190-1254`) | correct on every curve kind I ran | Difference: `'cate_projection[age]'`. Log ratio: `'log_crr_projection[age]'`. EP on both scales: redirects to `model=curve.model.basis` with `method='tmle'`, and that same-basis fit's `refute(estimand="cate_projection[cos3(age)]")` runs. DR-TMLE and per-arm C-TMLE projections name `cate_projection[age]`, and `fit.diagnostics.refute(estimand=...)` runs on both, so the redirect never points at a refusing call. A curve with no producing fit still meets its replay gate, as before. `refute()`, `planned_refits()` and `capability("refute")` all carry the resolved record |
| 4 `EffectCurveResult.plot` docstring (`effect_curves.py:931-938`) | correct | Each keyword is in `plotting.curve`'s signature and reaches `_effect_curve` (`_curves.py:470-484`). `max_rug_points` reaches it as `rug_limit` |
| 5 band note of `curve.plot()` (`_curves.py:2460-2466`) | correct, shares strings | The plot and the summary now share `band_coverage`. Page fit: the plot note reads "A registered study measures its joint coverage ... rademacher multipliers and 1,000 draws", which matches `curve.summary()` note [2], and `band.support.label == "supported"`. A band with `support=None` reads unmeasured, and the measured test checks this as its mutation control. With no band, the note is skipped: the block sits under `if band is not None` (`:2452`). An EP curve has no band and prints the EP note alone (run). `SupportLabel` is `Literal["supported", "experimental"]` (`_support.py:98`), so "so it is experimental" is the only other case |

Old strings: grep of `src`, `tests` and `docs` (`.md`, `.py`, `.ipynb`) finds no other
assertion or quotation of "leave covariates=None", "callable frame", "frame -> (n, p)",
`'cate_projection[W1]'` as a refute alternative, or the old band-note sentence. The remaining
hits are the new tests' negative assertions and one docstring.

Minor findings on the code:

- **m1. The EP refute condition overstates the case.** It says "An EP curve's fit reports no
  coefficients", but `curve.fit.diagnostics` is the nuisance fit's facade (`ep.py:1419-1421`),
  and `curve.fit.diagnostics.refute(estimand="cate_projection[(intercept)]")` runs (run `r10`).
  The redirect itself is right. Fix: "An EP curve's fit reports no coefficients on the curve's
  basis."
- **m2. A stratum curve names a marginal coefficient.** On `fit.effect_curve(stratum="W3=1")`
  the row names `'cate_projection[age]'`. That coefficient exists on the producing fit, so the
  redirect works. But commit `241b90a4c` says "names one of that curve's own coefficients", and
  that is not true here. Optional fix: append the stratum label (`[age][W3=1]`), or reword the
  commit message when the PR is squashed.
- **m3. One assertion is tautological.** `test_curve_assessment.py:83`,
  `rows["refute"] == _curve_refute_row(fitted, rows["refute"])`, re-applies an idempotent
  function, so it cannot fail. The new parametrized witnesses carry the check. Drop the line or
  compare against the expected alternative text.

## 2. Page claims

Verified by running:

- **Support labels.** `fit.to_frame()["support"]` reads supported on both rows.
  `curve.summary()` prints `Status: supported`. A supported `fit.summary()` has no label
  column. A pooled model with weights adds the column and note [1].
- **CE-N2.** `fit.summary()` prints the coefficient bands with an experimental note.
- **Bootstrap.** `bootstrap_support` reads supported with `cross_fit=False` and experimental
  when cross-fitted, with note [2].
- **Strata.** The names follow `cate_projection[age][W3=1]`. `stratum=1` raises and names
  `['W3=0', 'W3=1']`, and `stratum="W3=1"` runs.
- **Targeting.** With `grid=` the band is printed over 4 points. The default grid has 40 rows
  at q = 0.1 with no SE. At q = 1 the TOC is 0 with no interval.
- **CE-N1.**
  - Difference scale: `omitted_confounding` returns `[0.00574, 0.01038]`.
    `robustness_value` and `contour` run.
  - Log ratio: all three raise X82, and so do a `strata=` fit's.
  - `fit.diagnostics.refute(estimand="cate_projection[age]")` gives "3 tests, no pass or
    fail". Without `estimand=` it raises.
  - The E-value is refused on every projection fit and on the EP curve. The log-ratio
    `Constant()` case redirects to `RiskRatio()`.
- **Assess.** `curve.assess(include_refits=True, include_retargets=True)` reads
  `truncation_curve` completed.
- **Plot.** The figure has the dotted average-effect line with the constant-term note.
- **EP.** The `final_learner=` fence runs inside the page test.
- **`Constant()`.** One row, supported.

Majors:

- **M1. EP readers are sent to paragraphs that are false for them.** `:268` says "Check the
  curve with `curve.diagnostics` as above." Three statements above (`:153-174`) do not hold on
  an EP curve:
  - "With `include_retargets=True` it also runs the truncation curve": on an EP curve
    `truncation_curve` reads `unavailable` and redirects (run `r10`).
  - "The sensitivity analyses run on the fit the curve came from": `curve.fit.sensitivity`
    raises `AttributeError` (`EPFit` has no `sensitivity`). The curve's rows redirect to a
    *separate* fit, the default fit on `model=curve.model.basis`.
  - `fit.diagnostics.refute(...)` gets the same redirect.

  The reference states all three (`technical-reference/conditional-effects.md:675-689` and the
  Refusals rows). Fix: in the EP section, after "as above", add one sentence: "On an EP curve,
  the truncation curve, the refutation tests and the sensitivity analyses point instead to the
  default fit on the same functions, `model=curve.model.basis`, which you fit yourself." Link
  [assessing a curve](../technical-reference/conditional-effects.md#assessing-a-curve).
  Alternatively, scope `:153` and `:161` to "a curve with a declared basis".
- **M2. The plot paragraph gives a wrong reason for the wide ends.** `:124-125` says the
  interval is "widest at the ends of the range, where fewer rows sit." The page's `age` is
  uniform on (18, 90) (prelude), so the ends do not hold fewer rows. A straight line's interval
  widens with distance from the centre of the data, because the slope's uncertainty is
  multiplied by that distance. Run: the narrowest width is at age 52 (mean 54.3), and the width
  is 0.35 and 0.38 at the ends against 0.19 at the minimum. The plan's cited source
  (`effect_curves.py:920-929`) makes no such claim. Fix: "For a straight line the interval is
  narrowest near the average age and widens toward the ends of the range, because any error in
  the slope grows with distance from the centre."

Minors:

- **m4. The bounds sentence is vague and one word is wrong.** `:170-171` says "the bounds built
  for a single average". The four rows are `missingness`, `tipping_gamma`,
  `simulated_confounding` and `marginal_bounds`, "each defined for a mean or a contrast of
  means" (Refusals table). Two of them are not bounds. Fix: "the other analyses written for an
  average effect". Also "refused on every curve fit" hides the log-ratio `Constant()`
  redirect to `RiskRatio()`. That can stay with the owner link, but "every fit of a
  conditional contrast" is more exact than "curve fit".
- **m5. The refusal timing reads wrong for the sensitivity calls.** `:467-469` puts "the
  hidden-confounding checks on the log-ratio scale or with groups" in a list that "each refuse
  before any model is fitted". To a data scientist that is false: the check is called on a
  result that is already fitted. Fix: move that item to its own clause, "and the
  hidden-confounding checks ... refuse when called".
- **m6. The EP final step is described for one scale only.** `:206`, "The last step fits the
  curve to the corrected differences with least squares", holds on the difference scale only.
  On the log ratio the final stage is a weighted log loss (Refusals row on log-ratio
  `final_learner`). Fix: "On the difference scale the last step fits ... with least squares."
- **m7. The dropdown hides a property, not just numbers.** The EP dropdown (`:241-254`) took
  "The correction is what keeps the curve on target when the outcome model is wrong and the
  treatment model is right." That sentence is a property the reader needs. The plan moved only
  the study numbers. Keep this one sentence on the main path, before the dropdown.
- **m8. The coefficient-band sentence links an owner that does not state it.** `:49-52` says
  `fit.summary()`'s coefficient band was measured by no study. The fact is right (run), but the
  linked "status and evidence" covers the grid band only. Fix: write "its note says whether a
  study measured it" and drop the claim, or link the band section of
  [results-assessment](results-assessment.md).
- **m9. New terms are left undefined.** "influence checks of the coefficients" (`:157`) is
  undefined jargon: say "how much single rows sway each coefficient". "Refutation tests"
  (`:166`) should link [try to break the result](refutation.md). "Robustness value" and
  "contour plot" are covered by the sensitivity-guide link, which can stay.
- **m10. Wording and wrap.**
  - "The note on the band in `curve.summary()`, and in the notes of the `curve.plot()` figure,
    gives it." (`:45-46`) is inverted. Write "`curve.summary()` and the notes of the
    `curve.plot()` figure give it in their note on the band."
  - `:358-359` leaves a hard break inside a sentence ("more weight / on large fractions").
    Reflow it.
- **m11. "Average effect" needs its scale.** `:91`: "`Constant()` ... its coefficient is the
  average effect". On the log ratio it is the marginal log risk ratio. Add "on the fit's
  scale".

## 3. Borrowed facts

- Each new refusal, label and study sentence links its owner in the same paragraph: reference
  "assessing a projection fit", "refusals", "status and evidence", "targeting curves", the
  projection-compositions and EP study pages, and `results-assessment.md#read-the-support-label`.
- No full list is copied. The "What is not supported yet" paragraph sends the score-check and
  targeting refusals to the reference table rather than listing them. The plan asked for that.
- The one weak link is m8.

## 4. Plain language and tells

- Paragraph lengths hold: the longest new paragraphs have five or six sentences.
- No em dashes, openers or narration of the page.
- The new text mostly says what the code does before the API name.
- Remaining items: m9 and m10, and the misplaced closing paragraph (m12).

## 5. Length

The main path is 3,701 words against 3,238 at base, +463. The plan estimated +90 to +260. The
opening status paragraph was planned at "same length" and grew by about 45 words.

The growth is mostly justified: the corrections replace false claims, and the plot, the basis
rows and the bootstrap label fill real gaps. These blocks can leave the main path without a
restructure:

- **m12. The "where next" paragraph is under the wrong heading.** It sits under "What is not
  supported yet" (`:476-481`, about 65 words) and belongs to no refusal. Put it, with the
  reference link, under a new `## Go deeper` heading. This also gives the page the Go deeper
  section it lacks.
- The second paragraph of "Check the curve" (`:161-171`, about 130 words): the sensitivity
  bound, the refutation readings and the log-ratio and group refusals. Keep its first sentence
  ("The sensitivity analyses run on the fit the curve came from, and the curve's report points
  there") and move the rest into a "Details: sensitivity analyses and refutation on the fit"
  dropdown, where M1's EP sentence can also go.
- The band-withholding sentences of the targeting section (`:377-380`, about 50 words) can move
  into a "Details: when the band is left out" dropdown. The `grid=` fence already shows the
  outcome.
- The `fit.summary()` versus `fit.to_frame()` mechanics in the opening paragraph (`:39-42`,
  about 30 words) could become one clause plus the results-assessment link.

These moves bring the main path to about +190 words, inside the plan's range.

## 6. Roadmap move

- The delivered row (`docs/roadmap-delivered.md:10`) is placed newest first. Its link uses the
  full SHA `1e98b68c49b0c7d8d874488df5ef876023cfaeea`, and the anchor
  `#x124-messages-docstrings-and-records-that-misstate-the-code` matches the heading
  `### X124. Messages, docstrings and records that misstate the code` at that commit
  (`roadmap.md:644`). `test_roadmap_layout.py` passes.
- `docs/roadmap.md` no longer names X124. The X120 dependency now reads `none`, and X120's
  section never named X124. The remaining hits in `tests/` are historical docstrings, which
  `roadmap-delivered.md` allows ("Code comments, tests and evidence pages still name delivered
  items by their IDs").
- **m13. The row does not say what each part was.** It reads "(a) to (g)" with no description,
  unlike the X108, X110 and X123 rows beside it. Add a short clause per part, for example
  "(a) bootstrap docstrings; (b) cluster-variance and stacked-label docstrings; (c) the
  separable identify summary; (d) trial role refusals and curve preview names; (e) the dose
  truncation curve; (f) the adaptive IPTW comparator record; (g) count tests for hard-coded
  page counts". Optionally name the PRs (#755, #756, #764, per `archive/INDEX.md:19`).

## Out of scope, for the coordinator

- On a DR-TMLE projection with an estimated treatment model, `curve.plot()` raises from
  `predict(interval=True)` ("the curve's standard error is not defined here"). It does not draw
  the point curve alone, as it does for EP. This is older than the branch.
- On a projection fit, `fit.diagnostics.refute()` with no `estimand=` raises "estimand 'ate'
  was not requested in this fit". The fit's own `refute` row says "choose an explicit estimand
  from [...]". The raised message should carry the row's text. This is older than the branch.
