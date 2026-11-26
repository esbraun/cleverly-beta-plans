# Review of X118 part (c) plan: `twins-causal-inference`

Reviewed against cleverly-tmle `3f6dea23` (0.2.8). Inputs: `plan-c.md`, `scope.md` part (c),
`reviews/ex-twins-causal-inference.md`, `docs/development/example-notebooks.md` (EN),
`docs/development/writing-for-readers.md`, `guide/decisions.md` (2026-11-25). One synthetic probe
(3,000 rows, GLM learners, ATT with `q_bounds`) was run to see what `assess().summary()` prints; no
TWINS fit was run.

## Check 1: review findings at the base commit

- TW-S1 discharged: the stored `att-fit` output prints note [1] (skew-widened interval, df 250 or
  more) and `att-fit-reading` reads it; the title's "156 to 191 g" matches `[-190.70, -155.70]`.
  No "Wald" claim remains.
- TW-S3 discharged: `metadata.cleverly_execution.recorded.cleverly_version == "0.2.8"`, `setup`
  prints `cleverly 0.2.8`.
- TW-P3 discharged: `tests/unit/test_documentation_runtime.py:601-610`
  (`test_every_static_only_notebook_calls_the_current_api`) and the release line
  `docs/development/releases.md:67-70`. Note for the row: the guard skips calls through the
  sensitivity facade and `refute(**kwargs)` (`test_documentation_runtime.py:641-644`), so the new
  `marginal_bounds(...)` and `refute(dummy_outcome=..., ...)` keywords are checked only by this
  row's execution. No change needed here (shared infrastructure).
- Main path: `scripts/render_for_reader_review.py` reports 1,977 of 2,000 words (plan says 1,974;
  immaterial). Dropdown words are uncounted (`tests/unit/test_render_for_reader_review.py:82-84`).
- Every other finding (TW-S2, S4, U1 to U7, U10, P1, P2, P4) is handled; TW-U8 and TW-U9 are skipped
  with true reasons (`ConditionalContrast` is the CATE, `src/cleverly/study.py:3127-3133`; U9 is
  optional and costly). The handling of U5, U7, U10, U3, U4, P2 and S2 has the problems below.

## Findings

### C-P1 (blocker) The planned plasmode reading names the wrong fitted law

- **Evidence:** plan item 5 reads "plasmode resamples the real covariates with a fitted outcome
  law" (copied from TW-U5). The plasmode resamples `W`, draws `A` from a logistic treatment model
  fitted once and clipped to the fit's `g` bounds, and draws `Y` from the declared
  `simulated_outcome` process, not from a fitted outcome law
  (`docs/technical-reference/validation-methods.md:3150-3160`). The page would state a false
  mechanism.
- **Fix:** read it as: the plasmode resamples the pairs' recorded covariates, redraws smoking from a
  logistic model fitted to the real smoking records (limited to 0.025 to 0.975), and draws birth
  weights from the same declared bounded process, so its truth is exact on the resampled pairs.
  Say that its treatment model is a main-effects logistic model, not the page's Super Learner.

### C-P2 (major) The dose reading compares rows of one fit without `contrast`

- **Evidence:** plan item 12 reads "the gradient is consistent with a dose effect" and rules out
  `contrast`. EN:278 requires `result.contrast(...)` and its interval for any comparison of two
  estimates from one fit; `TMLEResult.contrast` takes any reported names
  (`src/cleverly/estimators/base.py:961-1040`). Each row is
  E[Y(k) - Y(0) | A = k] (`ATT.definition`, `study.py:2479-2482`), so a row difference mixes the
  dose and the population, as the plan says, but an ordering of four estimates whose top arm holds
  433 + 20 pairs still needs its uncertainty. Also, the "well-defined treatment" condition that
  `identify-reading` explains concerns the reference arm ("how a mother came not to smoke"); the
  dose rows bear on versions of the treated arm.
- **Fix:** either read each row against its own interval and drop the gradient sentence, or print
  one `result.contrast(lambda p: p[3] - p[0], [<21+ row>, <1-5 row>])` with its interval and read
  it as a difference between the effects in two different groups of mothers, not a dose effect.
  Tie back with a checkable relation instead: the binary ATT averages the dose rows by the share of
  smokers at each amount (print `sum(share_k * att_k)` beside the binary ATT on the 51,418 pairs),
  which is why the protocol's "any amount" version matters. Pin that relation in `check_stored`
  only if the reading states it.

### C-P3 (major) The dose fit's propensity limits and the credibility rule are undecided

- **Evidence:** plan item 12 leaves the limits to a running probe. For an ATT the default lower
  limit is a fixed 0.025 (`src/cleverly/utils/bounds.py:123-150`), above the 21+ arm's 0.9% share,
  so it raises that arm's probability for most rows and changes the weights g_k/g_0 that the
  correction step uses (the probe warned that 38.9% of units fall outside the per-arm limits).
  An ATT needs no floor on a small g_k; its overlap condition is g_0(W) away from 0 among the arm-k
  pairs. "Leans on truncation" and "cannot be estimated credibly" have no stated threshold, so the
  pooling decision would be made after seeing the rows.
