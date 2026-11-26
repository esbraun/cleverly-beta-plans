# X120 part (a) plan: `longitudinal-survival` notebook

Review: `reviews/ex-longitudinal-survival.md` (LS-S1 to S6, LS-U1 to U8, LS-P1 to P4), written at
`d30703e`. Every finding was re-checked on cleverly-tmle `origin/main` `f430d8f1a` (package 0.2.8)
on branch `x120-plan`, with probes run on the page's own fits (scripts in this thread's scratchpad,
not committed). The notebook's ten non-refit cells, both lessons X108 added since the review
(`balance`, `caps`) and the two refit cells all reproduce their stored outputs:
`scripts/execute_notebook.py docs/examples/longitudinal-survival.ipynb --check` exit 0 in 28.5 s;
fast tier `pytest -q tests/unit/test_documentation_runtime.py -k longitudinal-survival` 9 passed;
slow tier `... -k longitudinal-survival -m slow` 1 passed in 22 s. Main path today: 1,974 of 2,000
words (`scripts/render_for_reader_review.py`).

One docs-and-callback PR, plus a small code fix of a warning message (N1), a dataset truth
function for the rule lesson, and their tests. No registered study is touched.

Settled, not reopened: the 2,000-word limit stays for this page (Eric, 2026-11-25,
`guide/decisions.md`); X123 and X124 are closed, so code defects found here are fixed in this row.

## Re-check of each finding on `f430d8f1a`

Status: **still true**, **fixed** (true at `d30703e`, no longer true), or **wrong** (was not true
when written). Counts: still true 15, fixed 3, wrong 0. Plus one new finding (N1) and two side
notes.

