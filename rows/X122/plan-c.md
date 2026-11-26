# X122 part (c) plan: sampling weights, strata and missing treatment values (rev 1)

Base: cleverly-tmle main `f1b5596c` (0.2.8). Finding EC-11 (`reviews/ex-coverage.md`). Docs-only
part: one new tutorial notebook, its callback, its probe, and the pages that list tutorials. No
code change in `src/`, no registered study.

## 0. Sources read

- `src/cleverly/datasets/synthetic.py:1465-1568` (`biased_sampling_dgp`, `sampling_probability`,
  `make_biased_sample`): population `W1, W2 ~ N(0, 1)`, `g(W) = expit(0.4 W1 - 0.3 W2)`,
  `Q(a, W) = 1 + W1 + 0.5 W2 + a (1 + 1.2 W1)`, unit Gaussian noise; kept with
  `pi(W1) = clip(expit(0.9 W1 - 0.2), 0.15, 0.9)`, `sampling_weight = 1/pi`. Truth: population
  ATE 1.0, `ate_selected` the ATE over the kept rows' covariates.
- `src/cleverly/datasets/longitudinal.py:434-484` (`make_longitudinal_weighted`): a biased sample
  of `make_longitudinal` kept with 0.3 when `W1 > 0`, else 0.9, weight `w = 1/pi`; truth is the
  population regimen means.
- `docs/technical-reference/point-treatment-tmle.md:510-610` ("Weights, strata, and clusters"):
  tilted law `dP_w`, stratum parameters, and "A fit with a declared missing treatment admits fixed
  weights, clusters and baseline strata".
- `docs/user-guide/data-design.md:18-322` (weights, `weights_estimated`, strata, known chances
  beside weights / `mechanism_law`, missing treatment and the composite indicator).
- Support rows `src/cleverly/_support_rows.py`: T06 (weighted, binary), T07 (weighted, continuous,
  `fluctuation="linear"`, in sample), T13 (strata, binary, unweighted), D10.tmle_outcome_treatment
  (missing outcome and treatment, binary), G04 (cross-fitted weighted LTMLE regimen means).
- `docs/development/example-notebooks.md` (outline, checks rule, sensitivity table, callback,
  word budget 2,000), the `survey-nonresponse` notebook and callback as the model page.

## 1. Scope

