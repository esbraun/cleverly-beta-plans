# Docs review: `docs/examples/discharge-to-readmission.ipynb`

Reviewed against `esbraun/cleverly-tmle` at `origin/main` d30703e (version 0.2.8). Review only: no
docs, code or PR changed. The result feeds the docs-review roadmap items (see "Proposed roadmap
groups" at the end).

Finding kinds: `STALE` (a claim or comment that no longer matches code or output), `MISSING-USE`
(a shipped tool this scenario naturally calls for and the page never runs), `MISSING-PAGE`
(something `docs/development/example-notebooks.md` requires that the page lacks or breaks).
Sizes: S under half a day of edits, M a day with new cells and a re-execution, L several days or
needs a new study or code. A claim marked **(guess)** was not confirmed by running code or reading
a test.

## Counts

| kind | count |
| --- | --- |
| STALE | 5 |
| MISSING-USE | 8 |
| MISSING-PAGE | 3 |

## What the notebook uses

Data and design: `make_point_survival(continuous_event_time=True, n_times=4)`,
`make_team_readmission`, `navigation_protocol`, `team_readmission_protocol`, `StudyProtocol`
(`dataclasses.replace`), `TimeToEvent(grid=...)`, `LongitudinalTreatment(cluster=, time_varying=,
censoring=)`, `CausalStudy.identify`.

Estimation: `RegimeMean`, `RegimeContrast`, `TMLEMethod` with `ModelSpec` (outcome, pseudo,
treatment, censoring learners), `CrossFitting` (off, and 5 folds with clusters), `Runtime`,
`result.contrast`, `result.plot` (the one figure).

Checks: `result.assess()` (`score_equations`, `support`, `nuisance_models` rows only),
`diagnostics.refute` (`placebo`, `subset`, `random_common_cause`, `dummy_outcome`,
`simulated_outcome` with `LogisticHazardOutcome`), `sensitivity.evalue`,
`sensitivity.simulated_confounding` with `ConfounderStrengthGrid` (first program only), and a
hand-written drop-one-covariate refit loop.

## How I checked

- Ran every code cell except the three refit cells (`simulated-confounding`, `refute`,
  `refute-generated`) in one namespace on current main with `pip install -e .`. Every cell's
  printed output is identical to the stored output, except `setup`, which prints the installed
  version (`cleverly 0.2.8` against the stored `0.2.4`). The 13 cells ran in under 10 seconds in
  total.
- Static-checked the refit cells' imports and signatures (`SparseInfluenceWarning`,
  `LogisticHazardOutcome`, `ConfounderStrengthGrid`, `calibration_frame`, `n_replicates`).
- Called the refusal paths directly (they fail before any refit): `plasmode`, `dummy_outcome`,
  `negative_control_outcome`, `future_treatment` and `evalue` and `simulated_confounding` on the
  team fit.
- Probed each MISSING-USE tool on the notebook's own data with the notebook's learners, and
  recorded whether it runs.
- Read `docs/development/example-notebooks.md`, `writing-for-readers.md`,
  `technical-reference/index.md`, `user-guide/survival.md`, the longitudinal sections of
  `validation-methods.md` and `longitudinal-tmle.md`, and the callback
  `tests/unit/tutorial_semantics/discharge_to_readmission.py`.

Not verified: the stored outputs of the three refit cells against 0.2.8. The stamp records 0.2.4
and an unclean worktree (`recorded.cleverly_commit` 86df2e5). Run
`python scripts/execute_notebook.py docs/examples/discharge-to-readmission.ipynb --check` once.
By my estimate it takes a few minutes: the first program fits in about 0.3 s and the team fit in
about 0.2 s, and the refit cells hold about 170 refits.

## STALE

### D2R-S1. The few-cluster sentence is wrong (size S)

- Where: cell `failure-reading`, notebook line 1145: "with 20 to 39 teams the interval widens to
  allow for few teams, and below 20 `cleverly` reports none."
