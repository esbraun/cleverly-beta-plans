# Docs review: `docs/examples/longitudinal-survival.ipynb`

Reviewed at `esbraun/cleverly-tmle` `origin/main` d30703e (package version 0.2.8). The notebook is
"Readmission when death can come first: longitudinal TMLE". Read first: `CLAUDE.md`,
`docs/development/writing-for-readers.md`, `docs/development/example-notebooks.md`,
`docs/technical-reference/index.md`, `longitudinal-tmle.md` (survival, eliminated events, refutation and
sensitivity sections), `validation-methods.md`, the callback
`tests/unit/tutorial_semantics/longitudinal_survival.py`, and the user guide pages `survival.md` and
`longitudinal.md`.

## How this was checked

- The ten code cells before the refutation section (`setup` to `failure-mode`) were **re-executed on current
  main** (package 0.2.8, one thread, about 5 s in total) and diffed against the stored outputs. They reproduce byte for byte, apart
  from the printed version line (`cleverly 0.2.4` stored, `0.2.8` now). The fast-tier tests of this notebook
  pass (`pytest tests/unit/test_documentation_runtime.py -k longitudinal-survival`: 6 passed). So no stored
  number in a non-refit cell is stale on current main.
- The refit cells (`refute-checks`, `refute-generated`) were **not** executed. Their readings are pinned by
  `check_refits` in the slow tier. I did not confirm that the slow tier is green on main. I did check their
  scope claims against `validation/_interpretation.py` and the longitudinal refutation study page.
- Every availability claim in the MISSING-USE rows was run as a cheap probe on the page's own fit
  (`effect` and `result` from the cells above, the same explicit logistic and linear learners). "Runs" means
  the call returned. It says nothing about whether the numbers are good.
- `python scripts/render_for_reader_review.py` gates pass, at **1,990 of 2,000 main-path words**. That
  matters for every fix below that adds main-path prose. `python -m tests.prose --path` gives only
  advisory long-sentence rows. No style findings are listed here.

## Methods and options the notebook uses

`CausalStudy` with `LongitudinalTreatment` (two binary decisions, one time-varying covariate, two competing
causes as a mapping, `censoring=`, and `eliminate=("death",)` in the failure-mode section);
`RegimeMean` and `RegimeContrast` (static `always` and `never` regimens, horizons 1 and 2);
`TMLEMethod` with `ModelSpec` (explicit logistic and linear learners including `pseudo_learner`),
`CrossFitting(enabled=False)` and `Runtime`; `StudyProtocol` through `longitudinal_navigation_protocol()` and
`dataclasses.replace`; `study.identify(...)`; `result.contrast(lambda ...)`; `result.assess()` with the
`support` report; the simultaneous bands (printed in the default summary only); the drop-one-covariate refit
benchmark; `refute(tests=("placebo", "subset", "random_common_cause", "bootstrap_stability"),
noise_nodes=True)`; `refute` with `dummy_outcome`, `simulated_outcome` and `plasmode` through
`MultinomialHazardOutcome`.

## Claims verified against code (no finding)

