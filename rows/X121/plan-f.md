# X121 (f) plan: `trial-with-external-data` notebook, rev 2

Part (f) of X121, with X113's TR-P1. Source: `reviews/ex-trial-with-external-data.md` (ETD-S1 to
ETD-P1) and `rows/X122/reviews/ug-effects.md` TR-P1. Base: cleverly-tmle main `e671bb7c`. One PR,
docs plus two small code fixes that the review found (below). No study: the page's own draws are
readings, and every property claim links a registered study.

## Rev 2: the generator changes (review finding 1)

The review (`plan-f-review.md`) showed that the page's narrowing (standard error 0.46 against
0.67) is a lucky draw: over 60 draws of the page's law (seeds 200 to 259, page learners and split
seed) the ratio of the borrowed to the pilot-alone standard error has quartiles 0.741, 0.886,
1.022, and is below 1 in only 72% of draws. The study agrees (efficiency contrast 1.022 on `a1a`,
1.056 on `a1b`, laws with a bias that varies with the covariates). Sweeps of two variants of the
records' offset, same seeds:

| records' offset | ratio quartiles | share below 0.8 | share below 1 | coverage |
| --- | --- | --- | --- | --- |
| `3 + 2 * prior_utilization` (now) | 0.741, 0.886, 1.022 | 0.40 | 0.72 | 0.95 |
| `3 + 1 * prior_utilization` | 0.643, 0.776, 0.898 | 0.58 | 0.87 | 0.97 |
| `3` (constant) | 0.545, 0.663, 0.771 | 0.85 | 0.98 | 0.93 |

Decision: the records' offset becomes the constant 3. The page's question is whether the records
can tighten the answer, and a tutorial should show the method on a law where it does what its
theory says typically, not on a draw in the lowest 5% of its own law. Seed 11 is kept (no seed
search): under the new law it gives ratio 0.36 / 0.67 = 0.54, near the lower quartile, every fold
keeps only the constant in the bias model, and the estimate is 6.26 (5.55 to 6.97) against the
truth 6.05. Every number on the page moves, so every reading, the `index.md` row and the callback
are rewritten from the new outputs. No multiplier is quoted ("about a third" goes); the printed
standard errors are. The estimate reading adds one sentence, from the study, that the gain needs
the difference to be simple: on the study's laws where the difference changes with the covariates
the gain mostly vanished (link the technical entry's efficiency contrast, no numbers copied). The
sweep scripts and outputs are committed to `rows/X121/probes/f/` in this repo. The truth for pilot
patients does not depend on the offset, so it stays 6.05.

Options under law B (60 draws, seeds 300 to 359, `probes/f/optsB*.out`): forced arm over pilot
alone min 0.996, median 1.031; controls-only over pilot alone min 0.991, median 1.011; default over
pilot alone median 0.668, below 0.8 in 0.73; default below both forced arm and controls-only in
0.97; binary error -0.0022 (Monte Carlo se 0.0031), coverage 59 of 60; controls-only coverage 58
of 60, forced arm 57 of 60. So "about as wide as the pilot alone" holds in every draw for both,
and "the default is narrower than both" in 97%; no multiplier for the default's gain (73% below
0.8).

The rev 1 probe numbers below are kept as the record of the old law; the implementation quotes
only the re-executed outputs.

Probes at `e671bb7c` (scratch scripts, outputs quoted here) re-checked every finding:

- ETD-S1 is already discharged: the stamp and `setup` print 0.2.8.
- The main path is 1,487 words of 2,000 (`scripts/render_for_reader_review.py`).
- ETD-S2 holds: the offset is added to both arms of the records, and the records' offer share
  (1,203 of 2,440) is close to the pilot's (262 of 560), so it moves the unadjusted gap little. It
  does bias a covariate-adjusted pooled fit, because at a given risk the share of record rows
  differs between the arms (study control K1). `docs/examples/index.md:27` repeats the wrong
  mechanism.