| id | status | evidence on current main | action |
| --- | --- | --- | --- |
| LS-S1 stamp | fixed | stamp now `cleverly_version` 0.2.8, commit `47dc6528`; `setup` prints 0.2.8; `test_every_notebook_was_executed_on_the_current_version` passes. `cleverly_worktree_clean` is still `false` | re-execute from a committed clean tree at the end, so the stamp records `true` |
| LS-S2 sparse-warning advice | still true (page part); code part fixed by X123 #762 | `sparse.py:406-419` now says "(Inference(n_bootstrap=199, bootstrap_interval='bca') on a method object)", and `methods.py:946` gives `Inference` a `bootstrap_interval` field. Probe: `replace(sequential, inference=Inference(n_bootstrap=199, bootstrap_interval="bca"))` runs through `effect.estimate` in 19.4 s and gives the flagged row a BCa interval [0.0236, 0.0437] against Wald [0.0230, 0.0397], with the note "No validation study covers the bootstrap interval ... experimental". The percentile route prints the advice "Refit with bootstrap_interval='bca' (Inference(bootstrap_interval='bca') on a method object)", also runnable. The `estimate-reading` still says only "Treat that interval as approximate" | page: Go deeper lesson that runs the advice (below); main-path sentence points to it |
| LS-S3 refusal reasons | still true | `refute-limits` unchanged: "have no derivation yet for an event outcome with two decisions", roadmap linked with no item. Ledger `detail`: E-value, bound, robustness value, contour "no longitudinal sensitivity derivation is registered ... F16"; `simulated_confounding` "replays a survival or competing-risk fit whose treatment is one baseline decision held over every node ... F13"; `evalue(result, estimand=(...))` raises `_EValueRefusal` naming F16 | fold each reason, with its roadmap anchor, into the reading that needs it (with LS-P2) |
| LS-S4 MSM link | still true | `where-next` unchanged; `example-notebooks.md:389` still says no tutorial fits a longitudinal projection | rewrite `where-next` (with LS-P3) |
| LS-S5 incoming link names | still true, partly fixed | `examples/index.md:35` and `:201`, `getting-started/index.md:24`, `user-guide/survival.md:547`, `user-guide/refutation.md:543`, `separable-effects.ipynb:1218` and `README.md:143` now use the page title. Still "Time-to-event outcomes", the title of `user-guide/survival.md`: `technical-reference/longitudinal-tmle.md:47` and `:264`, `discharge-to-readmission.ipynb:1851`. Descriptive uses ("the time-to-event page/example", `index.md:60,93,118`, `sequential-pricing`, `survey-nonresponse`, `msm-projections`, `references.md:1954`) do not collide with a title | fix the two technical-reference lines here; hand `discharge-to-readmission.ipynb:1851` to part (b), which owns that notebook |
| LS-S6 "those models" | still true | `estimate-reading` dropdown unchanged | name the offer and enrollment models |
| LS-U1 headline label | still true | probe: `result.contrast(...)` → `experimental`, "Row G13.in_sample licenses no derived estimate"; `RegimeContrast` fit → four rows `supported`, `G13.in_sample`, same numbers (readmission t=2 0.0223, SE 0.0181, CI -0.0137 to 0.0573) | headline from a `RegimeContrast` fit in `contrasts`; `refute-fit` goes |
| LS-U2 balance | fixed (X108, `db67dade6`) | the `balance` lesson prints `sensitivity.covariate_balance(result).average(over="history")` before and after weighting (confounding 0.61 to 0.02, censoring 0.25 to 0.14), as `example-notebooks.md` "weights and balance over time" places it under Go deeper | none |
| LS-U3 model checks | still true | `assessment.report("nuisance_models")`: in-sample calibration slopes 1.001 (SE 0.070) and 1.001 (0.055) for the offer models, 1.005 (0.184) and 1.008 (0.263) for the enrollment models; the `assessment` cell prints only the ledger rows | print the four mechanism rows; one sentence |
| LS-U4 dynamic rule | still true | probe: `DynamicRegimen("needs_rule", (offer_at_discharge, offer_if_needs), rule_kind="known")` in `RegimeContrast` runs in 0.4 s, `supported` `G13.in_sample`; day 60 readmission +1.8 per 100 (0.0181, SE 0.0183), death -13.0; day-30 rows equal `always` (the rule offers at discharge to all). The G13 study has a dynamic plan on its own law with a binary L2 (`ordinary-competing-risk-longitudinal-tmle.md:4,17`). `make_longitudinal_competing` returns no rule truth | Go deeper lesson, with a truth function |
| LS-U5 `IPSI` | still true | not in part (a) scope (`scope.md`) | not added; waive in the PR body |
| LS-U6 cross-fitted fit | still true | probes, `RegimeContrast`, default `CrossFitting()` (10 folds): logistic 0.9 s; spline-logistic outcome and spline-linear pseudo learner 1.4 s, day-60 readmission 0.0225 (SE 0.0180), all four `supported` `G13.cross_fitted`; shallow `HistGradientBoostingClassifier` outcome 13.3 s, 0.0209, `supported` | Go deeper lesson with the spline learners (deterministic, so no `HARDWARE_SENSITIVE_CELLS` entry) |
| LS-U7 long panel | still true | `data` comment unchanged; `user-guide/longitudinal.md` "Read a long panel" says `event=` takes a mapping of cause to column for competing risks | one comment line |
| LS-U8 optional readouts | still true, partly fixed | X108 added the truncation curve and `kish` (the `caps` lesson); `ratio`, `rmtl`, `incidence_total`, `plot` still absent, none changes the conclusion | not added; waive |
| LS-P1 refutation on the main path | fixed (guide changed) | `example-notebooks.md:119` and `:135` now let "Try to break the result" open Go deeper; `weekly-outcomes` (2,000 budget) does so; Eric kept the limit | keep refutation under Go deeper; no budget change |
| LS-P2 refusal section | still true | `refute-limits` is a level-three section of 162 words; the guide (`:342-344`) says one sentence in the reading that needs it | delete the section, fold sentences (with LS-S3) |
| LS-P3 where-next | still true | names only the MSM page and the index | rewrite |
| LS-P4 method evidence | still true | `method-evidence` is a paragraph of two studies; no row for `eliminate=` (`eliminated-competing-events.md`); probe: eliminated risks `supported` `G48.in_sample`, its `result.contrast` difference `experimental`, a `RegimeContrast` eliminated fit `supported` `G48.in_sample` with identical numbers (-0.0157, CI -0.0596 to 0.0267) | table, gap sentences, label in `failure-reading` |

### New finding N1 (code message, fixed in this row)

