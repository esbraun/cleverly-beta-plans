# Docs review: `docs/examples/collaborative-tmle.ipynb`

Reviewed at `esbraun/cleverly-tmle` `origin/main` `d30703e` (package version 0.2.8). Nothing in the code or the
docs was edited, and no PR was opened.

Kinds: **STALE** (a call or claim that no longer matches the code), **MISSING-USE** (a shipped method, option,
plot, check, assessment, refutation or sensitivity tool the scenario calls for and the page does not use),
**MISSING-PAGE** (something `docs/development/example-notebooks.md` or `writing-for-readers.md` requires, or a
tutorial no page provides). Sizes: S (a cell or a sentence), M (a new cell plus callback and prose), L (a new
notebook or a design decision).

Counts: **STALE 3, MISSING-USE 11, MISSING-PAGE 4. Total 18.**

## How this was checked

- Read `CLAUDE.md`, `writing-for-readers.md`, `technical-reference/index.md`, `example-notebooks.md`, the
  technical entry `collaborative-tmle.md`, the user-guide sections on collaborative fits, the notebook, its
  callback `tests/unit/tutorial_semantics/collaborative_tmle.py` and the two study pages it links.
- Installed `cleverly` 0.2.8 from `origin/main` and ran the nine non-refit code cells (`setup` to `assessment`) with
  the notebook's own code. **Every stored output reproduces exactly** (estimates 0.1629 and 0.1483, intervals,
  weight table, AUCs, protocol and identify text). The four refit cells (`refutation`, `sensitivity`, `generated`,
  `stress`) were not re-run. I read their calls against the signatures.
- Fast tier for this notebook passes: `pytest tests/unit/test_documentation_runtime.py -k collaborative` gives
  6 passed. `python -m tests.prose --path` reports only the advisory long-sentence list, no gated finding.
- Exploration calls (listed per finding) ran on the notebook's own fitted objects with the same cheap learners.
  Anything not run is marked **guess**.

### Methods the page uses

`CausalStudy` with `PointTreatment` and `navigation_protocol()` (`StudyProtocol`), `ATE(reference=0)`,
`study.identify`, `TMLEMethod` (in sample; logistic treatment model; `ParametricOutcome("arm_interactions")`),
`CollaborativeTMLEMethod(strategy="oat", oat_design="per_arm")` with `ParametricMechanism(degree=3)`,
`diagnostics.support()`, `diagnostics.nuisance_models()`, `assess()` (reads `attention` and the
`nuisance_models` report only), `plotting.overlap` (standard fit only), `validation.refute` (`placebo`,
`random_common_cause`, `subset`, then `simulated_outcome` with `BernoulliAdjustmentOutcome`), the omitted-variable
bound on the **standard** fit (`elements`, `robustness_value`, `benchmark`, `omitted_confounding`), and
`simulated_confounding` with `ConfounderStrengthGrid` on both fits.

### Claims checked and found accurate

At-a-glance numbers; the weight table and the 14% tail claim; SE ratio 0.815; AUC readings; the refutation numbers
(0.013 shift, 11% and 12% short placebo SEs, per the callback); the interval-only-with-the-parametric-pair claim
(`LogisticRegression` mechanism, `HistGradientBoostingClassifier` outcome, and `oat_design="shared"` each give
no interval; the pair gives one, in sample and at 5 folds); the clustered-design refusal for `strategy="oat"`
(`C-TMLE has no clustered result ... id=`); the `gain / (1 + gain)` reading of `benchmark` (matches
`_benchmark_strengths`, `omitted_variable.py:2760-2766`); the registered-study claim (same law, n = 1,500, same
learners, `cross_fit=False`, `ctmle-oat-per-arm-parametric.md`); the probe numbers (callback reads the committed
logs); links and anchors (link test passes). Refit-cell time is about 15 s, far inside the 5-minute budget, so
the additions below fit.

## Findings

### STALE