- **Fix:** before the execution, fix an explicit `Targeting(g_bounds=(lower, upper))` with `lower`
  below the smallest arm share, with the reason above in a code comment. Print for each row the
  share of rows moved by the limits, the 99th percentile of the fitted P(A = k | W) among
  non-smokers against its maximum among arm-k pairs, and the truncation curve with each move
  divided by that row's standard error. Pre-declare the pooling rule in the plan, for example "pool
  11-20 and 21+ if the 21+ row moves by more than 0.5 of its standard error across the curve".

### C-P4 (major) The richer-treatment-learner trigger is driven by the estimate

- **Evidence:** plan item 7 replans "if the ATT moves by more than one standard error". That makes
  the main fit depend on the estimate it produces. The choice of treatment library should rest on
  the treatment model's own evidence, which the plan's pre-execution probe already computes. Also,
  the two fits share every row, so the spread of their difference is much smaller than either
  standard error; "moved by under one SE" means only "within the uncertainty of either estimate",
  not "no difference" (the reason behind EN:278).
- **Fix:** declare the rule on the probe, before the execution: if the added candidate takes
  material Super Learner weight and lowers the cross-validated risk, or brings the slope interval
  to include 1, put it in the main fit's library (the full rerun happens anyway). In that case the
  lesson shows the library without it. Otherwise keep the lesson descriptive with no trigger. Word
  the SE reading as above, as `over-adjustment-reading` already does.

### C-P5 (major) Three method-evidence rows overstate what their studies cover

- **Evidence:**
  - `omitted-variable-bound-plugin-standard-error` validates `nu2_estimator="plugin"`. The page
    calls the default, which resolves to the doubly robust estimator
    (`src/cleverly/sensitivity/omitted_variable.py:1505-1511`). The study does not cover this page.
  - `asymmetric-wald-intervals` has no ATT row (`grep -c att` = 0). Its continuous cells are
    stratum `ey1`/`ate` on held-out laws (method-evidence page, "What was tested").
  - `omitted-variable-bound-standard-error` is an in-sample TMLE on `make_linear_ate(n=1000)` with
    correctly specified GLMs (its lines 26-30), not a cross-fitted bounded fit.
  - The generated-outcome tests (`dummy_outcome`, `simulated_outcome`, `plasmode`) have no
    method-evidence page (no file under `method-evidence/` names them), yet the plan gives them no
    row and no gap sentence.
  - Verified correct: `stacked-point-treatment-cv-tmle` (bounded continuous ATT, GLM, ten folds,
    lines 11-19, 67-68), `refuter-calibration-point` (ATE, n = 2000, five folds),
    `calibration-slope-warning` (ATE, binary, n = 2000), `evalue-limit-coverage` (`stratum` and
    `time_to_event` only), `marginal-bound-limit-coverage` (ATE only, line 142). No study covers a
    multi-arm ATT, so the dose gap sentence is right.
- **Fix:** drop the plug-in row. Mark the interval and bound-SE rows "another law; no ATT row" and
  "another law; in-sample", and add gap sentences for the skew-widened interval on an ATT and for
  the generated-outcome tests (level 1, numbers only).

### C-P6 (major) `assess().summary()` prints rows that cannot run on this fit

- **Evidence:** the probe's summary ends with a "Not run" table that lists "DR-TMLE corrections:
  the fitted method does not use the correction system" and two missing-outcome rows ("requires a
  fit with missing outcomes") beside the rows that are only off by default. EN:142-147: "a step that
  prints a capability list with unavailable rows: print only the rows that run". The page already
  shows a full `summary()` in `att-fit` (EN:256 is met).
- **Fix:** print the "Results" and "Checks" blocks, or `assessment.to_frame()` filtered to the
  rows that ran plus those off by default (worst-case bounds, cap on extreme weights), and say in
  one sentence that the other lessons run the rest. Keep the callback's refusal scan green.

### C-P7 (minor) The marginal-bounds reading needs three qualifications

- **Evidence:** `breakdown` is the smallest grid Γ whose range holds 0
  (`src/cleverly/sensitivity/marginal.py:263-273`), so on the grid 1, 1.5, 2 the true breakdown
  lies somewhere in (1, 1.5]. The Γ = 1 row is the cross-fitted AIPW estimate, not the TMLE
  estimate (`marginal.py:1406-1408`). Γ caps only the odds of smoking and leaves the hidden
  factor's link to birth weight at its worst case. That is why it tips far earlier than the
  omitted-variable bound the conclusion quotes.
