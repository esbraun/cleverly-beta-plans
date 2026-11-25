# Docs review: `docs/examples/plots.ipynb`

Reviewed at `esbraun/cleverly-tmle` `origin/main` d30703e (`cleverly` 0.2.8). Review only; no docs or code
were edited and no PR was opened.

## How this was checked

- Read `CLAUDE.md`, `docs/development/writing-for-readers.md`, `docs/technical-reference/index.md`,
  `docs/development/example-notebooks.md`, `docs/api/plotting.md` and `tests/unit/tutorial_semantics/plots.py`.
- Ran every code cell except `simulated-confounding` (a refit cell) in one namespace on current main, with
  the notebook's own explicit learners (`MPLBACKEND=Agg`, 1 thread), and diffed the printed text against the
  stored outputs. Dumped every figure's text and `plotting.notes(fig)` for each non-refit figure.
- Probed, on the same namespace, which shipped plots draw on the notebook's four fits (list under MISSING-USE).
- Targeted tests only: `pytest tests/unit/test_documentation_runtime.py -k "plots and (narrated or consistent or semantics)"`
  gave 3 passed. The full suite was not run.
- Not verified: the stored output of `simulated-confounding` (refit cell, not executed), and the rendered pixels
  of any figure (I read figure text and notes, not images).

## Methods and plots the notebook uses

Fits: `ATE` TMLE (`PointTreatment`, linear and logistic learners, `cross_fit=False`), `AdaptiveIPTWMethod`,
`IncrementalEffect` (IPSI), `missingness=` TMLE, `LTMLE` (end-of-study, two visits, censoring),
`ContinuousSurvivalTMLE` (two causes, simultaneous band), `CoverageStudy`.
Checks: `diagnostics.support()`, `covariate_balance`, `diagnostics.truncation_curve()`, `sensitivity.evalue()`,
`marginal_bounds()`, `simulated_confounding()` with `benchmark_covariates`, `missingness_tilt()`, `tipping_gamma()`.
Plots: `forest`, `overlap` (point, per-visit, `censoring=True`), `balance` (point only), `sensitivity` (via
`TruncationCurve.plot`, `MarginalSensitivityBounds.plot`, `MissingnessTilt.plot`), `confounding` (surface only),
`curve` (IPSI policies, continuous-time risks), `zipper`, `notes`, `style`. A hand-drawn E-value figure.
That is 7 of the 14 functions in `cleverly.plotting.__all__`'s plot list.

## What checked out (no finding)

All 17 non-refit cells run on main with no error. Every API call in them is valid on 0.2.8. Every number the
prose quotes matches its stored output except the ones in S3. The tilt crossing (2.507), the E-value
chain (0.453, 1.506, 2.38, 2.22), the support tables, and the zipper counts all match. The three fast-tier
checks above pass. The balance claim "weighting with the true chances leaves about the same gap" is true
(my probe: true-chance weights give prior_utilization 0.191 against 0.185 fitted); see S9 for why it is unpinned.

## STALE

