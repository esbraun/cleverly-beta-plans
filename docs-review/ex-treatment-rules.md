# Docs review: `docs/examples/treatment-rules.ipynb`

Reviewed at `esbraun/cleverly-tmle` `origin/main` `d30703e` (package version 0.2.8). The notebook's stamp
records version 0.2.6 and commit `5366debe`. Read first: `CLAUDE.md`,
`docs/development/writing-for-readers.md`, `docs/development/example-notebooks.md`,
`docs/technical-reference/index.md`. No docs or code were edited, and no PR was opened.

## What was run

- Cells `setup` to `rule-sensitivity` (13 code cells, `refute` excluded) were re-executed in a fresh
  venv at 0.2.8 with the notebook's own learners. Every stored output reproduces exactly, except the
  version line (`cleverly 0.2.6` stored, `0.2.8` now). So no estimate, table or printed number of the
  executed cells is stale.
- `pytest -q tests/unit/test_documentation_runtime.py -k treatment-rules`: 6 passed (fast tier).
- The `refute` cell was NOT re-run (refit cell, per the brief). `src/cleverly/validation/refute.py`
  changed substantially after the stamp (X106 G1 to G5, #735, #740, #741, #742, #743). Its stored
  numbers are unverified (see TR-3).
- Probe code lives only in the session scratchpad. Every "ran" claim below is a call on the
  notebook's own fits (`learned`, `options`, `random_fit`) with a 2x2 or default grid.

## Methods the notebook uses

`make_treatment_rules`, `navigation_protocol` + `StudyProtocol` (`dataclasses.replace`),
`PointTreatment`, `CausalStudy.identify`, `LearnedRuleValue()` (plug-in rule), `TMLEMethod` with
`ModelSpec`, `CrossFitting(n_folds=10, fold_evaluation=True)` and `CrossFitting(enabled=False)`,
`Runtime`, `learned.assess()` and `report("support")`, `RegimeMean` and `RegimeContrast` with `Static`
and `Stochastic(..., density_kind="known")`, `result.contrast(...)`, `sensitivity.robustness_value`,
`benchmark`, `omitted_confounding`, `diagnostics.refute(tests=placebo/subset/random_common_cause)`,
`learned_rule_truth`, `treatment_rule_value`.

## Findings

Size: S = a markdown or one-cell edit, M = a new code cell with its callback and a re-execution,
L = new code or a new page. "Guess" marks a claim I could not verify against code or a test.

### STALE

| id | cell / line | finding | evidence | proposed fix | size |
| --- | --- | --- | --- | --- | --- |
| TR-1 | `title` ("`cleverly` does not yet estimate the rule's gain over current practice, so that gap has no interval"); repeated in `interpret`'s caveats by implication | Incomplete, and wrong for two of its readings. The learned rule's gain over *no offers* and over *offer to everyone* has an interval, from a registered study (rows `T44.fold_evaluated` and `T44.stacked`, supported). Only the typed `CausalStudy` path lacks it, and "current practice" is not a `Static` regime (a contrast against the observed mean is not shipped: guess, I found no row or test for it). | `docs/user-guide/estimands.md:401-422`; `docs/technical-reference/method-evidence/learned-rule-contrast.md`; ran: `RegimeContrast((Static(0), LearnedRule()), ...)` raises `CapabilityError` that names `TMLE(learned_rule=..., interventions=[...])` | Say what is true: the gain over a fixed plan has an interval through the lower-level `TMLE(learned_rule=..., interventions=[Static(0)])` spelling, and the gain over what staff actually did has none. Link the estimands guide. The typed-study gap is TR-14. | S |
| TR-2 | `rule-reading` ("`CrossFitting(enabled=False)` ... when the outcome model has a fixed set of terms, as this logistic model does") | The notebook's own `outcome_model` is a `Pipeline`, which `cleverly` does not read as fixed-terms. Ran: `LearnedRuleValue()` in sample with that pipeline emits `InSampleLearnerWarning` and the row reads `experimental`. With `class FixedTerms(Pipeline): cleverly_learner_family = "parametric"` the warning and the label disappear. Side observation: the `lottery` regime fit keeps its in-sample warning block even with `FixedTerms` (the learned-rule path honours the mark, the `RegimeMean` summary does not; cause is a guess). The reading "Warning [1] concerns flexible models" is correct but leaves a warning on the page. | `docs/user-guide/estimands.md:316-345`; ran with both pipelines, both estimands | Name the declaration in the reading ("a fit whose models you declare as fixed-terms"), or drop "as this logistic model does". Optionally use `FixedTerms` in the `estimate` cell so the in-sample sentence is demonstrable. | S |
| TR-3 | stamp of the whole notebook; `setup` output `cleverly 0.2.6` | The notebook was executed at 0.2.6 / `5366debe`. 265 commits and 94 `src` files have changed since, 0.2.7 and 0.2.8 shipped. The executed non-refit cells still reproduce (above). The `refute` cell's stored numbers (placebo, subset, noise rows for both fits) are unverified because X106 rewrote `refute.py` after the stamp. Several other notebooks are also stamped on older versions, so this is repo practice, not a defect of this page. | stamp in `metadata.cleverly_execution.recorded`; `git log 5366deb..HEAD -- src` | Re-execute with `scripts/execute_notebook.py` in whichever PR next edits the notebook (the stamp changes then anyway), and run `--check` once to read the refute rows. | S |

### MISSING-USE

All of these ran on the notebook's own fits unless marked. Each is "natural for the scenario": a
hospital choosing who gets a limited offer.

| id | cell / line | what is missing | evidence | proposed fix | size |
| --- | --- | --- | --- | --- | --- |
| TR-4 | after `estimate`/`rule` | `OptimalRuleValue` (the value of the best possible rule). The page says "neither answer says what the best possible rule achieves", and the simulation knows the answer (0.7197). Ran: `ey_optimal_rule` 0.717, 95% CI 0.690 to 0.743, contains 0.7197. It reads `experimental` here (supported only with known treatment probabilities, `treatment_probabilities=`), so the reading must say why. | `src/cleverly/study.py:2653`; `docs/user-guide/estimands.md:365-398`; `method-evidence/learned-rule-optimal-value.md` | One short cell with the same method and a reading that contrasts it with the learned rule's target, and states the `experimental` label. | S |
| TR-5 | `lottery`/`gains` | The learned rule is never compared with the random offer on the same footing: the two values come from different fits and the page only quotes both shares. `TMLE(learned_rule=..., interventions=[Static(0), Static(1)])` reports `ate_learned_rule[learned rule vs always 0]` with an interval. The contrast with a *random offer* beside a learned rule is not shipped (guess: no row found). | `learned-rule-contrast.md`; `docs/user-guide/estimands.md:401-422` | Show the learned rule's gain over no offers next to the random offer's 2.6 per 100 (needs TR-14 or the lower-level spelling), so "rule vs random offer" has one table. | M |
| TR-6 | after `sensitivity` | `simulated_confounding` on the random offer. `example-notebooks.md` asks for it on a regime "where the intervention has a known density" (this one declares `density_kind="known"`). Ran with `ConfounderStrengthGrid(treatment=(0, .3), outcome=(0, .3))`: contrast 0.0262 moves to 0.0184 / 0.0175 / 0.0375, induced treatment association -0.0446 at treatment 0.3 (so not the near-zero mislabel case). The "checks rule" (lines 296-303) could exempt it because `omitted_confounding` already reads the fit; that reading is a guess, the table row is explicit. | `docs/development/example-notebooks.md:274,296-303`; `src/cleverly/sensitivity/simulated_confounding.py:1750` | Add the cell (it joins `REFIT_CELLS`) or add one sentence that says why the page skips it and link `point-treatment-tmle.ipynb`. | M |
| TR-7 | `rule-sensitivity` | `simulated_confounding` on the learned rule runs as a frozen-rule replay (X82 part F, (o)). Ran: value 0.7174 moves to 0.5883 (outcome 0.3), 0.6954 (treatment 0.3), 0.6345 (both). The page reads only the omitted-variable bound. Also `contour` and `elements` are in the assessment ledger as `completed` but are never read on the page; `plotting.confounding(...)` needs `null=` for a level (ran: raises, asks for `null=`). | `src/cleverly/sensitivity/_simulated_confounding_learned.py`; `docs/roadmap.md` X82 table "Learned rules"; `docs/technical-reference/validation-methods.md#simulated-common-cause-stress-surface` | One refit cell and a reading that says the rules are held fixed (same wording the bound uses). Either read `contour` or filter the ledger so unread rows are not listed. | M |
| TR-8 | `refute-reading` ("For a learned rule, those tests have no simulated truth yet") | True for the rule, but the random-offer fit does support `simulated_outcome` and `plasmode` with `BernoulliAdjustmentOutcome` (static check: `refute_refusal(...)` returns `None`; I did not execute them). The learned rule refuses both with "learned rules have no generated truth yet". `bootstrap_stability` is accepted on both. The page therefore under-uses the checks its own table lists for a regime fit. | `src/cleverly/validation/refute.py:2905-2921`; ran `refute_refusal` on `random_fit` and `learned` | Run the two generated-outcome tests at a small `R` on the random offer, with a reading, and tighten the sentence to say which fit lacks them. | M |
| TR-9 | `rule-reading` ("a rule that reads need and living situation") | `LearnedRule(loss="ep", modifiers=Modifiers(["need"], domains={"need": (-1, 1)}))` gives a rule that reads need alone, which is easier to deploy and explain. The page's own band table shows the rule is nearly a need cutoff. Ran: 0.710, 95% CI 0.682 to 0.736, 2.6 s. Supported per the guide for two options, fold evaluation, default shapes. | `docs/user-guide/estimands.md:252-290`; `method-evidence/learned-rule-ep.md` | One cell and a short reading; compare the point with the plug-in rule's 0.717. | S |
| TR-10 | `rule`/`rule-reading` ("depends on which 200 patients the fold holds") | `CrossFitting(repeats=R)` reports the mean over R splits and `plotting.repeats` draws it. Ran R=3: 0.717, 95% CI 0.689 to 0.742. The page notes split dependence and then relies on one split (`(split,) = record.splits`). Note: `refute`'s rule-holding tests refuse `repeats` above 1, so the refutation must keep the one-split fit. | `docs/technical-reference/point-treatment-tmle.md` "The mean over splits"; `refute.py:1800` | Optional short cell, or one sentence in the Details dropdown. | S |
| TR-11 | `rule-reading` | `strata=("lives_alone",)` reports the rule's value inside each group. Ran: overall 0.717, `lives_alone=0.0` 0.750 [0.712, 0.785], `lives_alone=1.0` 0.683 [0.643, 0.721]; no support column printed. "Who should get it" is a group question, and `lives_alone` is a column of the page. | `docs/roadmap.md` X28 and `method-evidence/learned-rule-strata.md`; `docs/user-guide/estimands.md` | Optional cell. | S |
| TR-12 | `title` / `plan` / `rule-reading` | The claim "navigation helps patients with high need and harms patients with low need" is asserted from the simulation's truth and a crude split (which the page says is confounded). A conditional effect curve (`ConditionalContrast(Modifiers(["need"], domains=...))`, EP learner) estimates it. Ran: curve at need = -0.8, -0.4, -0.1, 0, 0.2, 0.6 reads -0.271, -0.144, -0.020, 0.018, 0.082, 0.155, and reads `experimental` with the page's pipeline as the outcome learner. | `docs/examples/conditional-effects.ipynb`; `docs/user-guide/conditional-effects.md` | One cell before `estimate`, with a figure paired with printed values (`plotting.curve`), and a link to `conditional-effects.ipynb`. | M |
| TR-13 | whole page | No figure. `plotting.forest` (learned rule, `options`, `random_fit`), `overlap` (learned and regime fits), `repeats`, `calibration` and `influence` all ran on the page's fits. `weights`, `learners` and `curve` on a truncation curve refuse (longitudinal or SuperLearner only). `targeting` (the TOC for capacity-limited ranking by a score) needs a `ConditionalContrast` fit and fits the page's limited-capacity story: guess that it earns a place. | `src/cleverly/plotting/__init__.py`; ran each | Optional. A forest of the three values and an overlap figure, each with printed values beside. | S |
| TR-14 | whole page, API | The typed `CausalStudy` has no declaration for a learned rule beside known regimes (`RegimeMean`/`RegimeContrast` refuse a `LearnedRule` item), which blocks TR-1 and TR-5 from being shown in the tutorial's own style. I found no roadmap row for a typed spelling (searched `docs/roadmap.md`). | `docs/user-guide/estimands.md:402`; ran both refusals | Coordinator decision: a roadmap row (code, L) for a typed learned-rule contrast, or accept the lower-level spelling in the docs. | L |
| TR-15 | `where-next` | Links go to `interventions.ipynb`, two reference entries and the index. Missing: `conditional-effects.ipynb` (the EP curve and the sample-split scoring of a data-tuned rule with `RegimeContrast`), `cross-fitting.ipynb`, and `plots.ipynb`. | `docs/examples/conditional-effects.ipynb` cells `identify`, `score` | Add two or three sibling links by file name (rule R14). | S |

### MISSING-PAGE (what `docs/development/example-notebooks.md` requires, and shipped methods with no tutorial)

| id | cell / line | finding | evidence | proposed fix | size |
| --- | --- | --- | --- | --- | --- |
| TR-16 | `interpret` | The conclusion never says that the page shows one simulated draw. The outline requires it once, there. Only `title` says the data are simulated. | `example-notebooks.md:92,240`; text search of the notebook finds no such sentence | Add the sentence to `interpret`. The callback's `covers` assertions then read as relations on this draw. | S |
| TR-17 | `refutation-heading` and `refute` | The refutation section is level three under "Go deeper", after the conclusion and the method-evidence table. The outline puts "Try to break the result" on the main path at level two, before the sensitivity section and the conclusion, and the conclusion does not cite it. Moving it re-orders a refit cell (`REFIT_CELLS` is unchanged) and needs a re-execution. | `example-notebooks.md:75-95,97-101` | Move the section ahead of `sensitivity`, promote the heading, and cite its finding in `interpret`. | M |
| TR-18 | `example-notebooks.md:265-277` | The sensitivity table has no row for a learned-rule fit, yet the page runs `robustness_value` and `omitted_confounding` on one and cites "The point bound of a learned-rule value". Ran, for the row's content: `benchmark` refuses ("the refit relearns the rule"), `evalue` refuses (F27), `marginal_bounds` refuses, `simulated_confounding` and `contour` run. | `validation-methods.md:1031`; ran each | Add a table row: `robustness_value()`, `omitted_confounding()` with explicit strengths and `simulated_confounding()`, read as a point bound on the fixed fold rules with no limits, and name the three refusals. | S |
| TR-19 | `example-notebooks.md:331-367` (worked-examples table) | Shipped learned-rule features appear in no tutorial: `OptimalRuleValue`, contrasts with known regimes, rule learners (`blip`, `weighted_classification`, `ep`), the mean over splits, strata, weights and clusters, an intermediate held at a level. The table has one row, "Value of a learned treatment rule". `docs/workflow.md` and `docs/getting-started/` do not mention them either. | search of `docs/examples`, `docs/workflow.md`, `docs/getting-started`, `README.md` finds no `OptimalRuleValue`, `LearnedRegimen` or `ey_optimal_rule` | Add rows for the families TR-4, TR-5, TR-9, TR-10 and TR-11 land, in the same change that lands them. | S |
| TR-20 | new page | No tutorial fits the two-node learned regimen, `LTMLE(regimens=LearnedRegimen())` (supported for two yes-or-no treatments, dropout and one yes-or-no outcome, per the user guide). It has a registered study and an implementation-matrix mention. A host is a guess (`sequential-offers.ipynb` is the closest scenario). | `docs/user-guide/longitudinal.md:302-316`; `method-evidence/learned-regimen-ltmle.md` | A section or a short example, then a table row. | L |

## Counts

STALE 3, MISSING-USE 12, MISSING-PAGE 5 (20 findings). Sizes: S 11, M 6, L 3.

## Suggested grouping for roadmap rows

1. "Treatment-rules example: claims and stamp" (TR-1, TR-2, TR-3, TR-16, TR-17): one notebook rewrite
   pass, all S or M, with one re-execution.
2. "Treatment-rules example: sensitivity and refutation coverage" (TR-6, TR-7, TR-8, TR-18):
   refit cells plus the one table row in `example-notebooks.md`.
3. "Learned-rule options in the tutorials" (TR-4, TR-9, TR-10, TR-11, TR-12, TR-15, TR-19):
   each option shown once with a supported label, plus the worked-examples table rows.
4. "Typed learned-rule contrast" (TR-14, TR-5): a code row, then the docs.
5. "Learned two-node regimen example" (TR-20).