| claim | evidence |
| --- | --- |
| The method list, "six other methods cannot estimate this question" | `effect.available_methods()` returns `fit=tmle, sdr, ipsi, gcomp, ipw, parametric_gformula, 6 do not` |
| Five checks do not run on this fit: negative control, future treatment, E-value, omitted-variable bound, simulated confounding | `result.assess().to_frame()` rows `omitted_confounding`, `robustness_value`, `benchmark`, `simulated_confounding`, `evalue` are `unavailable` and `refute` needs an estimand; `refute.py:1313` refuses a negative control on a survival fit (roadmap X82); `evalue.py:605-650` admits only a baseline-held `TimeToEvent` fit |
| Drop-one-covariate refits are the sensitivity analysis this fit kind gets | `example-notebooks.md` sensitivity table, row "longitudinal TMLE, with or without a time-to-event outcome" |
| The learners are consistent with the simulation's offer and enrollment models | `datasets/longitudinal.py:782-870`: `A1`, `A2`, `C1`, `C2` are logistic in the recorded history |
| "In the simulation all three raise the risk of an event" | `datasets/longitudinal.py:505-510`: age 0.3, readiness -0.2 (so less ready is riskier), needs 0.4 |
| Merged-event truth equals the page's competing truth | `survival_truth` equals the sum of the two `competing_truth` values (the callback asserts it); the survival study uses `make_longitudinal_survival` with the same hazards |
| The refutation scope sentence (one event type, 1,000 patients, five folds, plain logistic models) | `method-evidence/refuter-calibration-longitudinal.md` "What was tested", cell L1; `_interpretation.py:891-897` |
| Generated outcomes print `descriptive` below 400 refits, and the plasmode passes at 400 | `refute.py:195-199` (`DEFAULT_OUTCOME_REPLICATES`); probe log line 10; `validation-methods.md` "The longitudinal plasmode" |
| The "Kish 50, coverage loss below 0.001" comment in `failure-mode` | re-ran the eliminated fit with warnings on: Kish 50, relative SD 0.140, loss -0.000 |
| The always and never groups (938, 671), the 78.8% effective-size share, and no truncated cells | `result.diagnostics.support()`; `truncation_curve` at bound 0.01 shows 0 truncated cells |
| `eliminate=` treats a death as censoring in its period, after leaving the plan and before readmission | `user-guide/survival.md` "Ask what the risk would be had the other event been prevented" |

## Findings

Kinds: STALE (a statement that is wrong or out of date, or a page that departs from the current guide),
MISSING-USE (a shipped feature the scenario calls for that the page does not use), MISSING-PAGE (a section
or link `example-notebooks.md` requires that is absent or misplaced). Size: S under about 2 hours, M about
half a day, L more. "Confirmed" means I checked it in code or by running it. "Guess" marks a judgment.

### STALE

| id | where | evidence | fix | size |
| --- | --- | --- | --- | --- |
| LS-S1 | cell `setup` output, and the stamp in the notebook metadata | The stored line is `cleverly 0.2.4`, and the stamp records `cleverly_version` 0.2.4, commit 86df2e5 and `cleverly_worktree_clean: false`. The package is 0.2.8. Confirmed by re-execution: no other non-refit output moved. All 22 notebooks carry a version from 0.2.3 to 0.2.6, so this is cross-cutting. Guess: no gate compares the printed version, since the fast tier passes. | Re-execute with `scripts/execute_notebook.py` at the next edit of this notebook, so the stamp names a clean commit and the current version. Fold it into the structure row below. A release-time re-execution of every notebook is a separate cross-notebook question. | S |
| LS-S2 | cell `estimate` stored warning, and cell `estimate-reading` | The stored `SparseInfluenceWarning` (from `inference/sparse.py:407` and `:414`) tells the reader to "Refit with n_bootstrap=199, bootstrap_interval='bca'". The page fits through `TMLEMethod`, whose `Inference` takes `n_bootstrap` but no `bootstrap_interval` (probe: `TypeError ... unexpected keyword argument 'bootstrap_interval'`). `user-guide/longitudinal.md` "Bootstrap for sparse regimens" says "The `CausalStudy.estimate` route does not accept `bootstrap_interval`", which is only on `LTMLE` and `SDR` (`longitudinal/estimator.py:5250`). The reading says only "Treat that interval as approximate" and never gives the reader a remedy the page can run. `Inference(n_bootstrap=20)` runs here in 1.6 s, so 199 is about 16 s and fits the 60-second cell rule. Confirmed. | Two parts. Code: make the warning name a call that works on the route it fired on, or let `Inference` take the interval. Page: refit once with the percentile bootstrap through `Inference(n_bootstrap=199)` and read the flagged `always, death @ t=1` row, or say in one sentence that BCa needs `LTMLE(...)`. The percentile interval carries the fit's support label, so say what it prints. | M |
| LS-S3 | cell `refute-limits` | The cell says the E-value, the bound, "and simulated confounding ... have no derivation yet for an event outcome with two decisions". For simulated confounding the refusal is an implementation gap in the replay, not a missing derivation: the ledger row reads "replays a survival or competing-risk fit whose treatment is one baseline decision held over every node ... docs/roadmap.md F13 tracks it" (`sensitivity/_simulated_confounding_longitudinal.py:50-69`). The E-value and the bound are F16. The cell links the roadmap page with no item. The `refute` negative-control refusal is X82. Confirmed. | State each refusal with its own reason and link the roadmap items F16, F13 and X82 by anchor, as `example-notebooks.md` does. Fold into LS-P2, because the cell goes away there. | S |
| LS-S4 | cell `where-next` | "A program that compares many navigation schedules can summarize them with one trend line ... [MSM projections](msm-projections.ipynb) shows how." That notebook is a point-treatment page: three one-time contact schedules (its cell 0). `example-notebooks.md` says "No tutorial fits a longitudinal projection". The reader who follows the link finds no over-time example. Guess: whether a competing-risk fit can be projected at all is not stated on the pages I read. | Reword so the link is honest ("the same idea for one decision"), and point to `user-guide/longitudinal.md` "Longitudinal MSM projections" for the over-time form. Fold into LS-P3. | S |
| LS-S5 | incoming links to this page | The page is titled "Readmission when death can come first". Other pages call it "Time-to-event outcomes" or "the time-to-event example/page/tutorial": `technical-reference/longitudinal-tmle.md:44` and `:261`, `discharge-to-readmission.ipynb:1683`, `sequential-pricing.ipynb:1410`, `survey-nonresponse.ipynb:1396`, `msm-projections.ipynb:1545`, `examples/index.md:60`, `:93`, `:118`, `references.md:1912`. `user-guide/survival.md` is itself titled "Time-to-event outcomes", so the technical reference sends the reader to a page of another name that collides with a real page. Confirmed by grep. | Use the index title in the notebook cells (markdown edits that leave the stamp alone, per "Own one notebook"), the technical reference and `index.md`. | S |
| LS-S6 | cell `estimate-reading`, Details dropdown | "When the outcome models are wrong and those models are right, the standard error can be too large" names no antecedent for "those models". The intended claim is that the influence-curve standard error is conservative when the outcome models are wrong and the offer and enrollment models are right. Guess: that is the intended reading. | Name the models in the sentence. | S |

