# Docs review: `docs/examples/cross-fitting.ipynb`

Reviewed at `esbraun/cleverly-tmle` `origin/main` d30703e (package version 0.2.8). The notebook is the
"Flexible models and shared teams: cross-validated TMLE" example. Read first: `CLAUDE.md`,
`docs/development/writing-for-readers.md`, `docs/development/example-notebooks.md`,
`docs/technical-reference/index.md`, `cv-tmle.md`, `inference.md`, `validation-methods.md`, the callback
`tests/unit/tutorial_semantics/cross_fitting.py`, and the user guide page `methods-learners.md`.

## How this was checked

- Every code cell was compared with the code by name, and the eight cells that are not refit cells were
  **re-executed on current main** (`OMP_NUM_THREADS=1`, 4 cores, about 15 s in total) and diffed against the
  stored outputs. All eight reproduce the stored text byte for byte, apart from the printed version line
  (`cleverly 0.2.4` stored, `0.2.8` now). So no stored number is stale on current main.
- The two refit cells (`fold-check`, `team-plasmode`) were **not** executed. Their readings are pinned by
  `check_refits` in the slow tier. I did not confirm that the slow tier is green on main.
- Availability claims in the MISSING-USE rows were run as cheap probes with a linear outcome learner and a
  logistic treatment learner on the same two datasets (`navigation_data`, `make_clustered`). They say a call runs. They
  say nothing about boosted-model numbers.
- `python scripts/render_for_reader_review.py` gates pass (1,805 of 2,000 main-path words, no step numbers,
  no bold openers). The prose test gives only advisory long-sentence rows. No style findings are listed here.

## Methods and options the notebook uses

`TMLEMethod` with `CrossFitting(n_folds=5)`, `CrossFitting(enabled=False)` and `CrossFitting(n_folds=5, repeats=3)`;
`Targeting(q_bounds=(0.0, 1.0))`; `ModelSpec` with explicit `HistGradientBoosting*` and `LogisticRegression` learners;
`Runtime`; `PointTreatment(cluster=...)`; `ATE(reference=0)`; `StudyProtocol` through `navigation_protocol()` and
`dataclasses.replace`; `result.assess()` with the `support`, `nuisance_models` and `score_equations` reports;
`result.diagnostics.support()` and `.run_all().report("nuisance_models").repeat_spread_frame()`;
`result.sensitivity.elements()` and `.robustness_value()`; `refute(tests=("random_common_cause", "subset"),
seed_spread=True, n_replicates=5)`; `refute(tests=("plasmode",), simulated_outcome=BernoulliAdjustmentOutcome(...),
n_replicates=400)`; `plotting.repeats`; `result.split_plan`; `result.summary().note(...)`.

## Claims verified against code (no finding)

| claim | evidence |
| --- | --- |
| Default cap `[0.0114, 0.9886]` is `5 / (sqrt(n) ln n)` at n = 3,000 | `estimators/tmle.py:1172` docstring; the header prints it |
| A cross-fitted continuous outcome needs `q_bounds`, and the in-sample fit needs none | probe: `CapabilityError` with `q_bounds=None` and `CrossFitting(n_folds=5)`; `CrossFitting(enabled=False)` runs; docstring at `methods.py:635` |
| A binary outcome needs no `q_bounds` | `methods.py:635` docstring: refused on a binary outcome |
| `refute` defaults to 20 replicates for `placebo`, `subset` and `random_common_cause` ("5 instead of 20") | `validation/refute.py:206`, `:210` |
| Teams: normal reference at 40 or more, t at 3 to 39, experimental below 10, point estimate only below 3 | `inference.md` "Few clusters"; `MINIMUM_T_REFERENCE_CLUSTERS` |
| The plasmode adds a team effect only for a continuous outcome | `cluster_sd` exists on the two continuous outcome declarations and not on `BernoulliAdjustmentOutcome` (`validation/outcome_processes.py:245`, `:368`, `:527-562`) |
| The doubly robust nu^2 reads low when the treatment model has error | `validation-methods.md:852-853` |
| Every cited registered coverage (0.5225, 0.945, 0.9475, 0.84125) and every probe number | `_assert_unprinted_sources` in the callback, which runs in the fast tier |