On a `RegimeContrast` study fit the `SparseInfluenceWarning` names a row the fit does not report.
Probe: `study.identify(RegimeContrast(schedules, reference="never", horizons=(1, 2))).estimate(method=sequential)`
warns "1 estimate(s) ... cif_regimen[always, death @ t=1] (Kish 42, relative SD 0.153 ...)",
but `contrast_fit.estimates` holds only the four `ate_regimen` rows, and
`contrast_fit.diagnostics.influence()` shows those four with relative SD 0.043 to 0.092 (none
flagged), so the advice "see result.diagnostics.influence()" leads to a table without the named
row. Cause: `LTMLE.fit` warns over every estimate it built, levels included
(`longitudinal/estimator.py:6670-6692`), and only afterwards `CausalEffect._estimate_longitudinal`
keeps the target's rows (`study.py:8151-8166`). The flag itself is relevant: the bounded
contrast's interval reads the two level intervals by correlated MOVER
(`estimator.py:4950-4952`, `interval_scale` `mover`), so the noisy level variance does enter
`ate_regimen[always vs never, death @ t=1]`'s interval. The defect is the wording. Once LS-U1 moves
the headline to `RegimeContrast`, the page's headline fit prints this message.

Fix (minimal, keeps which fits warn):

- `inference/sparse.py`: `warn_sparse_influence(..., readers: Mapping[str, tuple[str, ...]] | None = None)`.
  A flagged name with readers renders as "cif_regimen[always, death @ t=1], which the fit does not
  report and whose interval ate_regimen[always vs never, death @ t=1] reads (Kish 42, relative SD
  0.153, ...)". The advice ending keeps the method-object form; the influence pointer says the
  table lists the reported rows. Numpydoc for the new parameter.
- `longitudinal/estimator.py:6681`: pass `readers` when the engine knows its reported names: for
  each unreported level, the reported contrasts whose `components` (or contributors) include it.
- `study.py` `_longitudinal_engine` / `_estimate_longitudinal`: hand the target's prefixes (the
  `prefixes` table at `:8156`) to the engine as a private setting, so a direct `LTMLE` user, who
  sees every row, gets today's text unchanged.

The trigger set stays the same on purpose: `sequential-pricing` quotes committed sweep counts of
`SparseInfluenceWarning` on `RegimeContrast` fits ("82 of 200",
`tests/unit/tutorial_semantics/sequential_pricing.py:954,1088-1121`,
`reviews/notebook-review/probes/sequential-pricing/sweep.py:97-107`); changing which fits warn
would make those page facts stale. Only this notebook prints the warning text in a stored output
(`grep -c "read their influence curve" docs/examples/*.ipynb`), and only on stderr for the contrast
fit, so no other notebook's freshness check moves.

Tests (`tests/unit/test_sparse_influence.py`): (1) a `RegimeContrast` study fit of
`make_longitudinal_competing(n=4_000, seed=53, censoring=True)` with the page's learners warns with
text that names `ate_regimen[always vs never, death @ t=1]` and says the level is not reported;
(2) the `RegimeMean` fit of the same data keeps today's text byte for byte (regression);
(3) a direct `LTMLE(...).fit` keeps today's text; (4) witness: `readers=` on a report with no
flagged row emits nothing, and a flagged row without readers renders as today; (5) the result's
`fit_warnings` and the summary "Warnings" note carry the new text.

### Side notes (not fixed here)

- The bootstrap sup-t band block of a `RegimeMean` study fit with `Inference(n_bootstrap=...)`
  lists all 12 engine rows, the 4 unreported `ate_regimen` rows included ("cover all 12 rows").
  X119 (e) sent the same root cause ("bands cover 3 rows") to the coordinator. The page's new
  bootstrap lesson prints only selected rows, so it does not show the block. Recommendation: the
  coordinator routes it; fold it in here only if asked (it lives next to N1 in
  `study.py:8200-8201`, `_narrow_bootstrap`).
