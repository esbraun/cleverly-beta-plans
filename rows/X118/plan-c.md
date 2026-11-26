# X118 part (c) plan: `twins-causal-inference`

Base: cleverly-tmle main `3f6dea23` (0.2.8). Review source: `reviews/ex-twins-causal-inference.md`
(18 findings, reviewed at `d30703e`). Branch in both repos: `claude/project-thread-15jvvm`.

## State at the base commit

- X108 already re-executed the notebook on 0.2.8 (stamp `recorded.cleverly_version = "0.2.8"`),
  rewrote the interval reading for the skew-widened t (TW-S1), trimmed the main path (1,974 of
  2,000 words, `scripts/render_for_reader_review.py`) and added the static-only signature guard
  `test_every_static_only_notebook_calls_the_current_api` (TW-P3). TW-S1, TW-S3 (stamp) and TW-P3
  are therefore discharged; this part does not redo them.
- Main path has 26 spare words. Everything new goes after "## Go deeper" (guide/decisions.md,
  2026-11-25), or into Details dropdowns, which the measure does not count.
- Stored cell times (s): att-fit 47, refute 2,227, sensitivity 830, refute-generated 546,
  simulated-confounding 379, over-adjustment 82. One full networked execution is about 70 min on
  one core, so it runs in this cloud session (n_jobs=1 everywhere, well under 24 h).

## Probes run for this plan (8,000-row subsample, GLM learners; structure only)

- `result.assess().summary()` prints one table: 8 checks run, 8 not run with reasons.
- `cleverly.sensitivity.covariate_balance(result)` prints 71 standardized differences before and
  after the ATT weights, with "28 of 71 ... larger than 0.1 before weighting and 0 after" on the
  subsample. `plotting.balance`, `plotting.calibration`, `plotting.influence` and
  `plotting.sensitivity(truncation_curve)` return figures. `plotting.learners` needs a
  SuperLearner fit, which the page's fit is.
- `result.diagnostics.planned_refits(estimand="att", tests=(placebo, subset,
  random_common_cause))`: 60 refits, at most 360 model fits, no fitting.
- `result.sensitivity.marginal_bounds(estimand="att")`: gamma 1, 1.5, 2; the range reaches 0 at
  gamma 1.5; note [1] "No validation study licenses the interval for the range for this kind of
  fit, so read it as descriptive". 8 s on the subsample.
- `plasmode` and `dummy_outcome` on this fit: both refuse the default Gaussian process because the
  fit declares `q_bounds`. The plasmode reads the `simulated_outcome` declaration, so
  `tests=("simulated_outcome", "plasmode")` with the existing `BoundedAdjustmentOutcome` runs it.
  `dummy_outcome` takes `dummy_outcome=BoundedAdjustmentOutcome(effect=0, adjustment_scale=0)`
  (probe running; if it refuses, the reading states the requirement in one sentence and the cell
  runs the two that work). At least 10 draws are required.
- Dose: `cigar6` codes, read first-hand in the NCHS 1989 linked-file user guide (NBER copy
  `https://data.nber.org/lbid/docs/LinkCO89Guide.pdf`, record layout p. 18, location 121): 0
  nonsmoker, 1 = 1-5, 2 = 6-10, 3 = 11-20, 4 = 21-40, 5 = 41 or more cigarettes per day, 6 unknown.
  In the 51,874 eligible pairs: 43,430 / 1,649 / 3,213 / 2,673 / 433 / 20, and 456 smokers with no
  stated amount. A four-level ATT (`ATT(reference=0)`, levels 1-5, 6-10, 11-20, 21+ with codes 4
  and 5 pooled) fits on all 51,418 pairs with stated amount; GLM learners gave -138, -160, -208,
  -250 g, every row `experimental`, and a warning that 38.9% of units fall outside the per-arm
  truncation bounds for some arm (the 21+ arm has a 0.9% share). Probe of explicit lower
  `g_bounds` and the truncation curve is running.

## Changes

Every change keeps the cell ids the callback reads. New cells get new kebab-case ids.

### Main path (word-neutral; stays at or under 2,000)