## Findings

Kinds: STALE (a statement that is wrong or out of date), MISSING-USE (a shipped feature the scenario calls for
that the page does not use), MISSING-PAGE (something `example-notebooks.md` requires that is absent).
Size: S under about 2 hours, M about half a day, L more. "Confirmed" means I checked it in code or by running
it. "Guess" marks a judgment.

### STALE

| id | where | evidence | fix | size |
| --- | --- | --- | --- | --- |
| XF-S1 | cell `setup` output, and the stamp in the notebook metadata | The stored line is `cleverly 0.2.4`. The stamp records `cleverly_version` 0.2.4, commit 86df2e5 and `cleverly_worktree_clean: false`. The package is 0.2.8 (`src/cleverly/_version.py`). Confirmed by re-execution: no other non-refit output moved. | Re-execute with `scripts/execute_notebook.py` at the next edit of this notebook so the stamp names a clean commit and 0.2.8. No prose change. Fold into XF-P1 to XF-P3 rather than a separate pass. | S |
| XF-S2 | cell `method-evidence` | The cell says "No study uses this page's boosted models or five folds". The clustered study uses five grouped folds (`method-evidence/clustered-point-treatment-cv-tmle.md`, "What was compared") and the repeated study uses five folds with three draws (`repeated-cross-fitting.md`, "What was tested"). The cell also says "Two simulation studies" while the page relies on four: the repeated study is cited only in `repeated-folds-reading`, and the few-cluster floor study (`few-cluster-floor-tmle.md`) backs the t-reference rule that `team-clusters-reading` states. Confirmed. | Rewrite the gap sentence to name what is really uncovered (boosted learners, 3,000 rows, teams of 15, and the fold count of the first fit only where true). List the repeated and few-cluster studies in the same cell, one line each. | S |
| XF-S3 | incoming references | `point-treatment-tmle.ipynb` line 1504 and `collaborative-tmle.ipynb` line 1110 call this page "the grouped-patients example". `randomized-pilot.ipynb` line 834 calls it "the shared-teams example". The index title is "flexible models and shared teams". `technical-reference/cv-tmle.md:34` says the tutorial only "measures what an in-sample interval costs under a flexible learner", but it also covers teams, repeated splits and a plasmode check. Confirmed. | Use the index title in the three notebooks (a markdown edit that leaves the stamp alone, per `example-notebooks.md` "Own one notebook"). Widen the sentence in `cv-tmle.md`. | S |

### MISSING-USE

