# X121 part (b): `treatment-rules` notebook

Owner: thread "Review treatment rules notebook". Base: cleverly-tmle main `e671bb7c` (0.2.8).
Branch: `claude/project-thread-q8fmz3` in both repos. One cleverly-tmle PR: docs, plus two public truth helpers in `cleverly.datasets` (revision 2). No study.

## State on main (re-checked 2026-11-26)

The notebook was re-executed on 0.2.8 (`12d2f15a`) and trimmed to 1,974 of its 2,000 main-path
words after the review. "Try to break the result" and "How we know the method works" already open
"Go deeper", and `interpret` cites the refutation result, which the outline now allows.

Every probe below ran on the notebook's own fits at `e671bb7c` (scratchpad scripts, numbers to 4
places).

| id | status on main | action |
| --- | --- | --- |
| TR-1 | stale: "`cleverly` gives that gap no interval yet" (`title`). X123 (d) ships `LearnedRuleContrast(against=(..., NaturalCourse()))` | main-path contrast section (below); `title` quotes the gain over current practice |
| TR-2 | confirmed: the in-sample fit with the page's `Pipeline` warns `InSampleLearnerWarning` and reads experimental | rewrite the dropdown sentence: the one-rule fit is supported only when the models are declared fixed-terms, which this pipeline is not until marked; link the estimands guide |
| TR-3 | done (stamp 0.2.8, refute executed) | re-execute in this PR anyway |
| TR-4, EC-40 | missing. `OptimalRuleValue()` with `method`: 0.7174 [0.6900, 0.7433], experimental (estimated treatment model); truth 0.7197 | Go deeper lesson |
| TR-5, TR-14 | X123 (d) delivered. `LearnedRuleContrast(against=(Static(0), random offer, NaturalCourse()))` with `method`: rule minus current practice 0.0481 [0.0293, 0.0669], minus random offer 0.0229 [0.0074, 0.0385], minus none 0.0487 [0.0191, 0.0782]; every row supported (`T58.combined.fold_evaluated`) | main-path contrast section |
| TR-6 | missing; the sensitivity table's regime row asks for it (known density) | Go deeper lesson, refit cell |
| TR-7 | missing; `contour`, `elements` listed unread in the assessment ledger | same lesson; filter those two rows from the printed ledger with a code comment |
| TR-8 | `simulated_outcome` and `plasmode` run on `random_fit` (L1, descriptive, R=20); the learned rule refuses both | run both on the random offer in the refutation lesson; tighten the sentence to name the fit that lacks them |
| TR-9, EC-41 | `LearnedRule(loss="ep", modifiers=need)` 0.7097 [0.6823, 0.7357] T51; `blip` (LinearRegression) 0.7196 T39.blip; `weighted_classification` (LogisticRegression) 0.7176 T39.weighted_classification; all supported | Go deeper lessons |
| TR-10 | `repeats=3` 0.7167 [0.6895, 0.7424] T38.split_mean | options lesson row |
| TR-11 | `strata=` lives on the design: `PointTreatment(..., strata=("lives_alone",))` gives 0.7168, 0.7502, 0.6834, T41.binary supported | options lesson |
| TR-12, TR-13 | EP curve on need (`ConditionalContrast`, `"ep"`), experimental: -0.239 at -0.8, -0.021 at 0, 0.049 at 0.2; crosses zero near 0.05, above the true sign change at -0.1 | Go deeper lesson with `curve.plot` figure and printed values |
| EC-28 | `fold_evaluation=True` is used, never contrasted; the stacked report gives 0.7174 (T42.rows), equal here because every fold holds 200 rows | one sentence and row in the options lesson |
| TR-15 | missing links | add `conditional-effects.ipynb`, `cross-fitting.ipynb`, `plots.ipynb` |
| TR-16 | missing | one sentence in `interpret` |
| TR-17 | discharged by the outline rule (`example-notebooks.md:116`): refutation may open Go deeper and `interpret` reports it | none |
| TR-18 | missing table row; ran: `benchmark`, `evalue`, `marginal_bounds` refuse on the learned rule, `contour` and `simulated_confounding` run | add row to `docs/development/example-notebooks.md` sensitivity table |
| TR-19 | one table row | extend the "Value of a learned treatment rule" row in the worked-examples table with what the page fits |
| TR-20 | X122 (f) | none |

