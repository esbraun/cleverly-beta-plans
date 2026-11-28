# X122 (f) plan: a learned rule over two decisions, rev 2

## Rev 2: remediation of the plan review (`plan-f-review.md`, implement after changes)

Each finding is accepted. Where this section and the rev 1 text below differ, this section wins.

1. (blocker) Section 0's "-0.25" is wrong: it ignores navigation's path through `self_care_14`.
   The truth dict gains, by root-finding, the navigation cutoff when nobody gets telemonitoring
   (`navigation_cutoff_without_telemonitoring_with_others` / `_alone`, about -0.05), and the best
   rule's cutoffs are computed by root-finding too (not grid points). The value `ey_best_rules`
   keeps the study's grid rule. The `first-rule` lesson gets a code cell that prints the cutoffs
   it narrates; the dataset test pins them against `law._arm_values` with a fixed node-2 arm. Under
   telemonitoring for everyone navigation never helps; the cell prints that too.
2. (major) The fixed-plan fit is dropped. The `truth-check` reading compares true values only (the
   learned rules' true value against the best fixed plan's), and says the page gives no interval
   for that difference because a learned regimen is fitted alone.
3. (major) Seeds named now: data `seed=7`, `random_state=11` (the reviewer's probe draw). The
   association reading and the index row claim only the relation that holds on every one of 200
   swept draws: patients who completed both decisions look better than both would make them. No
   claim about the other paths or the ranking.
4. (major) New helper `two_decision_rules_protocol()` in `datasets/two_decisions.py`, derived from
   `longitudinal_navigation_protocol()` with `replace` (precedent `team_readmission_protocol`),
   fields matching the page's law. `example-notebooks.md` gets an exception sentence beside the
   `plots` paragraph: a learned two-node regimen is fitted with `LTMLE` directly because
   `CausalStudy` cannot declare it, so the page prints the record and no result carries its
   fingerprint. The callback calls `assert_protocol_recorded(NOTEBOOK, "protocol", protocol)` with
   no results.
5. (major) Sensitivity-table row: "none runs: every `cleverly.sensitivity` entry and `refute()`
   refuse (F16, F13, F27), and a refit without a covariate relearns the rules, so its move is not
   a benchmark of confounding. State the limit in one sentence in the conclusion." Each refused
   check is stated once on the page (refutation and the truncation curve in `assessment` only;
   the sensitivity limit in `interpret` only).
6. Node-2 figure and prints use only tracked rows whose observed navigation equals the rule's
   node-1 code, split by that arm; codes built from `result.folds` and `fold_rules`.
7. `learned_regimen_truth(result, frame)`: learners read from `result.estimator` and cloned;
   refuses `pseudo_learner=None`, a non-`LogisticRegression` outcome learner, weights, a frame
   that is not the fit's data, other columns, a row mismatch; docstring states clip, tie and
   censored-row conventions and does not say "exact" (trapezoid accurate to about 1e-5).
8. The graph is drawn from the law with every arrow, and the missing arrows are named.
9. Also edited: `docs/README.md` longitudinal row and counts, `examples/index.md` counts, a link
   from the technical entry's learned-regimen section to the page, the notebook in the
   longitudinal `docs_map` area's `see=`, and the method-evidence cell links the technical entry
   section. The refit pin is `REFIT_CELLS = ()`.
10. Word allocation (main path 2,000): title 170, plan 260, data readings 150, association 110,
    protocol and identify 330, estimate list and reading 330, truth-check 120, rules 180,
    assessment 140, interpret 170, method-evidence 120. The `rules` figure moves under Go deeper
    first if over budget. The `plan` cell quotes no numbers.
11. No study number is quoted (the draw covers). The support-row reading names the treatment and
    dropout models; the `kish` reading says why it differs from the effective-size ratio.
    `interpret` adds one sentence: to score one fixed rule, fix it and fit it as
    `DynamicRegimen(..., rule_kind="known")` on independent records.


Part (f) of X122 (EC-42 in `rows/X122/reviews/ex-coverage.md`, TR-20 in
`rows/X121/reviews/ex-treatment-rules.md` (archived; at plans commit `f3802104`)). Base: cleverly-tmle main `f1b5596c`. One PR: a new
tutorial notebook, its callback, a new simulated-data module in `cleverly.datasets` with its tests,
and the doc tables that list tutorials. No study: the page uses the law, size, folds and learners
of the registered `learned-regimen-ltmle` study, so its method-evidence row reads "the law of this
page", and no new property claim is made.

The X120 (b) thread that the scope names for the alternative home (a Go deeper section of
`discharge-to-readmission`) has closed (X120 is in the archive), and that page's two-decision part
is a team-clustered survival fit, which a learned regimen refuses (`id=`, survival outcome). So
the part ships as a new page.

## 0. What the code does (probes at `f1b5596c`, scratch scripts in `/tmp/claude-0/x122f/`)

- `LTMLE(regimens=LearnedRegimen())` (`src/cleverly/longitudinal/learned.py:131`) fits two binary
  decisions with censoring after each and an end-of-study outcome. On a 2,000-row draw of the
  study law (`tests/studies/_learned_regimen_law.py`, seed 7, fold seed 11) with the study's
  declared learners the fit takes 0.4 s, reports `ey_regimen[learned regimen]` 0.589 (95% CI 0.547
  to 0.629) and reads `supported` (row `G47`). The harness truth of its ten fold rule pairs is
  0.5537, inside the interval. Optimal pair value 0.5579; fixed plans 0.4371 (neither), 0.4586
  (second only), 0.4600 (first only), 0.2635 (both).
- `result.learned_regimen.describe()` prints the target, fold weights, each node's treated share
  by fold and the rule disagreement (0.0535 at node 1, 0.0791 at node 2 on that draw).
  `LearnedRegimenNode.gap_quantiles` holds the margin diagnostic.
- `result.assess()`: 16 rows, 0 need attention. `score_equations` passed, `support` completed
  (no truncation, minimum effective-sample-size ratio 97.1%), `nuisance_models` completed. Every
  refutation, the truncation curve and every sensitivity entry read `unavailable`: refits relearn
  the rules (F27); the bounds and E-value have no longitudinal derivation (F16); the simulated
  confounder refuses a censored end-of-study fit (F13); missingness tilt has no longitudinal
  adapter (F16).
- `sensitivity.covariate_balance(result)`, `result.diagnostics.influence()` and
  `plotting.weights` run on the fit.
- `CausalStudy` cannot declare a learned plan (`src/cleverly/study.py:5871`), so the page calls
  `LTMLE` directly; `LTMLE.fit` takes no protocol, so no fingerprint is stored on the result.
- Raw outcome rates by observed path on seed 7: both 0.360 (true fixed-plan value 0.264), neither
  0.459 (0.437), first only 0.479 (0.460), second only 0.470 (0.459). The raw rates rank "both"
  far above its true value, because who got each decision depends on readiness and the day-14
  score.
- Best rule of the law: telemonitoring where the day-14 score exceeds 0.083 without navigation
  and 0.583 after it; navigation where readiness exceeds 0.236 (living with others) or 0.326
  (living alone). Navigation alone helps above readiness -0.25, so the best first rule is shifted
  by the second decision.

## 1. Scope

Ships:

1. `docs/examples/two-decision-rules.ipynb` (stem `two-decision-rules`), title "Two decisions
   after discharge: a learned treatment rule with longitudinal TMLE" (the "<subject>: <method>"
   rule). Health-program framing: at discharge the program decides whether to offer navigation;
   at day 14 it decides whether to start home telemonitoring, using a day-14 self-care score.
   Outcome: stayed home through day 30. Rows drop out of follow-up after each decision.