| id | where | evidence | fix | size |
| --- | --- | --- | --- | --- |
| XF-U1 | cell `fold-check` | `DEFAULT_TESTS` is `placebo`, `random_common_cause`, `subset` (`validation/refute.py:193`). The page runs the last two and sends the reader to `point-treatment-tmle.ipynb` for the shuffled offer, which that page runs on a simpler fit. A flexible treatment model is where a shuffled offer is most likely to find a spurious effect. Probe: `placebo` runs on a cross-fitted fit (refuted mean -0.002 against 0.128, verdict descriptive). Confirmed that it runs. Guess: five refits add about 15 s on the boosted fit, so the 5-minute refit budget holds. | Add `placebo` to the `tests` tuple at `n_replicates=5`, one sentence of reading. Update `REFIT_CELLS` and `check_refits` only if the cell id changes. | S |
| XF-U2 | after cell `team-clusters` | The team fit gets only a plasmode check. The page itself says "Declaring teams fixes the interval, not confounding". On that fit these all run: `clustered.assess()` (no attention rows, effective sample size 0.83 and 0.88), `clustered.sensitivity.robustness_value()` (rv 0.115, rva 0.072), and `refute(clustered, tests=("placebo", "random_common_cause", "subset"), n_replicates=5)`. The omitted-variable bound sums its curve within clusters (`sensitivity/omitted_variable.py:1832`; `validation-methods.md` "Reference distribution"). Confirmed by probe on logistic learners. The `example-notebooks.md` sensitivity table has no row for a clustered fit, so a reader gets no rule. | Add one short cell on the team fit that prints the overlap rows and the robustness value, with a two-sentence reading. Add a clustered-fit row to the sensitivity table in `example-notebooks.md` in the same change. Decide whether the shuffled offer on the team fit is worth a refit cell. | M |
| XF-U3 | section "Check the fit" | The reading is about overlap and treatment-model calibration, and the page draws nothing for either. Probe: `plotting.overlap(result)`, `plotting.calibration(result)` and `plotting.balance(result)` all run on a cross-fitted fit. The printed companions already exist (smallest probability, effective sample size, calibration slope), so `test_every_published_figure_has_a_non_image_companion` is met. An overlap figure of the in-sample and out-of-fold probabilities would show the effect the reading describes in words ("overfit probabilities near each patient's actual offer"). `plots.ipynb` owns the full tour. `plotting.weights` is longitudinal-only and refuses. | Add the overlap figure for both fits and the calibration figure for the out-of-fold fit. One sentence of reading each. The 2,000-word main-path budget is nearly spent (see XF-P3). | S |
| XF-U4 | sections "Estimate the effect" and "Why predicting on the training rows misleads" | The page names costs by hand ("about five seconds", "over half an hour") and never says what `CrossFitting()` does by default (10 outer folds, and a Super Learner with 5 inner folds when no learners are passed; `methods-learners.md` "Two fold layers" and `cv-tmle.md` "What this solves"). The reader who drops the explicit learners gets 30 to 120 s per fit. `IdentifiedEffect.planned_fits(method=...)` (`study.py:6597`) counts the fits before running: probe on this page's repeated fit prints 30 fits. `diagnostics.planned_refits` does the same for `refute`. `SuperLearner` and `learner_folds` appear nowhere. Confirmed. | Add `print(effect.planned_fits(method=...).total_fits)` before the repeated-splits cell and one comment in the estimate cell saying what the defaults are and how to get them. Keep the explicit learners. | S |
| XF-U5 | cell `team-clusters` | `Inference(n_bootstrap=100, bootstrap_resampling="cluster")` gives an independent cross-check of the team-level standard error. Probe: 4 s, bootstrap SE 0.029 against 0.030 from the cluster sums, labelled experimental because no study covers it (`inference.md` "Few clusters" table). Guess on value: optional, since the page already has a registered study and a plasmode check for this SE. | Optional. If added, say in the reading that cleverly marks it experimental. | S |
| XF-U6 | section "Where to go next" | `cv-tmle.md` "Variations" lists CV-TMLE shapes that change the estimator and have registered studies: `fold_evaluation=True` (`fold-evaluated-point-treatment-cv-tmle.md`) and `targeting_scheme="fold"` (`fold-targeted-point-treatment-cv-tmle.md`). Both run on the team fit (probe: SE 0.0299 and 0.0297 against 0.0301). The page names neither. Guess: a link and one sentence is enough, because a code comparison would break the "comparison only when it teaches a distinction" rule in `example-notebooks.md`. | One sentence and a link to `cv-tmle.md` "Variations" in "Where to go next". | S |

### MISSING-PAGE