## Changes

### Main path (budget 2,000; now 1,974)

1. `title`: replace the stale sentence with the gain over current practice from the contrast
   section, 4.8 per 100 (95% CI 2.9 to 6.7).
2. New section after `gains-reading`, before the sensitivity section: heading `compare-heading`
   "Compare the rule with current practice and the random offer", code `compare`, reading
   `compare-reading`. One `LearnedRuleContrast` fit with `method` (ten folds, fold-evaluated),
   against `Static(0)`, the random offer and `NaturalCourse(name="current practice")`. Prints
   the three contrasts per 100 with intervals and support labels, the share each option offers
   (rule vs random offer, so the reader sees the capacity difference), and, simulation only, the
   true gains over no offers and over the random offer (from `learned_rule_truth` of this fit
   and `treatment_rule_value`). The reading says: every option is fitted on the rule's folds, so
   the comparator values differ slightly from the in-sample fit above; the rule reaches more
   patients than the random offer, so the 2.3 per 100 is not a gain at equal capacity; the
   current-practice interval is exact only when the outcome model is right or the treatment
   chances are known (owner: estimands guide), linked, not copied.
3. Pay for it: move the deploy paragraph of `rule-reading` into a new dropdown "Details: the
   rule you would deploy" (no words lost), and tighten `lottery-heading`.
4. `interpret`: add the gain over current practice and "This page shows one simulated draw".
5. `assessment` code: drop `contour` and `elements` from the printed ledger, with a comment that
   they are parts of the omitted-variable bound read in the sensitivity section.
6. `rule-reading` dropdown: TR-2 sentence.

Target: at most 2,000 words, measured with `scripts/render_for_reader_review.py`.

### Go deeper (order)

1. `method-evidence`: add a row for the contrast (`learned-rule-contrast-comparators`, T58) and a
   gap sentence for the optimal value (no study covers an estimated treatment model).
2. "Try to break the result": existing cell, plus a new refit cell `generated-outcomes` running
   `simulated_outcome` and `plasmode` with `BernoulliAdjustmentOutcome` at `n_replicates=20` on
   the random offer's gain; reading says level L1, descriptive, and that the learned rule has no
   generated truth.
3. New lesson "A simulated missing confounder" (`simulated-confounding`, refit cell):
   `ConfounderStrengthGrid(treatment=(0, 0.3), outcome=(0, 0.3))` on the random offer's gain and
   on the learned rule's value (frozen rules). Reading: a scenario, not a bound; the induced
   treatment association (-0.033 at 0.3) shows the treatment cells are not the mislabel case;
   the rule cells hold the ten rules fixed.
4. New lesson "The value of the best possible rule" (`optimal`): `OptimalRuleValue()` with
   `method`; reading: same numbers as the learned rule because the same fit, a different
   question; experimental because the treatment chances are estimated (supported only with
   `treatment_probabilities=`); its conditions in plain words; true value printed.
5. New lesson "How the effect changes with need" (`effect-curve`): EP curve on need with the
   page's learners, printed at seven need values beside the true sign change, `curve.plot`
   figure; then `LearnedRule(loss="ep", modifiers=need)` value, a rule that reads need alone.
   Link `conditional-effects.ipynb`.
6. New lesson "Other ways to learn and report the rule" (`rule-options`): one table of value,
   interval and support label for the page's rule, the stacked report, `loss="blip"`,
   `loss="weighted_classification"`, and `repeats=3`; then the `strata=` fit by living
   situation. Reading: differences are inside one standard error, so not a ranking.
7. `where-next`: TR-15 links.

### Callback `tests/unit/tutorial_semantics/treatment_rules.py`

Pin each new reading: labels and rows, intervals covering the printed truths where the prose
says so, `CI > 0` for the current-practice gain, the curve's sign change between the printed
need values, refit assertions in `check_refits`, `REFIT_CELLS` updated, `NARRATION_SOURCES` for
cross-section decimals.

