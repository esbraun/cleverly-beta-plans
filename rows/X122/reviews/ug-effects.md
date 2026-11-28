# Docs review: conditional effects and trial-with-external-data guide pages

Pages: `docs/user-guide/conditional-effects.md` (388 lines, "CE") and
`docs/user-guide/trial-with-external-data.md` (180 lines, "TR").
Code and docs at `esbraun/cleverly-tmle` origin/main `d30703e` (merge of #750).
Method: read both pages and their owners (`technical-reference/conditional-effects.md`,
`adaptive-tmle.md`, `roadmap.md` P1/F40), read `effect_modification.py`, `bases.py`,
`effect_curves.py`, `targeting_curves.py`, `estimators/ep.py`, `estimators/atmle*.py`,
`_working_basis.py`, `methods.py`, `study.py`, then installed the package at that SHA and ran
the pages' own fences (using the `_CONDITIONAL` and `_TRIAL` preludes of
`tests/unit/test_documentation_runtime.py`) plus variants. Every finding below was either run or
read at the cited line. Guesses are marked **(guess)**. Nothing was edited and no PR was opened.

Line numbers are those of the page at `d30703e`.

## Counts

| kind | CE | TR | total |
| --- | --- | --- | --- |
| STALE | 4 | 6 | 10 |
| MISSING-USE | 5 | 2 | 7 |
| MISSING-PAGE | 1 | 1 | 2 |
| total | 10 | 9 | 19 |

Sizes: S = a paragraph or a few lines, M = a section or a notebook cell group, L = a new page or
tutorial.

## Proposed roadmap groups

Natural groups for roadmap items (all docs work, no code):

1. **G-CE-labels**: CE-S1, CE-S2, CE-S3, CE-S4. One pass over the conditional-effects page's
   status claims against the reference's Status and Refusals sections. Size M.
2. **G-CE-surface**: CE-U1 to CE-U5. Add the shipped surface the page never shows (curve plot,
   all bases, final learner, diagnostics extras, links to the tutorial and the learned rule).
   Size M.
3. **G-CE-tutorial**: CE-P1. A worked tutorial for the projection fit with intervals, the
   heterogeneity test, the band, `assess_score` and `targeting_curve`. Size L.
4. **G-TR-accuracy**: TR-S1 to TR-S6. Correct and complete the trial page's dictionary, refusal,
   option, summary and diagnostics text, and source the learner-misfit claim. Size M.
5. **G-TR-options-example**: TR-U1, TR-U2, TR-P1. A "go deeper" run of the options the guide
   lists and the notebook never runs (binary outcome, missing outcomes, controls only, `pooled`,
   `force_arm`, custom basis), and how to read the selected terms. Size M.

---

## Conditional effects (CE)

### STALE

**CE-S1. The four "other settings" are labelled experimental, but three read supported.**
Kind STALE. Size S.
- Page: `conditional-effects.md:315-334`. "Four more settings fit the coefficients of a working
  model. Their numbers are computed, but they are labelled `experimental` until their validation
  study has run."
- Evidence: `technical-reference/conditional-effects.md` Status table rows
  `T49.in_sample.missing_treatment` / `T50.in_sample.missing_treatment`,
  `T49.in_sample.missing_both`, `T49.strata` / `T50.strata`, `T49.repeats` / `T50.repeats`,
  `T49.in_sample` (in-sample Wald and bootstrap), all from the passed `projection-compositions`
  study (56 gated cells); `roadmap.md` P1 text says the same and keeps only the cross-fitted
  bootstrap with F2. Run at `d30703e` on a 400-row frame: `repeats=3`, `strata=` (with the stratum
  in `adjustment`), `treatment_missingness=` with `cross_fit=False`, and `cross_fit=False` all
  return `support == "supported"` in `fit.to_frame()`. `n_bootstrap=30` with `cross_fit=False`
  prints no experimental note; with cross-fitting the summary adds "No validation study covers
  the bootstrap interval of ... so cleverly marks it experimental". The `support_limits` text of
  `T49` says the same.