- Evidence: `src/cleverly/_inference_status.py:176-177` (`ltmle_cross_fitted` floor 4),
  `FEW_CLUSTER_THRESHOLD = 40` (line 108), `MINIMUM_T_REFERENCE_CLUSTERS = 3` (line 134),
  `docs/technical-reference/longitudinal-tmle.md:2567` and `:2601`. I refit the team contrast on the
  first J teams of the page's data with the page's method:

  | teams | interval | label |
  | --- | --- | --- |
  | 2 | none (`std_error` refused) | |
  | 3 | t reference, very wide | experimental |
  | 4, 10, 19, 20, 25, 39 | t reference | supported (row G07) |
  | 40 | normal reference | supported (row G05.cross_fitted) |

  So the interval widens for fewer than 40 teams, is labelled supported from 4 teams for this
  contrast (cross-fitted always against never, two binary decisions, censored), and is missing only
  below 3. Other contrasts and arm means keep a floor of 20 (`longitudinal-tmle.md:2601`).
- The callback does not pin this sentence (no assertion on cluster floors in
  `discharge_to_readmission.py`), which is how it went stale.
- Fix: rewrite the sentence to "with fewer than 40 teams the interval widens to allow for few
  teams, and with fewer than 3 `cleverly` reports none", with the contrast limit in a Details
  dropdown. Add a `check` assertion that reads the floors from a test or study page, or a
  `UNPRINTED_DECIMALS`-style pin to `few-cluster-floor-cross-fitted-ltmle.md`.

### D2R-S2. The assessment comment says deferred checks run later, but the truncation curve never does (size S)

- Where: cell `assessment`, notebook lines 793-794: "The others run later on this page (deferred),
  or do not apply to this kind of fit."
- Evidence: the ledger of `result.assess()` on the first fit has `truncation_curve` as `deferred`
  with "call result.diagnostics.truncation_curve() directly with bounds". The notebook runs the
  deferred `refute`, `simulated_confounding` and `evalue`, but not `truncation_curve`. The
  unavailable rows (`omitted_confounding`, `robustness_value`, `benchmark`, `contour`,
  `marginal_bounds`, `missingness`, `tipping_gamma`) are not "not applicable": the ledger says F16
  tracks them.
- Fix: run the truncation curve (MISSING-USE D2R-U4), or reword the comment to say what is deferred
  and what the ledger marks unavailable.

### D2R-S3. The negative-control sentence names the wrong reason for the first program (size S)

- Where: cell `refute-generated-reading`, notebook line 1673: "A negative-control outcome is an
  outcome the offer cannot affect, so its estimate should be zero; these data hold none."