1. **TW-P1, `load-data`.** Print the 18 adjustment column names
   (`print("adjustment variables:", ", ".join(ADJUSTMENT))` in place of the bare count line or
   beside it). The existing dropdown in `load-data-reading` already explains the level coding; add
   one sentence there (dropdown, uncounted) on the "not recorded" and pooled levels if not covered.
2. **TW-U6, `refute`.** Before the refute call, print `planned_refits(...)` totals (refits, model
   fits, candidate fits) from the same tests and seed. In `refute-heading`, replace "The cell
   takes about 40 minutes." with a sentence of equal length that says the first line counts the
   refits before any run, and keep a time figure from the new execution.
3. No other main-path prose change except where the rerun moves a quoted number.

### Go deeper (new and revised lessons, in this order)

4. **TW-P2, `method-evidence`.** Rewrite as the required table: one row per fit or instrument
   with section, registered study link and "this law or another": the ATT fit
   (`stacked-point-treatment-cv-tmle`, another law: bounded continuous ATT, GLM, ten folds), the
   interval (`asymmetric-wald-intervals`), the omitted-variable bound and its standard error
   (`omitted-variable-bound-standard-error`, `-plugin-standard-error`), refutation
   (`refuter-calibration-point`: ATE rows, so the ATT reads `descriptive`), the calibration flag
   (`calibration-slope-warning`), the E-value (`evalue-limit-coverage`: no continuous outcome),
   marginal bounds (`marginal-bound-limit-coverage`: ATE only). Each study's coverage claim is
   re-read from its page before it is written. Gap sentences: learners, three folds, n, the dose
   fit. The page's own simulation sentence (the 400-draw probe) moves into this cell. Technical
   entry link kept.
5. **TW-U5, `refute-generated`.** Run `simulated_outcome` and `plasmode` from the same
   `BoundedAdjustmentOutcome` at 10 draws, and `dummy_outcome` with an independent bounded
   process at 10 draws. Print one line per test (level, verdict, true effect, mean, bias with
   interval). Reading: level 1, no pass or fail; plasmode resamples the real covariates with a
   fitted outcome law; the 400-draw probe covers `simulated_outcome` only. Keep the 400-draw
   dropdown.
6. **TW-U3, U1, U2: new lesson "### The full check report"** (cells `full-report`,
   `full-report-reading`). Print `assessment.summary()` once and say which lines matter (R12);
   print the largest weighted standardized differences from `covariate_balance(result)` (top
   rows plus the before/after count line) and draw `plotting.balance(result)`; draw
   `plotting.calibration(result)` and `plotting.learners(result)` with the printed slope and the
   Super Learner weights as companions; draw `plotting.sensitivity(curve)` for the truncation curve
   already printed in `overlap`. Readings name the fitted model each figure describes and what it
   cannot see (balance covers recorded covariates only).
7. **TW-U10, new lesson "### Does a richer treatment model change the answer?"** (cells
   `richer-treatment`, `richer-treatment-reading`). Refit with one added treatment candidate that
   targets the flagged under-dispersion (slope above 1): an L2-penalized logistic model with
   pairwise interactions of the expanded covariates, chosen by a short probe among two or three
   candidates on the full data before the execution. Print the new calibration slope with its
   interval, the Super Learner weights, and the ATT with its interval next to the main fit. Read
   the move in standard errors, descriptively (two fits on the same data; not a test). If the ATT
   moves by more than one standard error, stop and replan: the main fit would then change.
8. **TW-U4, new lesson "### Bounds when treatment odds may shift"** (cells `marginal-bounds`,
   `marginal-bounds-reading`). `result.sensitivity.marginal_bounds(estimand="att")` on the grid
   the summary prints, the breakdown gamma, and `plotting.sensitivity(bounds)`. Reading: Tan's
   marginal sensitivity model bounds the odds of smoking, not variance shares, so it is a different
   lens from the omitted-variable bound; quote its descriptive label (note [1]) and that the
   registered coverage study covers the ATE only (link the owner page, no copy of its cases).
9. **TW-S2, `evalue-reading`.** Under Chinn's logistic-shape assumption the odds ratio is the same
   at every cutoff; the risk ratio is its square root, a second approximation that is closer for
   common outcomes (`src/cleverly/sensitivity/evalue.py:29-34, 92-93`;
   `validation-methods.md` E-value section). Keep the "no study checks it" sentence.