| id | where | evidence | fix | size |
| --- | --- | --- | --- | --- |
| XF-P1 | cell `interpret` | `example-notebooks.md` ("The page outline", the `interpret` row, and "Rules for markdown cells") requires saying once, in the conclusion, that the page shows one simulated draw. No markdown cell of this notebook says it (searched for draw, sample and simulated). `point-treatment-tmle.ipynb` `interpret` has the sentence. Confirmed. | Add the sentence from `point-treatment-tmle.ipynb` to `interpret`, adapted to this page. | S |
| XF-P2 | whole page | The outline requires the landmark "Why a simple comparison misleads" and a cell id `association`. This page has neither. The naive difference (0.185 against the true 0.163) and its cause sit inside the `data` cell and `data-reading`. `point-treatment-tmle.ipynb` has `association-heading`, `association`, `association-reading`. Confirmed. | Split the naive-comparison lines out of `data` into an `association` cell with its own heading and reading. The callback reads no `association` id, so only the stamp moves. | S |
| XF-P3 | headings "Try to break the result" and "Go deeper" | The outline puts "Try to break the result" on the main path, before the conclusion. Here it is a level-three heading under "Go deeper", after `interpret`, so the conclusion is written before the refutation checks run. Moving the two cells (87 and 131 words outside the dropdown) puts the main path at about 2,023 words against the 2,000 gate. Adding XF-U1 to XF-U4 adds more. Confirmed by word count. Guess: this is a decision for Eric (raise `--budget` for this page, as the guide does for four other pages, or cut prose). | Move `refutation-heading` to `refutation-reading` above `interpret` as a level-two landmark, mention the checks in the conclusion, and trim or raise the budget. | M |
| XF-P4 | cell `method-evidence`, cell `team-clusters-reading` | `example-notebooks.md` ("How we know the method works") says not to copy study results, cell names or citations into the notebook, to list each fit with its study and whether the study uses the page's law, and to add one sentence that says a probe script under `reviews/notebook-review/probes/` checks a reading and does not validate the method. This page quotes 52%, 94.5%, 84% and 95% in the prose, and 0.84125 and 0.9475 in a dropdown. The callback pins all of them (`_assert_unprinted_sources`), so none can go stale silently. The probe sentence appears in dropdowns only. Confirmed. Guess: pinned numbers are a lower risk than the rule assumes, so Eric may prefer to accept them. | Either replace the numbers with links and move the probe sentence into `method-evidence`, or record the numbers as accepted, pinned exceptions. Do it with XF-S2. | S |
| XF-P5 | cell `sensitivity-reading` | The reading says a confounder that explained all the score's remaining variation would erase the effect "with a weight-side strength of about 0.23". No cell prints it. The callback derives it (`_check_robustness`, a sign change of `omitted_confounding(cf_y=1.0, cf_d=0.22 or 0.24)`) and lists `"0.23"` in `UNPRINTED_DECIMALS` with that reason. The rules reserve that mapping for repeated-draw numbers. Rule: "Print each number the prose quotes". Confirmed. | Print the break-even `cf_d` in the `sensitivity` cell (`sensitivity.omitted_confounding(cf_y=1.0, cf_d=...)` with a one-line root solve, or two bracketing prints) and drop the `UNPRINTED_DECIMALS` entry. | S |

## Counts

STALE 3, MISSING-USE 6, MISSING-PAGE 5. Total 14 (S 12, M 2). All are confirmed except the judgment calls marked
"guess" (XF-U5, XF-U6, XF-P3 budget, XF-P4 pinning).

## Suggested roadmap grouping

1. **Bring `cross-fitting` to the outline** (XF-P1, P2, P3, P4, S2, S1, S3): one row, markdown and structure
   edits, one re-execution, one stamp. Needs Eric's call on the word budget (XF-P3).
2. **Use what the scenario calls for** (XF-U1, U2, U3, U4, P5): new cells and one new refit call. Owns the
   clustered-fit row of the sensitivity table. Run after group 1 so the page is edited once.
3. **Optional extras** (XF-U5, U6): only if group 2 leaves word budget.

## Watch list (accurate today, likely to move)

- `team-clusters-reading` says "a few fits start the unmarked interval lower for the average treatment effect
  only". For the page's own fit (stacked cross-fitted `TMLE`) the floor is 10, the same as the default, so the
  clause applies to other fits (`inference.md` "Few clusters" floor table). That table's stacked row is "held while
  the family is redeclared" by X54. If X54's registration moves the floor, this sentence changes. The
  notebook carries the same thresholds in prose, so the registration PR should grep this page.
- `method-evidence` and the repeated-splits reading cite study pages by path. A study rename breaks them. The
  link test catches it.

## Considered and not recommended

- `RiskRatio` or `OddsRatio` on the top-box outcome. Runs (risk ratio 1.32), but it adds an estimand without
  changing the page's lesson. `population-impact.ipynb` shows both.
- `evalue()`, `marginal_bounds()`, `simulated_confounding()` and the truncation curve. The checks rule keeps these on
  `point-treatment-tmle.ipynb`. The cross-fitting page does name that page for the benchmarked bound, as the sensitivity
  table asks.
- `EPMethod` and the other methods in the `identify` output. `EPMethod` refuses an `ATE` (it estimates a
  `ConditionalContrast`), and the other listed methods have their own pages.