- `example-notebooks.md:309` says "On a time-to-event fit, add `evalue(estimand=(numerator,
  denominator))`", but `evalue` refuses this two-decision competing-risk fit (F16). The sentence
  reads as applying to every longitudinal time-to-event fit. Report to the coordinator for the
  guide owner; the page states the F16 refusal instead.

## Edits to the notebook

### Outline

Main path (before "Go deeper"); `*` marks a changed cell.

1. `title`* At a glance (trim; same headline numbers, now from the `RegimeContrast` fit).
2. `plan`* The question (trim).
3. `setup-heading`, `setup`, `setup-reading`, `data-heading`, `data`* The data (`data`: LS-U7
   comment line).
4. `association` Why a simple comparison misleads (unchanged).
5. `protocol-heading`*, `protocol`, `identify-heading`, `identify`, `identify-reading`* Describe
   the study and its assumptions (trims).
6. `estimate-heading`*, `estimate`, `estimate-reading`* Estimate readmission and death risk by
   day 30 and 60 (trim the heading; LS-S2 sentence; LS-S6 in the dropdown).
7. `contrasts-heading`*, `contrasts`*, `contrasts-reading`* Compare the two schedules (LS-U1).
8. `assessment-heading`*, `assessment`*, `assessment-reading`* Check the weights and the models
   (LS-U3).
9. `sensitivity-heading`*, `sensitivity`, `sensitivity-reading` How much does each recorded
   variable move the answer? (LS-S3 refusal sentences with F16 and F13 links).
10. `failure-heading`, `failure-mode`*, `failure-reading`* Why treating death as dropout answers a
    different question (supported eliminated contrast; label sentence, LS-P4).
11. `interpret`* What we can and can't conclude (trim; one clause naming the checks under Go deeper).

Go deeper, in this order (refit cells stay last, so no later cell reads a name a refit cell binds):

12. `method-evidence`* How we know the method works: the LS-P4 table.
13. `balance-heading`*, `balance`, `balance-reading`, `caps`, `caps-reading`* Weights and balance
    period by period (only the renamed section name in the two readings).
14. new `bootstrap-heading`, `bootstrap`, `bootstrap-reading`: Check the flagged interval with the
    bootstrap (LS-S2).
15. new `crossfit-heading`, `crossfit`, `crossfit-reading`: Flexible models with cross-fitting
    (LS-U6).
16. new `rule-heading`, `rule-protocol`, `rule`, `rule-reading`: Offer on day 31 only to patients
    with identified needs (LS-U4).
17. `refutation-heading`*, `refute-checks`*, `refute-checks-reading`* Try to break the result
    (`refute-fit` and `refute-fit-reading` deleted; negative-control and future-treatment
    sentences folded in).
18. `generated-heading`, `refute-generated`, `refute-generated-reading` Test the method on events
    with a known answer (unchanged code; reads `contrast_fit`).
19. `refute-limits` deleted (LS-P2).
20. `where-next`* Where to go next (LS-S4, LS-P3).

### Each stale statement and its fix

| cell | now | fix |
| --- | --- | --- |
| `estimate-reading` (LS-S2) | "Treat that interval as approximate; the readmission answer does not use it." | "The warning's suggested refit with the bootstrap runs under Go deeper; the readmission answer does not use this share." No number on the main path |
| `estimate-reading` dropdown (LS-S6) | "When the outcome models are wrong and those models are right, the standard error can be too large." | "When the outcome models are wrong and the offer and enrollment models are right, the standard error can be too large." Check the claim against `technical-reference/longitudinal-tmle.md` before keeping it; if it is stated there only for known mechanisms (as X119 (a) found for the conservative-interval sentence), drop it and record the reason |
| `contrasts-heading` (LS-U1) | "`result.contrast(...)` turns the eight shares into always-minus-never differences" | "`RegimeContrast` estimates the always-minus-never differences directly, ..."; the event-free sentence stays and says it is combined with `result.contrast(...)` |
| `refutation-heading` | "`refute` needs the difference as a named estimate, so the first cell refits it with `RegimeContrast`." | delete; the checks read `contrast_fit` from "Compare the two schedules" |
| `refute-fit-reading` | "The two lines match ..." | delete with its cell |
| `refute-limits` (LS-S3, LS-P2) | one section on five refused checks, "no derivation yet", bare roadmap link | delete. `sensitivity-heading`: "`cleverly` cannot yet bound how far a missing confounder could move this estimate or give its E-value, since no derivation covers a fit with two decisions ([F16](../roadmap.md#f16-longitudinal-sensitivity-bound-estimation)), and its simulated-confounder replay needs one decision held over time ([F13](../roadmap.md#f13-longitudinal-simulated-confounding-replay))." `refute-checks-reading`: one sentence for the negative control (refused on an event outcome, [X82](../roadmap.md#x82-refutation-and-sensitivity-checks-for-every-estimator)) and one for the future-treatment check (its only candidate, `identified_needs`, is already in the history). |
| `failure-reading` (LS-P4) | no label | one sentence: the death-as-censoring risks and their difference print `supported`, from a study of `eliminate=` on another law with simpler models (link the study in `method-evidence`, not here) |
| `method-evidence` (LS-P4) | paragraph, two studies, no `eliminate=` row | table below |
| `where-next` (LS-S4, LS-P3) | MSM projections "shows how" | two or three sentences: `separable-effects.ipynb` (the treatment's two parts, the question this page's conclusion leaves open), `discharge-to-readmission.ipynb` (one decision, days 30, 60 and 90), `sequential-offers.ipynb` (one row per patient and period), `plots.ipynb` (the figures); the reference entries `technical-reference/longitudinal-tmle.md` ("Survival and competing risks", "Eliminated competing events") and `user-guide/survival.md`; MSM projections described as "the same idea for one decision", with `user-guide/longitudinal.md` "Longitudinal MSM projections" for the over-time form. Section names in words (rule R14) |
| `balance-heading`, `caps-reading` | quote the section name "Check the weights behind the estimate" | the new name |
| `technical-reference/longitudinal-tmle.md:47`, `:264` (LS-S5) | "[Time-to-event outcomes](../examples/longitudinal-survival.ipynb)" | "[Readmission when death can come first](...)" |

### The headline on the supported route (LS-U1)

`contrasts` cell:

```python
from cleverly import RegimeContrast

