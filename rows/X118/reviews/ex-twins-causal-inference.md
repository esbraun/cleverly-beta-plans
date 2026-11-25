# Docs review: `docs/examples/twins-causal-inference.ipynb`

Reviewed at `esbraun/cleverly-tmle` `origin/main` d30703e (`cleverly` 0.2.8). Review only, no docs or
code edited, no PR. Kinds: **STALE** (the page disagrees with current code or docs),
**MISSING-USE** (a shipped method, option, plot, check that this page's scenario calls for and does
not use), **MISSING-PAGE** (something `docs/development/example-notebooks.md` requires, or a
page-level gap, that is absent). Sizes: S under a day of one thread, M a few days or a rerun plus
rewrite, L a new section with new fits and its own review.

Counts: STALE 4, MISSING-USE 10, MISSING-PAGE 4. Total 18.

## What the notebook is

A real-data capstone (US twin birth certificates, 51,874 pairs, 1989-1991) that estimates the
effect on the treated (ATT) of smoking on mean pair birth weight. It is a static-only notebook: the
data download means no tier executes it, and its stored outputs are stamped `cleverly` 0.2.3.

Methods and instruments it uses: `CausalStudy` + `PointTreatment`, `StudyProtocol`, `ATT(reference=0)`,
`TMLEMethod` with `SuperLearner` (GLM or logistic + boosting), `CrossFitting(n_folds=3,
learner_folds=3)` (stacked CV-TMLE), `Targeting(q_bounds=...)`, `result.assess()` (three reports:
`nuisance_models`, `support`, `score_equations`), `plotting.overlap`, `diagnostics.truncation_curve`,
`diagnostics.refute` (`placebo`, `subset`, `random_common_cause`, `simulated_outcome` with
`BoundedAdjustmentOutcome`), `sensitivity.robustness_value`, `benchmark` (18 covariates + 2
groups), `omitted_confounding`, `contour().plot`, `evalue`, `simulated_confounding`.

## How this was checked

- Read `CLAUDE.md`, `docs/development/writing-for-readers.md`, `docs/technical-reference/index.md`,
  `docs/development/example-notebooks.md`, the notebook's callback
  `tests/unit/tutorial_semantics/twins_causal_inference.py`, and the 0.2.4 to 0.2.8 release notes.
- Ran the targeted checks, all green: `pytest tests/unit/test_documentation_runtime.py -k twins`
  (6 passed), `tests/unit/test_documentation_links.py -k twins` (4 passed), `python -m tests.prose
  --path` (advisory sentence-length findings only).
- Downloaded the pinned TWINS files and ran the non-refit cells for real: `setup`, `load-data`,
  `plausibility`, `association`, `protocol`, `identify`. Every printed count and the `identify`
  summary reproduce the stored output exactly (51,874 pairs, crude -195.5 g, same conditions table).
- Ran `att-fit`, `assessment`, `overlap` and the non-refit sensitivity calls
  (`robustness_value`, `omitted_confounding`, `contour().plot`, `evalue`) with fast explicit learners
  (boosting cut to 20 and 30 iterations). Once on a 8,000-row subsample and once on all 51,874 rows.
  Numbers differ from the stored ones because the learners differ; I used these runs for structure,
  attribute names and warnings only.
- Did not execute `refute`, `benchmark`, `simulated_confounding`. Their calls were checked by
  signature (`inspect.signature`, dataclass fields): every keyword and every read attribute resolves.
  `result.diagnostics.planned_refits` (no fitting) confirms 20 draws x 3 tests = 60 refits.
- API drift check: every `cleverly` name, keyword and attribute the notebook reads still exists in
  0.2.8 (`Targeting(q_bounds=)`, `CrossFitting(learner_folds=)`, `result.nuisance.outcome.arms`,
  `.propensity.arm(1.0)`, `assessment.report(...)`, `RefutationTest.rung/.readings/.statistic_*`,
  `BenchmarkResult.cf_y/.cf_d/.psi_short/.psi_long`, `SensitivityBounds.bias/.ci_lower/.ci_upper`,
  `SimulatedConfoundingResult.cells/.calibrations`, `ObservedConfounderCalibration.covariate/.role/
  .strength`). `identify` still lists the same four conditions and the same 11 non-fitting methods.

