# Docs review: `docs/examples/dose-response.ipynb`

Reviewed at `esbraun/cleverly-tmle` `origin/main` d30703e (`cleverly` 0.2.8). Review only: no docs or code
were edited and no PR was opened. Probe scripts are in `docs-review/ex-dose-response-probes/`.

## How this was checked

- Read `CLAUDE.md`, `docs/development/writing-for-readers.md`, `docs/development/example-notebooks.md`,
  `docs/technical-reference/index.md`, `docs/technical-reference/dose-response.md`, both dose-response study
  pages, the `DoseResponse` and `DoseResponseTMLE` source, `tests/unit/tutorial_semantics/dose_response.py`, and
  the dose-response rows of the roadmap.
- `python scripts/execute_notebook.py docs/examples/dose-response.ipynb --check` (14 s, exit 1). Every number
  reproduces. Only two outputs differ (finding S6).
- Targeted tests for the stem: `pytest tests/unit/test_documentation_runtime.py tests/unit/test_documentation_links.py -k dose-response`
  gave 18 passed. `python -m tests.prose --path docs/examples/dose-response.ipynb` reports only the advisory
  count of 8 sentences over 30 words. The full suite was not run, and the notebook has no refit cells
  (`REFIT_CELLS = ()`).
- Probes on the notebook's own configuration (same generator, seed 2, learners, bins), with the assessment
  surface the page never calls. Scripts: `probe_notebook_fit.py` (the page's fit, reproduces its estimates to
  three decimals), `probe_seeds.py` (seeds 3 to 8), `probe_plots.py`, `probe_refute.py`.
- Not verified: the rendered pixels of the figure (I did not look at the image), and the stored claim that the
  bars at 30% "stretch across most of the plot".

## Methods the notebook uses

Data: a simulated continuous dose (discount) with two confounders and a binary outcome, an inline generator.
Fit: `DoseResponse` declaration (6 doses, 2 bandwidths, `support=(2, 32)`, `nodes_per_piece=8`) and one
cross-fitted `DoseResponseTMLE` (gradient boosting outcome model, logistic-regression hazard for the binned
dose density, `density_bins=12`). Reads: `result.to_frame()`, `result.estimate(h, dose).inference` and
`.support.label`, `result.pair_support` columns through `to_frame()`, `result.quadrature_shift`,
`result.band.critical_value`, `.pointwise_critical_value`, `.support.label`, `curve.weight`, `curve.pairs`,
`curve.support_floor`, `plotting.curve(..., truth=)`. No `CausalStudy`, no `StudyProtocol`.

## What checked out (no finding)

- Every API call in the code cells is valid on 0.2.8, and a fresh run reproduces all printed numbers.
- Every number in the prose matches a stored output (the prose decimals test passes).
- The conditions text matches `dose-response.md` (the range must sit inside the observed doses; the fit refuses
  a range that reaches past them; the band covers any declared bandwidth chosen after the fit; a pointwise
  interval at a chosen bandwidth is not adjusted; the quadrature warning level 0.05).
- The label claims match `DOSE_RESPONSE_MEASURED` and the stored output: pairs above the floor read
  `supported`, the two 30% pairs and the band read `experimental`.
- The weights Details block matches the technical reference (signed weight at the end of the range,
  `-0.92/h`, about 7.5 times the interior squared weight).
- The links resolve, including `../user-guide/estimands.md` ("A curve over a continuous dose") and both study pages.

## STALE