- ETD-S3 holds: the cross-fitted pilot fit raises `CapabilityError` "needs a declared q_bounds".
- ETD-M2: `assess()` 16 rows, 4 run and passed, 12 not run (all "no bound/refutation is derived
  for an adaptive working-model fit"); `score_equations()` influence 8.3e-4 against tolerance 0.058,
  converged; `corrections()` one pass, converged. Bias columns by fold: 0 `1, prior_utilization,
  age*prior_utilization`; 1 `1, prior_utilization`; 2 `1, prior_utilization_hinge0`; 3 `1,
  prior_utilization, discharge_risk*prior_utilization`; 4 `1, A, age_hinge4, prior_utilization,
  discharge_risk*prior_utilization, A*age_hinge4`. Every fold holds a `prior_utilization` term;
  fold 4 also keeps arm terms that the law does not have.
- Two code defects, found by the probes, that the page would print:
  - **C1.** `assess()` labels the adaptive fit's corrections row "DR-TMLE corrections"
    (`vocabulary.CHECK_NAMES["corrections"]`), but `AdaptiveTMLECorrections` reports the
    trial-membership fluctuation passes, not DR-TMLE. The nuisance row says "outcome and treatment
    models" though the fit has a third, trial-membership model. Fix with the existing
    `check_label` hook (`_assessment_summary.item_check_name`, used by the continuous-survival
    nuisance report): `check_label` ClassVars on `AdaptiveTMLECorrections` ("trial-membership
    corrections") and `AdaptiveTMLENuisanceReport` ("outcome, treatment and trial-membership
    models"), two `vocabulary` constants, and a unit test that the battery prints them. Rev 2
    (review finding 5): the corrections label is "targeting updates" (the report holds the
    effect- and bias-model steps and the trial-membership passes), and the nuisance label is a
    property that adds "and missingness" when the learners hold that role; both tested, the
    missingness case included.
  - **C2.** `AdaptiveTMLEResult.summary(detail="full")` omits the Study section that the
    point-treatment, dose-response and longitudinal TMLE full summaries print (review finding 6:
    not "every other"; the continuous-survival and g-formula summaries also lack it and stay out of
    scope) (`_summary/_setup._protocol_section`). Fix: append
    `_protocol_section(result.identified_effect.protocol)` in `_atmle_summary.atmle_summary` under
    `detail == "full"`, update its docstring, and test both the recorded and the "No study
    protocol was recorded." cases.
  X124 (code messages) is closed, and `guide/science.md` (fix within the row) outranks the scope
  file's routing line, so both go in this PR with tests, noted in the PR body.
- Options on the page's own frame (seed 1 split), each against its truth (6.054 for pilot patients):
  `form="pooled"` 6.31 (se 0.37, covers, 0.5 s); `force_arm=True` 6.42 (se 0.69, covers, 1.7 s);
  `working_basis=make_pipeline(StandardScaler(), PolynomialFeatures(2, include_bias=False))` 5.99
  (se 0.45, covers, 1.2 s); controls-only records 6.50 (se 0.67, covers, 1.3 s); missing outcomes
  (indicator from its own stream `default_rng(12)`, response `expit(1.8 + 0.5 age - 0.4 A)`, 19%
  missing) 6.32 (se 0.40, covers, 1.7 s); binary outcome `score > 55`, truth by the normal law
  over the large draw's pilot rows 0.261, fit 0.320 (se 0.038, covers, 1.7 s). Boosted outcome
  learner 5.95 (se 0.37, covers, 3.0 s). No option refuses, so none is a refusal lesson.

## Changes to `docs/examples/trial-with-external-data.ipynb`

Main path (word budget 2,000; target at most 1,950 after the edits):

1. `plan` (review finding 7): pooling is wrong for two reasons. Unadjusted, sicker patients were
   offered navigation more often in the records. After adjusting for the covariates, the records'
   higher scores still bias a pooled fit, because at a given risk the records make up a different
   share of each arm. The "short formula" example becomes "such as a fixed offset, or a trend in
   one characteristic".
2. `association-reading` (ETD-S2): the gap is off because the records' sicker patients were offered
   navigation more often, and sicker patients score higher and gain more. The records' higher
   scores add to both of their arms, and the records hold about the same share of offered patients
   as the pilot (the printed table), so they move this gap little; the next sections handle them.
   Same correction in `docs/examples/index.md:27`.
3. New `protocol-heading` ("## Set up the analysis", intro of two sentences), `protocol` and
   `protocol-reading` cells between `association` and the identify step (ETD-M1). `replace(
   navigation_protocol(), ...)` changes `target_population` (patients enrolled in the pilot and
   patients in the records of other network hospitals; `TrialATE(population=)` picks which ones the
   effect averages over), `eligibility` (second entry names the pilot hospitals and the records'
   hospitals), `outcome` (the 30-day patient-reported transition score on the simulated scale, not
   "a share of the maximum", which the generator does not draw), and `assumption_rationale[0]`
   (the pilot drew each offer at random; nothing is assumed about how the records' hospitals chose),
   and `intercurrent_event_handling[2]` (review finding 2): the score has no worst value, so death
   before day 30 is handled by the hypothetical strategy, worded as `msm-projections` does. The
   all-patients condition (a pilot and a record patient with the same characteristics respond
   alike) stays in `comparison-reading`, not in the protocol, because it belongs to one estimand.
   Print `"\n".join(protocol.summary_lines())`. Pass `protocol=protocol` to `CausalStudy`. The
   `identify-heading` cell keeps its id and becomes an intro paragraph under the new heading (no
   heading of its own, so there is one "Set up the analysis" landmark). No link targets the old
   anchor (grep).
4. `identify`, `estimate` (ETD-M9): `# For your own data, ...` comments on the design's column
   names and on the learners.
5. `estimate` (ETD-M3): after the two comparison lines, `print(borrowed.summary())` once.
   `estimate-reading`: read the summary's lines that matter (the `experimental` support label and
   note [1]; note [2], the interval widened on the skewed side; note [3], the external rows'
   trial-membership chance), and add the ETD-S3 sentence: the pilot-alone fit is in sample because a
   cross-fitted fit of a continuous outcome needs a declared `q_bounds`, and the pilot's score has
   no known range. Trim the existing reading so the section grows by at most about 60 words.
6. `assessment` (ETD-M2): print `assess()` as "checks run: 4, passed: 4; not run: 12" plus the
   common reason's first clause, the score check as pass/fail with the influence-to-tolerance ratio
   (0.01; never a raw residual), corrections passes and convergence, and each fold's bias columns.
   Drop the fold-0 term counts (the fold list replaces them). New `overlap` code cell in the same
   section: `cleverly.plotting.overlap(borrowed)`, printing the plotted quantities beside it (the
   floor, the external rows' minimum and quartiles of the trial-membership chance, the share below
   the floor, the trial rows' treatment-chance range) and `plotting.notes(fig)`.
   `assessment-reading` (ETD-M2, M7): every fold kept a `prior_utilization` term, the column the
   simulation's offset reads; fold 4 also kept arm terms the simulation does not have, so the
   choice varies by fold. (Rev 2: under the constant offset every fold keeps only the constant,
   so the reading says the fit found the simple difference the simulation has; the callback
   asserts the exact fold lists' bias columns are the constant alone.) Name the trial-membership model (logistic regression, linear in the three
   covariates, so it cannot see a bend or an interaction) and that the chances are the initial ones
   before targeting moves them (the plot's note). The 0.014 is information only for the trial
   effect.
7. `interpret`: one clause that the four fit checks ran and passed; keep the refused-checks
   sentence (the checks table for adaptive TMLE in `example-notebooks.md`).
8. `method-evidence` (ETD-M8, review findings 3 and 10): table with one row per fit or lesson. Pilot with records, trial effect →
   `adaptive-tmle-trial` (other laws: the paper's laws). All patients (Go deeper) → the same study,
   another law. Flexible learners under selective enrollment (Go deeper) → `adaptive-tmle-selective`,
   another law. Pilot alone, in sample → `canonical-point-treatment-tmle`, another law. Gap
   Options lesson → the trial study for controls-only records, missing outcomes and the pooled
   form (another law); the forced arm → the technical entry's exact-law efficiency evidence (no
   study cell runs it); binary outcome → the trial study's reported stress row, not gated. Gap
   sentences: no study uses this page's linear learners at 560 pilot rows with five folds; nothing
   covers a custom `working_basis=`; no study runs a boosted outcome learner at 560 pilot rows (the
   selective study uses Super Learner at 3,200 rows). Link the new "Validation issues special to
   this method" section (ETD-P1). No study results or cell names copied. The first paragraph's
   description of how a simulation study works is cut to one sentence to hold the word budget; if
   the main path still passes 1,950 words, the section opens "Go deeper", which
   `example-notebooks.md` allows.

Go deeper (each lesson its own level-three section):

9. `comparison` (all patients): `comparison-reading` names the trial-membership model and its
   limits (ETD-M7, one clause, pointing back to the overlap reading).
10. New lesson "### Each option against the known answer" (TR-P1, ETD-M5, M10): cell `options`
    runs, on the same question and split, `form="pooled"`, `force_arm=True`, a custom
    `working_basis=` (standardized covariates and their squares and products), controls-only
    records (the frame without the records' offered rows), and missing outcomes (an `answered`
    column from `np.random.default_rng(12)`, so no stored number above moves; `ModelSpec(
    missingness_learner=LogisticRegression(max_iter=1000))`). It prints one line per fit (estimate,
    standard error, interval, whether it contains 6.05) beside the default, and draws
    `plotting.forest(...)` of the pilot alone, the default and each option with `truth=` the
    pilot-patient effect (the printed lines are the figure's companion; its notes sentence goes in
    the reading). Cell `binary-outcome`: `good_transition = transition_score > 55`, a logistic
    outcome learner, truth computed from the large draw's pilot rows by the normal law of the
    score (printed). Readings: what each option is for (one line each, borrowing the user guide's
    Options table wording by link), what the draw shows (each interval contains the truth here;
    the forced arm stays about as wide as the pilot alone because it gives each external arm a
    free shift, so the records carry no information on the effect's level, the technical
    entry's exact-law result; the controls-only fit is also about as wide in this sample, with no
    reason claimed), and that one draw shows no property. The missing-outcome reading (review
    finding 8) states its condition: the fit assumes a pilot patient's non-response depends only on
    the covariates and the arm, true here by construction and not checkable on real data; the
    tilt checks a missing-outcome fit would usually get are refused for this method (pointing to
    `interpret`). The relations quoted are checked on a 60-draw sweep of the new law
    (`rows/X121/probes/f/`); any relation below 90% of draws is qualified "in this sample". Say
    that the binary outcome's records' difference passes through a threshold, which the candidate
    terms describe only roughly (the study's reported stress row), without quoting study numbers.
11. New lesson "### Flexible learners" (ETD-M6): cell `flexible` refits with
    `HistGradientBoostingRegressor(max_depth=3, max_iter=100, learning_rate=0.05,
    early_stopping=True, random_state=0)` as the outcome learner, the treatment learner kept
    logistic (the `example-notebooks.md` booster rule is on the treatment learner below 10,000
    rows). Prints it beside the linear fit and the truth. Reading: the boosted model can fit an arm
    by risk interaction that the linear one cannot; one draw does not rank them; the selective
    enrollment study is where flexible learners were checked; the `interpret` advice stands.
    Listed in `HARDWARE_SENSITIVE_CELLS` (float32 sums of the booster), as `dose_response.py` does.

Callback (rev 2, review finding 9): the fold-0 count assertion is replaced by the fold-list
assertions; the missing-outcome assertion reads `nuisance_models().learners` for a missingness
role and the printed response share; the binary truth is asserted against an independent
computation in `check` (a potential-outcome Monte Carlo of `simulate`'s law at a fixed seed, within
its Monte Carlo error), not "in (0, 1)". New cells pass `Runtime(random_state=1, n_jobs=1)` only
if the page's existing cells do too; otherwise the page stays consistent (review nit 11; default is
1).

Callback `tests/unit/tutorial_semantics/trial_with_external_data.py`: add `_check_protocol`
(`changed_fields(protocol, program) == {...}` and `assert_protocol_recorded(NOTEBOOK, "protocol",
protocol, borrowed, pooled_fit)`), extend `_check_assessment` (4 run and passed, 12 not run,
score converged with ratio below 1, corrections converged, every fold's bias columns hold a
`prior_utilization` term, overlap values match the support report), add `_check_options` (each
option's interval contains the truth, the forced-arm and controls-only standard errors are at
least 0.9 of the pilot alone's, the default's below them, the controls-only fit reports
`controls_only`, the missing-outcome fit's design carries `missingness`), `_check_binary` (truth
in (0, 1), interval contains it), `_check_flexible` (contains the truth). `NARRATION_SOURCES` and
`UNPRINTED_DECIMALS` as the readings need. No refit cell (none of the new calls is a refit), so
`REFIT_CELLS` stays empty.

Timing: each new cell under 10 s on the probe machine; the whole notebook under 60 s.

## Other pages

- `docs/user-guide/trial-with-external-data.md` (TR-P1): one sentence under the Options table:
  the worked example runs each option on simulated data beside the known answer, under its Go
  deeper heading, linked by file.
- `docs/technical-reference/adaptive-tmle.md` (ETD-P1): new section "Validation issues special to
  this method", before "Evidence": (a) every fit is a working-model projection under the
  experimental label, so coverage of the trial effect rests on the oracle-approximation condition
  no data check confirms (link Inference status); (b) no refutation, sensitivity bound or truncation
  curve is derived, so the fit checks are the four diagnostics (link Refusals); (c) the efficiency
  gain needs the external difference to be simple: the study's contrast gains on the law with no
  difference and not on its laws with a covariate-dependent one; (d) the studies ran
  at their own learners and sizes (spline learners at 4,000 rows; Super Learner at 3,200 for
  selective enrollment), and main-terms learners under selective enrollment are a reporting row
  only; (e) the binary-outcome scenario is a reported stress row, not gated; (f) review finding 4:
  neither study declares a property cell, so the validation grid has no row (link
  `technical-reference/index.md`); separately, the R `atmle` pairing for the pooled form is
  declared and has not run, and the CV form has no comparator. Facts taken from the page's own
  Evidence section, linked, not copied as numbers.
- `docs/examples/index.md:27`: the mechanism fix of item 2.
- Docstrings and any page `tests.docs_impact` lists for C1 and C2.

## Checks

`ruff format` and `ruff check` on the notebook; `scripts/execute_notebook.py` from a clean commit,
then `--check`; `pytest tests/unit/test_documentation_runtime.py -k trial-with-external-data`; the
refit-cells test by name; `pytest tests/unit/test_documentation_links.py -k trial`; the new unit
tests and `tests/unit/test_atmle_workflow.py`; `python -m tests.prose` and `--update` with judged
findings; the reader review of the changed cells (the page is not rewritten whole, so the gated
measures plus a focused read of the new readings); `nox -s docs`; `python -m tests.docs_impact
--worktree --body-file <body>`.

## Not in scope

ETD-S1 (done). An arm-dependent offset in the generator (ETD-S2's optional variant): the
forced-arm option shows that case. TR-U2 (known trial chance) stays with X113's delivered text.

## Rev 3 (answers `plan-f-review-2.md`)

- Minor 1: the estimate reading says that on the study's laws where the difference changes with
  the covariates the borrowed fit was no more precise than the trial alone.
- Minor 2: the reason for law B is the theory, the sweep confirms it. With a constant offset the
  ideal bias model is the constant alone, which is the condition (law `a0`) under which the
  exact-law gain (0.48 of the trial-only bound) and the study's gated efficiency contrast hold; the
  old `3 + 2u` law is an `a1`-type law, where the study found no gain. The assessment reading says
  the fit kept only the constant and left out the covariates.
- Minor 3: the code's labels stand, amending item C1: "the three prediction models" and "the four
  prediction models" (with a missingness model). Naming the models overflows the checks table's
  name column and breaks the finding column mid-word (rendered and checked); the nuisance report
  names each model.
- Minor 4: the callback list that holds is the one in the code: protocol fields exact, estimate and
  summary notes, four checks run and passed and twelve not run, score and corrections converged,
  every fold's bias columns exactly `("1",)`, overlap values, each option covering with the forced
  arm and controls-only within 10% of the pilot alone's standard error and the pooled and
  squares-and-products within 10% of the default's, a missingness learner role, the binary truth
  against an independent potential-outcome Monte Carlo, the boosted fit covering. Earlier
  callback text in this plan (fold-0 counts, `prior_utilization` terms) is superseded.
- Nit 5: the C2 docstring names dose-response. Nit 6: `probes/f/seed11_lawB.out` holds the
  seed-11 figures under law B; the notebook's stored outputs are the record.
