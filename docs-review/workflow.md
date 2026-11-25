# Docs review: `docs/workflow.md`

- Page: `docs/workflow.md` in `esbraun/cleverly-tmle`, 1,331 words, seven numbered sections.
- Reviewed at: `origin/main` `d30703e` (0.2.8, after #750).
- Method: read `CLAUDE.md`, `docs/development/writing-for-readers.md` and
  `docs/technical-reference/index.md`; ran every code fence on the page (with explicit linear
  learners, on a 200-row and a 400-row binary-outcome frame with the page's column names, and on a
  300-row continuous-outcome frame); checked every claim against `src/cleverly/`; then ran steps
  4 to 7 on the other result families (LTMLE, point-time-to-event, adaptive TMLE with external
  data, the EP effect curve). Nothing was edited and no test suite was run.
- Evidence tags: **verified** means I ran it or read the line cited. **guess** means inferred.

## Verdict

Every method name, signature and printed structure the page uses still exists and behaves as
written. I found no wrong code. The page's weakness is coverage: it is a point-treatment TMLE
walk-through that never reaches plotting, the support label, refutation, per-check sensitivity,
the other designs, the other methods, cost preview or provenance, and it links to none of the user
guides that cover them. There are 5 STALE items (none a false statement of behaviour), 9 MISSING-USE
items and 2 MISSING-PAGE items.

What I checked and found correct (no finding needed):

- `StudyProtocol` fields (`protocol.py:96-105`) match the page's example and its table.
- `PointTreatment(randomized=, treatment_probabilities=, weights=, cluster=)` and the
  "empty adjustment set is an identification claim" refusal (`study.py:645-690`).
- `effect.summary()`, `effect.available_methods().summary()` (printed yes/no for all 12 methods),
  `summary(detail="full")` printing the study description or "No study protocol was recorded."
- `TMLEMethod(models=, cross_fitting=, inference=, runtime=)` and the four component signatures;
  `MethodConfigurationError` on `effect.estimate(bogus=3)`; the continuous-outcome refusal text
  and the `Targeting(q_bounds=)` and `cross_fit=False` fixes (`CapabilityError` message verified).
- `result.assess()` structure (header counts, Results, Checks, Not run, suggested next steps),
  `include_refits=True` adding the refutation tests and worst-case bounds, `include_retargets=True`
  adding the cap-on-extreme-weights curve. The four per-check calls run.
- Few-cluster thresholds (3, 10, 40; `_inference_status.py:98-165`), the lower floors "for the ATE
  only", `result.inference_status`, the logit and MOVER intervals, the skew-t and `df` column, the
  withheld intervals for a constant arm cell and an out-of-range estimate
  (`STATUS_RECORDS["constant_arm_cell_plugin"]`, `["out_of_range_plugin"]`).
- `result.save()`, `cleverly.load()` and `VersionMismatchWarning` (`serialize.py`,
  `_saved_version.py`, `tests/unit/test_serialization.py:728-838`).
- All five internal anchors resolve to headings. The three outside links return 200 (the PMC page
  serves a captcha to a script, so I could not read its title: **unverified** that PMC4219328 is
  the treatment-versions paper).
- Steps 4 to 7 run unchanged on `LongitudinalResult` (LTMLE and `TimeToEvent`),
  `AdaptiveTMLEResult` and `EffectCurveResult`: `assess`, `diagnostics.{support,nuisance_models,
  score_equations}`, `sensitivity.run_all`, `save` and `load` all return. The page can therefore
  say these steps are shared. It does not say so.

## Findings

### STALE

**W-01 · STALE · `docs/workflow.md:48-62, 176-178` · S**
The page narrates a dataset it never defines. `data` is undefined in the step 2 fence, and step 7
says "this page's fit is weighted and clustered by household, every fold keeps a household
whole, and the households differ in size ... this page's 40 keep the normal reference". The 40 comes
only from the docs-test prelude (`tests/unit/test_documentation_runtime.py:161-171`, `_FRAME`:
`household=_rng.integers(0, 40, 200)`, renamed at `:219-227`). A reader who copies the fences gets a
`NameError`, and a reader with their own data has a different household count (my 400-row
variant printed `Clusters: 100`). No test pins the "40" in the prose. **Evidence:** verified (ran the
page under both frames; `grep workflow tests/` finds only the prelude).
**Fix:** build `data` in a visible block (or a collapsed one) with the generator and the rename, say
the household count in the text of step 2, and add `result.summary()` output showing `Clusters: 40`;
or reword step 7 to a condition ("with 40 or more households ...") that needs no data.

**W-02 · STALE (drift risk, not false today) · `docs/workflow.md:180-186` · S**
The page hand-copies the few-cluster rule: "From 3 to 39 households ... Student t", "10 households
for this page's cross-fitted fit", "Below 3 households it withholds the interval". All three numbers
are correct today (`FEW_CLUSTER_THRESHOLD=40`, `CLUSTER_INTERVAL_FLOORS["tmle_stacked"]=10`,
`MINIMUM_T_REFERENCE_CLUSTERS=3`). Only `technical-reference/inference.md` is tied to the code
(`tests/unit/test_inference_status_registry.py`); `writing-for-readers.md#facts-a-reader-page-borrows`
says a reader page should state the case it needs and link the owner, not copy thresholds. The copy
also omits that a fold-evaluated fit takes `J - V` degrees of freedom at every count
(`inference.md`, "Few clusters" table), so "from 3 to 39 households" is not the whole rule.
**Evidence:** verified against `_inference_status.py` and `inference.md:521-560`.
**Fix:** keep the status name and the sentence "a clustered fit with few households gets a labelled
interval, and with fewer than three none", drop the numbers, link `inference.md`.

**W-03 · STALE (wording) · `docs/workflow.md:83` · S**
"`CausalStudy` stamps the optional protocol onto ... each fitted result." There is no
`result.protocol` (`hasattr` is `False`); the protocol is on `result.identified_effect.protocol`
and the summary prints it. The behaviour the sentence promises is true. **Evidence:** verified.
**Fix:** "onto the identified effect, so every fitted result prints it", or name
`result.identified_effect.protocol`.

**W-04 · STALE (loose condition) · `docs/workflow.md:70-71` · S**
"With `weights=` as well, the design also names `mechanism_law=`." The code requires `mechanism_law`
only beside declared `treatment_probabilities` and weights that are not all equal
(`study.py:540-545, 645-651`; `data-design.md:117-124`), and it refuses at fit time without it.
Equal weights, or weights with no declared probabilities, need no `mechanism_law`; declaring
`mechanism_law` without `treatment_probabilities` is a `DataError`. **Evidence:** verified in code.
**Fix:** "With `treatment_probabilities=` and weights that are not all equal, the design also names
`mechanism_law=`".

**W-05 · STALE (names something the package does not record) · `docs/workflow.md:174-176` · S**
Step 7 asks the reader to report the "package version or commit". `Provenance` deliberately
records no git commit (`provenance.py:4-14`). It records the `cleverly` version, the data
fingerprint, the fold fingerprint, the numpy and scikit-learn versions and an optional `run_id`
(`Runtime(run_id=)`, `methods.py:852-872`). The page names none of these, so a reader cannot find
the version the page tells them to report. **Evidence:** verified (`print(result.provenance)` gives
`Provenance(n=400, cleverly 0.2.8, created=...)`).
**Fix:** "the package version, data fingerprint and settings that `result.provenance` records, with
`Runtime(run_id=...)` to tie the fit to your own commit or job".

### MISSING-USE

**W-06 · MISSING-USE · whole page, best at `docs/workflow.md:172` · S**
The page has no plotting step. The workflow's last stage is "report the result", and the reader's
manager wants a figure. Shipped and working on this page's fit (verified): `result.plot()`,
`cleverly.plotting.forest`, `overlap`, `balance`, `calibration`, `influence`, and
`cleverly.plotting.notes(fig)`, which reports why an interval is missing or experimental
(`docs/api/plotting.md`, `docs/examples/plots.ipynb`). The page links neither.
`weights`, `targeting`, `zipper`, `learners`, `bootstrap`, `repeats` correctly refuse on this fit
with a message that names what they need. `AdaptiveTMLEResult` has no `plot()` (verified
`AttributeError`), so the sentence should say "most results".
**Fix:** add a short "Look at it" subsection to step 6 (an overlap plot and balance plot as
checks) and step 7 (a forest plot with `notes(fig)`), one fence, link the plotting page and the
plots tutorial.

**W-07 · MISSING-USE · `docs/workflow.md:172-196` · S**
Step 7 lists what to report but never mentions the support label, the package's own statement of
whether a registered study covers the fit (`supported` or `experimental`). It is the first limit a
reader should report. It prints only when an estimate is experimental (a `support` column and a
note), `result.to_frame()` carries `support` on every row (verified: `support  supported`), and
`estimate.support` holds the reason and evidence. The page uses the word "experimental" only for
few clusters. **Evidence:** `results-assessment.md:146-181`, `reading-output.md:120-140`.
**Fix:** one paragraph in step 7 and `to_frame()` in the report fence; link
`results-assessment.md` ("Read the support label") and `reading-output.md`.

**W-08 · MISSING-USE · `docs/workflow.md:148-170` · S**
Refutation and the individual sensitivity analyses are named but never called. The page says
`include_refits=True` adds "refutation tests" and stops. Verified working on the page's fit:
`result.diagnostics.refute()` (three tests: shuffled treatment, added noise column, random
subsamples, with `expected` columns and no pass or fail), `diagnostics.planned_refits()`,
`diagnostics.truncation_curve()`, `sensitivity.benchmark(covariates=...)`,
`sensitivity.simulated_confounding(grid=...)`, `sensitivity.marginal_bounds()`, `evalue()`,
`omitted_confounding()`, `robustness_value()`, and `assess(arguments={...}, random_state=)` for
choosing their inputs (`results-assessment.md:82-146`). The assess note already suggests these
calls, so the page can show one. **Fix:** a fence with `refute()` and `benchmark(covariates=...)` and
one sentence on `arguments=` and `random_state=`; link the "Sensitivity analysis" section.

**W-09 · MISSING-USE · `docs/workflow.md:43-71` · S**
Step 2 shows weights, cluster, randomized and known allocation probabilities but none of the other
design roles the data scientist meets on first real data: `missingness=` (outcome observed
indicator) and `treatment_missingness=`, `strata=`, `intermediate=`, `treatment_adjustment=`,
`outcome_family=`, `weights_estimated=`, and a continuous or vector treatment
(`study.py:518-585`; `data-design.md` "Missing outcomes and missing treatments", "Continuous
treatment"). Missing outcomes are the most common one and the page is silent. It also uses
`weights="sampling_weight"` without saying what the weights mean (probability weights that
restore the target population; `data-design.md:310`, "Observation weights are not estimand
weights"), although the summary note says the estimate "describes the population that the
observation weights represent". **Fix:** a short list under the step 2 fence, each role in one line
with a link to `data-design.md`.

**W-10 · MISSING-USE · `docs/workflow.md:43-86` · S**
No step inspects the declared design. `print(study.summary())` (`study.py:5269`, `study_summary`)
shows rows, treatment levels, adjustment set, weighted treated share, cluster count, effective sample
size and whether a protocol was recorded (verified output), which is the check a reader wants
before `identify`. `study.summary(detail="full")` also prints the protocol. The page mentions
`summary(detail="full")` only for a fitted result. **Fix:** one fence line after the
`CausalStudy(...)` fence.

**W-11 · MISSING-USE · `docs/workflow.md:8-12` (step 1 target list) · M**
The target-family sentence omits shipped families that have their own guide sections: survival risks
and restricted mean survival time, competing events and separable effects (`survival.md`), a curve
over a continuous dose (`estimands.md:594`), learned and optimal treatment rules (`estimands.md:192`),
population attributable risk and fraction, the natural course mean, controlled direct effects
(`estimands.md:658`), and the trial's effect with external data (`TrialATE`,
`trial-with-external-data.md`). All are exported from `cleverly` (`__init__.py`, estimands
`PopulationAttributableRisk`, `NaturalCourseMean`, `OptimalRuleValue`, `LearnedRuleValue`,
`ControlledDirectEffect`, `TrialATE`, `ModifiedTreatmentPolicy`). **Fix:** rewrite the list as one
sentence per family with a link to the guide section, or a two-column table (question | typed
estimand and guide), since this is a comparison across the same columns.

**W-12 · MISSING-USE · `docs/workflow.md:45-46` · S**
"Use `PointTreatment` for one treatment node and `LongitudinalTreatment` for an ordered treatment
history." `CausalStudy` accepts five designs (`study.py:5189-5236`): `PointTreatment`,
`LongitudinalTreatment`, `TimeToEvent`, `LongPanel` and `TrialWithExternalData`. A reader with a
follow-up time and an event code, a long panel, or a pooled trial has no design named.
**Fix:** one sentence naming the other three with links to `survival.md`, `longitudinal.md` and
`trial-with-external-data.md`.

**W-13 · MISSING-USE · `docs/workflow.md:117-146` · S**
Step 5 shows only `TMLEMethod`. `effect.available_methods()` on the page's own fit lists
`adaptive_iptw`, `collaborative_tmle` and `drtmle` as available (verified), and the package ships
`EPMethod`, `DRTMLEMethod`, `CollaborativeTMLEMethod`, `AdaptiveIPTWMethod`, `AdaptiveTMLEMethod`,
`SDRMethod`, `IPSIMethod`, `GComputationMethod`, `IPWMethod` and `ParametricGFormulaMethod`. The page
says when to leave the `"tmle"` preset nowhere and links no method guide. **Fix:** two sentences
(use `available_methods()` from step 4 to see the alternatives; when the other methods fit) and a
link to `methods-learners.md` ("Method presets").

**W-14 · MISSING-USE · `docs/workflow.md:117-146` · S**
Learners and cost are absent. The fence uses `LinearRegression` and `LogisticRegression` and never
says what the default is (a `SuperLearner` library that costs 30 to 120 seconds a fit, per
`CLAUDE.md`), that the defaults are 10 outer and 5 inner folds (`methods.py`, `CrossFitting`
signature) against the page's 5 and 3 without a reason, or how to count the cost first:
`effect.planned_fits(random_state=)` and `study.planned_fits(estimand, ...)`
(`study.py:5406, 6597`; `methods-learners.md:303-345`; verified `PlannedRefits(refits=60,
learner fits=at most 360)` for the refutation). A data scientist moving from this page to real data
needs this step. **Fix:** a "learners and cost" paragraph with `planned_fits`, links to
`methods-learners.md` ("Learner choices", "Count the model fits before a long run").

**W-15 · MISSING-USE · `docs/workflow.md:122-134, 172-208` · S**
Reporting has no accessor and one unexplained option. Step 7 never says where the estimate and
interval are read (`result["ate"]`, `result.estimate`, `result.to_frame()`), and the
`Inference(simultaneous=False)` in the step 5 fence is never explained (default `None`; the
bands and `n_bootstrap` are not mentioned; `Inference` signature). For a result with several
estimates, `result.contrast()`, `result.ratio()` and `covariance()` (`study.py:307-363`) are
the path to a derived effect. The persistence paragraph tells the reader to see the results guide
"for replayability rules" but names no call (`restored.replayability.summary()`,
`results-assessment.md:1355-1395`). **Evidence:** verified signatures and outputs; the
`simultaneous` default meaning is a **guess** from the signature. **Fix:** one sentence on
`to_frame()`, one on why the fence turns the band off (or drop it), and name `replayability`.

**W-16 · MISSING-USE (optional) · whole page · S**
`variable_importance` and `variable_importance_plan` (exported from `cleverly`) appear only in
`methods-learners.md`, with no example or workflow step. Whether the workflow should mention them
is a judgment call (**guess**: a "which columns matter" aside in step 5). Low priority.

### MISSING-PAGE

**W-17 · MISSING-PAGE · whole page · M**
The page links five pages (`conditional-effects`, `data-design`, `results-assessment`,
`point-treatment-tmle`, `inference`, `cv-tmle`) and none of: `user-guide/estimands.md`,
`methods-learners.md`, `longitudinal.md`, `survival.md`, `trial-with-external-data.md`,
`reading-output.md`, `capabilities.md`, `api/plotting.md`, or any `examples/` notebook. The page is
the "one analysis" hub (`index.md:55-70`, `getting-started/index.md:14`), so a reader who finishes
it has no route to the guide for their design or to a tutorial for their method. **Fix:** a
closing "Where next" list keyed to the reader's situation (longitudinal, survival, trial plus
external data, conditional effects, flexible learners, reading output, plots, examples), or inline
links where W-11 to W-14 add them.

**W-18 · MISSING-PAGE · `docs/workflow.md` (whole) · M**
There is no section where the longitudinal and survival workflow is stated. Steps 4 to 7 hold
unchanged for `LongitudinalTreatment`, `TimeToEvent`, trial plus external data and EP curves
(verified), and the hardest parts differ only in steps 1 and 2 (node-aligned roles, regimes,
censoring, horizons). The page says "longitudinal quantity" once. **Fix:** after W-12, a short
"Over time and survival" subsection that says steps 3 to 7 are the same, shows the `RegimeContrast`
estimand and the three design roles that differ, and links `longitudinal.md` and `survival.md`.
Not a new page.

## Not scored (style, per the review brief)

- Numbered headings (`## 1. Formulate ...`) break R13 ("do not number steps"), and the page's own
  prose refers to none of them by number.
- `python -m tests.prose` reports the longest sentence on the page as 50 words (line 188).

## Counts

| kind | count | ids |
| --- | --- | --- |
| STALE | 5 | W-01 to W-05 |
| MISSING-USE | 11 | W-06 to W-16 |
| MISSING-PAGE | 2 | W-17, W-18 |

Sizes: 15 S, 3 M, 0 L. Natural groups for roadmap items: (a) reporting and limits (W-06, W-07,
W-05, W-15); (b) checks (W-08, W-10); (c) design and estimand coverage (W-09, W-11, W-12, W-18);
(d) methods, learners, cost and routing (W-13, W-14, W-16, W-17); (e) accuracy fixes (W-01 to
W-04), which fold into whichever PR rewrites the page.