# The day-30 death difference reads the share flagged above, so its fit repeats that warning.
with warnings.catch_warnings():
    warnings.simplefilter("ignore", SparseInfluenceWarning)
    contrast_fit = study.identify(
        RegimeContrast(schedules, reference="never", horizons=(1, 2))
    ).estimate(method=sequential)
target = "ate_regimen[always vs never, readmission @ t=2]"
```

(`import warnings` and `SparseInfluenceWarning` move up from `sensitivity` to this cell.) Print the
four differences with `show(...)` and their `support.label`. `differences["readmission", h]` and
`differences["death", h]` become `contrast_fit[...]` estimates (same keys, so `sensitivity` and the
callback keep reading them). The event-free per-plan shares and difference stay
`result.contrast(...)` (no typed estimand holds them) and print their label, `experimental`. The
"day 60 ... per 100 patients" block is unchanged, so `title` and `interpret` quote the same
+2.2, -1.4, +5.7, -13.8, +11.5. `contrasts-reading` adds one sentence: the four differences print
`supported`, meaning a simulation study covers this kind of fit, and the event-free rows,
combined by hand, print `experimental`; link
[Read the support label](../user-guide/results-assessment.md#read-the-support-label).

Whether to silence the warning in `contrasts`: recommended, with the comment above, because
`estimate` already shows and reads it; after N1 its text would name the day-30 death difference,
which the comment states.

`failure-mode`: add `eliminated_contrast` (a `RegimeContrast` on the eliminated study, 0.3 s) and
bind `eliminated_t2 = eliminated_contrast["ate_regimen[always vs never @ t=2]"]`; keep `eliminated`
(`RegimeMean`) for the never and always risks in the table. Print the label of both. Numbers are
identical to today's (probe), so the readings keep their decimals.

### The missing checks

- **LS-U1**: above.
- **LS-U2**: fixed by the `balance` lesson. Nothing to add; the `assessment-reading` keeps naming the
  weights only.
- **LS-U3**: `assessment` adds, after the weights table,

  ```python
  models = assessment.report("nuisance_models").to_frame()
  mechanisms = models[models["role"].isin(["treatment", "censoring"])]
  print("offer and enrollment models, fitted on all rows (time 2 is the day-31 offer):")
  print(mechanisms[["role", "time", "calibration_slope", "calibration_slope_se"]].round(2).to_string(index=False))
  ```

  with plain labels (`role` relabeled to "offer"/"enrollment"). Reading, one or two sentences: a
  slope near 1 means predicted chances match observed rates on average; these are checked on the
  rows the models were fitted on, so they cannot show the models are right or catch a missing
  variable (the guide's calibration rule, `example-notebooks.md:280`). The heading becomes "Check
  the weights and the models", and its paragraph says what the slope is.
- **LS-U7**: `data` comment, one line: "Data with one row per patient and period load with
  `cleverly.LongPanel`, as `sequential-offers.ipynb` does; `event=` takes the two causes as a
  mapping."

### LS-U4 and LS-U6: after Go deeper

Neither is the point of the page, and the main path has about 25 free words, so both go under Go
deeper, where they cost no budget words. Fast-tier time stays far under the 60-second cell rule.

**`crossfit` lesson (LS-U6).** `flexible = replace(sequential, cross_fitting=CrossFitting(),
models=replace(sequential.models, outcome_learner=make_pipeline(SplineTransformer(n_knots=4),
LogisticRegression(max_iter=2000, random_state=41)), pseudo_learner=make_pipeline(SplineTransformer(n_knots=4),
LinearRegression())))`; the offer and enrollment models stay logistic (they match the simulation,
and the guide's booster rule makes a flexible treatment learner a separate lesson). Fit the
`RegimeContrast`, print the four differences beside the in-sample ones and the truth, with labels
(`supported`, `G13.cross_fitted` today). Reading: what cross-fitting does in one sentence, the
day-60 readmission difference moves 0.0223 to 0.0225 on this draw, both intervals contain the
truth, and the label comes from the cross-fitted competing-risk study (exact mechanisms there; this
fit estimates them). 1.4 s.

**`rule` lesson (LS-U4).** `rule-protocol`: `rule_protocol = replace(protocol,
treatment_strategies=(*protocol.treatment_strategies, "Offer navigation at discharge, and on day 31
only to patients with identified needs above zero"), treatment_versions=(*protocol.treatment_versions,
"The declared navigation contacts, at day 31 only when needs are above zero"))`, printed by
fingerprint and the two changed fields (guide "The protocol step"). `rule`:
`DynamicRegimen("needs_rule", (1, lambda history: rule_arm_at_node_two(history["identified_needs"])), rule_kind="known")`
(a constant first node is the documented form, `datasets/longitudinal.py:135`), fitted with the
page's `sequential` on `RegimeContrast({"always": 1, "never": 0, "needs_rule": rule}, reference="never",
horizons=(1, 2))` in a new `CausalStudy` carrying `rule_protocol`. Print the rule's four
differences against the truth, with labels; print the share of day-31 at-risk patients with needs
above zero among those offered at discharge (observed, so the reader sees how many offers the rule
saves; label it observed). Reading: day-30 rows equal `always` because the rule offers everyone at
discharge; day-60 readmission +1.8 per 100 and deaths -13.0 against the truths; the rule was
written by hand, not learned (`rule_kind="known"`); the label comes from the competing-risk study,
whose rule reads a binary covariate on its own law. 0.4 s.

Truth: new `competing_rule_truth(a1, rule2, cause, horizon, *, split=0.0, nodes=48, panel=160)` in
`src/cleverly/datasets/longitudinal.py`, the competing analogue of `longitudinal_rule_truth`
(`:186`): the same two Gauss-Legendre panels on the L2 axis meeting at `split`, the same
`_check_step_rule` precondition, and the hazards and shares of `competing_truth` (`:726`). Horizon 1
returns `competing_truth(a1, ·, cause, 1)` (no rule acts before node 2). Standalone: no new keys in
`make_longitudinal_competing`'s truth dict, so no other test or study moves. Export from
`cleverly.datasets`, numpydoc with an Example, row in `docs/api/datasets.md`.

Tests (`tests/unit/test_datasets_longitudinal.py`): agreement with a Monte Carlo draw of the
intervened law (an independent sampler that applies the rule row by row to drawn L2) within 4 MC
SE; the rule `rule_arm_at_node_two` gives a value strictly between the `always` and the
`(1, 0)` static truths for readmission at t=2 (nonzero witness that the indicator acts); a
deliberate mutation (rule applied with the indicator reversed) moves the value by more than 10 MC SE;
horizon 1 equals the static `always` truth; quadrature stable to 1e-6 between `panel=160` and
`320`; refusal of a non-step rule. The callback pins the notebook's truths as literals.

**LS-U5** is outside part (a). **LS-U8** stays out (none changes the conclusion).

### Bootstrap lesson (LS-S2 page part)

`bootstrap`: refit `effect` (the `RegimeMean`) with
`replace(sequential, inference=Inference(n_bootstrap=199, bootstrap_interval="bca"))`, about 20 s;
print, for the flagged `always, death @ t=1` share and the two day-60 readmission shares, the
estimate, the influence-curve interval and the BCa interval from the bootstrap table, and the
printed note that no study covers the bootstrap interval (so `cleverly` marks it experimental). Do
not print the full summary (its band block has the side-note defect). Reading: what BCa does in
plain words; the flagged share's interval moves from [0.0230, 0.0397] to [0.0236, 0.0437] on this
draw, wider on the high side where few deaths sit; the readmission shares barely move; the BCa
interval is experimental. No general claim.

### Method evidence table (LS-P4)

| fit on this page | study | law |
| --- | --- | --- |
| competing-risk LTMLE, in sample (estimate, contrasts, rule) | `method-evidence/ordinary-competing-risk-longitudinal-tmle.md` | another law: finite-support covariates, its rule reads a binary L2 |
| death as censoring (`eliminate=`) | `method-evidence/eliminated-competing-events.md` | another law; saturated cell means at n = 16,000 |
| cross-fitted (Go deeper) | `method-evidence/cross-fitted-competing-risk-longitudinal-tmle.md` | another law |

Gap sentences: every study gives the method the exact offer and enrollment probabilities and none
fits them from data as this page does; the event-free rows combined by hand and the BCa interval
have no study; the refutation study used one event type (`refuter-calibration-longitudinal.md`).
One sentence that the 100- and 400-refit runs in the refutation Details are a simulation for this
page (`reviews/notebook-review/probes/longitudinal-survival-refuters/`), not a study that validates
the method. Link "Validation issues special to this method". Read each study page's own "What was
compared" before writing its row (the eliminated page's main table describes a three-level held
treatment; the review read two binary nodes for `G48.in_sample`).

### Main-path words

| change | words |
| --- | --- |
| today | 1,974 |
| `contrasts-heading` and `contrasts-reading` (LS-U1, labels) | +45 |
| `assessment-heading` and `assessment-reading` (LS-U3) | +40 |
| `sensitivity-heading` (F16, F13 reasons) | +30 |
| `failure-reading` (label) | +20 |
| `estimate-reading` (LS-S2 pointer) | +5 |
| `interpret` (checks clause) | +10 |
| trims: `estimate-heading` -40 (the learner list), `identify-reading` -25, `title` -20, `plan` -20, `protocol-heading` -15, `interpret` -15 | -135 |
| estimate | about 1,990 of 2,000 |

Trim by choosing what to say, keeping every condition (CLAUDE.md "Documentation writing"); no
main-path explanation moves into a dropdown to meet the budget. If the measured count crosses
2,000, cut the `failure-reading` label sentence to a clause first. Go deeper grows by about 450
words (three lessons) and shrinks by about 175 (`refute-limits`, `refute-fit-reading`).

## Callback and tests

`tests/unit/tutorial_semantics/longitudinal_survival.py`:

- `check`: `differences["readmission"|"death", h]` now come from `contrast_fit`; keep the
  `_summed` identity (psi to 1e-12, SE rel 1e-8) against `result`'s levels; assert the four rows
  `supported` with row `G13.in_sample` and the event-free rows `experimental` (the nonzero witness
  that the route sets the label: `result.contrast` of the same pair reads `experimental`).
- Replace `_check_refutation` (its `refute-fit` cell is gone) with assertions that `contrast_fit`
  is a `RegimeContrast` fit of 4,000 rows and 2 nodes and `target` is its day-60 readmission row.
- `failure-mode`: `eliminated_t2` from `eliminated_contrast`, label `supported`, row
  `G48.in_sample`; psi and CI equal to the `result.contrast` value to 1e-12 (same numbers, so the
  narrated relations stay).
- `assessment`: the printed mechanism rows are the four treatment and censoring rows, `evaluation`
  `in_sample`, each slope within 0.05 of 1 (the reading's "near 1"), and the "Check the weights and
  the models" heading text.
- New `_check_bootstrap_lesson`, `_check_crossfit_lesson`, `_check_rule_lesson` (truth literals
  from `competing_rule_truth`, day-30 rule rows equal to `always` to 1e-12 and day-60 rows not
  equal, `changed_fields(rule_protocol, protocol) == {"treatment_strategies", "treatment_versions"}`,
  `assert_protocol_recorded(NOTEBOOK, "rule-protocol", rule_protocol, rule_fit)`, labels and rows,
  each interval covers its truth as narrated).
- `check_refits`: unchanged names (`contrast_fit`, `target`, `refutation`, `stability`,
  `generated_tests`, `adjusted`), so it keeps working; `REFIT_CELLS` stays
  `("refute-checks", "refute-generated")`.
- `NARRATION_SOURCES`: add an entry only if a main-path reading quotes a Go deeper number (plan:
  none); keep `"assessment-reading": {"0.01": "estimate"}`. `UNPRINTED_DECIMALS` unchanged.

Tests that read the notebook (`tests/unit/test_documentation_runtime.py`): the freshness test
`test_tutorial_semantics_at_documented_size` (printed text against stored outputs, refit cells
skipped), `test_every_notebook_has_an_internally_consistent_execution_artifact`,
`test_every_notebook_records_its_repository_context`,
`test_every_notebook_was_executed_on_the_current_version`, the two narration tests,
`test_every_published_figure_has_a_non_image_companion`,
`test_every_notebook_passes_the_gated_reader_measures`, `test_the_derived_refit_cells_are_the_reviewed_ones`
(by name), and in the slow tier `test_tutorial_refits_at_documented_size`. Links:
`tests/unit/test_documentation_links.py`.

## Checks before the PR

```bash
.venv/bin/ruff format . && .venv/bin/ruff check .
.venv/bin/python scripts/execute_notebook.py docs/examples/longitudinal-survival.ipynb > execute.log 2>&1; echo "exit $?"
.venv/bin/python scripts/execute_notebook.py docs/examples/longitudinal-survival.ipynb --check > check.log 2>&1; echo "exit $?"
.venv/bin/python -m pytest -q tests/unit/test_documentation_runtime.py -k longitudinal-survival
.venv/bin/python -m pytest -q tests/unit/test_documentation_runtime.py -k longitudinal-survival -m slow
.venv/bin/python -m pytest -q tests/unit/test_documentation_runtime.py -k test_the_derived_refit_cells_are_the_reviewed_ones
.venv/bin/python -m pytest -q tests/unit/test_documentation_links.py -k "longitudinal-survival or longitudinal-tmle"
.venv/bin/python -m pytest -q tests/unit/test_sparse_influence.py tests/unit/test_datasets_longitudinal.py
.venv/bin/python -m pytest -q --doctest-modules src/cleverly/datasets/longitudinal.py src/cleverly/inference/sparse.py
.venv/bin/python -m pytest -q -n auto --dist loadgroup        # fast suite: N1 touches a shared warning
.venv/bin/python scripts/render_for_reader_review.py docs/examples/longitudinal-survival.ipynb --output <scratch>
.venv/bin/python -m tests.prose && .venv/bin/python -m tests.prose --update
nox -s docs
git fetch origin main && .venv/bin/python -m tests.docs_impact --worktree --body-file <draft body>
```

Execute from a committed clean tree so the stamp records `cleverly_worktree_clean: true`. Run the
reader review on the rewritten sections (`contrasts`, `assessment`, the new lessons). Expected
docs-impact routing: `study.py` (data-design, estimands pages), `inference/` (inference pages),
`datasets/` (API page, updated). Waive with reasons: LS-U5 (outside part a), LS-U8 (no readout
changes the conclusion), and each routed page the message fix leaves true.

## Re-execution

`scripts/execute_notebook.py` runs the notebook in a kernel with one native thread, offline, and
writes the stamp. Today the whole notebook, refit cells included, runs in 28.5 s wall on this
4-vCPU cloud machine (`--check`, exit 0); the slow-tier test takes 22 s. The new cells add about
22 s (BCa refit 20 s, cross-fitted 1.4 s, rule 0.4 s), so about 50 s in all and well under the
5-minute refit and 60-second cell limits. The cloud can do it: no network, no R, no local queue.

## Open questions, with recommendations

1. **N1 scope.** Change only the wording (recommended: keeps the `sequential-pricing` sweep facts
   true), or also flag a reported contrast by its own influence curve and drop flags of unreported
   levels (more exact for non-MOVER contrasts, but it changes which fits warn and needs the
   `sequential-pricing` sweep rerun and page re-read: a separate follow-up).
2. **Bootstrap lesson or one sentence.** Recommend the lesson: the page prints the warning on its
   main fit, the advice now runs on this route in 20 s, and the guide asks for an end-to-end remedy,
   not a caveat. The alternative is one sentence naming the refit, with no output.
3. **Rule truth.** Recommend the standalone `competing_rule_truth` (as X119 (e) did for its rule),
   so the lesson reads against a known answer. Without it the lesson would have to drop the truth
   column, which every other lesson on the page prints.
4. **Cross-fitted learners.** Recommend spline learners (deterministic, 1.4 s) over the booster
   the review probed (13 s, float32 rounding that needs a `HARDWARE_SENSITIVE_CELLS` entry).
5. **LS-S5 in `discharge-to-readmission.ipynb:1851`.** Recommend handing it to part (b) by
   `message_thread`/coordinator rather than editing another part's notebook here.
6. **Side notes** (bootstrap band block, `example-notebooks.md:309` E-value sentence): report to
   the coordinator; not fixed here unless assigned.