- **Fix:** write "by Γ = 1.5" or pass a finer grid (for example 1.1 to 1.5 by 0.1). Do not equate
  the Γ = 1 row with -173.27. Add one sentence explaining why the two lenses give different
  margins, so the reader does not read a contradiction.

### C-P8 (minor) The E-value wording "closer for common outcomes" is ambiguous

- **Evidence:** `src/cleverly/sensitivity/evalue.py:29-38`: RR ≈ sqrt(OR) is the common-outcome
  approximation. It can lie above or below the risk ratio, and for a rare outcome the odds ratio
  itself is closer. Chinn's factor assumes logistic-shaped weights with equal spread in both groups.
  Under that assumption the odds ratio is the same at every cutoff, but the risk ratio is not.
- **Fix:** "Under Chinn's assumption (birth weights logistic-shaped with the same spread in both
  groups), the odds ratio of weighing above a cutoff is the same for every cutoff. The code then
  takes its square root as the risk ratio, an approximation meant for a common outcome that can err
  in either direction." Drop "any fixed cutoff" from the risk-ratio clause.

### C-P9 (minor) Figure companions can pass the test for the wrong reason

- **Evidence:** `test_every_published_figure_has_a_non_image_companion`
  (`test_documentation_runtime.py:677-704`) passes on any text in the figure's cell. Plan item 6
  draws `plotting.sensitivity(curve)` in `full-report` while the curve prints in `overlap`. EN:253
  asks for the plotted values with the figure, and EN:87 limits a reading to its own section.
- **Fix:** each figure cell prints the values it plots: reprint the truncation curve's columns
  next to its figure, the balance rows next to `plotting.balance`, the Super Learner weights next to
  `plotting.learners`, and the bounds rows next to `plotting.sensitivity(bounds)`. Draw
  `plotting.confounding` inside `simulated-confounding`.

### C-P10 (minor) Callback items the plan does not name

- **Evidence:** in `tests/unit/tutorial_semantics/twins_causal_inference.py`:
  - the exact line `"draws: 10; level L1; verdict descriptive"` in `refute-generated` breaks when
    item 5 changes the print to one line per test;
  - the loop asserts no `"refus"` in any code cell's output, which C-P6's summary and any fallback
    print must respect;
  - `figures == 3`.
  New readings quote main-path prints (slope 1.07 from `assessment`, SE 8.87 and ATT from
  `att-fit`). Those need `NARRATION_SOURCES` entries or a reprint in the lesson's own cell (EN:87-94).
  Item 5's fallback ("if dummy refuses") is moot: `dummy_outcome` accepts a
  `BoundedAdjustmentOutcome` with `effect=0, adjustment_scale=0`
  (`src/cleverly/validation/refute.py:2115-2141`, `validation/outcome_processes.py:687-693`,
  `validation-methods.md:3329-3331`).
- **Fix:** list these in item 16, and settle item 5 on the bounded independent process. Put the
  `planned_refits` print inside the `refute` cell (item 2). A separate cell would need its own
  main-path reading (the callback requires a markdown cell after every code cell).

### C-P11 (minor) `example-notebooks.md` edits: wrong line numbers and a true fact deleted

- **Evidence:** the "shows the full report" sentence is at EN:327-330, not 289-291. The last
  sentence of EN:11-14, "it is not a program tutorial", is still true and encoded in code
  (`NOT_TUTORIALS`, `tests/unit/tutorial_semantics/__init__.py`). Only the X88 sentences are
  stale.
- **Fix:** delete the X88 sentences, and move "not a program tutorial" into the static-only
  paragraph at EN:31-33. Consider noting the multi-arm ATT in the method-family row at EN:372.

### C-P12 (minor) Cost and the 60-second rule for the new fits

- **Evidence:** EN:250 asks non-refit cells to stay under 60 s. `richer-treatment` and `dose` are
  non-refit full fits (`att-fit` alone took 47 s). Pairwise interactions of 71 expanded columns give
  about 2,556 features: about 1.06 GB per float64 copy at 51,874 rows, fitted 12 or more times.
- **Fix:** record the probe's time and peak memory, and waive EN:250 in the PR body with its reason
  (the static-only notebook is outside the fast tier). If the interaction model is too slow, choose
  a cheaper candidate in the probe.

## Check summaries

- Check 2 (statistical accuracy): C-P1, C-P2, C-P3, C-P4, C-P7, C-P8. `dummy_outcome` with a
  bounded process at effect 0 and adjustment scale 0 is accepted (C-P10). The `marginal_bounds`
  ATT composition exists (`marginal.py:52-55`) and reads `descriptive` (study line 142).
- Check 3 (evidence pages): C-P5.
- Check 4 (budget and outline): no finding on the word budget. All new material sits after
  "Go deeper" or in dropdowns, and the two main-path edits are code or word-neutral. Outline: C-P6
  (unavailable rows) and C-P9 (companions).
- Check 5 (callback and static tests): C-P10. The static API guard needs no change.

Verdict: revise