10. **Simulated confounding.** Add `plotting.confounding(surface)` beside the printed table if it
    accepts this surface (companion already printed); no prose beyond one clause.
11. Over-adjustment lesson unchanged.
12. **TW-U7, new lesson "### Does the amount smoked matter?"** (cells `dose`, `dose-reading`).
    Build `cigarettes` from `cigar6` (codes and source above; 21-40 and 41+ pooled as 21+ because
    the top level has 20 pairs; the 456 smokers with no stated amount leave this fit only, stated
    with the count). Fit `ATT(reference=0)` over the four levels with the same learner libraries
    and the propensity limits the probe supports for a 0.9% arm, print each row's estimate,
    interval and support label, the per-arm share, and the truncation curve. Reading: each row is
    the effect among mothers who smoked that amount, so the rows describe different populations;
    the gradient is consistent with a dose effect but differences between rows mix dose and who
    smokes that much (no `contrast` across populations); every row is `experimental` (link the
    support-label owner page). Ties back to the well-defined-treatment condition of `identify`.
    If the limits probe shows the 21+ row leans on truncation, the reading says so with the
    number; if the 21+ row cannot be estimated credibly, the lesson pools 11-20 and 21+ instead
    and says why.

### Other files

13. **`where-next` (TW-P4).** Add the ATT reference entry
    (`../technical-reference/point-treatment-tmle.md#conditional-population-effects`, anchor
    verified at plan time), `../technical-reference/cv-tmle.md`, and `conditional-effects.ipynb`
    for effect modification (TW-U8 is left to that page; reason below).
14. **TW-S4, `docs/development/example-notebooks.md`.** Delete the stale X88 paragraph (lines
    11-14); restate line 289-291 so it names what twins runs (the full assessment report, balance,
    the figures, both generated-outcome tests, marginal bounds). Update the static-only paragraph
    (lines 31-33) only if the callback changes its shape.
15. **TW-U6 second half.** Add `checkpoint=RefutationCheckpoint(...)` to
    `reviews/notebook-review/probes/twins-birth-weight/generated_outcome_400.py`, if its API
    takes a directory, with a comment that the committed log predates the checkpoint and the
    checkpoint changes no draw. If any test hashes the probe, skip this and say so.
16. **Callback `tests/unit/tutorial_semantics/twins_causal_inference.py`.** Update the figure
    count and figure bindings; add `check_stored` relations for each new reading (for example the
    dose rows are all negative and ordered as the reading says only if it says so; the marginal
    breakdown gamma quoted equals the printed one; balance count line present; plasmode and dummy
    lines printed at level `L1`); `UNPRINTED_DECIMALS`, `NARRATION_SOURCES`, `DERIVED_DECIMALS`
    for any new literal outside its section. Pin relations, not numbers.
17. **Docs hygiene.** `python -m tests.prose --path`, judge, `--update` the ledger with reasons;
    `nox -s docs`; `python -m tests.docs_impact --worktree --body-file <body>`; link test.

## Execution

Commit the code edits, `ruff format` / `ruff check` the notebook, then one clean-checkout run of
`python scripts/execute_notebook.py docs/examples/twins-causal-inference.ipynb` in the background
with the log in scratch (about 70 min plus the new cells, estimated 110 min). Then rewrite every
reading from the stored outputs and correct every quoted number the rerun moved (title, readings,
`interpret`). A markdown-only edit after that needs no new execution.

## Not done, with reasons

- **TW-U8 effect modification**: a `ConditionalContrast` is an ATE-scale conditional effect,
  not a split of this page's ATT, so it answers a different question; `conditional-effects.ipynb`
  teaches it and `where-next` links it.
- **TW-U9 repeated cross-fitting**: multiplies every downstream refit (about 70 min each repeat)
  for a split-noise reading that the `subset` refutation already partly gives. Low value against
  the cost; the scope of part (c) does not list it.

## Checks before the PR

Targeted only (no full suite in the cloud): `pytest tests/unit/test_documentation_runtime.py -k
twins`, `tests/unit/test_documentation_links.py -k twins`, the reader measures, prose, `nox -s
docs`, docs impact. The reader review (writing-for-readers.md) runs on the changed and new
readings, since the main path barely changes this is not a whole-page rewrite.