### Other files

- `docs/development/example-notebooks.md`: sensitivity-table row for a learned-rule fit (TR-18),
  worked-examples row (TR-19). Each added in its own row, so part (a)'s edits do not collide.
- Prose ledger refresh (`python -m tests.prose --update`), `tests/docs_impact`, `nox -s docs`.

## Checks

`pytest -q tests/unit/test_documentation_runtime.py -k treatment-rules`, the same with `-m slow`,
`test_the_derived_refit_cells_are_the_reviewed_ones`, the link test, `python -m tests.prose`,
`ruff format`/`ruff check`, `nox -s docs`. Re-execute with `scripts/execute_notebook.py`.

## Revision 2 (after `reviews/plan-b-review.md`, REVISE)

Every finding is taken. Changes to the plan above:

- **B1, B2.** The simulated-confounder lesson runs on the random offer's gain only (the regime
  row of the sensitivity table asks for it). Its reading follows note [2] and the table: the
  induced treatment association stays near zero (0.019 at the anchor, -0.033 at treatment 0.3),
  so the treatment cells measure mislabelled offers, not confounding; the outcome cells are
  read as moves of the gain under flipped outcomes, a scenario and not a bound. No surface on
  the learned rule. The TR-18 table row names `robustness_value()` and `omitted_confounding()`
  only, with `benchmark`, `evalue` and `marginal_bounds` refused, and says
  `simulated_confounding()` runs as a frozen-rule replay but qualifies only under the checks rule.
- **S1.** The deploy paragraph leaves the main path for a Go deeper lesson "Which rule to deploy,
  and the best possible rule", merged with the `OptimalRuleValue` lesson. `NARRATION_SOURCES`
  follows it. Word count measured with `render_for_reader_review.measure` before hand-off.
- **S2, S3.** `title` drops the 67.0 and quotes only the contrast fit's gain over current practice;
  `compare-reading` says the joint fit moves the rule's value too (0.7176 against 0.7174) while
  the rules are the same.
- **S4.** `make_treatment_rules` gains `truth["ey_natural_course"]`, the exact share under the
  generator's offer law (0.6256... computed in closed form by the same quadrature), so the
  notebook prints the true gain over current practice without hard-coding the law. Docstring and
  doctest updated; `tests/docs_map.py` already maps the module to this notebook. The reading
  notes that the gains over no offers and over the random offer sit about one standard error
  below their truths in this sample.
- **S5.** Current-practice condition worded as the estimands guide words it (right when the
  outcome model is right or the treatment chances are known, otherwise approximate), plus that
  the page's outcome model contains the true law; the method-evidence row cites
  `learned-rule-contrast-comparators`.
- **S6.** No generated-outcome refit; `refute-reading` names the learned rule as the fit with no
  generated truth and links the point-treatment example for the random-offer kind of check.
- **S7.** The options lesson keeps the page's rule, the need-only EP rule, `blip`,
  `weighted_classification` and `repeats=3`, each with its label; the reading says each row is a
  different target, and `cleverly` does not contrast two learned rules, so the table is not a
  ranking. The stacked report gets one sentence (equal here because every fold holds 200 rows).
- **S8.** New public helper `cleverly.datasets.treatment_rules_effect(need)`: the true
  difference in the chance of staying home, offered minus not, at a need score, averaged over
  living situation. The curve cell prints it beside the EP curve; the reading says the curve has
  no interval, reads experimental, sits below the truth at low need and crosses zero near 0.06
  rather than -0.1, which is where the rules miss patients. Curve values pinned at 3 places after
  checking reproduction in the fast tier. `title` attributes "helps high-need, harms low-need" to
  the simulation.
- **S9.** `lottery-reading` and the TR-2 sentence reconciled against the warning the stored
  output actually prints.
- **S10.** `interpret` gains one clause on what the surface found.
- **Nits.** Optimal-value reading says why the estimate sits below 0.7197; `compare` prints the
  shares offered (rule 0.4475, random offer 0.2468); method-evidence gap rows for the curve and
  the option fits.
- `REFIT_CELLS` becomes `("sensitivity", "simulated-confounding", "refute")`.
