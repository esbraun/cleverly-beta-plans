# Docs review: `docs/examples/sequential-pricing.ipynb`

Reviewed at `esbraun/cleverly-tmle` origin/main `d30703e` (package version 0.2.8). Read-only review: no
docs or code were edited and no PR was opened. Cells are named by id (index in brackets).

## How this was checked

- Read `CLAUDE.md`, `docs/development/writing-for-readers.md`, `docs/development/example-notebooks.md`,
  `docs/technical-reference/index.md` and the sections of `longitudinal-tmle.md`, `inference.md`,
  `validation-methods.md`, `roadmap.md` and the `mtp-*` study pages that the notebook cites.
- Targeted tests only: `pytest tests/unit/test_documentation_runtime.py -k sequential-pricing`
  (6 passed, 14 s; the fast tier runs every non-refit cell and the callback).
- Re-ran the ten non-refit code cells in one namespace and diffed each printed output against the stored
  output. Every output is identical except the version line in `setup` (F07). The `refute` cell, the
  only refit cell, was **not** executed.
- Probed the fit with fast explicit learners: other estimators, `RegimeMean`, `diagnostics.influence()`,
  plots, a tuned cap, `variance="policy_weighted"`, and `refute_refusal` for each skipped check. Each probe
  is cited under its finding. Probe scripts are in the reviewer's scratchpad, not committed.
- `scripts/render_for_reader_review.py`: gated measures PASS, **2,588 of 2,600** main-path words.
  `python -m tests.prose --path`: one finding, already accepted in `tests/prose-report.md`.
  **Sizing consequence:** the main path has no room. Every addition below goes under "Go deeper" or
  replaces main-path text.

## Methods and tools the notebook uses

`make_sequential_pricing` and its `truth`; `pricing_protocol()` / `StudyProtocol`; `CausalStudy`,
`LongitudinalTreatment(continuous_treatment=PRICE_BANDS)`, `study.identify(RegimeContrast(PRICE_PLANS,
reference=...))`; `PRICE_PLANS` and `price_rise` (modified treatment policies at each node, hand-written
`ModifiedPolicy`/`Piece`/`Support` shown in a comment only); `TMLEMethod` (longitudinal TMLE) with
`ModelSpec(ratio="classifier")`, `CrossFitting(enabled=False)`, `Runtime`, `Targeting(q_bounds=(0, 10))`
for revenue; `result.estimates`, `.support.label`, default simultaneous bands (printed, not read);
`result.diagnostics.support()`; `result.assess()` with `report("support")` and `report("nuisance_models")`;
`refute` with `placebo`, `subset`, `random_common_cause` (`noise_nodes=True`), `bootstrap_stability` at
`n_replicates=10`; `cleverly.learners.thread_limit`; two plain scikit-learn regressions as the foil.

## Verified, no finding