## Remediation of the plan review (`plan-c-review.md`)

Probe added after the plan (full 51,874 rows, the page's outcome library, three treatment
libraries): current SL slope 1.073 ± 0.027, ATT -173.27 (SE 8.87); plus a less-regularized booster
(max_leaf_nodes 63, no depth cap) slope 1.071, weight 0.16-0.25, ATT -172.76; discrete SL (picks
the page's booster) slope 1.052 ± 0.026, ATT -171.44. Out-of-fold slopes of the single candidates
(sklearn, 3 folds): logistic 0.99, page booster 1.03, depth-3 booster 1.06, free booster 1.01,
penalized pairwise-interaction logistic 0.61 (overfits; dropped).

- **C-P1** plasmode reading: it resamples the real covariates, redraws smoking from a logistic
  model fitted once and clipped to the probability limits, and draws birth weight from the
  declared `BoundedAdjustmentOutcome` (validation-methods.md plasmode section). No "fitted outcome
  law".
- **C-P2** dose reading: each row read on its own interval as the effect among mothers who smoked
  that amount. No row-to-row gradient claim; one sentence says the rows are different groups of
  mothers, so their differences mix amount and who smokes it. The cell prints the share-weighted
  average of the four rows beside the binary ATT (the binary ATT is that average when every smoker
  has a stated amount; here 456 do not, so the reading calls it a near match, not an identity).
  The tie-back is to versions of the smoking arm (the protocol's "any amount"), not to the
  no-smoking condition.
- **C-P3** dose limits fixed before the run: `Targeting(q_bounds=NCHS_RANGE, g_bounds=(0.001,
  0.999))`, printed truncation curve at 0.0005, 0.001, 0.005. Probe (GLM learners) moved each row
  by under 0.02 SE across those limits, and the 21+ row has df 88. Declared rule: pool 21+ into
  11-20 only if the 21+ row prints df below 30 or moves by more than 0.5 SE across the printed
  limits. Otherwise four levels.
- **C-P4** richer-treatment lesson, decided by the probe, not by the ATT: no candidate removes the
  flag (best slope 1.05, interval excludes 1), so the main fit stays. The lesson refits with the
  less-regularized booster added and prints its weight, slope and ATT. Reading: the flag is a
  small, precisely measured under-dispersion that a richer library does not remove, and the
  estimate agrees with the main one well within either interval (no SE-unit test language).
- **C-P5** method-evidence table: drop the plug-in study; say `asymmetric-wald-intervals` has no
  ATT row; the omitted-variable-bound standard-error study is in-sample, linear law, n = 1,000;
  gap sentence for the generated-outcome tests (no study page) and the dose fit.
- **C-P6** full report: print only the assessment rows that ran (from `assessment.to_frame()`),
  not the not-run table; the page's one full summary stays `att-fit`.
- **C-P7** marginal bounds: "by gamma 1.5" with the coarse grid, or a finer grid (1, 1.1, 1.2,
  1.3, 1.5) if cheap; say the gamma 1 row is the bound's own doubly robust estimate; one sentence
  on why it tips earlier (no limit on the confounder's link to birth weight).
- **C-P8** E-value wording: the square root is the common-outcome approximation and can err either
  way; no "any fixed cutoff" in the risk-ratio clause.
- **C-P9** every figure cell prints the values it plots (truncation figure goes in a cell that
  prints the curve).
- **C-P10** callback: update the pinned generated-outcome line, the figure count, the "refus" scan
  stays green (no refusal printed), `NARRATION_SOURCES` for main-path numbers the new readings
  quote; `planned_refits` stays inside `refute`; dummy fallback removed.
- **C-P11** keep "is not a program tutorial"; delete only the X88 sentences; full-report sentence
  is at lines 327-330.
- **C-P12** cell time: the TWINS notebook is static-only and already exceeds the 60 s rule
  (att-fit 47 s plus refits); the PR body states the new fits' times. Interaction design dropped.

Verdict after remediation: implement (minors and majors fixed in this plan; blocker C-P1 is a
wording fix).