Marks: **verified** means I ran it or read the line cited. **guess** means an inference I did not
confirm.

---

## STALE

### TW-S1 (STALE, M) The interval is no longer the plain Wald interval

- **Where:** cell `att-fit-reading`, dropdown "Details: the interval, and the outcome range" ("The
  Wald interval comes from the influence curve ... valid in large samples ..."); stored output of
  `att-fit` (no interval note); every quoted 2-decimal bound (`-190.66`, `-155.88`, "156 to 191 g" in
  `title` and `interpret`); `overlap-reading` and `refute-reading` compare against it.
- **Evidence (verified):** 0.2.7 upgrade notes: "An unclustered continuous-outcome target takes a
  skew-widened t interval, which always contains the earlier normal interval"
  (`docs/development/release-notes-0.2.7.md:12-15`, #712). The rule is
  `src/cleverly/inference/influence.py:1457` (`_skew_reference`; applies when `outcome_family ==
  "gaussian"`, unclustered, no transform) and is documented at
  `docs/technical-reference/inference.md:94-110` and in the registered
  `method-evidence/asymmetric-wald-intervals.md`. The summary prints a new note
  (`src/cleverly/_summary/vocabulary.py:636-642`, `skew_widened_large_df`) that the stored
  `att-fit` output lacks. On all 51,874 rows with fast learners: `interval_scale == "skew_t"`,
  df 832, interval (-194.3673, -160.1502) against the symmetric one (-194.3425, -160.2744), so the
  limits move by 0.02 and 0.12 g and the printed notes renumber ([1] skew, [2] truncation).
- **Effect:** small numerically (guess for the full-learner fit: same order, a few tenths of a gram
  at most), but the Wald sentence is wrong and the two-decimal limits and the p-value text will move on
  a rerun. The narration test reads stored outputs only, so nothing fails until someone reruns.
- **Fix:** rerun the notebook (see TW-S3), reword the dropdown to name the skew-widened t and link
  `../technical-reference/inference.md#small-sample-scale` and the `asymmetric-wald-intervals` study
  (also feeds TW-P2), refresh the quoted limits in `title`, `att-fit-reading`, `interpret` and the
  callback's pinned relations.

### TW-S2 (STALE, S) E-value wording skips the second approximation

- **Where:** cell `evalue-reading`: "converts the effect into an approximate risk ratio, 0.780, for
  twins weighing above any fixed cutoff, if the weights follow a logistic-shaped distribution in each
  group (Chinn's assumption)".
- **Evidence (verified):** the Gaussian path applies Chinn's `log(OR) = 1.81 d` and then the
  common-outcome conversion `RR ~ sqrt(OR)` (`src/cleverly/sensitivity/evalue.py:29-34`, `:92-93`;
  `docs/technical-reference/validation-methods.md:2515-2518`: "an approximate analysis, not an exact
  continuous-outcome risk ratio"). Under the logistic-shape assumption it is the odds ratio that is
  the same at every cutoff; the risk ratio is its square root, an approximation that depends on how
  common the outcome is at the cutoff. The stored note [2] of the `evalue` cell already says "each step is
  an approximation", so the prose is the less careful of the two.
- **Fix:** say the odds ratio is cutoff-free under that assumption and the risk ratio is its square
  root, a second approximation that is closer for common outcomes. Keep the "no study checks it" line
  (also verified: `evalue_limit` rows cover `stratum` and `time_to_event` only).

### TW-S3 (STALE, M) Stored outputs and the stamp predate 0.2.4 to 0.2.8

- **Where:** `cleverly_execution.recorded.cleverly_version = "0.2.3"` and the printed `cleverly 0.2.3`
  in cell `setup`.
- **Evidence (verified):** `src/cleverly/_version.py` is 0.2.8. Only the gated half of the stamp is
  tested, so a stale recorded version passes (`docs/development/contributing.md:109-114`). Of 22
  notebooks, this one and `conditional-effects` carry 0.2.3; all 22 are older than 0.2.7, so the
  S1 interval change touches every notebook with an unclustered continuous-outcome estimate (guess:
  `conditional-effects`, `dose-response`, `weekly-outcomes` among them; their own review threads
  should confirm).
- **What I checked is unchanged:** the `identify` summary (byte-identical), the assessment attention
  list (`support`, `nuisance_models`), the report structure, `truncation_curve` columns,
  `robustness_value`, `omitted_confounding`, E-value structure. 0.2.8's `refute` changes are stated as
  "values unchanged" (`release-notes-0.2.8.md`, #735, #742). I could not rerun `refute`, `benchmark`,
  `simulated_confounding` here, so their numbers are unverified (guess: unchanged).
- **Fix:** one networked rerun, `python scripts/execute_notebook.py
  docs/examples/twins-causal-inference.ipynb`, after the other changes of this group, then the targeted
  checks. Cost from the page's own text: about 40 min `refute`, 15 min `benchmark`, 7 min
  `simulated_confounding`, plus the fit.

### TW-S4 (STALE, S) `example-notebooks.md` still describes the pre-rewrite state

- **Where:** `docs/development/example-notebooks.md:11-14` ("Roadmap item X88 rewrites the notebooks
  to this page ... Until a notebook's rewrite merges, use it as an example of code-cell practice, not
  of prose or headings. The TWINS notebook ... is not a program tutorial.").
- **Evidence (verified):** `grep -rn X88 docs` finds only that line. No roadmap file lists X88, the
  twins notebook follows the outline (landmarks `At a glance` to `Where to go next`), and the page
  now carries a plain-language reading under every cell.
- **Fix:** delete or restate the paragraph. Also settle the line at `:289-291`, which says twins
  "shows the full report": either TW-U3, TW-U4 and TW-U5 bring the notebook up to it, or the sentence
  names what the page does run.

---

## MISSING-USE

### TW-U1 (MISSING-USE, S) Covariate balance for the ATT weights

- **Where:** cells `association` and `association-reading` build a four-row imbalance table by hand;
  `assessment` never shows balance after weighting.
- **Evidence (verified):** `cleverly.sensitivity.covariate_balance(result)`
  (`src/cleverly/sensitivity/balance.py:339`) and `cleverly.plotting.balance(result)`
  (`src/cleverly/plotting/_weights.py:666`) run on this ATT fit. Output has unweighted and weighted
  standardized differences over the 71 expanded columns, for example `married` -0.392 unweighted and
  -0.054 weighted on the subsample run.
- **Fix:** under "Check the fit" print the largest weighted standardized differences and draw
  `plotting.balance(result)`. The `association` table can stay as the motivating picture. The page
  gets a check that the weighting does what the overlap section only argues.

### TW-U2 (MISSING-USE, S) Diagnostic figures that the readings describe in words

- **Where:** `assessment-reading` (calibration slope 1.07 "suggests trying a richer treatment
  learner"), `att-fit` bullets ("a cross-validated blend"), `overlap` (truncation table without a figure).
- **Evidence (verified, each returns a Figure on this fit):** `plotting.calibration(result)`
  (`plotting/_diagnostics.py:354`), `plotting.learners(result)` (`:778`, the Super Learner weights),
  `plotting.influence(result)` (`:1719`), `plotting.sensitivity(truncation_curve)` (accepts the
  curve the page already prints). `plotting.confounding(surface)` takes the `simulated_confounding`
  result (signature checked, not run) and would replace the table-only surface.
- **Fix:** add the calibration and learner-weight figures to "Check the fit" and the truncation figure
  to `overlap`, each with its printed companion (the page already prints the numbers, so the
  companion rule is met).

### TW-U3 (MISSING-USE, S) The combined assessment report

- **Where:** cell `assessment` prints three single reports. `example-notebooks.md:291` says this page
  "shows the full report".
- **Evidence (verified):** `result.assess().summary()` prints one table: 8 checks run, 8 not run, each
  with a reason, plus suggested next steps. `result.validate()` returns `ValidationReport(3 rows,
  needs attention)`. Neither appears on the page.
- **Fix:** print `assessment.summary()` once, say which lines matter (rule R12), and keep the three
  detailed reads.

### TW-U4 (MISSING-USE, M) Marginal sensitivity bounds (`marginal_bounds`)

- **Where:** "What if a confounder is missing?" uses only the omitted-variable bound, the E-value and
  the simulated surface.
- **Evidence (verified):** `result.sensitivity.marginal_bounds(estimand="att")` runs (capability row
  `available, refits the models`; `src/cleverly/sensitivity/marginal.py:1395`). On the subsample run,
  gamma 1.5 gives bounds (-352, +36) and gamma 2 gives (-476, +189) against the point estimate
  -167, so the breakdown (bounds reaching zero) is at gamma 1.5.
  `plotting.sensitivity(bounds)` draws it. `point-treatment-tmle.ipynb` already runs it, and
  `example-notebooks.md:289` lists it in the full set. The registered `marginal-bound-limit-coverage`
  study covers the `ate` only (`:143`), so the ATT reading must say it is descriptive.
- **Fix:** add one subsection under "Go deeper" (Tan's odds-of-selection model is a different lens
  from the variance-explained bound) with the descriptive label stated. Needs one extra refit set, so
  rerun with TW-S3.

### TW-U5 (MISSING-USE, M) `plasmode` and `dummy_outcome` generated-outcome checks

- **Where:** "Test the method on birth weights with a known effect" runs only `simulated_outcome`
  (10 draws) and cites the 400-draw probe.
- **Evidence (verified):** `_KNOWN_TESTS` in `src/cleverly/validation/refute.py:848` includes
  `dummy_outcome` and `plasmode`; `example-notebooks.md:283` asks for all three at a small `R`;
  `point-treatment-tmle.ipynb` runs `simulated_outcome` and `plasmode`. `plasmode` resamples the real
  covariates with a fitted outcome law, which suits a real-data page whose point is that the
  covariates are not simulated.
- **Guess:** whether `plasmode` accepts this fit (ATT, `q_bounds`, SuperLearner) cleanly. The refusal
  would print at once, so the author finds out in minutes.
- **Fix:** add `plasmode` (and `dummy_outcome`, which needs a `GaussianIndependentOutcome`) in the
  same cell family at a small `R`, read as level 1, and say what the 400-draw probe covers.

### TW-U6 (MISSING-USE, S) Preview and checkpoint the long refits (0.2.8)

- **Where:** `refute-heading`, `sensitivity-heading`, `simulated-confounding-heading` give run times
  by hand ("about 40 minutes", "15 minutes", "7 minutes").
- **Evidence (verified):** `result.diagnostics.planned_refits(estimand="att", tests=("placebo",
  "subset", "random_common_cause"), random_state=SEED)` returns without fitting: 60 refits, at most
  360 learner fits, 2,880 candidate fits (`src/cleverly/validation/_planned_refits.py:339`, 0.2.8
  #740). `refute(..., checkpoint=RefutationCheckpoint(dir), progress=cb)` resumes `dummy_outcome`,
  `simulated_outcome` and `plasmode` draws (`validation/_refute_checkpoint.py:82`, #741).
- **Fix:** print the planned counts before the `refute` cell and quote them in place of the minutes
  guess. The 400-draw probe `reviews/notebook-review/probes/twins-birth-weight/generated_outcome_400.py`
  (8,767 s) should use `checkpoint=` so a dropped session resumes. `sample_limit=` is not a
  substitute here (guess: it changes the question to an m-unit fit).

### TW-U7 (MISSING-USE, L) Dose of smoking, which the page's own caveat asks for

- **Where:** `protocol` ("Any recorded tobacco use, at any amount and in any trimester"),
  `identify-reading` (well-defined treatment needs the effect not to depend on how), `interpret`.
- **Evidence (verified):** the same TWINS file carries `cigar6`, the cigarettes-per-day category.
  Among the 51,874 eligible pairs, smokers split 1,649 / 3,213 / 2,673 / 433 / 20 over codes 1 to 5,
  456 not stated (computed from the pinned CSV). A multi-level treatment already fits:
  `PointTreatment(treatment=<dose category>)` with `ATT(reference="0")` returns one ATT per dose
  level. On a 12,000-row subsample with GLM learners it printed -125, -163, -230 and -324 g for
  levels 1 to 4, support label `experimental`, plus a `PositivityWarning` (57.9% of units outside the
  truncation bounds for some arm).
- **Guess:** the `cigar6` code meanings (the 1989 NCHS guide must be read first-hand; the page
  already cites it), and how to treat the 20-pair top level (pool or drop).
- **Fix:** a "Does the amount smoked matter?" section: ATT by dose with overlap per arm, read as
  a gradient and as evidence about the well-defined-treatment condition. Claims stay at the label
  the summary prints (`experimental`); no new method needed. A larger design call: the strongest
  extension this scenario offers.

### TW-U8 (MISSING-USE, L, optional) Who loses most: effect modification

- **Evidence (verified):** `ConditionalContrast(Modifiers([...]), model=Linear([...]))`
  (`effect_modification.py`, `bases.py`: `Linear`, `Indicators`, `BSpline`) fits on this data: on the
  subsample, intercept -141 g and a `married` coefficient of -46 g [-155, 69]; support `experimental`
  ("No validation study covers this kind of fit"). A modifier must be an adjustment column, which all
  18 are.
- **Limit (verified from the summary):** it is a conditional effect for everyone (ATE scale), not among
  smokers, so it does not split the ATT; positivity then covers mothers with little chance of
  smoking. The user guide's example fits `ConditionalContrast` only on the ATE scale
  (`docs/user-guide/conditional-effects.md`). I found no ATT-scale conditional contrast (guess; read
  `effect_modification.py` before scoping).
- **Fix (optional):** a short section with `heterogeneity_test()` and the effect by education or
  birth order, labeled experimental, or leave it to `conditional-effects.ipynb` and link it from
  "Where to go next".

### TW-U9 (MISSING-USE, M, optional) Repeated cross-fitting for split noise

- **Evidence (verified):** `CrossFitting(repeats=k)` exists (signature `repeats: int = 1`), and
  `plotting.repeats(result)` refuses a one-repeat fit with "fit with repeats=2 or more". The page uses
  one 3-fold split; registered `repeated-cross-fitting` covers the method.
- **Fix (optional):** repeat the main fit and report the spread between splits (also gives `repeat_spread`).
  Cost multiplies each downstream refit, so confine it to the main fit or leave it out. Low priority.

### TW-U10 (MISSING-USE, M, optional) Act on the flagged calibration

- **Where:** `assessment-reading`: "this page keeps its fit, so the estimate carries that caveat"
  (propensity calibration slope 1.07, interval 1.05 to 1.10, check flagged `needs attention`).
- **Evidence (verified):** the flag reproduces on the fast-learner fits (slope 1.08). The rule is
  registered (`method-evidence/calibration-slope-warning.md`).
- **Fix (optional, guess about the effect):** add one richer treatment candidate (deeper boosting or a
  logistic model with interactions) to the Super Learner and show whether the slope moves toward 1 and
  whether the ATT moves. A flagged check left standing on a capstone invites the question. Requires a
  full rerun (TW-S3), so decide before that rerun.

---

## MISSING-PAGE

### TW-P1 (MISSING-PAGE, S) The data step does not print the columns

- **Where:** cell `load-data` output; `example-notebooks.md:149-151` ("Print the column names in the
  data step").
- **Evidence (verified):** the stored output prints counts and `adjustment variables: 18`. The
  `identify` summary truncates to six names and "12 more".
- **Fix:** add `print(list(pairs.columns))` (or the 18 `ADJUSTMENT` names) to `load-data`, with a
  plain reading of the level coding ("not recorded" levels, pooled sparse levels).

### TW-P2 (MISSING-PAGE, M) The method-evidence cell covers one fit of several instruments

- **Where:** cell `method-evidence` ("### How we know the method works"); required shape at
  `example-notebooks.md:307-320` (a row per fit with its study and law, a gap sentence per uncovered
  part, the page's own simulations, the technical entry).
- **Evidence (verified):** the cell is one paragraph citing `stacked-point-treatment-cv-tmle`. That
  study's bounded-continuous-outcome ATT rows are real (`method-evidence/stacked-point-treatment-cv-tmle.md:67-68`)
  and use ten folds and a GLM, which the gap sentence partly says. It omits the studies behind the
  rest of the page: `asymmetric-wald-intervals` (the interval, see TW-S1),
  `omitted-variable-bound-standard-error` (in-sample ATT bound standard error, `:26`, `:29`) and
  `omitted-variable-bound-plugin-standard-error`, `refuter-calibration-point` (placebo and subset rows
  cover the `ate`, not the ATT, which the descriptive verdict reflects: verified with
  `cleverly.validation._interpretation.resolve` on this fit), `evalue-limit-coverage` (no
  continuous), `calibration-slope-warning` (the flag the page reads). The "page's own simulations"
  sentence sits only in the dropdown.
- **Fix:** rewrite as the required table with the gap sentences, link each study page, and move the
  probe sentence into the cell.

### TW-P3 (MISSING-PAGE, M) No tier checks that the notebook's code still runs

- **Where:** `tests/unit/tutorial_semantics/__init__.py:90` (`STATIC_ONLY = {"twins-causal-inference"}`),
  `tests/unit/test_documentation_runtime.py:549` (reads committed text only).
- **Evidence (verified):** the notebook has no `check`, no tier executes its cells (ruff lints them
  and the gated stamp hashes them, nothing more), and the recorded half of the stamp only has to be
  well formed. That is how a 0.2.3 stamp survived to
  0.2.8 and how TW-S1 went unseen.
- **Fix (infrastructure, so report to the orchestrator under `example-notebooks.md` "Own one notebook"):**
  a fast-tier test that parses the code cells and binds each `cleverly` call to its signature (names,
  keywords), plus a release-checklist line to rerun this notebook locally. Verified here that all current
  calls bind.

### TW-P4 (MISSING-PAGE, S) "Where to go next" lacks the reference entries

- **Where:** cell `where-next`; `example-notebooks.md` requires "the next tutorial and the related
  reference entries".
- **Evidence (verified):** the cell links `point-treatment-tmle.ipynb`, `cross-fitting.ipynb`,
  `results-assessment.md` and the index. The reference pages appear only in the dropdowns
  (`validation-methods.md`, `cv-tmle.md`).
- **Fix:** add [Conditional-population effects](../technical-reference/point-treatment-tmle.md#conditional-population-effects)
  (the ATT entry; anchor verified) and `cv-tmle.md`, and the examples that TW-U7, TW-U8 and TW-U4
  would point to (`conditional-effects.ipynb`, `dose-response.ipynb`).

---

## Checked and no finding

- All printed counts, the crude difference, the `identify` summary and the protocol print reproduce.
- Narrated numbers match stored outputs (association, gestation table, assessment, overlap,
  robustness, simulated confounding, over-adjustment). Callback `check_stored()` passes.
- Links resolve (link test); anchors `results-assessment.md#sensitivity-analysis`,
  `validation-methods.md#omitted-variable-bounds-...`, `cv-tmle.md#validation-issues-special-to-this-method`.
- Verdicts: `descriptive` is still right for the ATT fit (no `VERDICT_EVIDENCE` row covers an
  ATT, a Super Learner or 3 folds).
- "Benchmark reports the gain statistics (Appendix E.5)" matches `omitted_variable.py:2762`.
- The outcome-strength calibration of `simulated_confounding` ("block multiple correlation times SD";
  "signed standardized marginal coefficient") matches `simulated_confounding.py:1620-1665`.

## Considered and not proposed

- DR-TMLE, C-TMLE, EP, adaptive IPTW as comparators: `identify(ATT)` lists them as not fitting this
  question (full summary, "Why a method does not fit"); `tmle` is the only method.
- Controlled direct effect with gestational age as the intermediate: valid only without an
  unmeasured common cause of gestation and weight, which the page's own graph (U) denies.
- Missing treatment (`treatment_missingness=`) for the 2,732 unstated pairs: refuses the ATT and ATC
  (`docs/user-guide/data-design.md:195-199`), and is in-sample only.
- `variable_importance`, negative-control outcome (no clearly unaffected, unadjusted outcome in the
  file: guess that father's race or origin could serve, which needs subject review), `ATC`, twin-level
  `cluster=` fit.

## Suggested grouping for roadmap items (first cut)

1. **Refresh and correct** (rerun once): TW-S1, TW-S2, TW-S3, TW-P1, TW-P4, with TW-U10 decided
   before the rerun.
2. **Bring the capstone to the full report**: TW-U1, TW-U2, TW-U3, TW-U4, TW-U5, TW-U6, TW-P2, TW-S4.
3. **New analyses**: TW-U7 (dose), then TW-U8 and TW-U9 if wanted.
4. **Guard**: TW-P3 with the release-checklist line.
5. **Cross-notebook**: the S1 interval change reaches every notebook stamped before 0.2.7 with an
   unclustered continuous-outcome estimate.