2. `tests/unit/tutorial_semantics/two_decision_rules.py`, the callback.
3. `src/cleverly/datasets/two_decisions.py`:
   - `make_two_decision_rules(n=2000, *, seed=None, backend=None)`: the study law with program
     names: `readiness` (W1, uniform on -1 to 1), `lives_alone` (W2), `navigation` (A1),
     `tracked_14` (C1, 1 = still followed), `self_care_14` (L2), `telemonitoring` (A2),
     `tracked_30` (C2), `home_30` (Y). Same draw order and random stream as
     `_learned_regimen_law.draw`, so a frame equals the study's draw column for column. Returns
     `(frame, truth)` with `ey_best_rules` (optimal pair), `ey_neither`, `ey_navigation_only`,
     `ey_telemonitoring_only`, `ey_both`, the best rule's telemonitoring cutoffs by navigation arm
     and its navigation cutoffs by `lives_alone`, each by quadrature.
   - `learned_regimen_truth(result, frame, outcome_learner, pseudo_learner)`: the true stacked
     value of the rule pairs a `LearnedRegimen` fit of a draw used, mirroring
     `learned_rule_truth` (`datasets/treatment_rules.py:289`): refit each fold's backward
     Q-learning on its training rows with the caller's learners, check the refit rules equal
     `result.learned_regimen.fold_rules` on every row, integrate each fold's pair exactly and
     weight by `n_v / n`. Refuses (ValueError) a fit that is not an unweighted two-node
     `LearnedRegimen` fit of these columns, or a node-2 learner that is not a main-terms
     `LogisticRegression` (the quadrature needs a blip whose sign is affine in `self_care_14`),
     or any row mismatch.
   - Exported from `cleverly.datasets`, listed in `docs/api/datasets.md` and
     `docs/api/object-index.rst`, mapped in `tests/docs_map.py` ("two-decision data", see the new
     notebook).