The data and truth keys, the protocol text, the identify summary and conditions, every estimate in
`ltmle`, `revenue`, `failure-mode`, `support` and `assessment` (fresh run equals stored output); the
callback pins the "refuses" claims (raw 12% rise → `DataError`, static price → `CapabilityError`,
`IPWMethod`, empty baseline, `future_treatment`, `simulated_outcome`, `evalue` F16,
`simulated_confounding` F13). The roadmap anchors named in the page (F13, F16, X63 part (c), X82 part J)
exist and still say what the page says. The placebo-calibration sentence in `refute-reading` matches
`_BAND_CELLS["LJ1"]` (`validation/_interpretation.py`): a study-only `QuadraticLogistic` learner,
five-fold fits and 20 refits, so no user fit can reach the verdict. `dummy_outcome`, `simulated_outcome`
and `plasmode` are all refused on the binomial renewal fit, as the page says. Note
(`refute_refusal` probe: "cannot replace an original outcome family='binomial' with the registered
'gaussian' process").

## Summary

26 findings: **8 STALE**, **11 MISSING-USE**, **7 MISSING-PAGE**. Sizes: 12 S, 12 M, 2 L.
Guesses are marked GUESS. Everything else was checked against code, a stored output or a probe.

Suggested roadmap groups (the lead decides):

| group | findings | note |
| --- | --- | --- |
| A. Pricing page correctness refresh | F01, F03, F04, F05, F06, F07, F20 to F24 | one PR; markdown edits plus one `execute_notebook.py` pass; no study reruns |
| B. Pricing probe rerun | F02 | Python only, about 1.5 runner hours; then edit the Details numbers |
| C. Weights, intervals and figures | F09, F10, F11, F13, F16 | the heavy-weight toolkit of this fit; trims needed (F10, F13) |
| D. Other estimators and targets | F12, F14, F15 | Go deeper cells |
| E. Reference pages | F08, F25, F26 | `example-notebooks.md` table rows, a longitudinal user-guide section |
| F. Optional, needs a data-generator change | F17, F18, F19 | each moves every stored number of the page |

## STALE

**F01. STALE. Cell `protocol-reading` [12]. Size S.**
The page says a fit without a protocol prints `causal study protocol: absent` under
`summary(detail="full")`. The result summary now prints `No study protocol was recorded.`
Evidence: `src/cleverly/_summary/vocabulary.py:837` (`NO_PROTOCOL`);
`tests/unit/test_study_protocol.py:262-273` asserts that constant for the study section; probe: the page's
own fit without `protocol=` gives `['No study protocol was recorded.']` in `summary(detail="full")`. The old
string survives only in `protocol.py:257-267`, a helper the summary does not use. No callback line pins the
page's sentence, which is why it drifted.
Fix: quote the current sentence, or describe it without a backticked string (R15), and add an
`assert vocabulary.NO_PROTOCOL in ...` line to the callback.

**F02. STALE. Cells `ltmle-reading` [18], `revenue-reading` [21], `failure-mode-reading` [24],
`assessment-reading` [30], `refute-reading` [33] (all Details blocks). Size M.**
The repeated-draw counts were computed with the identity Wald interval, which was the default before the
asymmetric-interval change. The interval the page shows is now MOVER for the renewal contrasts and the
skew-widened t for the revenue contrasts. For seed 1000, `sweep.csv` holds `-0.1152, -0.0899` (renewal rise),
`-0.4224, -0.2035` (revenue rise) and `-0.0307, 0.1792` (revenue cut). The stored notebook output holds
`-0.1154, -0.0900`, `-0.4241, -0.2033` and `-0.0362, 0.1798`. The sweep columns equal `psi ± 1.96 se` to four
places, so the 186/187/184/191 coverage counts, "interval contained zero on 60 of 200" and the 94.5%
placebo figure all describe an interval the reader never sees.
Evidence: `reviews/notebook-review/probes/sequential-pricing/sweep.csv` (row seed 1000);
`docs/technical-reference/inference.md` "Small-sample scale" (lines 39-110: "the longitudinal estimators
for a contrast of two bounded levels" take MOVER); `docs/technical-reference/method-evidence/asymmetric-wald-intervals.md`.
The callback checks only row 0's `psi` and `se` (`tests/unit/tutorial_semantics/sequential_pricing.py:934`
onward), so it cannot see this.
GUESS: the counts move by a few draws, not by a lot, but nothing here shows it.
Fix: rerun `sweep.py` (200 draws, about 18.6 s each, about 1 h) and `placebo.py` (400 draws, about 20 min)
on current main in a runner thread; regenerate the logs and csv; update the Details numbers,
`UNPRINTED_DECIMALS` and the callback asserts; add a callback check that sweep row 0's `lo`/`hi` equal the
page's printed interval so the probes cannot drift again. The same check should name which interval the
probes measure.

**F03. STALE. Cell `other-estimators` [37], read with the `identify` output [14]. Size S.**
"Three other estimators could answer the same question" is followed by a table of LTMLE, SDR,
g-computation and IPW. The `identify` output on the same page lists the methods that fit: `tmle`, `sdr`,
`gcomp`, `parametric_gformula`. IPW is not among them and the page says it refuses. So the three others are
SDR, g-computation and the parametric g-formula, and the table has no row for the last.
Evidence: `identify` output in cell 14; probe: `SDRMethod` fits in 3.4 s (-0.1025, interval -0.1154 to
-0.0900, label `supported`), `ParametricGFormulaMethod` fits (-0.1053), `GComputationMethod` fits and
withholds the interval with sklearn learners (`CapabilityError: .ci is not defined here`); callback
`_check_refusals`: `IPWMethod` raises "IPW of a modified treatment policy".
Fix: say three others fit and name them; keep IPW as one sentence about a fourth that refuses; link
`parametric-gformula.md` and `sequential-baselines.md`.

**F04. STALE. Cell `other-estimators` [37], SDR row. Size S.**
"Its interval runs short under heavy weights, which the technical entry measures on other data." The
technical entry and `mtp-pricing` measure SDR on this page's own law: at three nodes the SDR default
interval passes (coverage 0.932 to 0.947, `pricing_sdr_tau3`), and at five nodes the cut's interval reads
0.919 (red). `G39.sdr.tau3` is a support row for this configuration.
Evidence: `docs/technical-reference/method-evidence/mtp-pricing.md` accuracy table;
`src/cleverly/_support_rows.py:5316` (`pricing_sdr_tau3` in `G39.sdr.tau3`);
`docs/technical-reference/longitudinal-tmle.md` "The interval under heavy cumulative density ratios".
Fix: state what the study measured on this law (passes at three months, the cut runs short at five), by link,
not "on other data".

**F05. STALE. Cell `ltmle-reading` [18]. Size S.**
"The label does not look at the models or the plan." The key reads the plan family
(`regimens=("mtp",)`), engine, node count, splitting, outcome scale, ratio route, missing-data kind and
treatment kind. It does not read the learners, the sample size, or which rise factor or which of the plans.
Evidence: `src/cleverly/_support_rows.py:5271-5321` (docstring and `long_row` call);
`docs/user-guide/longitudinal.md:446` ("The label checks the plan family of the fit").
Medium confidence: the sentence is half right. Fix: "The label reads the kind of plan, the number of months,
the splitting, the outcome scale and the ratio route, and not the learners, the sample size or the size of
the rise."

**F06. STALE. Cell `sensitivity` [34]. Size S.**
"`cleverly` has no bound yet ... (it is on the roadmap)" links the roadmap page with no item. The refusals
the fit itself prints name F16 (`omitted_confounding`, `robustness_value`, `evalue`, `benchmark`, `contour`,
`marginal_bounds`, `missingness`, `tipping_gamma`) and F13 (`simulated_confounding`).
Evidence: probe of `result.assess().to_frame()` (ten sensitivity rows, all `unavailable`, each with its F
number). `skipped-checks` [38] already names F16 and F13 in plain text, but without links.
Fix: link `../roadmap.md#f16-longitudinal-sensitivity-bound-estimation` and
`../roadmap.md#f13-longitudinal-simulated-confounding-replay` in the sentence that needs them.

**F07. STALE. Cell `setup` [3] and the execution stamp. Size S.**
The stored output prints `cleverly 0.2.4`; the package is 0.2.8. The stamp records `cleverly_version`
0.2.4, `cleverly_worktree_clean: false` and commit `26d6a178` (not in main's history). 22 of 22 notebooks
print the version, so `execute_notebook.py --check` will name this cell on every notebook at every release.
Evidence: diff of the re-run `setup` cell; `docs/development/contributing.md:104-121` (the recorded half is
not gated).
Fix: handle once for all notebooks (re-execute at the release bump, or have the check ignore this line).
This notebook should not carry its own patch.

**F08. STALE. `docs/development/example-notebooks.md` lines 342 and 349. Size S.**
Row "Continuous policies at declared boundaries, with learned and tuned inputs → sequential-pricing": the page
shows a classifier-learned ratio and nothing tuned (no tuned cap, no learned density). Row "Sequentially
doubly robust longitudinal estimation": "no tutorial fits end-of-study SDR", yet SDR has a supported row at
this page's configuration (`G39.sdr.tau3`) and fits it in 3.4 s.
Fix: either add the tuned-cap and SDR cells (F15, F12) or narrow the rows to what the page shows.

## MISSING-USE

Each item runs on this fit as stated. Place all of them under "Go deeper" (budget: F-sizing above).

**F09. MISSING-USE. Cell `assessment` [29] and its reading [30]. Size S.**
`result.diagnostics.influence()` is the diagnostic that backs the page's own claim that "a few subscribers
carry the interval", which the page only reports from the 200-draw sweep. Probe output on this draw: Kish
effective rows **433.7** (rise) and **105.7** (cut) of 10,000; variance relative SD 0.047 and 0.097 (below
the 0.125 warning level); skewness -1.3 and -6.7. The user guide says `run_all()` does not include it, so
the assessment ledger omits it (`docs/user-guide/longitudinal.md`, option table, last row).
Fix: one cell and two sentences in the assessment section: the cut's interval rests on about 106 effective
rows although 1,554 effective rows carry the weights. Add `plotting.influence(result)` only if F10 happens.

**F10. MISSING-USE. Whole page (it has no figure). Size M.**
`cleverly.plotting.weights(result)` is built for this story (docstring: "at which time point do a
longitudinal fit's weights grow too large?"; it has a branch for modified-treatment nodes,
`plotting/_weights.py`). `forest(result, truth=...)` draws the contrasts, and `influence(result)` and
`calibration(result)` also draw on this fit. `overlap` refuses (continuous first node) and `curve` refuses
(end-of-study outcome), so the page should not promise them. `plots.ipynb` shows `weights` and `forest`
on other data. Probe: `forest`, `weights`, `influence`, `calibration` returned figures; `overlap`,
`curve`, `bootstrap`, `repeats` raised refusals or `ValueError` on this fit.
Fix: add a forest plot of the contrasts in "Effect on renewals" and the weights plot in "Check the weights and
the models", each with the printed values that already exist (the page prints both tables, so the
`test_every_published_figure_has_a_non_image_companion` rule is met). Needs one main-path word trade-off
(budget 2,588 of 2,600).

**F11. MISSING-USE. Cell `ltmle-reading` Details [18] and cell `assessment-reading` [30]. Size M.**
`variance="policy_weighted"` is the shipped remedy for the situation the page measures (the cut's weights
reach 31, effective size 15.5%, 36 of 200 sparse-influence warnings). The user guide recommends it
(`docs/user-guide/longitudinal.md:426`); the page never mentions it. Probe: via `LTMLE(..., ratio="classifier",
n_folds=1, simultaneous=False, variance="policy_weighted")` the fit runs in 6.3 s and gives the rise
-0.1025 (SE 0.0065, interval -0.1154 to -0.0897) and the cut 0.1050 (SE 0.0079, interval 0.0890 to 0.1204),
`variance_source` = `policy_weighted`, label **`experimental`**. It is experimental at three months
because no gated cell measures that configuration (`_support_rows.py:2994`, "held-out learner screen read
SE ratio 1.079 to 1.085 and coverage 0.965 to 0.968 ... not a gate"). It is not reachable from the
`TMLEMethod`/`CausalStudy` route the page uses: `Inference` has no `variance` field
(`src/cleverly/methods.py:777-841`), and the option refuses `simultaneous=True`, cross-fitting and
`n_bootstrap`.
Fix: a Go-deeper cell that refits both plans with the direct `LTMLE` call and prints the widened intervals
beside the default, with the experimental label read in plain words. Separate code question for the lead:
expose `variance=` on `Inference` so a `CausalStudy` user can reach it (not part of this notebook).

**F12. MISSING-USE. Cell `other-estimators` [37]. Size M.**
All three alternatives that `identify` lists run here (F03). The comparison that teaches something on this
page is on revenue: the page keeps a wrong linear outcome model "to show what a wrong outcome model costs"
and says the model carries most of the bias, but never shows what the correction step removed.
`GComputationMethod` with the same outcome learner prints the uncorrected estimate; SDR (supported row
`G39.sdr.tau3` for renewal) shows the other doubly robust route. Fit costs: SDR 3.4 s.
Per `example-notebooks.md` ("Comparisons") a comparison needs the estimand, assumptions, mechanism,
evidence and reading, and goes under Go deeper.
Fix: replace the prose table by two short fits (SDR on renewal, g-computation on revenue) with a `forest`
plot or table. Caveat: g-computation hides its interval when a regression is not a `cleverly.learners.GLM`;
read the point estimate only, or use `GLM` learners.

**F13. MISSING-USE. Cell `ltmle` [17]. Size M.**
The main output carries warning [1] ("The models were fitted and evaluated on the same rows ... With
flexible learners this can make the interval too narrow; cross-fitting ... gives out-of-fold predictions")
and the page never reads it; the code comment points the reader to `CrossFitting(n_folds=5)` for flexible
learners. The cross-fitted configuration has a supported row for a binary outcome on the classifier route
(`G39.ltmle.tau3_cross_fitted`, cell `crossfit_ltmle_learned_classifier_tau3`, `_support_rows.py:5324`);
revenue has none (stays experimental). A refit with five folds also turns the nuisance report from
`in_sample` to out-of-fold.
Fix: one Go-deeper cell: refit renewal with `CrossFitting(n_folds=5)`, print both contrasts beside the
all-rows fit and the new AUC and calibration slope, and say in one sentence that revenue has no support row.
Cost is about five times the 3-second fit. Note for any `refute` rerun on it: the calibrated placebo scope
needs a study-only learner (see "Verified"), so the verdict stays `descriptive`.

**F14. MISSING-USE. Cells `plan` [1], `ltmle` [17]. Size M.**
The question asks "what share would renew ... and what would month-3 revenue be" under the rise, but the
fit reports only contrasts; the level under each plan appears only in the `truth` printout. A
`RegimeMean(PRICE_PLANS)` fit on the same method gives levels with intervals. Probe: renewal 0.7396
(0.7309 to 0.7481) engine, 0.6371 (0.6206 to 0.6532) rise, 0.8446 (0.8275 to 0.8602) cut; truth 0.7301,
0.6298, 0.8450. Note the engine-price interval misses the truth by 0.0008: a draw, but it argues for reading
levels as context and contrasts as the answer.
Fix: print the three renewal levels (and the revenue levels) so the manager's "from what to what?" has an
answer. Budget: replace the `truth` level printout in `data` rather than add words.

**F15. MISSING-USE. Cell `support` [26] or a new Go-deeper cell. Size M.**
A price cap learned from the data, for the case where the engine's band is not recorded:
`Scale(1.12, cap=SupportBoundary(LinearQuantileRegression(features=("engaged_t",)), q=0.95),
target="population")` at each month, from `cleverly.interventions`. Probe: it fits in 6.8 s and gives
-0.0849 with label `experimental` ("Nearest row: G39.ltmle.tau3 ... differing on options (tuned_cap=True)").
Its evidence is `mtp-tuning` (two decisions). The `longitudinal-tmle.md` table lists this family
("learned and tuned inputs") as the one this page shows (see F08).
Decision for the lead: add it as a labelled-experimental lesson, or narrow the F08 table row. Do not add it as
a default path.

**F16. MISSING-USE. Cell `assessment-reading` [30]. Size S.**
The reading says the classifier behind the weights is not scored and tells the reader to "refit with another
classifier and compare the estimates"; the page does not. Each refit takes about 3 seconds. The nuisance report
prints `not scored: continuous node ratio estimated by classification, no density`.
Fix: refit with two other classifiers (a degree-3 logistic and a regularized booster) and print the two
contrasts in one table. Say plainly that agreement does not prove the ratio is right.

**F17. MISSING-USE (optional). Cell `refute` [32]. Size M.**
`bootstrap_measurement_error` has no use in any example notebook (grep of `docs/examples`). On this page
`usage` is a score. Probe: `refute_refusal` accepts `BootstrapMeasurementError(variables=("usage",))`
but requires at least 40 draws ("asked for 20 draw(s) under a rule that requires 40"), and refuses
`engaged_1` ("its values are all 0 or 1, and a panel carries no categorical metadata, so relative Gaussian
noise would make a binary column real-valued"). That is a limit worth one sentence.
Per the checks rule in `example-notebooks.md` a further check needs a reading that changes the
conclusion: judgment, so low priority. Cost: 40 refits, which doubles the page's refit budget.

**F18. MISSING-USE (optional). Cells `skipped-checks` [38], `refute` [32]. Size L.**
`negative_control_outcome` is the only refutation check that can bear on a missing confounder, and the page
says no pre-month-1 measure exists. The generator draws no unrecorded cause, so even a pre-period measure
would test nothing. Adding one means a second law with an unrecorded cause, which moves every stored number,
the `truth` keys and the three probes. GUESS on value: low unless F02's rerun is already paid for.

**F19. MISSING-USE. Whole page; data. Size L.**
Dropout at a continuous-policy node has support rows (`G39.ltmle.tau3_cross_fitted_censored`, `mtp-pricing-censored`;
`_support_rows.py:5371`) but only the study's own law carries it. `make_sequential_pricing` has no dropout
argument (`src/cleverly/datasets/pricing.py:502`), so the page cannot show it, and the examples index says
"No one leaves the data before the outcome". Needs a generator change, a protocol change and a rerun.
Do last, and only if the lead wants a censored price example.

## MISSING-PAGE

**F20. MISSING-PAGE. Cells `association` [8] and `association-reading` [9]. Size S.**
The outline row "Why a simple comparison misleads" asks for "the naive difference beside the known answer".
The cell prints three group-mean tables and no naive estimate. The page's naive numbers (`omit` -0.0202,
`adjust` -0.0796 against -0.1003) arrive two sections later.
Evidence: `example-notebooks.md:85`. Fix: move the one-line `omit` result into `association-reading`, or
rename the section to say it shows the associations only. Budget-neutral if it replaces a table.

**F21. MISSING-PAGE. Cell `skipped-checks` [38]. Size S.**
`example-notebooks.md:300-302` says to state each refused check once, in one sentence inside the reading
that needs it, "and not in a section of its own", and to link `point-treatment-tmle.ipynb` for a named
check. The page has a section of its own and no link to `point-treatment-tmle.ipynb`. The two paragraphs also
repeat what `refute-reading`, `sensitivity` and `other-estimators` say.
Fix: fold each refusal into its reading; link `point-treatment-tmle.ipynb` once for the checks that page runs.
Nets a few hundred words back to the main path (and gives room for F10 and F14).

**F22. MISSING-PAGE. Cell `method-evidence` [36]. Size S.**
`example-notebooks.md:318-319` requires a link to the "Validation issues special to this method" section of
the technical entry. The cell links `longitudinal-tmle.md` without it. Fix: add the link to
`../technical-reference/longitudinal-tmle.md#validation-issues-special-to-this-method` (that heading exists;
R14 prefers a heading that is meant to stay, and the dev page itself requires this one).

**F23. MISSING-PAGE (judgment). Cells `ltmle` [17], `revenue` [20]. Size S.**
The outline asks each fit's settings to be "explained in a short list". The page explains them in code
comments and one paragraph; there is no list, and `Targeting(q_bounds=...)` first appears in the heading's
prose without a plain meaning. The comments cost no words, so this may be an intended trade. Say so in the
roadmap item or add a three-line list.

**F24. MISSING-PAGE. Cell `where-next` [39]. Size S.**
Links missing that the page's own content calls for: `interventions.ipynb` (the one-decision version of the
same continuous policies; the dev table puts "Continuous modified treatment policies" there),
`point-treatment-tmle.ipynb` (the sensitivity tools this page cannot run), `cross-fitting.ipynb` (the fix the
output warning names), `plots.ipynb` (if F10 is not done). The existing links resolve and say what they say.

**F25. MISSING-PAGE. `docs/user-guide/longitudinal.md`. Size M.**
The page sends the reader to the longitudinal user guide "to read a panel and report the simpler
comparisons". The guide has sections for dynamic rules and stochastic policies but none for a continuous-dose
policy over time: declaring a band (`continuous_treatment=`, `Support`), writing a map with `Piece`, the
classifier ratio, `Targeting(q_bounds=)` for a continuous outcome, and `variance="policy_weighted"` (mentioned
only inside the bootstrap section). The only user-level text is two sentences in `docs/user-guide/estimands.md:544`
and the technical entry. Fix: add a section "Declare a continuous-dose policy over time" with a short example,
linking the notebook for the full analysis.

**F26. MISSING-PAGE. `docs/development/example-notebooks.md`, "Sensitivity analysis for each kind of fit"
table. Size S.**
No row names the case this page is: a longitudinal fit with a modified treatment policy at a node. Every
sensitivity and benchmark call refuses it (F16, F13, X63 (c) for the covariate-drop benchmark); the page runs
none and reads the refusals. Fix: add a row saying what runs (nothing), what to say, and the three roadmap
anchors, so the page's missing "What if a confounder is missing?" section is by design and not by omission.
Also state the case for `longitudinal TMLE ... other than the two below`, whose row asks for a covariate-drop
refit that this fit's empty-baseline refusal prevents.