Ships `docs/examples/sampling-weights.ipynb` (title "An interview of a sample of patients:
TMLE with sampling weights"; the reviewer may propose a better "<subject>: <method>" title),
`tests/unit/tutorial_semantics/sampling_weights.py`, the probe
`reviews/notebook-review/probes/sampling-weights/` (script and logs), and the list updates in §7.

Story, in the shared navigation program: a day-30 functional-status interview is costly, so the
program interviews a sample of discharges and picks high-risk patients more often (chance 0.15 to
0.90 by discharge risk, recorded for every interviewed patient). Question: the effect of the
navigation offer on the interview score over *all* discharges. Column names: `Y` ->
`function_score`, `A` -> `transition_navigation`, `W1` -> `discharge_risk`, `W2` -> `age`,
`sampling_prob`, `sampling_weight`; plus `high_risk = discharge_risk > 0` built in the data step.

Refused or limited compositions are stated in one sentence where a reading needs them, never shown
as a refusal (example-notebooks.md "Do not show a refusal as a lesson").

Out of scope: survey design strata and finite-population corrections in the variance (cleverly has
none; the page says the standard error treats sampled rows as independent draws), clusters (linked
to `cross-fitting.ipynb`), estimated weights beyond one sentence on `weights_estimated=True`.

## 2. Theory

No new estimator. Weighted TMLE estimates the ATE under `dP_w = w dP_S / E_S[w]`, which equals
the population law because selection depends on `W1` only and `w = 1/pi(W1)` (generator
docstring). Strata: the stratum ATE `E_w[Y(1) - Y(0) | high_risk = s]`; exact truths from the law,
`1 + 1.2 E[W1 | W1 > 0] = 1 + 1.2 sqrt(2/pi) = 1.9575` and `1 - 1.2 sqrt(2/pi) = 0.0425`
(computed in the notebook from the stated equation). Missing treatment: composite indicator
`I(A = a, R_A = 1)`, identified when the offer record is missing at random given `W` and `A`.

Linear-remainder question does not arise (no new target). The outcome model `LinearRegression` on
`(A, W1, W2[, high_risk])` omits the `A x W1` term, so it is wrong; the logistic treatment model is
correct. The page says the estimate stays on target because the treatment model is right, and the
interval needs both models reasonably accurate (rate condition), stated once in a Details dropdown.

Support labels at the shown fits (checked at `f1b5596c`):

| fit | label | row |
| --- | --- | --- |
| weighted ATE, in sample, `Targeting(fluctuation="linear")` | supported | T07 |
| unweighted ATE (the failure mode) | supported | point rows |
| weighted + `strata=("high_risk",)` | experimental, every row incl. the marginal | none (T07 has no strata, T13 no weights, binary) |
| weighted + missing treatment, continuous | experimental | D10 is binary with missing outcome too |
| weighted LTMLE regimen means, 5 folds | supported | G04 |

In-sample fits throughout: a cross-fitted fit of this unbounded outcome needs `q_bounds`, which the
generator does not have, and a missing treatment refuses cross-fitting. The page says in one
sentence why out-of-fold predictions are off (parametric learners, no known score range).

Page probe (`probe.py`, 200 draws, seeds 1000-1199, n_population 8,000, the page's learners),
pre-plan run: weighted ATE coverage 0.955 (bias -0.002, SD/SE 1.00); unweighted fit covers its own
selected-sample target 0.970 and the population ATE 0/200 (bias +0.486); stratum high 0.930,
stratum low 0.965, stratified marginal 0.945; weighted missing-treatment ATE 0.955. The committed
probe reruns this at 500 draws and logs it; readings quote it as "a simulation run for this page".

## 3. Code (notebook cells)

Outline from example-notebooks.md, ids in brackets.

1. `title`: At a glance (question; weighted answer with CI; unweighted answer as a different
   question; the one caveat: selection must depend only on recorded characteristics with known
   chances, plus no hidden confounding).
2. `plan`: The question, with a `text` graph: `W -> A -> Y`, `W -> Y`, `discharge_risk -> S`
   (interviewed). Not drawn: `A -> S`, `Y -> S`, hidden causes. Prose says what each missing arrow
   assumes.
3. `setup`, `data`: imports, version; `make_biased_sample(n_population=8_000, seed=<seed>)`, rename,
   `high_risk`; print shape, columns, head, range of `sampling_prob`, sum of weights against
   `n_population`, population ATE and selected-sample ATE.
4. `association` ("Why a simple comparison misleads"): mean discharge risk in the sample against
   the weighted mean; raw difference in means.
5. `protocol`: `replace(navigation_protocol(), target_population=..., outcome=...,
   assumption_rationale=(..., sampling clause, ...))`; callback asserts `changed_fields`.
6. `identify`: `PointTreatment(outcome, treatment, adjustment=("discharge_risk", "age"),
   weights="sampling_weight")`, `ATE(reference=0)`; reading names that `sampling_prob` is not an
   adjustment column and that `weights=` sets the population.
7. `estimate`: `TMLEMethod(ModelSpec(LinearRegression(), LogisticRegression(max_iter=1000,
   random_state=s)), CrossFitting(enabled=False), Targeting(fluctuation="linear"),
   Runtime(random_state=s, n_jobs=1))`; summary; truth. Details dropdown: tilted law, interval
   condition, probe coverage.
8. `failure-mode` (own landmark "What an unweighted analysis answers", the point of the page):
   same method without `weights=`; print both with coverage of population ATE and of
   `ate_selected`; `plotting.forest(...)` with printed values.
9. `strata` (own landmark "Effects for high- and low-risk patients"): weighted fit with
   `adjustment=(..., "high_risk")`, `strata=("high_risk",)`; table of stratum rows with support
   label and the exact stratum truths; and the unweighted stratified fit's stratum rows beside them
   (the low-risk unweighted estimate is pulled up because inside that group the sample leans toward
   the boundary). Reading states the experimental label and why (no study covers weights with
   strata), that `strata=` reports subgroups and is not a survey design stratum in the variance, and
   that a stratum column must be in `adjustment`.
10. `assessment`: `full.assess()` support report (smallest chance, capped share), effective sample
    size from `result.data.weight_report()` and the summary's Weights line; outcome R^2. In-sample
    unpenalized logistic calibration slope is 1 by construction, so not printed.
11. `sensitivity` ("What if a confounder is missing?"): `robustness_value()`, `benchmark()` for each
    covariate with `omitted_confounding(benchmark=...)`, the tipping `cf_d` at `cf_y = 1` by
    bisection, contour figure with printed values. Reading per the R-rule on OVB wording; bounds
    read the weighted population.
12. `interpret`: conclusion, one-draw sentence, conditions (selection on recorded characteristics,
    known chances, no hidden confounding, consistency, no interference), what no check covers.
13. Go deeper:
    - `method-evidence` "How we know the method works": T07 study
      (`learned-weighted-point-treatment-tmle.md`, other law), `weighted-point-treatment-tmle.md`
      (binary), `stratified-point-treatment-tmle.md` (unweighted, binary), the composite study
      `composite-missing-drtmle` page for missing treatment (binary, missing outcome too),
      `cross-fitted-weighted-end-of-study-longitudinal-tmle.md`; one sentence per gap; the probe
      sentence; link to "Validation issues special to this method".
    - `refutation` "Try to break the result": `refute(full, tests=("placebo", "subset",
      "random_common_cause"))`, verdict column `descriptive`.
    - `missing-offer` "When some offer records are missing": mask the offer in the frame with a
      seeded draw `P(recorded) = expit(1.5 + 0.8 age - 0.7 offer)` in the cell (states the rule),
      fit weighted with `treatment_missingness="offer_recorded"` and
      `missingness_learner=LogisticRegression`; print estimate, label, truth, and the
      complete-record fit that drops rows without the offer for contrast only if it teaches (plan:
      no; keep one fit). Reading: assumption (record missing at random given characteristics and
      the offer), experimental label, ATT/ATC/population-intervention targets refused (one
      sentence, link data-design.md).
    - `two-decisions` "The same weights over two decisions": `make_longitudinal_weighted(n=4_000,
      seed=...)`, `LongitudinalTreatment(..., weights="w")`, `RegimeMean(regimens={"always": 1,
      "never": 0})`, `CrossFitting(n_folds=5)`, the msm-projections learners; weighted and
      unweighted means against the truth. Reading: why means, not the contrast (selection shifts
      both means alike; the study page names this).
    - A short "Known chances beside weights" paragraph in the `identify` reading or Details: weights
      here read only `discharge_risk`; a design that also declares `treatment_probabilities=` must
      pass `mechanism_law=` (link data-design.md#known-chances-beside-weights). And
      `weights_estimated=True` for weights fitted from these data (one sentence, link).
14. `where-next`.

Main-path words: target 1,800-2,000 (gated). Refutation and missing treatment and two decisions
go under Go deeper by the budget rule.

## 4. Tests

The callback asserts each narrated seeded relation: weighted CI covers 1.0; unweighted CI misses
1.0 and covers `ate_selected`; stratum truths 1.9575/0.0425 recomputed from the law by quadrature
(an independent witness of the closed form); each stratum CI covers its truth if narrated; the
weighted and unweighted low-risk estimates differ in the narrated direction; support labels equal
the narrated ones (`supported` for the main, `experimental` for strata and missing offer); the
protocol's changed fields; the missing-offer recorded share and estimate covers 1.0; weighted
regimen means closer to the truth than unweighted, with the narrated coverage. Probe numbers in
`UNPRINTED_DECIMALS` with the log path and asserted against the log. `REFIT_CELLS` from
`refit_cells()` (expected: `sensitivity`, `refutation`).

Mutation witness: the weighted-vs-unweighted gap is the nonzero witness that the weights matter;
the callback asserts it exceeds 5 standard errors.

## 5. Studies

None. Docs-only part. The page probe is a reading check, not a validation study.

## 6. Plots and assessment

No new estimator, target or option. Figures: `plotting.forest` (failure mode), the OVB contour.
Each paired with printed values.

## 7. Docs

- `docs/examples/index.md`: a row in "Find the example for your problem", the method table, the
  "One treatment, other designs" toctree after `survey-nonresponse`, "Twenty-one" -> "Twenty-two".
- `docs/development/example-notebooks.md` "Worked examples by method family": add sampling-weights
  where it fits (missing-data row for the missing treatment; new mention under ATE).
- `docs/README.md` point-treatment TMLE row of notebooks.
- `tests/docs_map.py`: add the notebook to the point-treatment `see=` and the datasets areas that
  name the generators if any.
- `docs/user-guide/data-design.md`: link the new page from the weights/strata bullets and the
  missing-treatment section.
- Roadmap: X122 stays open (other parts); no edit, or a progress note only if the roadmap lists
  parts done (it does not).
- `tests/prose-report.md` ledger refresh.

## 8. Order of work

Plan review; write and execute the notebook; callback; probe at 500 draws; reader review;
implementation review; prose, docs_impact, targeted tests, `nox -s docs`; PR when CI has a slot.

## 9. Open questions

1. Title and stem. Recommend stem `sampling-weights`, title "An interview of a sample of patients:
   TMLE with sampling weights".
2. Strata on the main path though experimental? Recommend yes, as its own landmark, since the row
   names it and the reading explains the label; the marginal answer comes from the supported
   unstratified fit.
3. Keep the two-decision lesson? Recommend yes (the row names `make_longitudinal_weighted`; G04
   supports it) under Go deeper, kept to one cell.

## Rev 2: remediation of plan-review-c.md

- F1: the unweighted failure-mode fit uses the default `Targeting()` (supported, T01.continuous);
  the page says the weighted fit uses the linear update because that is the setting the weighted
  study measured. Both stratified fits read `experimental`; the callback asserts every printed label.
- F2: Details say the estimate stays on target because the treatment model is right, that with a
  correct parametric treatment model the interval is valid or slightly wide although the outcome
  model is wrong (probe SD/SE), and that flexible learners need the rate condition.
- F3: add `point-treatment-tmle.md` (tutorial list and weights section), `user-guide/sensitivity.md`
  and `user-guide/refutation.md` tutorial tables, index "twenty-third", `docs/README.md` count; link
  the composite study by its file `observational-missing-data-dr-tmle.md`.
- F4: the robustness value's confidence-limit value and the one-sided limits read as descriptive on
  a weighted fit; the reading explains the `cf_y = 1` clip of the `discharge_risk` benchmark.
- F5: the missing-offer reading says the offer and record models are not correctly specified here
  (recording depends on the offer), and makes no double-robustness claim; probe coverage quoted.
- F6: the exact selected-population effect 1.48656 and selected-stratum effects 2.089/0.254 are
  computed in the notebook by one-dimensional quadrature over discharge risk; probe and callback
  score against them.
- F7: two-decision lesson at `n=8_000`; the "misses" reading is backed by the probe.
- F8: the plan cell says only the interviewed patients' records reach the analyst (outside survey
  firm); Where to go next points to `survey-nonresponse.ipynb` when every record is at hand.
- F9: refit-cell assertions in `check_refits`; the weights-gap witness divides by
  `sqrt(se_w^2 + se_u^2)`; calibration slope left out without the wrong reason.
- F10: "age, standardized" in the protocol and the record rule.

## Rev 3 (after implementation review)

- m7 deviation: the two-decision lesson keeps `make_longitudinal_weighted`'s generic columns (`A1, A2, W1, W2, L2, C1, C2, Y, w`). That generator's law has a yes-or-no outcome, dropout and a time-varying measure that do not match the navigation program's columns, so program names would describe variables the law does not have. The heading says the columns keep their generic names, and a code comment names each one.
- Tipping strength: bisected on the point bound (`.lower`), not the one-sided confidence limit (impl-review M1).
- Contour grid widened to `grid_bounds=(0.4, 1.0)` so the zero line and both benchmarks are drawn (accuracy A1).