- Fix: rewrite the paragraph. Say which settings read `supported` and the condition each needs
  (stacked cross-fitting for `strata=` and `repeats=`, in sample for a missing treatment and for
  the bootstrap), that the cross-fitted bootstrap reads experimental, and link the reference's
  Status and evidence section instead of copying the row list.
- Related, same paragraph: `PointTreatment(strata=["S"])` raises `DataError` ("baseline strata
  must also be adjustment covariates") unless `S` is also in `adjustment=`. The page never says
  so (ran). Add it. `fit.heterogeneity_test(stratum=)` and `fit.effect_curve(stratum=)` exist
  (reference, Baseline strata) and the page shows neither.

**CE-S2. "The status line of `fit.summary()`" does not exist.**
Kind STALE. Size S.
- Page: `conditional-effects.md:35-36` ("The status line of `fit.summary()` reads `supported`
  for a fit like the one the study ran"). The same sentence pattern at `:182` for
  `curve.summary()` is correct.
- Evidence: ran the first fence. `fit.summary()` printed no status line and no `support`
  column. `src/cleverly/estimators/_point_summary.py:1005` writes "Why ... is experimental"
  only for experimental estimates, and `reading-output.md:121-123` says a `support` column
  appears only when an estimate is experimental. The label is in `fit.to_frame()["support"]`
  (both coefficients read `supported`), and `curve.summary()` has a `Status:` line.
- Fix: say where the label is read: `fit.to_frame()["support"]`, or the effect curve's summary
  status; a supported fit's `summary()` is silent and an experimental one adds a column and a
  note. Link reading-output.

**CE-S3. The targeting-curve band is withheld when any fraction has no interval; the page's own
example shows this and the page does not.**
Kind STALE (incomplete claim). Size S.
- Page: `conditional-effects.md:289-291` ("the TOC column also carries a band that holds at all
  the listed fractions at once") and `:303` ("A fraction with fewer than 50 rows in its top group
  reports its point without an interval").
- Evidence: reference, Targeting curves, D2: the band "is withheld when any point's SE is 0 or
  withheld". Ran the page's `effect.targeting_curve("risk_score", ...)` on the 400-row prelude
  frame: q = 0.1 has 40 rows in the top group, so it prints without an interval, and every band
  column is `-` for all ten fractions. Note [4] of the output says "No interval: fewer than 50
  rows". `targeting_curve` takes `grid=` and `groups=` (`study.py` signature), so a reader can
  drop the small fractions.
- Fix: one sentence connecting the two claims and naming `grid=` as the way to keep the band.
  Optionally re-pick the prelude size so the page's example shows a band.

**CE-S4. "What is not supported yet" omits the refusal most readers will hit first.**
Kind STALE (incomplete). Size S.
- Page: `conditional-effects.md:379-385`.
- Evidence: reference Refusals table. A continuous or vector treatment refuses with
  `implementation_gap` (P1): ran `PointTreatment(..., treatment_kind="continuous")` then
  `identify(ConditionalContrast(...))`, which raises "ConditionalContrast does not yet compose
  with a continuous or vector treatment ... Discretize the treatment and declare treatment= and
  reference= on the contrast." Also omitted: `assess_score` with a missing treatment, `strata=`
  or three or more `compare=` columns (X98); a targeting curve with `repeats` above 1,
  `target_weights=True` (X92); the truncation curve of a curve (P1).
- Fix: add the continuous/vector-treatment refusal with its way out (discretize, or the
  dose-response page for a smooth dose-response curve), and one sentence pointing at the
  reference's Refusals table for the rest, since the writing guide says not to copy a full case
  list.

### MISSING-USE

**CE-U1. `curve.plot()` is never shown.** Kind MISSING-USE. Size S.
- Page: no mention; only `gain.plot()` at `:283-284` and `:291`.
- Evidence: `effect_curves.py:908` (`EffectCurveResult.plot`: curve, pointwise interval, rug of
  the modifier, band at the declared grid, average-effect reference line; kwargs `modifier=`,
  `by=`, `at=`, `outcome_label=`, `units=`). `docs/examples/conditional-effects.ipynb:467` uses it
  and its prose reads the figure.
- Fix: add `curve.plot(...)` after the `effect_curve` example and say what to read in it
  (the rug shows where the data thin out, which is where the interval widens).

**CE-U2. The basis table omits three shipped bases.** Kind MISSING-USE. Size S.
- Page: `conditional-effects.md:73-79`.
- Evidence: `bases.py` `__all__` ships `Constant`, `Interactions` and `interactions(additive,
  order)` ("an additive basis with the products of its components up to an interaction order"),
  and `UserBasis` (a function of the modifier rows, which must declare `basis_kind="known"` or
  is refused). The reference's Refusals row 3 and Assessing-a-curve paragraph name `UserBasis`
  and `Interactions`, but only `docs/api/learners.md` lists them for a reader.
- Fix: add rows for `interactions(Additive(...), order=2)` (pairwise effects of modifiers) and
  `UserBasis` (with the known-function declaration and its refusal). `Constant` can go in a
  clause (it reproduces the ATE).

**CE-U3. No link to the worked example, and no route from a CATE curve to a treatment rule.**
Kind MISSING-USE. Size S.
- Page: no link to `examples/conditional-effects.ipynb` or `examples/treatment-rules.ipynb`;
  the page ends at `:387-388` with a link to the reference only.
- Evidence: the notebook links back to this guide ("covers the simple shapes with intervals") but
  the guide does not link the notebook. `estimands.md:252-262` documents
  `LearnedRule(loss="ep", modifiers=...)`, which fits this same EP curve in each fold and treats
  where it is above zero, with its interval supported (study `learned-rule-ep`); the
  conditional-effects page, where a reader asks "so whom do I treat?", never mentions it.
- Fix: add a "Where next" paragraph: the tutorial, `treatment-rules`, and the learned-rule
  section of the estimands guide.

**CE-U4. The EP section never shows how to pass a final learner, and EP with `model=` is not
stated as supported.** Kind MISSING-USE. Size S.
- Page: `conditional-effects.md:188-191` ("a final learner you supply", "which the theory does
  not cover") and `:209-210`.
- Evidence: `methods.py:1409-1420` `EPMethod.final_learner` (regressor on the difference scale; a
  classifier with `predict_proba` and a `sample_weight` fit on the log-ratio scale; `model=None`
  only), and `EP_MEASURED` / ran: `estimate("ep", model=Linear(...))` reads `supported`
  (ep-cate's `ep_fixed_obs_4k` cells) while `final_learner=` reads experimental. The page says the
  default fit is "the better choice" there, which is fair, but a reader never learns that the
  EP coefficient route is a measured, supported configuration, or what the argument is called.
- Fix: one short example with `final_learner=` (say a gradient-boosting regressor) and its
  label, and one clause on the supported fixed-size-with-`model=` case.

**CE-U5. Diagnostics extras are not mentioned.** Kind MISSING-USE. Size S.
- Page: `conditional-effects.md:109-143`.
- Evidence: `curve.diagnostics` also has `run_all()`, `influence()` (redirects to
  `curve.fit.diagnostics.influence()` on a projection, refuses on EP; reference, last
  paragraph), `corrections` (`not_applicable` row of `assess()`) and `truncation_curve`
  (`unavailable`, with the advice to refit at the `g_bounds=` you want to compare, which the
  page never gives). Ran `curve.assess(include_refits=True)`: 21 rows, 0 need attention; the page
  describes them correctly but not the truncation advice.
- Fix: add the truncation advice to the paragraph on what `assess` lists as not run, and name
  `influence()` as the route to the influence-curve checks of the coefficients.

### MISSING-PAGE

**CE-P1. The page's main path, the projection fit with intervals, has no worked example.**
Kind MISSING-PAGE. Size L.
- Evidence: `grep` over `docs/examples/*.ipynb` for `heterogeneity_test`, `effect_curve`,
  `assess_score`, `Linear(`, `BSpline`, `Indicators`, `strata=` returns no file. The only
  conditional-effects tutorial fits `"ep"` and says "the conditional effects guide covers the
  simple shapes with intervals". `targeting_curve` appears once, in the notebook's rule-scoring
  cell (route 2). `ControlledDirectEffect` appears only in `population-impact.ipynb` with an
  `ATE` contrast, never with a conditional contrast. The supported, interval-bearing fits
  (`T49`, `T50` and their compositions, 64 + 56 + 37 gated study cells) and the score
  assessment (49 + 38 cells) have no reader-facing run with a known truth.
- Fix: a tutorial in the house format (At a glance, naive comparison, fit, checks, conclusion),
  on simulated data with a known effect: `Linear` and `Cosine` coefficients with intervals, the
  heterogeneity test and what a large p-value does not say, the band, `assess_score` of an
  external score and the paired comparison, `targeting_curve` for who goes first, and an
  `Indicators` modifier. A controlled-direct-effect curve can sit in Go deeper. The page's
  fences then link to it. Needs a `tests/unit/tutorial_semantics` callback.

---

## Trial with external data (TR)

### STALE

**TR-S1. The default candidate-term description is wrong for binary and few-valued covariates.**
Kind STALE. Size S.
- Page: `trial-with-external-data.md:151-153` ("The default candidate terms are each covariate,
  five bent-line pieces of it ..., and every product of two covariates").
- Evidence: `estimators/_working_basis.py:51-63` and the reference's The dictionary section: a
  covariate with fewer than nine distinct values (`CONTINUOUS_LEVELS = 9`) gets one indicator
  per level above the smallest and no linear term, hinges or products; continuous terms are
  standardized; a support screen drops a column unless it is nonzero on at least
  `max(10, ceil(sqrt(n)/2))` rows in each of two groups ("enough rows in both groups" is the
  page's version). A reader with a binary `site` or a count `prior_visits` below nine values gets
  a different dictionary than the page says.
- Fix: say the rule for few-valued covariates in one sentence, and name the screen's size.

**TR-S2. "What the method refuses" is incomplete in ways that matter for registry data.**
Kind STALE (incomplete). Size S.
- Page: `trial-with-external-data.md:155-164`.
- Evidence: reference Refusals: `CrossFitting(repeats > 1)` refuses (`methods.py:2194`, ran:
  "No source combines adaptive working-model fits across repeated splits"); `form="cv"` needs
  cross-fitting on and at least three folds; a bootstrap, simultaneous band or `n_jobs` setting
  is refused by name; `weights=`, `cluster=`, `strata=`, `intermediate=` and
  `treatment_missingness=` are not accepted by the design (ran: `TrialWithExternalData(...,
  weights="w")` raises `TypeError`, an unexpected keyword). Registry or survey data with weights
  or clustered sites is the likeliest request.
- Fix: add one sentence on weights, clusters and repeated splits, and link
  `scope-and-refusals.md` (Adaptive TMLE refusals) as the page already does for the rest.
  Because a missing `weights=` is a TypeError and not a typed refusal, **(guess)** the coordinator
  may also want a code row for it (a refusal naming the roadmap item); that is a code decision
  and not part of the docs fix.

**TR-S3. The claim that misfit learners "can miss the effect badly" has no source on the page.**
Kind STALE (unsupported claim). Size S.
- Page: `trial-with-external-data.md:87-89` ("When trial enrollment depends on the covariates, an
  interval from misfit learners can miss the effect badly, so report a fit with flexible
  learners").
- Evidence: the reference says the failure it targets is reported by Karim (2026), "a simulation
  caution from another paper, not a result of this library", and that the library's own control
  K6 (main-terms GLM nuisances on the same draws) "is a reporting row, because no cheap law is
  known on which main-terms nuisances fail at that size". So the library's own study does not
  show it. CLAUDE.md asks for a source, a test or a stated condition for each material claim.
- Fix: attribute the sentence to the outside report, link the `adaptive-tmle-selective` study
  page, and say what that study measured (flexible learners cover; the main-terms control is
  reported, not gated).
- Aside, owned by the technical-reference review: `adaptive-tmle.md` "Inference status" table
  still says "study S6 | pending the declared run" while the Evidence paragraph above it says S6
  has a committed result and an accepted exception.

**TR-S4. The reading of the summary omits that the interval is a t-based, possibly asymmetric
interval with a `df` column.**
Kind STALE (incomplete). Size S.
- Page: `trial-with-external-data.md:94-99` and the comparison at `:116-138`.
- Evidence: ran the page's fit. The summary table has `df` and `support` columns (`df` 91.6) and
  note [2] says "The interval of ate is built from a t distribution with the degrees of freedom
  in the df column ... widened further on the side where a skewed outcome makes misses more
  likely, so it need not be centred on the estimate." `results-assessment.md:40` explains it;
  this page does not, and the comparison section asks the reader to compare two intervals.
- Fix: one sentence under the summary reading, linking results-assessment.

**TR-S5. Options table and nearby text omit declared arguments and one warning.**
Kind STALE (incomplete). Size S.
- Page: `trial-with-external-data.md:140-149` and `:94-99`.
- Evidence: (a) `TrialATE(population=)` is a required argument with no default
  (`study.py:2246-2250`, "Required, because the two differ whenever trial membership depends on
  the covariates"); the page's example sets it but never says it is required, and
  `population="pooled"` "also needs every external row's covariates to occur in the trial".
  (b) `TrialWithExternalData(trial=...)` sets the value of `source` on trial rows (`study.py:964`,
  default 1); the page says "1 on trial rows, any other value on external rows" and does not
  give the knob. (c) `ModelSpec(missingness_learner=...)` fits the outcome-observation model
  (`methods.py:2103-2105`); the `missingness=` row does not name it. (d) The fit warns when the
  external treated rows are at or below `max(20, 1%)` of the external rows (`atmle.py:2062`);
  the page only describes the low-overlap warning.
- Fix: add the four facts to the Options table or a sentence beside it.

**TR-S6. The list of checks that run is shorter than the surface.**
Kind STALE (incomplete). Size S.
- Page: `trial-with-external-data.md:162-164` ("The checks that run are
  `result.diagnostics.support()`, `score_equations()`, `nuisance_models()` and
  `corrections()`").
- Evidence: ran: `result.diagnostics.influence()` returns an `InfluenceReport`;
  `result.diagnostics.run_all()` returns a `DiagnosticReport(6 rows, 0 need attention)`;
  `result.assess()` lists the four checks as `passed`, `truncation_curve` and `refute` as
  `unavailable`, and the ten sensitivity routes as `unavailable`; the notebook uses
  `support_report()`. The page lists the four but says nothing of what each reports.
- Fix: name `influence()` and `assess()`, and give one clause per check (what number to read).

### MISSING-USE

**TR-U1. Where to read the selected terms is not shown, and `working_models` prints a wall of
arrays.** Kind MISSING-USE. Size S.
- Page: `trial-with-external-data.md:98-99` ("`result.working_models` lists them for each of the
  five groups ... The terms are named by your adjustment columns, such as `age` and `A*age`").
- Evidence: ran: `print(result.working_models)` dumps penalty grids, risk arrays and fold
  indices. The readable route is `result.diagnostics.nuisance_models().folds[i].effect_columns`
  and `.bias_columns` (printed `('1',)` and `('1', 'risk_hinge4', 'prior_visits',
  'age*prior_visits')` on the page's fit); the notebook reads `working_models[0].effect.selected`.
- Fix: show the `nuisance_models()` line and a one-sentence reading ("a short list for the effect
  and a longer one for the external difference is normal").

**TR-U2. A trial-alone comparison could use the known randomization probability; the pooled
design cannot take it. (guess: a capability question, not a docs fix)** Kind MISSING-USE. Size S.
- Page: `trial-with-external-data.md:116-138` fits the trial alone with an estimated treatment
  model.
- Evidence: `PointTreatment` accepts `treatment_probabilities=` for a randomized trial
  (`randomized-pilot.ipynb`, `data-design.md`), and the notebook's "Where to go next" points to
  that pilot. `TrialWithExternalData` has no such field (signature at `study.py:960-966`) and the
  reference does not say why. Reader consequence: the trial-alone fit of the comparison is more
  efficient than the one the page shows if the randomization probability is known, and the
  comparison cannot be made on equal terms.
- Fix: say on the page that the pooled design estimates the trial's treatment model, and that a
  trial-alone fit with a known probability is the tougher baseline. If Eric wants the capability,
  that is a code item for F40's family, to be decided by him.

### MISSING-PAGE

**TR-P1. Most options the page lists are never run anywhere.** Kind MISSING-PAGE. Size M.
- Evidence: `grep` of `examples/trial-with-external-data.ipynb` for `binomial`, `missingness`,
  `force_arm`, `form=`, `working_basis`, `source_learner`, `controls` finds only unrelated
  `rng.binomial` calls. The notebook runs one Gaussian outcome, both external arms, the default
  `cv` form, `population="trial"` and a pooled variant in Go deeper. The registered study covers
  controls-only external data (`a4`), missing outcomes (`a5`), a binary outcome (`b1y`),
  `form="pooled"` (`f1a`, `f1b`) and `force_arm` (the `a0` efficiency contrast). The page's
  Options table is prose with no output, and the guide fences run only the default path.
- Fix: a Go deeper section on the notebook (or a short second page) that reruns the simulated
  pilot with: a binary outcome, missing outcomes in the pilot, controls-only records,
  `form="pooled"` timing and estimate beside `cv`, `force_arm=True` showing the interval no
  narrower than the trial's, and a custom `working_basis=`. Each against the known truth.

---

## Observations outside the two pages (not counted)

- `curve.diagnostics.planned_refits()` on a projection curve raises "diagnostic 'refute' is
  unavailable" and on the trial result the same; a preview of refits that raises a refutation
  refusal reads like a capability row that raises. **(guess)** it may be intended (it previews the
  refits of the diagnostics that need them) but the message names `refute`, not the preview.
  Not read in depth.
- `capabilities.md:26-34` and `methods-learners.md:27-37` restate the trial method's scope and
  label; both agree with the trial page and the code at this SHA.
- The prose ledger has one accepted row for the trial page
  (`tests/prose-report.md:37`) and none for the conditional page.

## What was checked and found current

For the record, so a later reviewer need not redo it. Each was run or read at `d30703e`.
- CE: both fences' calls and the coefficient names; `heterogeneity_test` text; the basis
  refusals and `Sieve` size refusal; `outside="clip"`; the `treatment=`/`reference=` pair; every
  `curve.diagnostics` description; `assess(include_refits=True)` content; the EP default labels
  (cross-validated size, fixed size with `model=None`, pooled outcome, declared schedule on both
  scales, `model=` declared) and refusals; `predict(interval=True)` refusal on EP; `clipped_share`;
  `assess_score` row names and the paired row; targeting-curve statuses and the 50 and 200
  row rules; the CDE fence and its stated refusals; the study numbers quoted for EP (six laws,
  about 8%, about twice against about twenty times, about four times, slope 0.99).
- TR: the design, estimand and method signatures; summary notes (external-row floor 0.01,
  five folds, `experimental` label); the overlap figure (panels, floor line, limit lines, note
  text); the refusal of a three-level treatment, a ratio, `ATE()`, `TMLEMethod`, the sensitivity
  analyses and `CrossFitting(repeats=2)`; the controls-only fit; `force_arm` and `form` defaults;
  the `trial` against `pooled` population wording.