### MISSING-USE

| id | where | evidence | fix | size |
| --- | --- | --- | --- | --- |
| LS-U1 | cells `contrasts` and `refute-fit` | The headline difference (+2.2 per 100) comes from `result.contrast(lambda psi: psi[0] - psi[1], ...)`, and that estimate carries support `experimental` ("Row G13.in_sample licenses no derived estimate", `result.contrast(...).support`). A `RegimeContrast` fit gives the same numbers (0.0223, SE 0.0181; the page's own cell `refute-fit` prints both) with support `supported`. The page builds the supported route only later, as a second fit "so `refute` can read it", and never says what label the headline carries. Confirmed by probe. The event-free combinations still need `result.contrast`, because no `RegimeContrast` row holds them. | Fit `RegimeContrast` first and print its `support` column, take the day-30 and day-60 differences for readmission and death from it, and keep `result.contrast` for the event-free rows only. `refute-fit` and its "the two lines match" reading then go away. Say in one sentence which rows are `supported` and which are `experimental`. The callback reads `differences`, so it changes. | M |
| LS-U2 | section "Check the weights behind the estimate" | `association` shows the imbalance (mean age 0.140 against -0.127 by first offer) and nothing shows whether the fit's weights remove it. `covariate_balance(result)` (`cleverly.sensitivity`, `longitudinal-tmle.md` "Covariate balance over time") runs on this fit and prints the before and after: first-offer age 0.269 to 0.000, readiness -0.384 to 0.002, day-31 needs 0.613 to -0.012, and the censoring rows. Only `plots.ipynb` uses it. The outline's "Check the fit" row asks for "the overlap check and the model checks". Confirmed by probe. | Print the `summary()` of `covariate_balance(result)` (about 12 lines, or filter to the confounding block) in `assessment` and read it in two sentences. | S |
| LS-U3 | cell `assessment` | The page prints the ledger rows `score_equations passed`, `support completed` and `nuisance_models completed` and reads only the first two. `assessment.report("nuisance_models")` runs and holds AUC, Brier, log loss and the calibration slope for the treatment and censoring models at each node (treatment slope 1.00 with SE 0.07 at node 1; 16 loss rows). The reading says the numbers "cannot show those models are right", which is the caveat these rows speak to. These are in-sample, so say that. Confirmed by probe. | Add the calibration slopes of the two mechanism models to the printed rows, one sentence of reading. | S |
| LS-U4 | new analysis after the estimate, or under "Go deeper" | The scenario says needs drive the day-31 offer, yet the page compares only the two extremes. A rule "offer on day 31 only to patients with identified needs above zero" is the natural policy question. `DynamicRegimen(..., rule_kind="known")` inside `RegimeContrast` runs on this fit in 0.3 s and prints `supported` (readmission +1.8 per 100 at day 60, SE 0.018; deaths -13.0). `user-guide/longitudinal.md` "Declare a dynamic rule" documents it, and `sequential-offers`, `sequential-pricing` and `weekly-outcomes` use `DynamicRegimen`, but no survival tutorial does. Confirmed by probe. Guess on value: high, since it is the question a health plan can act on. | Add the rule beside `always` and `never` in the contrast fit (LS-U1) and read it. A rule that reads a covariate has a known-rule caveat the page states in one sentence ("a rule written by hand, not learned from these data"). Updates the callback and the protocol's `treatment_strategies` field. | M |
| LS-U5 | new analysis under "Go deeper" | `IPSI` takes survival and competing-risk outcomes (`longitudinal-tmle.md` "IPSI compositions": survival horizons and one cause at a time). "What if the odds of an offer doubled?" is a question the plan can act on when it cannot offer to everyone. `IncrementalEffect([Incremental(1.0), Incremental(2.0)], reference="natural course", horizons=(1, 2))` with `IPSIMethod` runs on this fit and prints `experimental` (day-60 readmission +0.1 per 100, deaths -2.0 per 100). `weekly-outcomes.ipynb` shows `IPSI` on a repeated outcome only. Confirmed by probe. Guess on value: medium, and the `experimental` label has to be explained. | Optional second analysis, only if LS-U4 leaves word budget. Needs its own refutation sentence, and the page states the label. | M |
| LS-U6 | cell `estimate`, reading "On real data ... use flexible learners with the default cross-fitting" | The page recommends flexible learners and the default cross-fitting and shows neither. A cross-fitted fit (10 folds, `CrossFitting()` default) with a shallow boosted outcome learner (`HistGradientBoostingClassifier(max_depth=2, max_iter=60, early_stopping=False)`) and the same logistic mechanisms runs in 11 s on this fit, and all eight rows print `supported` (`G13.cross_fitted`). The logistic cross-fitted fit takes 0.6 s and also prints `supported`. Confirmed by probe. Guess: respect the `example-notebooks.md` rule that a boosted treatment learner below 10,000 rows is not passed bare, so put the booster on the outcome only, as probed. | Add one cross-fitted fit as a robustness read, compared on the day-60 readmission difference. Not a refit cell, so it runs in the fast tier within the 60-second budget. | M |
| LS-U7 | cell `data`, own-data comment | The comment tells the reader to load a wide frame with `enrolled_p1`-style columns. Claims data usually arrive one row per patient and period. `LongPanel` and `LongitudinalData.from_long_panel` read that layout (`longitudinal-tmle.md` "Long-panel input"; `user-guide/longitudinal.md` "Read a long panel"), `sequential-offers.ipynb` uses it, and `eliminate=` works on `LongPanel`. This page names neither. Confirmed. | One sentence and a link to `sequential-offers.ipynb` in the own-data comment. No code change. | S |
| LS-U8 | optional readouts | These run on the fit and may help a manager's reading, but none changes the conclusion. `result.plot(cause="readmission")` draws the two-point curve, difference panel and numbers following; with two horizons it is thin. `result.ratio(...)` gives the death risk ratio at day 60 (0.34, 0.27 to 0.43, `experimental`). `result.rmtl("always", 2, "readmission", versus="never")` and `rmst(...)` run (`experimental`). `result.incidence_total()` gives the joint standard error that the page rebuilds by hand for event-free survival. `result.diagnostics.truncation_curve(bounds=(0.01, 0.05, 0.1))` runs in 0.2 s: day-60 readmission moves at most 0.0024 (no cell truncated at 0.01 or 0.02). The ledger itself names the truncation curve as the call for sensitivity to the cumulative bound. Guess: the checks rule in `example-notebooks.md` keeps the truncation curve on `point-treatment-tmle`, and none of these meets "the check's reading changes the conclusion". `result.curve(scale="survival")` refuses with two causes (`CapabilityError`), as documented. | Do not add as a group. Pick `incidence_total()` or `ratio()` only if a reader review asks for it. | S |

### MISSING-PAGE

| id | where | evidence | fix | size |
| --- | --- | --- | --- | --- |
| LS-P1 | headings "Try to break the result" and "Go deeper" | The outline puts "Try to break the result" on the main path, before "What we can and can't conclude". Here it is a level-three heading under "Go deeper", after `interpret`, so the conclusion is written before the checks run. Moving the refutation cells puts words on the main path: `refutation-heading` 96, `refute-fit-reading` 14, `refute-checks-reading` 141 gives 251, so 1,990 becomes 2,241 against a gate of 2,000. Adding the generated-outcome cells (138 and 72) gives 2,451. This page is not on the 2,600-word list in `scripts/render_for_reader_review.py:33-36` and the guide, though it carries two analyses (competing events and `eliminate=`). The fixes LS-U1 to LS-U6 add more. Confirmed by word count. Guess: this is a decision for Eric (add the page to the 2,600 list, or cut prose, or keep refutation under "Go deeper" and amend the outline for survival pages). | Move the cells above `interpret` as a level-two landmark and mention the checks in the conclusion, or record why not. Needs the budget decision first. Callback reads cells by id, so no callback change. | L |
| LS-P2 | cell `refute-limits` | `example-notebooks.md` says to state each refused check once, in one sentence inside the reading that needs it, "and not in a section of its own". This page has a level-three section "Checks that do not apply to this fit" of 162 words, and the sensitivity reading already says the bound is unavailable for two decisions. The same caveat appears twice (rule R10). Confirmed. | Fold the E-value, bound and simulated-confounding sentences into the sensitivity reading and the negative-control sentence into the refutation reading, each with its roadmap item (LS-S3). Frees about 160 words for LS-P1. | S |
| LS-P3 | cell `where-next` | The outline asks for "the next tutorial and the related reference entries". The cell names only the MSM page (LS-S4) and the index. It omits `separable-effects.ipynb` (the other competing-event page, where the question is the treatment's two parts and the page's own conclusion says separating the paths "needs another question"), `discharge-to-readmission.ipynb` (readmission by day 30, 60 and 90 and cross-fitted TMLE), `sequential-offers.ipynb` (the long panel, g-computation and `DynamicRegimen`), `plots.ipynb` (the figures), and the reference entries `technical-reference/longitudinal-tmle.md` ("Survival and competing risks", "Eliminated competing events") and `user-guide/survival.md`. Confirmed. | Rewrite in two or three sentences with file links and section names in words (rule R14). | S |
| LS-P4 | cells `method-evidence` and `failure-reading` | The outline wants one row per fit with its study and whether the study uses the page's law, one sentence for each uncovered part, and one sentence on the page's own simulations. The cell is a paragraph of two studies. It omits the registered study of the `eliminate=` fit, `method-evidence/eliminated-competing-events.md`. Its rows are `supported` for `LTMLE` on two binary decisions in sample and with two folds, so the page's `eliminated` risk rows print `supported` (probe) and its contrast prints `experimental`. The study uses saturated learners at n = 16,000, not this page's logistic models at 4,000 (`user-guide/survival.md` "Details: where eliminate= works"). The failure reading never gives the label. The probe sentence ("a simulation we ran for this page ... is not a simulation study that validates the method") appears only in two dropdowns. Confirmed. | Turn `method-evidence` into the two-row table, add the `eliminate=` study, name the n and learner gap, and state the label in `failure-reading`. | S |

## Counts

STALE 6, MISSING-USE 8, MISSING-PAGE 4. Total 18 (S 12, M 5, L 1). Everything is confirmed except the judgment
calls marked "guess" (LS-S1 gate, LS-S4 MSM scope, LS-S6 intended reading, LS-U4 and LS-U5 value, LS-U6
learner choice, LS-U8, LS-P1 budget).

## Suggested roadmap grouping

1. **Bring `longitudinal-survival` to the outline and correct its stale statements** (LS-P1 to P4, S1, S3,
   S4, S5, S6): one row, markdown and structure edits, one re-execution, one stamp. Needs Eric's call on the
   word budget (LS-P1) before anything else is added.
2. **Headline on the supported route, and the missing checks of the fit** (LS-U1, U2, U3, S2 page part,
   U7): small code-cell edits in the same pass as group 1, so the page is edited once. Owns the callback change
   for `differences`.
3. **Two further analyses the scenario calls for** (LS-U4 dynamic rule, LS-U6 cross-fitted fit, LS-U5
   `IPSI` last): only if group 1's budget decision gives room. LS-U4 first, since it is the actionable policy.
4. **Code row, not a docs row** (LS-S2 code part): the `SparseInfluenceWarning` text on
   `inference/sparse.py:407` and `:414` names a keyword the `TMLEMethod` route cannot take. Any tutorial that
   fits through `CausalStudy` and hits a sparse row prints the same advice.
5. **Cross-notebook** (LS-S1, LS-S5): all 22 notebooks print an old version and the same link-name drift is
   probably elsewhere. One sweep, no analysis change.

## Watch list (accurate today, likely to move)

- `refute-limits` and the sensitivity reading say the bound, the E-value and simulated confounding refuse
  this fit. F16, F13 and F34 own those stops. When one lands, this page gains a check and the sentence
  becomes wrong. The callback does not pin it.
- `method-evidence` says "no study fits those models from data". The cross-fitted competing-risk study
  (`method-evidence/cross-fitted-competing-risk-longitudinal-tmle.md`) adds a flexible-tree pair, and the
  `G13.cross_fitted` support rows cover cross-fitted fits. Re-read both pages when LS-U6 lands.
- The `plasmode` 400-refit claim ("a verdict backed by exact theory") rests on the committed probe log from
  an earlier build. If `refute` verdict rules move (Fix-3 is regenerating refuter studies), rerun the probe.
- The 78.8% effective-size ratio and the 671 never-followers are pinned by `check`, so a fit change fails the
  fast tier, not the prose.

## Considered and not recommended

- `SDRMethod` and `GComputationMethod`. Both fit this question (SDR day-60 readmission 0.2505 and 0.2284 against
  0.2508 and 0.2285 for `LTMLE`; g-computation 0.2508 and 0.2327) and print `experimental`. Adding an
  estimator only as a reference value is ruled out by "Comparisons" in `example-notebooks.md`, and
  `sequential-offers` already shows g-computation next to TMLE.
- `IPWMethod` and `ParametricGFormulaMethod`. Both refuse the `ModelSpec` as written (IPW takes no outcome
  learner; the g-formula needs `covariate_learner=` or `hazard_learner=`).
- `survival_model="hazard"` and `isotonic=True`. Guess: not called for with two horizons, where monotonicity
  has nothing to fix. I did not run it.
- `LearnedRegimen`. It refuses a survival or competing-risk outcome (`longitudinal-tmle.md` "Learned
  regimens", X11 (b2)).
- `TimeToEvent` and `ContinuousSurvivalTMLE`. Both need one baseline treatment or exact event times;
  `TimeToEvent` refuses `time_varying=` and this page has two decisions with a covariate between them.
- `Separable`. It has its own page (`separable-effects.ipynb`) and needs a treatment with two parts.
- `negative_control_outcome` and `future_treatment`. The first is refused (`refute.py:1313`, X82). The second
  needs a pre-treatment measure outside the declared history, and the page's only candidate, `identified_needs`,
  is inside it.
- `bootstrap_measurement_error`. Runs on any fit, but the page has no declared measurement problem to
  stress.