| id | cell and line | what is wrong | evidence | proposed fix | size |
| --- | --- | --- | --- | --- | --- |
| S1 | `declare` (code comment, line 331) and the `declare-reading` text (line 346): "default 4", "uses 8 rather than the default 4" | `DoseResponse.nodes_per_piece` defaults to 8, so the page presents the default as a choice it made and quotes a wrong default. The stored output is unaffected because the page passes 8 | `src/cleverly/dose_response.py:230` (`nodes_per_piece: int = 8`), my probe prints the default 8, the study page lists "eight quadrature nodes per piece" as its setting. The callback asserts `nodes_per_piece == 8`, which still passes, so no test catches it. I could not find when the default changed: the history is squashed at `cad9419` | Drop the argument and the sentence, or say "the default of 8 nodes per piece is enough here" and keep the argument. Re-execute: the cell changes, the output does not | S |
| S2 | `method-evidence` (line 745): "A comparison with the R package npcausal has not reported yet" | The comparison has run and reported. Three of its six paired rows are red under `reporting`, one of them outside the pre-registered set, and the study page diagnoses all three | `docs/technical-reference/method-evidence/dose-response-npcausal.md` ("Results of the declared run"), `docs/technical-reference/method-evidence/dose-response.md` (opening paragraph), `docs/technical-reference/index.md:57`, `validation-grid.md:108`, roadmap rows `X93-upper-dose-calibration` and `X93-failure-worst-case` | Replace the sentence with one that links the study page, says it ran on a linear curve and that three of six paired rows are red with named owners, and says what that does and does not tell this page's reader (target recovery on a shared value, not a comparison of the two smoothers). The `unlinked-claim` rule needs the link | S |
| S3 | `refute` (line 703): "its result has no such methods, so this page cannot run them" | The result has them and each one refuses with a named reason. A reader who searches for the methods will find them | `src/cleverly/estimators/dose_response.py:217-286` (`diagnostics`, `sensitivity`, `validate`, `assess`). Probe: `result.diagnostics.refute()` raises `CapabilityError` ("no refutation test is derived for a kernel-smoothed dose-response curve ... X82"), every `result.sensitivity.*` entry raises `CapabilityError` naming X82 (bounds), X66 (simulated confounding) or "not a contrast" (E-value), and `result.assess()` prints 13 "Not run" rows, each with its reason | Say what is true in one sentence: `cleverly` has no refutation or missing-confounder check for this fit yet, and each call refuses. Link the reference ("Assessing the curve") and roadmap X82 part K. See P1 for where the sentence goes | S |
| S4 | `support-reading` (line 684): "At 25% the wider window has fewer effective rows than the narrower one, 155.6 against 207.6, which is why its interval is wider" | The cause does not carry the size of the effect. A Kish size of 155.6 against 207.6 predicts a standard error about 15% larger. The stored interval widths are 0.228 against 0.090, 2.5 times larger. The influence curve of the wide pair is far more concentrated: its influence-curve Kish is 1.6 against 104.2 for the narrow pair (U2). The prose attributes the whole gap to the clever-covariate Kish | Stored widths in `compare` output; probe `probe_notebook_fit.py` influence frame (`dose_response[h=5,a=25]` kish 1.556, `[h=2.5,a=25]` 104.173). The attribution is my inference from those numbers, not a measured cause | After U2, say what the printed numbers support: both windows rest on a few rows with very large weights, the wide one on fewer. Do not state a cause the Kish counts do not size | S |
| S5 | `identify` (line 290): the intervals "need ... both models ... reasonably accurate ... The data cannot confirm it" | Half true. The data cannot confirm the discount model, but the fit reports the outcome model's out-of-fold calibration, AUC, Brier score and log loss, and the page never shows them. On this fit the calibration slope is 0.943 (SE 0.047), AUC 0.704, and the check reads "no problem these metrics can detect" | `result.diagnostics.nuisance_models()` (`src/cleverly/estimators/dose_response.py:611`, reference "Assessing the curve"), probe output. A calibration slope near 1 does not show the model is right (example-notebooks.md rule on in-sample or in-fold calibration readings; here it is out of fold) | Say the data can check the outcome model's out-of-fold predictions in part, cannot check the discount model, and show the check (U1) | S |
| S6 | `setup` output (stored line `cleverly 0.2.4`) and the `plot` output | The stored version string reads 0.2.4 on a 0.2.8 package, so the published page tells the reader an old version. `--check` fails on `setup` and on the figure repr (`780x480` stored, `1560x960` in my sandbox, probably my kernel's inline dpi, a guess, since `msm-projections` also stores 780x480) | `--check` output. Execution stamps of the 22 notebooks record 0.2.3 to 0.2.6; none is at 0.2.8 | Re-execute at the next release. Not specific to this page, so group it with the other notebooks (see group E) | S |

## MISSING-USE

| id | scenario need | what exists | evidence | proposed fix | size |
| --- | --- | --- | --- | --- | --- |
| U1 | Is the fit sound? The page hand-builds a support table but never runs the quick checks | `result.validate()` (3 checks: equations solved, overlap, outcome and treatment models), `result.assess()`, `diagnostics.score_equations()`, `diagnostics.nuisance_models()`, `diagnostics.support()`. On this fit: equations solved `passed` (all 12 pairs), overlap `needs attention` (the two 30% pairs), models `done` ("no problem these metrics can detect") | `src/cleverly/estimators/dose_response.py:237-286`, reference "Assessing the curve" (`dose-response.md:234`), probe output. The outline asks for an `assessment` cell reading the checks (example-notebooks.md "The page outline", "Check the fit") and the page has `support` instead | Add an `assessment` cell after the estimate: print `result.validate().summary()`, read the overlap line against the existing table, the model line (S5) and the equations line in two sentences. Keep the `support` table and its cell id. Update the callback (the three outcomes) | S |
| U2 | Is each interval trustworthy? The page's "supported" and its headline both rest on the clever-covariate Kish and the floor of 50 | `result.diagnostics.influence()` gives each pair's influence-curve Kish, skewness, kurtosis and `variance_rel_sd` | Probe, page's fit (influence-curve Kish at doses 5, 10, 15, 20, 25, 30): bandwidth 2.5: 104.5, 85.6, 178.8, **8.6**, 104.2, **2.6**; bandwidth 5: 108.9, 201.0, 527.8, **8.3**, **1.6**, **3.4**. Pairs above the 0.125 sparse-influence threshold (`src/cleverly/inference/sparse.py:80`): 20% and 30% at 2.5; 20%, 25% and 30% at 5, five in all. The headline separation (bandwidth 5, band at 5% ends 0.503, band at 20% starts 0.515) uses the 20% pair at influence-curve Kish 8.3 and kurtosis 480. Seeds 3 to 8, same configuration (`probe_seeds.py`, 6 draws, a probe and not a study): influence-curve Kish at (5, 20%) is 4.5, 329.5, 138.7, 428.1, 489.5, 181.3, so 2 of 7 draws including the page's are below 10. At (5, 25%) the clever-covariate Kish is below 50 in 4 of the 6 other draws (31.5, 31.5, 21.5, 14.9) and 155.6 on the page's draw. So "only the 30% pairs are flagged" is draw-specific | Run a seed sweep of at least 60 draws of the shown configuration, as example-notebooks.md asks before an interval is called sampling variation, then either (a) keep the page's draw and print `influence()` for the pairs it reads, saying the 20% pair rests on a few rows and the 0.012 gap between bands is not a margin to lean on, or (b) re-declare the doses and range so the headline pairs have enough support. Tie the diagnostic to roadmap X95 part (a), which already asks for a support diagnostic that tracks interval error. What the headline conclusion survives is not known: this is a flag, not a refutation (the registered study measured coverage on its own law) | M |
| U3 | A warning at fit time when the influence curve is concentrated | `warn_sparse_influence` and `SparseInfluenceWarning` exist. Only the longitudinal estimator calls them. `DoseResponseTMLE.fit` emits only the Kish-floor warning, although five pairs exceed the threshold on the page's fit | `grep` over `src/cleverly`: `warn_sparse_influence` is called only at `longitudinal/estimator.py:6405`. The page's `caught` list holds one warning (stored output) while `influence()` reports `variance_rel_sd` 0.34, 0.62, 0.35, 0.80, 0.54. Whether the omission is deliberate (the floor plays this role here) is a guess I could not settle from the code | Decide in X95 part (a): emit `SparseInfluenceWarning` from the dose-response fit, or document why the floor replaces it. A new warning moves a stored notebook output | S |
| U4 | "How much does the share rise from 5% to 20%, and how sure are we?" The interpretation quotes "about 12 points" with no interval | `DoseResponseResult` has no `contrast`. The guide says to compare two estimates from one fit with `result.contrast(...)`. The page reads the simultaneous band instead, which is valid but gives no interval for the difference | No `contrast` on `DoseResponseResult` (`src/cleverly/estimators/dose_response.py`, methods listed above); `contrast` exists on `TMLEResult` (`estimators/base.py:957`) and on the survival and longitudinal results. The influence curves of every pair are stored (`ParameterEstimate.influence_curve`) and the band already stacks them | Roadmap item: contrasts between declared pairs of one fit, with a pointwise interval and a band over the family, labelled `experimental` until a study covers them. Until it ships the page can say plainly that the 12 points carry no interval and that the band comparison is the supported statement | M for the code and exact-law tests, L with a registered study for a `supported` label |
| U5 | The retention lead's next question: does the curve differ for new and long-time subscribers? | `strata=` on `DoseResponseTMLE.fit` gives one curve per baseline stratum from the same nuisance fits, and `plotting.curve(result, by=...)` draws one stratum. Pointwise intervals read `supported` for a binary outcome without other options and the band `experimental` (`dose-response.md` support table, scenario `strata`) | `src/cleverly/estimators/dose_response.py` (`fit(strata=...)`), `src/cleverly/plotting/_curves.py:1922-1938` (`by=`), tech reference "Compositions" and "Support label". Probe `probe_plots.py` on a small fit with a float 0/1 stratum: the labels read `V=0.0` and `V=1.0`, so `by="V=1"` raised `ValueError`. The docstrings say `"V=1"`; an integer column may give that form (a guess, I did not test it) | Add a "second population" landmark (example-notebooks.md allows one): refit with `strata=["tenure_group"]` on a binary tenure column, plot one curve with `by=`, read the two curves with the band caveat. Optional, since the page's one question is already answered. If added, mind the label format and the `strata` columns must also be covariates | M |
| U6 | Figures that read the diagnostics | `plotting.influence(result)` and `plotting.calibration(result)` both draw on a dose-response fit (probe). `overlap`, `balance`, `weights`, `repeats` refuse with a typed reason | `probe_plots.py` output. The `plots` notebook shows neither for a dose-response fit | After U1 and U2, draw `plotting.influence` for the pairs the page reads, paired with the printed Kish table (the `every_published_figure_has_a_non_image_companion` test needs the printed values). Optional | S |

## MISSING-PAGE

| id | requirement | what the page does | evidence | proposed fix | size |
| --- | --- | --- | --- | --- | --- |
| P1 | example-notebooks.md: "State each refused check once, in one sentence inside the reading that needs it, and not in a section of its own", and "Do not show a refusal as a lesson" | The `refute` cell is a level-two section, "Try to break the result", with no code and one paragraph of refusal. The outline's "What if a confounder is missing?" landmark is absent | `docs/development/example-notebooks.md` ("Which checks a page runs", the table of refusals). The `refute` cell, lines 696-707 | Delete the section. Put the one sentence from S3 into `interpret`, where the limit on the conclusion is stated, and keep the existing "no hidden confounding rests on how the engine works" sentence there. Remove the heading and update the callback only if it reads the cell (it does not) | S |
| P2 | example-notebooks.md "The protocol step" and the outline cell ids `protocol` and `identify`: print a study description and tie each result to it | The page says outright that it has no `StudyProtocol` because `DoseResponseTMLE` does not run inside `CausalStudy`, and writes the conditions out by hand in `identify` | Tech reference "Compositions": "`CausalStudy` not wired. Fit `DoseResponseTMLE` directly". The examples index says the same (`index.md`, renewal discounts paragraph). No roadmap row covers wiring it (grep of `docs/roadmap.md` for `DoseResponseTMLE`: X95, F39, X82 K and X66 (l) only) | Needs a decision by Eric, not a page edit. Either wire `DoseResponseTMLE` into `CausalStudy` (study description, `identify`, the `assess` rows keyed to the study), or record the exception in example-notebooks.md so the page is not read as missing a step. I recommend the second now and a roadmap row for the first, since wiring also brings the page into `workflow.md`, which never mentions a continuous-dose curve (A3) | L to wire, S to record the exception |
| P3 | example-notebooks.md "Sensitivity analysis for each kind of fit" | The table has a row for every kind of fit the tutorials use, including a continuous-dose shift, but none for a smoothed dose-response curve. A writer of the page cannot read from the guide what to run or say | `docs/development/example-notebooks.md:265-277` (rows end at adaptive TMLE). The facts for the row: every bound and the refutation refuse (X82 part K, X66 part (l)), the E-value is not applicable, the missingness tilt does not apply. All from `dose-response.md` "Assessing the curve" and the probe | Add a row: "kernel-smoothed dose-response curve | none runs; run `result.validate()` and `diagnostics.influence()` | name X82 part K and X66 part (l) in one sentence". Add a dose-response entry to "Which checks a page runs" if the page adds U1 and U2 | S |

## Adjacent findings (outside this notebook; for the reviewers of those pages)

| id | page | what is wrong | evidence | size |
| --- | --- | --- | --- | --- |
| A1 | `docs/technical-reference/dose-response.md` (last paragraph of "Validation", lines 287-289) | Says the npcausal study "is declared, and its runs are pending a local R run". The run has reported: three of six paired rows red, and the index and validation grid already say so | `method-evidence/dose-response-npcausal.md`, `docs/technical-reference/index.md:57`, `validation-grid.md:108` | S |
| A2 | `docs/user-guide/estimands.md` ("A curve over a continuous dose", lines 594-648) | Says `supported` holds for "a continuous outcome with `fluctuation=\"linear\"`", and omits the `q_bounds=` the reference table requires. It also never mentions `strata=`, `result.validate()` or `assess()`, `diagnostics.influence()`, or `plotting.curve(by=)` | `dose-response.md` "Support label" table and "Compositions" | S |
| A3 | `docs/workflow.md`, `docs/getting-started/`, `README.md` | None mentions the smoothed dose-response curve (grep for `dose-response`, `DoseResponse`; `workflow.md:96` mentions a continuous-dose policy only) | grep | S |

## Counts

| kind | count | ids |
| --- | --- | --- |
| STALE | 6 | S1 to S6 |
| MISSING-USE | 6 | U1 to U6 |
| MISSING-PAGE | 3 | P1 to P3 |
| adjacent (not counted above) | 3 | A1 to A3 |

## Proposed roadmap groups

Existing rows that already cover part of this: X82 part K (refutation and bounds for the curve), X66 part (l)
(simulated confounding), X95 parts (a) to (c) (support diagnostic, clustered rows, declared mechanism), F39
(unsmoothed curve). None needs a change of scope except X95 part (a), which should name `influence()` as a
candidate diagnostic (U2, U3).

| group | contents | size | note |
| --- | --- | --- | --- |
| A. Rewrite the dose-response example to the guide | S1, S2, S3, S4, S5, P1, U1, U2 page edits, U6 (optional). Re-execute, update the callback, run the prose ledger | M | Do U2's seed sweep first, since it can change the headline reading. S4 and S5 depend on U1 and U2 |
| B. Dose-response influence-curve diagnostic | U2 sweep, U3 warning, and X95 part (a) wording | S to M (code S, the sweep M) | Put under X95; a new warning moves stored outputs |
| C. Contrasts between declared dose-response pairs | U4 | M, L with a study | New item, `experimental` label first |
| D. `DoseResponseTMLE` inside `CausalStudy` | P2 | L | Decision for Eric. If declined, record the exception in example-notebooks.md (S) |
| E. Notebook stamp refresh at release | S6 across all notebooks | S | Cross-cutting, for the aggregating thread |
| F. Dose-response strata section (optional) | U5 | M | After A |
| G. Guide and neighbouring pages | P3, A1, A2, A3 | S | A1 is a one-line fix in the technical reference |