- Evidence: `validation-methods.md` ("Negative controls": "A survival or competing-risk fit refuses
  the control, because the event indicators define the risk sets") and
  `src/cleverly/validation/_interpretation.py:986-988` ("`refute` refuses a negative-control outcome
  on a survival fit"). The first program is a survival fit, so no control column would help. Only
  the team fit (binary end-of-study outcome) could take one, and its data hold none. I did not run
  the first-fit refusal with an array supplied **(guess on the exact message; the docs and the code
  comment agree)**.
- Fix: one sentence that a time-to-event fit takes no negative-control outcome, and that the team
  fit could take a pre-treatment one, which these data lack.

### D2R-S4. The verdict-scope sentence names the wrong differences (size S)

- Where: cell `refute-reading`, notebook lines 1584-1585: "The study behind the placebo and subset
  checks used out-of-fold predictions, other learners, and no teams."
- Evidence: `validation._interpretation.resolve("placebo", "t", fit_configuration)` on each fit
  (`src/cleverly/validation/_interpretation.py:981-1018`, cell L1 of
  `refuter-calibration-longitudinal.md`: LTMLE, survival, five folds, GLM, two nodes, n = 1,000).
  - First program differs on: cross-fitting off, **4 time points** (study: 2), the learner, and the
    placebo draw.
  - Team program differs on: **binary end-of-study outcome** (study: survival), the learner, the
    placebo draw and **100 clusters**. It is cross-fitted, so "out-of-fold predictions" is not a
    difference for it.
- The callback pins only the string "out-of-fold predictions in 5 folds" in the first program's
  evidence (`check_refits`), not the team's.
- Fix: say the differences per program, in one short list, from the `plain` text that
  `refute()` prints. Pin the exact axes in `check_refits`.

### D2R-S5. The stored version and stamp are from 0.2.4 (size S, shared with other notebooks)

- Where: cell `setup` prints `cleverly 0.2.4`; stamp `recorded.cleverly_version` is 0.2.4 and
  `cleverly_worktree_clean` is false.
- Evidence: a fresh run prints `cleverly 0.2.8`. 20 of the 22 example notebooks carry a stamp from
  0.2.3 to 0.2.6, so this is a cross-notebook issue; the fast tier gates the code and output
  digests, not the version, so no test fails.
- Fix: re-execute with `scripts/execute_notebook.py` when this notebook is next edited (every
  proposed item below needs that anyway). Do not open a separate item for it.

## MISSING-USE

All probes below ran on the notebook's own data and learners at the page's sizes.

### D2R-U1. The weight check has no plots, and the model checks are missing (size M)

- Where: section "Check the weights behind the estimate" (`assessment`, `assessment-reading`).
  Guide: the outline's "Check the fit" holds "the overlap check and the model checks"
  (`example-notebooks.md`, outline table).
- What exists and runs on both fits: `cleverly.plotting.weights(result)` (weights by time point
  with effective sample size, 4 time points), `overlap(result, censoring=True)` (the page's own
  user guide, `survival.md`, shows this call for this design), `balance(result)` (weighted
  covariate balance by time), and `calibration(result)` (treatment model at time 1, censoring
  models at times 2 to 4, outcome regression). All four drew without error; `weights` and
  `balance` and `overlap` also drew on the team fit. The page's only figure is `result.plot`.
- `assessment.report("nuisance_models")` holds 22 rows with losses and in-sample calibration slopes
  (1.00 to 1.04), which the page never reads. The page's whole argument depends on the treatment
  and censoring models being right, and its reading says only that the report "records" them.
- Fix: draw `weights` and `overlap(censoring=True)` for the first fit, print the numbers beside
  them (figure rule), read the calibration slopes of the treatment and censoring models with the
  guide's caveat (in-sample slope near 1 shows little, `notes(fig)` says this). Add `balance` as a
  one-figure check of whether weighting balanced `lives_alone` and `prior_admissions`.

### D2R-U2. The team fit never shows how few teams carry the interval (size S)

- Where: section "Patients who share a navigator team" and `team-estimate-reading`.
- Evidence: `cleverly.plotting.influence(team_result)` runs and notes "Kish effective count: 27 of
  100 clusters" (influence summed within each cluster first). The page says the team answer "rests
  mostly on one risk score" but not that about a quarter of the teams carry most of the
  uncertainty, which is the cluster-level reading that matches its failure-mode lesson. `influence`
  is in the plotting list at `src/cleverly/plotting/__init__.py`, and no example notebook calls it
  (grep of `docs/examples/*.ipynb`).
- Fix: one cell (or two lines in `team-estimate`) that prints the effective cluster count and draws
  `influence`, with a one-sentence reading.

### D2R-U3. Readmission-free days (RMST) and the risk ratio are never reported (size S)

- Where: section "Estimate readmission risk by day 30, 60 and 90".
- Evidence: `result.rmst(...)` and `result.ratio(...)` exist (`src/cleverly/longitudinal/estimator.py:2350`,
  `:2580`) and the user guide (`survival.md`, "Ratios and the restricted mean survival time")
  documents them for this design, including unequal check spacing. Probe: refit with
  `horizons=(15.0, 30.0, 60.0, 90.0)` (RMST needs every earlier check; the page's horizons skip day
  15, and `result.rmst("offered", 90.0, versus="not offered")` on the page's fit raises "needs the
  risk at every horizon 1 to 3"). With day 15 added the difference is **+7.75 readmission-free
  days of 90** (95% CI 5.19 to 10.31). `result.ratio` on the page's fit gives risk ratio 0.714 (CI
  0.650 to 0.784), the number the E-value cell already uses without showing it.
- Fix: add day 15 to `horizons`, print the RMST difference and the risk ratio, and read them in
  plain words ("days without a readmission in the first 90"). `horizons` is also read by
  `known`, `curve` and the callback; keep the day-15 rows out of the printed curve table or extend
  the `known` table to four days. `rmtl` refuses this fit ("declares no causes"); skip it.

### D2R-U4. The truncation curve is never run (size S)

- Where: section "Check the weights behind the estimate".
- Evidence: `result.diagnostics.truncation_curve(bounds=[...])` runs on both fits (first fit,
  bounds 0.01, 0.02, 0.05, 0.1: every risk unchanged to four decimals, 0 of 1,778 to 3,019 capped;
  team fit, bounds 0.01, 0.02, 0.05: contrast -0.1319, -0.1319, -0.1318, a change of 0.0001,
  1 of 5,938 score cells truncated). It takes 0.2 s. `plotting.sensitivity` refuses a longitudinal
  curve (X92, `src/cleverly/plotting/_sensitivity.py`), so the reading uses `to_frame()`. The
  assessment ledger names it as the call that answers "sensitivity to the cumulative treatment and
  censoring bound" (rows `missingness` and `tipping_gamma`).
- Value: the team fit's largest weight is 58.2 against a cap of 100, so "the floor does not move the
  answer" is a real reading there. Both curves are flat on this draw, so the reading is "the floor
  is not driving these answers", not a surprise.
- Fix: one cell and a two-sentence reading. This is a refit cell by the callback rule; add it to
  `REFIT_CELLS`.

### D2R-U5. No cross-check with exact event times (size M)

- Where: section "Estimate readmission risk by day 30, 60 and 90", `data-reading`, or "Go deeper".
- Evidence: the data record the exact readmission day (`continuous_event_time=True`; 9.3 in row 1),
  but the grid fit moves each event to the first check at or after it (`survival.md`: "A readmission
  on day 45 counts by day 60"). The page never says this. `TimeToEvent(grid="continuous")` with
  `RegimeContrast(..., horizons=(30.0, 60.0, 90.0))` fits the same data in 4.7 s with default
  learners and gives differences -0.0927, -0.1327, -0.1760 against the grid fit's -0.0941, -0.1356,
  -0.1753. Labels: day 30 and 60 `supported`, day 90 `experimental` (the continuous-time rule reads
  the share of events by the target time, `docs/user-guide/survival.md`). The run printed two
  `ConvergenceWarning`s from the default Cox library on the `treatment` and `main` hazards
  (`src/cleverly/survival/cox.py:342`) **(guess: harmless here, since the fit completed and the
  estimates agree; confirm before showing it)**. Dropouts here occur only at checks, so the
  continuous-time censoring model is not an exact match **(guess)**. Evidence page:
  `method-evidence/continuous-time-survival.md`, `continuous-survival-causes.md`.
- Fix: a "Go deeper" comparison that says why the two differ (events binned to checks against
  exact days; different nuisance models) and compares only differences, per the guide's comparison
  table. Also add the sentence about the binning where `data-reading` first mentions the day.
  Needs a reader-review pass, because it adds a second method.

### D2R-U6. The page's own caveat about misspecified models has no doubly robust check (size M)

- Where: the Details dropdown in `estimate-reading`: "This page's simulation draws the offer and
  dropout with chances that are not exactly logistic, so its models are close rather than exact."
- Evidence: `DRTMLEMethod` fits this `TimeToEvent` design (`survival.md`, "Keep the interval when
  one set of models is wrong"; study `method-evidence/survival-dr-tmle.md`; theory
  `dr-tmle/theorem.md#time-to-event-outcomes`). Probe with `ModelSpec(survival_model="hazard")` and
  the page's learners: it ran and gave risks 0.1831, 0.3194, 0.4369 (offered) and 0.2781, 0.4534,
  0.6110 (not offered), against the page's 0.184, 0.319, 0.437 and 0.278, 0.455, 0.612. It needs
  `survival_model="hazard"`; the default iterated-mean fit raises "SurvivalDRTMLE fluctuates the
  event hazard". The cross-fitting rule in the user guide ("fit flexible models with
  cross-fitting") means the cell should use `CrossFitting` and flexible learners to teach
  anything **(guess on the cost; not timed with flexible learners)**.
- Fix: a "Go deeper" comparison. Keep it only if the reading teaches the robustness distinction
  (the guide forbids an estimator "only as a reference value"); otherwise name it in one sentence
  and link `randomized-pilot.ipynb`, which shows DR-TMLE.

### D2R-U7. The natural program question, whom to offer, is not asked (size M)

- Where: "The question" and "Estimate readmission risk".
- Evidence: the design accepts a known rule at the baseline decision (`longitudinal.md`, "Declare a
  dynamic rule"; `DynamicRegimen(..., rule_kind="known")`). Probe: "offer to patients who live
  alone or have two or more prior admissions" gave `ate_regimen[targeted vs not offered @ t=4]`
  -0.1454 (95% CI -0.1851 to -0.1049, `supported`) against offering everyone -0.1753. The registered
  study covers known stochastic and modified treatment policies on this design
  (`method-evidence/point-treatment-survival-policies.md`); the one-arm and dynamic-rule rows are
  `supported` by the labels above **(guess: the study page names policies, not a deterministic
  rule; the label read `supported`)**. `treatment-rules.ipynb` already shows rules on point
  treatment, and `interventions.ipynb` dynamic regimes on a point treatment, but no page fits a
  rule on a time-to-event fit.
- Fix: add one plan to `plans` and one row to the curve table, or link `interventions.ipynb`.
  Choose in the roadmap item; the one-plan version is S, the full "which rule" story is M.

### D2R-U8. The refused dropout checks are not named (size S)

- Where: `evalue-reading` and `simulated-confounding-reading`.
- Evidence: the E-value note says it "assumes censoring is random given the treatment and
  covariates", and dropout is one of the page's three named threats. `missingness()` and
  `tipping_gamma()` are the tools that stress that assumption elsewhere, and both are `unavailable`
  on this fit with "F16 ... tracks this" (ledger rows 13 and 14). `example-notebooks.md` ("Which
  checks a page runs") asks each refused check to be stated once in one sentence in the reading that
  needs it.
- Fix: one sentence in `evalue-reading`: no dropout tilt exists for a time-to-event fit yet
  ([F16](../../docs/roadmap.md#f16-longitudinal-sensitivity-bound-estimation)), so the replay
  (which redraws censoring where the offer changed) and the drop-one-covariate refits are the only
  readings of the dropout assumption.

## MISSING-PAGE

These are requirements of `docs/development/example-notebooks.md` that the page breaks or lacks.

### D2R-P1. The refutation checks sit under "Go deeper", after the conclusion (size M)

- Where: cells `refutation-heading` to `refute-generated-reading` (notebook lines 1495-1680),
  under `## Go deeper` and `### Try to break the result`.
- Requirement: the outline lists "Try to break the result" as a level-two main-path landmark
  between "Check the fit" and "What if a confounder is missing?", and "Which checks a page runs"
  says "every other tutorial runs the refutation checks ... because its conclusion needs them".
  `## Go deeper` is reserved for theory, comparisons and further checks.
- Fix: move the refutation cells (ids `refutation-heading`, `refute`, `refute-reading`,
  `refute-generated`, `refute-generated-reading`) before `interpret`, promote the heading to level
  two, and keep `dummy_outcome` and `simulated_outcome` as the "further checks" under "Go deeper".
  `interpret` and the callback ids stay.

### D2R-P2. Three full library summaries are printed (size M)

- Where: cells `identify` (66 lines), `estimate` (68 lines), `team-estimate` (37 lines).
- Requirement: "Print only the part of a library summary that the reading needs ... Show a full
  `summary()` once on the page, and say which lines matter (rule R12)", and "Give every printed
  library word a plain meaning". The `identify` output holds `ey_regime`, `adjusting for history`,
  and a methods table the reading does not use; the estimate output holds `Out-of-fold predictions`,
  `Probability limits`, and a "Simultaneous 95% bands" block the reading mentions in one line.
- Fix: print the estimate table and the plan table of the first fit only, show the full summary once
  (the first fit), and name which lines matter. Printing less changes stored outputs, so every
  reading that quotes a number from the removed lines needs a check (`test_every_narrated_decimal`).

### D2R-P3. The team-fit refusal takes a paragraph, not a sentence (size S)

- Where: `simulated-confounding-reading`, last two paragraphs (notebook lines 1433-1443).
- Requirement: "State each refused check once, in one sentence inside the reading that needs it, and
  not in a section of its own", and the guide's rule that a tutorial does not show a refusal as a
  lesson. The paragraph gives three reasons; the live refusal text states one (a censored
  end-of-study fit has no outcome for a unit whose censoring the replay removes) and cites F13. The
  other two reasons (early readmission after the first decision, clusters) hold per
  `validation-methods.md` ("Longitudinal latent of X82 part F": no time-varying covariate after the
  first node, no cluster).
- Fix: one sentence naming the one reason that applies first, with the F13 link, and drop the other
  two.

## Verified, no finding

- Every printed number in the prose matches a stored output or the committed probe log
  (`reviews/notebook-review/probes/discharge-to-readmission/probe.log`), and the callback pins them.
- The `DataError` for a censoring between two checks ("`cleverly` refuses a patient who left
  follow-up between two checks") fires with the message the page implies (tested with one record at
  day 41).
- "`cleverly` flags the fit when more than 5% of any group sit there at a check":
  `src/cleverly/assessment.py:5290` grades a share above 0.05.
- The team fit's `evalue` and `simulated_confounding` refusals, the `dummy_outcome` and `plasmode`
  refusals for the binary end-of-study outcome, and the first fit's `plasmode` refusal for a held
  decision all fire with the reasons the page gives.
- Both programs' `placebo`, `subset`, `random_common_cause` verdicts read `descriptive`, as the page
  says, because the fits sit outside every `CalibrationScope` row (see D2R-S4 for the wording).
- "Simulation studies back the team interval only for cross-fitted fits": an in-sample fit of the
  same data reads `experimental` (row G05.in_sample licenses no Wald interval).
- Protocol fields, the shared-design link and the two reference-section names in "Where to go next"
  exist.

## Considered, not recommended

- `CollaborativeTMLEMethod`: the page has two covariates, so there is nothing to select.
- `SDR`, `SequentialGComputation`, `SequentialIPW` side by side: the guide forbids an estimator
  "only as a reference value", and nothing here teaches a distinction.
- `omitted_confounding`, `robustness_value`, `benchmark`, `contour`, `marginal_bounds`: refused on
  longitudinal fits (F16). The page already states this for the team fit; D2R-U8 covers the first.
- `plasmode`, `negative_control_outcome`, `future_treatment` on the team fit: no control column in
  the data, and plasmode refuses a binary end-of-study outcome. Do not add a column only to run them.
- `isotonic=True` and `survival_model="hazard", targeting=Targeting(algorithm="one_step")`
  (`survival.md`, "Keep the risk curve from dipping"): both run, but `isotonic_moves` is empty on
  this draw and the iterated-mean curve is already increasing. A one-sentence pointer to the user
  guide is enough; no cell.
- `bootstrap_stability` refutation: runs (0.6 s for 10 refits) and prints `descriptive` with no
  reference. It adds no reading.
- Conditional effects by `lives_alone`: the conditional-effects pages do not cover time-to-event or
  longitudinal fits (grep of `user-guide/conditional-effects.md` and the technical reference).
- `repeats=` on the team fit: the user guide marks any fit with repeats above 1 `experimental`, so
  it would weaken the team answer's label **(guess: not run)**.

## Proposed roadmap groups

One owner thread per notebook (`example-notebooks.md`, "Own one notebook"), so the groups below are
sequenced edits to one notebook, not parallel work. A whole-page rewrite triggers the guide's reader
review. Suggested order: A first (it has the only wrong claims), then B and D together (they share
the figure and `horizons` edits and one re-execution), then C.

| group | findings | size | one-line scope |
| --- | --- | --- | --- |
| A. Correct the stale claims | S1, S2, S3, S4, S5 (stamp comes free with any re-execution) | S | fix four sentences, one comment, add callback pins, re-execute once |
| B. Show the checks the page rests on | U1, U2, U4, P3 | M | weight, overlap, balance, calibration and influence plots with printed values; truncation curve; shorten the refusal paragraph |
| C. Report what the program reads | U3, U7, U8 | M | RMST and risk ratio, a "whom to offer" plan, name the refused dropout checks |
| D. Structure to the guide | P1, P2 | M | move refutation to the main path, print less library output |
| E. Cross-checks (optional, after A to D) | U5, U6 | M each | exact-time fit and DR-TMLE as "Go deeper" comparisons, only if the reading teaches a distinction |

Cross-notebook note: S5 (stale 0.2.x stamps) and the D2R-P2 pattern (full summaries) likely repeat
on other example notebooks **(guess for P2; confirm per notebook)**.