**ECT-S1. The `level L2` and "simulation study backs a pass" wording is not what the code means.**
Cells `generated-reading` and `refutation-reading`. The page says "`level L2` means a simulation study backs a pass
or fail at this number of refits", and that a pass or fail needs a backing study. In the registry, the
`generated_outcome` rows (`bias_band`, `se_ratio_band`, `coverage_band`) are `rung="L2"`, `exact=True`: the
reference is exact because the generated law has a known truth and i.i.d. draws, with no study behind it
(`src/cleverly/validation/_interpretation.py:15-21` and the rows at `:1764-1812`). The study-backed statement is true
only for the three descriptive tests of `refutation-reading`. Fix: in `generated-reading`, say the check is exact
because the outcome's true effect is known by construction, and a pass means each interval lies inside its declared
band at 400 refits. Keep the study-backed sentence for the three default tests. Size S.

**ECT-S2. The stored execution stamp and the printed version are 0.2.6; main is 0.2.8.**
Cell `setup` prints `cleverly 0.2.6`; the stamp records commit `5366debe` and `cleverly_worktree_clean: False`. No
test gates it (the consistency test is internal), and the nine cheap cells reproduce on 0.2.8, so no number has
moved. Fix: re-execute with `scripts/execute_notebook.py` when any other change lands in this notebook, so the
stamp names a clean tree and the current version. Do not open a row for this alone. Size S.