4. `tests/unit/test_datasets_two_decisions.py`: the frame equals `_learned_regimen_law.draw`
   under the column map for two seeds; each truth equals the study module's
   (`law_limit()["truth"]`, `static_values()`) to 1e-10; `learned_regimen_truth` equals
   `harness(...).truth` to 1e-12 on two fits; a mutation witness (a fit whose stored fold rules
   are altered on one row) raises; the refusals.
5. Doc tables: `docs/examples/index.md` (situation table row and the toctree), the examples
   toctree caption section, `docs/development/example-notebooks.md` ("Worked examples by method
   family": the learned-rule row and the longitudinal end-of-study row; the sensitivity table gains
   a row "a learned two-node regimen (`LearnedRegimen`)": none runs, each refusal stated once in
   the conclusion), `docs/user-guide/longitudinal.md` (one sentence linking the page from the
   learned-regimen paragraph), and the method-evidence page or technical entry where it lists
   tutorials, if it does (checked by `tests.docs_impact`).
6. `tests/prose-report.md` refreshed; `EXPECTED_REFIT_CELLS`/`REFIT_CELLS` set (the page has no
   refit cell, since every refit surface refuses).

Out of scope: any change to the learned-regimen estimator or its refusals; a new study.

## 2. The page outline (main path under 2,000 words)

| landmark (heading in the page's words) | cell ids | content |
| --- | --- | --- |
| At a glance | `title` | the question, the estimate with its interval and the true value of the learned rules, and the caveat that matters most: the answer is the value of rules learned from these records, which depends on the data, and it needs no unrecorded common cause at either decision |
| The question | `plan` | the two decisions, who they apply to, the rule's value in one sentence; a `text` graph: readiness, lives_alone → navigation → self_care_14 → telemonitoring → home_30, with readiness, lives_alone and self_care_14 into home_30, and dropout after each decision. Prose: self_care_14 is changed by navigation and drives telemonitoring and the outcome, so adjusting for it as an ordinary covariate removes part of navigation's effect and leaving it out confounds telemonitoring; a method over time handles both. Why one rule per decision learned backwards: the best navigation rule depends on what telemonitoring will do (cutoffs printed in the data step) |
| The data | `setup`, `data` | imports and version; `make_two_decision_rules(n=2000, seed=...)`, columns, head, the truth dict: the best rules' value, the four fixed plans, the cutoffs |
| Why a simple comparison misleads | `association` | observed outcome rate among patients who completed each of the four paths, beside each fixed plan's true value; reading: raw rates mix the plans' effects with who got them |
| Set up the analysis | `protocol`, `identify` | `replace(longitudinal_navigation_protocol(), ...)`: strategies (the learned rules; the four fixed plans are not compared in this fit, so the strategies field holds the learned rule and the two program plans stay only if the page reports them; decision: replace with one strategy, "Navigation at discharge and telemonitoring at day 14, each by a rule learned from the records available at that decision"), versions, outcome "stayed home through day 30", intercurrent events (readmission counts as not staying home; death composite; analyze the assigned offer). Print `summary_lines()`. Say in one sentence that the direct fit does not store this record, because a study cannot declare a learned plan yet. `identify` is a markdown-plus-code cell that prints the column roles passed to `fit`, and the conditions: exchangeability at each decision given the recorded history (judgment), positivity of each decision given history (data can check: the support row), dropout depends only on recorded history (judgment), consistency and no interference (judgment), and the learned-rule condition: the rules settle to one limit and few patients sit at the margin (data can check partly: the rule disagreement and margin numbers) |
| Estimate the value of the learned rules | `estimate` | the fit with the study's learners: `outcome_learner=LogisticRegression(C=1e6, max_iter=1000)`, `pseudo_learner` = cubic polynomial least squares pipeline, logistic treatment and censoring learners, `n_folds=10`, `random_state` fixed, `n_jobs=1` where accepted. A short list explains each setting, including why `pseudo_learner` must be one fixed learner (the refusal of a cross-validated selector, in one sentence). Print the estimate, interval, support label, and the full `summary()` once with the lines that matter named |
| How close to the true value | `truth-check` | `learned_regimen_truth(result, frame, ...)`; print it beside the estimate and the best rules' value |
| Which patients the rules treat | `rules` | `result.learned_regimen.describe()` relabelled, plus per node the treated share range and disagreement, and the margin quantiles; a figure of the stitched rule assignment against readiness (node 1, by lives_alone) and against self_care_14 (node 2, by navigation arm) with the true cutoffs drawn, and the printed shares above and below each true cutoff |
| Check the fit | `assessment` | `assess()` rows that ran (score equations, support, nuisance models), read in plain words; one sentence that refutation and the truncation curve are unavailable because each refit would learn other rules |
| What we can and can't conclude | `interpret` | the answer, its conditions, the target caveat, the limit that no sensitivity analysis or refutation reads this fit yet (bounds and E-value need a derivation over time, the simulated confounder refuses dropout before an end-of-study outcome, refits relearn the rules), one simulated draw |
| How we know the method works | `method-evidence` | table: the learned rules' value → `learned-regimen-ltmle` study, "this page's law, size, folds and learners"; gap sentence: coverage rests on correct treatment and dropout models, and no study measures a law where many patients sit near the margin; link to the technical entry's learned-regimen section |
| Go deeper | | |
| ↳ Weights and balance over time | `balance`, `influence` | the two-cell lesson of the checks table: `covariate_balance(result).average(over="history")` and `plotting.weights` with printed weights; second cell the `kish` column of `influence()`. The truncation curve refuses on this fit, stated once |
| ↳ The four fixed plans | `fixed-plans` | a separate `LTMLE` fit of the four static plans with the same learners, printed beside their true values; reading: the learned rules' value is above every fixed plan's true value in this law, and this page gives no interval for a difference between the rules and a fixed plan, because a learned regimen is fitted alone (one sentence, X11 (b2)) |
| ↳ Why the first rule depends on the second | `first-rule` (markdown, maybe a short code cell printing truth cutoffs) | the best navigation cutoff with telemonitoring by the best rule (0.24 / 0.33) against the cutoff that ignores the second decision; why backward learning |
| Where to go next | `where-next` | treatment-rules (one decision), interventions (fixed rules over time via `DynamicRegimen`), longitudinal user guide, technical entry |

Decision on the failure-mode landmark: none on the main path. The association landmark carries
the page's mistake for the index row ("raw rates by the path patients took mix each plan's effect
with who got it: patients who got both look far better than both would make them"). In-sample
scoring of a rule is the failure lesson of `treatment-rules`, and the page links it in the
estimate reading.

Seeds: the data seed and `random_state` are fixed before the first execution and not searched.
If the interval misses the learned rules' truth on that draw, the reading says so and quotes the
study's coverage (0.954), not sampling luck without a sweep.

## 3. Checks (callback)

- `covers(estimate, learned truth)` and the estimate's support label `supported` (both asserted;
  the reading narrates them).