| id | cell / line | evidence | fix | size |
| --- | --- | --- | --- | --- |
| PL-S1 | `setup` output | Stored output prints `cleverly 0.2.6`; a rerun on main prints `0.2.8`. The stamp records 0.2.6 and `cleverly_worktree_clean: false`. | Re-execute with `scripts/execute_notebook.py` at the end of the other fixes, so the stamp and the version print are current. | S |
| PL-S2 | `exact-curve` output | Rerun differs in one row: `offered relapse 1.0` interval stored 0.054 to 0.098, now 0.053 to 0.100 (all other rows equal). Likely cause (guess): `7b4d0f0` "Bound a combined hazard jump ..." (#732), or a later X6 or X106 change; the notebook was last executed in `adcbc8e` (11-18). I found no test that compares stored outputs with a fresh run, so the drift is silent. The `simulated-confounding` cell may have drifted too (not executed). | Re-execute the whole notebook (slow tier covers the refit cell) and update any prose number it moves; none of the prose quotes the moved row. | S |
| PL-S3 | `gamma-reading` | Prose: "the lowest interval limit is still above zero, at 0.090" and "its size could run from about 0.1 to 2.2". The `gamma` output at gamma 3 prints `lower_limit` 0.088 and `upper_limit` 2.337. So 0.090 is wrong at the written precision and 2.2 matches no printed value (2.337 rounds to 2.3). The narration test passes only because another output prints 0.090 (the double-odds row of `policy`) and 2.22 (the E-value limit): `narration_mismatches` accepts a number that rounds to any stored value (`test_every_narrated_decimal_matches_a_stored_output`). | Correct the two numbers to 0.088 and 2.337 (about 0.1 to 2.3). Cross-cutting note for the roadmap: the narration check cannot tie a decimal to its own cell; a per-cell variant would have caught this. | S |
| PL-S4 | `policy-reading`, `gamma-reading`, `tilt-reading`, `simulated-confounding-reading` | The prose says the figure "calls this kind of fit experimental", "calls the interval descriptive", "so the figures call them descriptive", and "The colour bar calls the map qualitative: neither a bound nor an interval". `docs/api/plotting.md` L8-L11: the figure carries no notes. Figure text I dumped holds none of these; the statements are in `plotting.notes(fig)`. The surface colour bar reads only "Refitted average effect, qualitative"; "not a bound or an interval" is in the notes (`src/cleverly/plotting/_confounding.py:45,1151`). | Rewrite each as the `forest-reading` does: "`plotting.notes(fig)` says ...". | S |
| PL-S5 | `forest-reading` | Prose: notes "suggest DR-TMLE ... for an interval". The notes text is: "pass the known treatment probabilities on complete data ..., or fit TMLE or DR-TMLE". The page's own first row already is a TMLE with an interval. | Say the notes give three routes, or drop the suggestion. | S |
| PL-S6 | `evalue` | The cell imports the private `cleverly.plotting._core` and calls `_core.header`, so the tutorial teaches a private API a reader will copy. | Use public `plotting.style()` plus `ax.set_title`, or ship the figure (PL-M5). | S |
| PL-S7 | `docs/development/example-notebooks.md` L288-291 | "`plots` draws them": refutation, `simulated_outcome` and `plasmode`, the omitted-variable bound with benchmarks, `evalue()`, `marginal_bounds()`, `simulated_confounding()`, the truncation curve. The notebook draws only the last three plus a hand-drawn E-value. No library plot exists for refutation, `simulated_outcome` or `plasmode` (the plot methods are listed in `docs/api/plotting.md`), and the bound is PL-M1. | Reword to what `plots` draws, after PL-M1 lands. | S |
| PL-S8 | `policy` output | Prints `ate_ipsi[half the odds vs current odds]`. `ate_ipsi` is a library word with no plain meaning (rule at `example-notebooks.md` L222). The reading explains the policies, not the label. | Say once in the reading that `ate_ipsi` is the average effect under an odds multiplier, or relabel the print. | S |
| PL-S9 | `balance-reading` | "Weighting with the true chances ... leaves about the same gap" is true (see above) but nothing prints or pins it: `UNPRINTED_DECIMALS` is empty and `check` has no assertion. `example-notebooks.md` L241 asks for a committed probe or a printed output. | Print the true-chance gap in the `balance` cell (`make_weak_overlap` has the propensity: expit(1.5 W1 + 1.05 W2)) and assert it in `check`, or commit a probe. | S |

## MISSING-USE

Each shipped tool below was run on the notebook's own fits unless noted.

| id | where it fits | evidence | fix | size |
| --- | --- | --- | --- | --- |
| PL-M1 | The "How strong would a missing confounder have to be?" section (`evalue`) | `result.sensitivity.contour(...)`, `robustness_value()` and `benchmark(covariates=["discharge_risk"])` all run on `result` (rv 0.255, `SensitivityContour.plot()` calls `plotting.confounding`). `example-notebooks.md` L266 names these as the default sensitivity for a point-treatment TMLE; `point-treatment-tmle.ipynb` and `twins-causal-inference.ipynb` already draw the contour. `src/cleverly/sensitivity/evalue.py` L35-L37 says to prefer the omitted-variable bound for a continuous outcome, which is this page's outcome, over the converted E-value. | Add the omitted-variable contour with the `discharge_risk` benchmark as the main figure of this section, and keep the E-value as the rough second view. | M |
| PL-M2 | The `node-overlap` section | The cell prints `max_weight` and `effective_n` per visit and the reading narrates their growth, but no figure shows them. `plotting.weights(visit_result)` and `covariate_balance(visit_result).plot()` (a `BalanceOverTime`) both draw. `docs/api/plotting.md` ("Fits over time") and `docs/user-guide/results-assessment.md` L736-L782 document them. | Add `weights` after `node-overlap` and `balance` over time (default view, `diagnostic="confounding"`) with a short reading each. | M |
| PL-M3a | A model-checks step after `balance` | `plotting.influence(result)` and `plotting.calibration(result)` draw on the main fit with no refit (`calibration` is the figure of `diagnostics.nuisance_models()`, `src/cleverly/validation/nuisance.py:234`). The page has no model check at all; the outline's `assessment` landmark names "the model checks". | Add one section: calibration of the outcome and treatment models and how few rows carry the uncertainty. | S |
| PL-M3b | Same step, fits that need one more small fit | `learners(result)` refuses ("pass a SuperLearner as a learner"), `repeats(result)` refuses ("fit with repeats=2 or more"), `bootstrap(result)` refuses ("fit with n_bootstrap > 0"); each draws on a fit that sets those options (`tests/unit/test_plotting_result_matrix.py`, `point_tmle_repeats`, `point_tmle_bootstrap`). `plotting.bootstrap` appears in no reader page outside the API page. | Fit once with a small SuperLearner, `repeats=3` and `n_bootstrap` of a few hundred (linear learners, n = 1,500, so cheap), then draw the three. Budget the refit cells against `example-notebooks.md` L215-L216. | M |
| PL-M4 | `exact-curve` and `exact-overlap` sections | On `exact_result`, `learners`, `weights`, `covariate_balance(...).plot()` and `influence` all draw (matrix row `continuous_survival`). `curve(measure="rmst")` refuses today because the fit declares no `restricted_horizons=`; `docs/user-guide/survival.md` L287 shows the option. | Add `weights` and `learners` for the continuous-time fit; declare `restricted_horizons=` and draw the RMST curve. Refits the fit, so redo PL-S2 after. | M |
| PL-M5 | The E-value figure | The notebook hand-draws the E-value curve (about 25 lines plus a private helper). The API has `SensitivityContour.plot()` for the bound but nothing for `EValue`. | Decide whether to ship `EValue.plot()` through `plotting.confounding`. A code change with its own tests and matrix cells (`test_plotting_result_matrix.py`); until then PL-S6 keeps the hand-drawn figure. | M |

Not a gap here: `plotting.targeting` is drawn in `conditional-effects.ipynb` (`ranking.plot`). The page's
"Where to go next" names that notebook only for the effect over age; add the targeting curve to the sentence (S).

## MISSING-PAGE

| id | what is missing | evidence | fix | size |
| --- | --- | --- | --- | --- |
| PL-P1 | Outline landmarks `plan`, `association`, `protocol`, `identify` and `method-evidence`; no `StudyProtocol` on the study | `example-notebooks.md` L72-L94 ("Every tutorial follows this outline") and L152-L201. `tests/unit/tutorial_semantics/plots.py` has no `assert_protocol_recorded`. The page is a plot tour, and L288 treats `plots` as a special case, but no sentence exempts it. | Decide, and record the decision in `example-notebooks.md`: either add a `method-evidence` cell (a table linking the registered studies for TMLE, adaptive IPTW, IPSI, `LTMLE` and continuous-time survival, plus the gap sentence) and the protocol step, or state the exemption. The exemption costs S; adding them costs M. | S or M |
| PL-P2 | A reader page that says how to read the plots the tutorial skips | Of 14 plot functions, 7 are not drawn here: `targeting` (elsewhere), `weights`, `calibration`, `learners`, `repeats`, `bootstrap`, `influence`. The user guide draws `influence`, `calibration`, `learners` and `weights` only for longitudinal and survival fits; `repeats` only in `cross-fitting.ipynb`; `bootstrap` nowhere. | Cover them through PL-M2, PL-M3a, PL-M3b and PL-M4 in a "Go deeper" lesson of this notebook, or as a separate plots-diagnostics notebook if the page would pass about 30 cells. | M |
| PL-P3 | A figure step in the front-door pages | `grep` finds no mention of plots in `docs/workflow.md` or `docs/getting-started/quickstart.md` (the only `getting-started` hit is the install extra). Owned by the reviewers of those pages; recorded here so it is not lost. | Link the plots tutorial from the workflow's check step. | S |

## Suggested groups for the roadmap

1. **Plots page accuracy** (S, do first, one PR): PL-S3, S4, S5, S6, S8, S9, then a single re-execution for S1 and S2.
2. **Plots page coverage** (M, one PR, after group 1): PL-M1, M2, M3a, M3b, M4, P2, with PL-S7 and the "Where to go next" edit. Re-execute once at the end.
3. **Outline decision** (S or M): PL-P1.
4. **Library figure** (M, code): PL-M5, with PL-S7 reworded to match.
5. **Cross-cutting test** (M, optional): a per-cell narration check (PL-S3 note).

## Counts

STALE 9, MISSING-USE 6, MISSING-PAGE 3.