**ECT-S3. The grouped-patients remedy is offered without its support label, under the wrong section name.**
Cell `interpret`: "Standard TMLE can group them (`PointTreatment(cluster=...)`, see the [grouped-patients
example](cross-fitting.ipynb))". The target section is "Patients who share a navigator team" (R14 asks for the
section's name in words). On this page's configuration the clustered TMLE fit reads **experimental**: with a
made-up `day` column of 10 patients per cluster, `TMLEMethod` in sample gave `experimental` ("No registered study
covers this configuration. Nearest row: T01.binary ... differing on dependence") and the same fit at
`CrossFitting(n_folds=5)` gave `supported` (row `T10.unweighted`). Fix: name the section, and say the grouped fit
is supported when cross-fitted. Size S.

### MISSING-USE

**ECT-U1. The point bound on the collaborative fit is never run, and the page's sentence about it is
incomplete.** Cells `sensitivity-heading`, `sensitivity`, `sensitivity-reading`.
The page says "`cleverly` refuses the bound for this collaborative fit", bounds the standard fit instead, and calls
the result "a rough guide" for the collaborative one. `example-notebooks.md:267` (row "C-TMLE") asks for
`robustness_value()`, `omitted_confounding()` and `simulated_confounding()` on the selecting fit, with a declared
point bound; the code supports it (`omitted_variable.py:1068`, `1176-1243`, `2804-2849`).
Run on main: `collaborative.sensitivity.robustness_value(assume_consistent_mechanism=True,
mechanism_learner=LogisticRegression(C=np.inf, max_iter=1000))` returns `rv = 0.111` (standard fit: 0.122), and
`omitted_confounding(cf_y=0.1, cf_d=0.05, ...)` returns the range [0.0573, 0.2393] ("range excludes 0"). Limits of
this route: it is a point bound with no one-sided limits and no `rva` ("No one-sided limits or limit robustness
value"), `elements()` and `benchmark()` stay refused on the collaborative fit, and without `mechanism_learner=` the
per-arm fit refuses even under the declaration (the callback's `_check_bound_limit` pins that).
Fix: add the declared `rv` and one point-bound row for the collaborative fit beside the standard fit, state the
declaration and the learner in the reading (the doc's rule), and replace "rough guide" with the two numbers. Update
`_check_bound_limit` and add the new calls to `check_refits`. Size M.
Interaction with ECT-U1: `example-notebooks.md:297` lets a page keep the simulated-confounder surface only "when it
is the only sensitivity output that reads the page's own fit". Once the collaborative fit has its own bound, the
`stress` section no longer qualifies on that ground. Decide then whether it stays as the failure-mode lesson or
shrinks to one sentence and a link to `point-treatment-tmle.ipynb`.

**ECT-U2. The cross-fitted per-arm collaborative interval is delivered and not shown.**
Cells `collaborative`, `method-evidence`, and the comment in `tmle` ("With flexible learners, use
`CrossFitting(n_folds=5)`"). X58 part (c) is delivered (`roadmap-delivered.md:15`;
`method-evidence/outcome-adaptive-per-arm-c-tmle-parametric-crossfit.md`); the user guide says "Studies cover
in-sample fits and five-fold cross-fitted fits" (`methods-learners.md:141`). Run on main: the same page fit at
`CrossFitting(n_folds=5)` gives 0.148 (0.092, 0.203), SE 0.0285, `Out-of-fold predictions: 5 folds`, inference
`influence_curve`; at `repeats=3` the support label is `supported` (row `C11.repeated`); at 3 folds it prints the
interval under `experimental`. The page's comment is misleading for this method, because a flexible learner gives
the collaborative fit no interval at all. Fix: one cell under "Go deeper" that refits at 5 folds with the same
pair and prints estimate and interval next to the in-sample one; link the cross-fit study in `method-evidence`;
rewrite the comment. Size S to M.

**ECT-U3. C-TMLE0 (`strategy="derivative"`) is not mentioned.**
Cells `collaborative-reading`, `method-evidence`, `where-next`. It is the one collaborative strategy that selects
nothing and takes the ordinary TMLE interval and bound (`collaborative-tmle.md:397-440`;
`methods-learners.md:147-165`; study `method-evidence/ctmle-derivative.md`). Run on main with the page's models and a
logistic treatment learner: 0.160 (0.096, 0.223), 11 of 1,500 rows at the cap (standard: 15), label `supported`
(row `C10.in_sample`), and `robustness_value()` works directly (`rv 0.120, rva 0.081`). `where-next` tells a reader
who distrusts the outcome model to use standard TMLE or DR-TMLE and omits this option. Whether it belongs in the
tutorial or only in the user guide is a judgment call (**guess**: it adds a third estimate to a page whose lesson
is two). Fix, if kept: a short "Go deeper" cell and a `where-next` sentence. Size M.

**ECT-U4. No forest plot of the page's central comparison.**
`plotting.forest(tmle, collaborative, truth=truth["ate"])` runs on both fits (checked). The page compares the two
estimates and the known answer only in prose and a printed table. Fix: one figure in `collaborative`, with the
printed values already beside it. Size S.

**ECT-U5. The covariate-balance check is the clearest picture of the page's lesson and is absent.**
Cells `failure-mode`, `failure-reading`, `assessment-reading`. `cleverly.sensitivity.covariate_balance(fit)` and
`plotting.balance(fit)` run on both fits. Numbers on this page (absolute standardized mean difference,
before weighting, then after): standard TMLE readiness 0.385 to 0.004, need 0.029 to 0.004, staffing 1.159 to 0.004;
**collaborative TMLE readiness 0.385 to 0.256, need to 0.099, staffing 1.159 to 1.159**. So the collaborative weights
leave staffing, and most of readiness, unbalanced by design: they balance the predicted-success score only. A reader
who runs a balance check on their own collaborative fit will see this and may read it as a failure, and the page's
condition ("right only if the outcome model is right") is exactly what explains it. Only `plots.ipynb` uses these
tools today. Fix: print the two balance tables (or the plot with its values) in `failure-mode` and add two
sentences to `failure-reading` or `assessment-reading`. Size S to M.

**ECT-U6. The overlap figure is drawn for the standard fit only.**
Cell `failure-mode`: `plotting.overlap(tmle, ...)`. `plotting.overlap(collaborative)` runs too. The text says the
collaborative probabilities stay inside 0.1 to 0.9, and the second panel would show it. Fix: draw both, standard and
collaborative, with the weight table beside them. Size S.

**ECT-U7. The truncation curve is never run on the standard fit.**
Cell `tmle` prints note [2] ("cleverly limited the estimated treatment probabilities ... result.diagnostics.
truncation_curve() shows the estimate under other limits") and the page leaves the pointer unused, on a page about
extreme weights. Run on main: `tmle.diagnostics.truncation_curve()` gives eight caps from 0.001 to 0.2; psi
0.1633 at 0.001, 0.1629 at the fitted 0.0177, 0.1628 at 0.1, 0.1542 at 0.2. That reads "the cap hardly matters
here", which supports the page's argument that the weights hurt the interval (the SE), not the estimate. Fix: one
short cell and two sentences. Size S.

**ECT-U8. The assessment summary is never printed.**
Cell `assessment` prints only `assessment.attention` and AUCs. `collaborative.assess().summary()` has useful lines
the page leaves out: "0.0% of units were capped at [0.018, 0.982]", the E-value (2.06 for the estimate, 1.71 for
the interval), `equations solved: passed`, and the list of 12 checks not run with the reason each omitted-variable
row is refused on this fit. Fix: print the summary once and read three lines. Size S. Optional.

**ECT-U9. The "wrong outcome model" caveat is asserted and not shown.**
Cells `collaborative-reading`, `where-next`. The page's main caveat is that collaborative TMLE needs the success
model right, and "a large gap warns of a wrong one". No cell fits a wrong model. The study has the cell
(`pseudo_true`: the interval covers the limit psi*, not the truth; `collaborative-tmle.md` "support limits"). **Guess,
checked once:** I tried `ParametricOutcome(features="main_terms")` (shared arm slopes) on this law over 60 draws
(seeds 100-159). The gap `|collab - standard|` had median 0.015 and 95th percentile 0.037, against 0.018 and 0.033
with the right model, so this misspecification does not separate and the "warns" sentence has no support from it.
A demonstration needs a stronger misspecification and a seed sweep of at least 60 draws before any wording
(`example-notebooks.md` rules for readings). Until then, soften "a large gap warns of a wrong one" or cite the
study cell. Size M (probe, then a cell and callback).

**ECT-U10. Risk ratio and odds ratio are available for this fit and not used.**
`study.identify(RiskRatio(reference=0)).estimate(method=<same collaborative method>)` gives 1.361 (1.208, 1.532),
and `OddsRatio` gives 1.82 (1.45, 2.28) (both ran). The question is a success rate, so a ratio is a natural second
reading. Judgment call, low priority (**guess**: the page may be better without them; `population-impact` already
shows these estimands). Size S. Optional.

**ECT-U11. DR-TMLE is recommended in `where-next` and never run, and the page's outcome model cannot be reused.**
Cell `where-next`. `DRTMLEMethod(models=ModelSpec(outcome_learner=ParametricOutcome(...), ...))` on this frame raises
a raw `ValueError: the outcome design needs 1 treatment column(s) followed by at least one covariate; got shape
(735, 1)` from `estimators/_nuisance.py:1223`, while `outcome_learner=GLM()` works (0.157, 0.092 to 0.220,
`supported`). The `tmle` cell's comment ("collaborative TMLE below reuses it") invites reuse of `outcome_model`. Fix:
either a short DR-TMLE cell with a learner that works, or a `where-next` sentence naming the learner. See also the
code note below. Size S to M. Optional.

### MISSING-PAGE

**ECT-P1. The conclusion does not say the page shows one simulated draw.**
Cell `interpret`. `example-notebooks.md:239` and rule R10 require one sentence, once, in the conclusion. A search
of the whole notebook for "draw" finds no such sentence (only the 2,000-draw probe). Fix: one sentence. Size S.

**ECT-P2. The estimate sections have no settings list.**
Cells `tmle-heading`, `collaborative-heading`. `example-notebooks.md:87` asks for "each fit, with each setting
explained in a short list". The page explains `strategy` and `oat_design` in prose and code comments and leaves
`ModelSpec`, `CrossFitting(enabled=False)`, `Runtime`, `ParametricMechanism(degree=3)` and the `C=np.inf` choice to
comments. Fix: a short list after each fit. Size S.

**ECT-P3. `method-evidence` lacks the two sentences the doc requires and misses two studies.**
Cell `method-evidence` against `example-notebooks.md:307-320`. (a) The page's own simulation
(`reviews/notebook-review/probes/collaborative-tmle-oat/`) is not labeled "not a simulation study that validates
the method". (b) The gap sentence names flexible learners only. It leaves out that the registered per-arm study is
in sample (the cross-fit study and its 5-fold-only scope are not linked; see ECT-U2) and that the derivative study
is unlinked (ECT-U3). Fix: add the label sentence and the gap and link sentences. Size S.

**ECT-P4. No tutorial runs a collaborative fit on a time-to-event outcome, and the family table omits that family.**
`CollaborativeTMLEMethod` on `TimeToEvent` (the "Collaborative TMLE of a risk curve" row of the implementation
matrix, `technical-reference/index.md:51`; study `method-evidence/survival-ctmle.md`; user guide
`survival.md:648-665`) appears in no notebook (`grep -l CollaborativeTMLEMethod docs/examples/*.ipynb` lists only this
one, and it uses a point treatment). The "Worked examples by method family" table
(`example-notebooks.md:321-366`) has no row for it. Computing the difference between the matrix's 41 families and
the table's 35 rows gives seven missing families: this one, "Hazard targeting beyond a held baseline treatment",
"Drift-corrected survival TMLE", "Continuous-time survival and competing risks", and the three conditional-effects
rows (CATE and log-CRR projections, targeting curves, external scores). Fix: add the seven rows to the table
(S), and decide whether the risk-curve family gets a tutorial (L, **guess**: it fits in `longitudinal-survival.ipynb`
or `discharge-to-readmission.ipynb` as a section rather than a new page). Size S for the table, L for the page.

## Notes outside this notebook (for the coordinator)

- Technical entry `collaborative-tmle.md:147` and the row at `scope-and-refusals.md:159` say the omitted-variable
  outputs refuse "on every strategy except `derivative`". They do not mention that `assume_consistent_mechanism=True`
  lifts the refusal for a selecting C-TMLE fit (`validation-methods.md:996` and `example-notebooks.md:267` do). That
  is a stale sentence in a technical page, owned by whoever reviews the technical reference.
- `DRTMLEMethod` with `ParametricOutcome` raises a bare `ValueError` about a design shape from deep in
  `_nuisance.fit`, not a `MethodConfigurationError` or `CapabilityError` that names the learner (ECT-U11). Code
  finding, not a docs finding. Reproduce with the `outcome_model` and frame of the page.
- `refute`'s signature annotates `simulated_outcome` as `GaussianAdjustmentOutcome | LogisticHazardOutcome |
  MultinomialHazardOutcome | None` (`validation/refute.py`), and the page passes `BernoulliAdjustmentOutcome`, which
  works. The annotation is stale. Code nit.

## Suggested groups for the roadmap

1. **Collaborative page, sensitivity and evidence (M to L):** ECT-S1, ECT-U1, ECT-U2, ECT-U3, ECT-P3. They share the
   callback edits (`_check_bound_limit`, `REFIT_CELLS`) and one re-execution.
2. **Collaborative page, plots and checks (M):** ECT-U4, ECT-U5, ECT-U6, ECT-U7, ECT-U8. ECT-U5 carries the
   substantive reading. Do not start ECT-U9 before a seed sweep chooses the misspecification.
3. **Page conformance (S):** ECT-P1, ECT-P2, ECT-S2, ECT-S3. Do these in the same change as group 1 or 2, so the
   notebook is re-executed once.
4. **Collaborative risk curve family (S for the table, L for a page):** ECT-P4, to merge with the survival
   notebooks' reviews.
5. **Optional, judgment calls:** ECT-U9, ECT-U10, ECT-U11.