- The truth dict equals the study module's values (via the dataset test, not re-derived here).
- The record: `n_folds == 10`, treated-share ranges and disagreement printed equal the record.
- `assess()` rows: score equations passed; the unavailable rows' reasons name F27 and F16.
- The association print's four rates and each fixed-plan truth; the relation "raw rate of both
  exceeds its true value" asserted.
- Fixed-plan fit: each interval and support label as narrated.
- `REFIT_CELLS = ()`.
- `UNPRINTED_DECIMALS` only for the study numbers the method-evidence cell would quote: none (the
  cell links the study and copies no result, per the outline rule).

## 4. Tests and checks before the PR

- `ruff format`/`ruff check` on the notebook and new modules; `mypy src/cleverly/datasets`.
- `python scripts/execute_notebook.py docs/examples/two-decision-rules.ipynb`, then `--check`.
- `pytest -q tests/unit/test_documentation_runtime.py -k two-decision-rules` (fast and `-m slow`),
  `test_the_derived_refit_cells_are_the_reviewed_ones`, `tests/unit/test_documentation_links.py
  -k two-decision-rules`, `tests/unit/test_datasets_two_decisions.py`, `tests/unit/test_docs_map.py`,
  the doctests of the new module, `tests/unit/test_documentation_api.py` if it lists datasets.
- `python -m tests.prose`, judge, `--update`; `scripts/render_for_reader_review.py` and the reader
  review (new data-scientist page); `nox -s docs`; `python -m tests.docs_impact --worktree
  --body-file <body>`.

## 5. Risks

- Names against the structural equations: navigation lowers `self_care_14` by 0.8 (navigators take
  on tasks patients would otherwise do), and telemonitoring helps patients with higher self-care
  and helps less after navigation. The page states only what the law does; it does not claim
  clinical realism.
- Word budget: the `identify` conditions and the `rules` lesson are the long cells; the fixed-plan
  and first-rule lessons go under Go deeper.
- The `learned_regimen_truth` refit must reproduce cleverly's Q-learning bit for bit on the rules
  (the harness does, rule L4); the dataset test pins it against the study harness.
