# X166 promises (C1)

Pinned cleverly-tmle `main`: `f89da19b` (2026-12-07). Sources: `docs/technical-reference/sequential-baselines.md` (SB),
`docs/technical-reference/parametric-gformula.md` (PG), `docs/user-guide/longitudinal-estimators.md` (LE),
`docs/user-guide/settings.md` (ST), `docs/user-guide/methods-learners.md` (ML), `docs/user-guide/capabilities.md`,
the support rows `G28.*` and `G29.*` in `src/cleverly/_support_rows.py`, and the docstrings of the nine symbols.
Each line: the promise, then the check (probe or test) that tests it. Verdicts are in `coverage.md`.

## Role and redirection

| # | promise | source | check |
| --- | --- | --- | --- |
| P1 | the baselines are reference estimators reported beside a targeted fit; each refusal of a cross-fit, MSM, trim, pooled hazard or repeats option redirects to `LTMLE`/`SDR` | SB, LE, PG Refusals | p03 |
| P2 | `GComputationMethod` (`"gcomp"`), `IPWMethod` (`"ipw"`), `ParametricGFormulaMethod` (`"parametric_gformula"`) are the study methods, `enabled=False` by default | ML, ST | p01, p07 |
| P3 | `gcomp()`, `ipw()`, `gformula()` are the one-call forms and take the same columns and `regimens=` | SB, LE, PG | p01 |
| P4 | `IPWMethod` takes `normalization`; `ParametricGFormulaMethod` takes `n_draws`, `n_derivative_draws`, `covariate_types`, `covariate_learner`, `hazard_learner` | ST | p07 |

## Estimates

| # | promise | source | check |
| --- | --- | --- | --- |
| P5 | the g-computation estimate equals the untargeted first step of `LTMLE` with the same outcome learner, bit for bit (W8) | SB, LE | p04, test W8 |
| P6 | every estimate is consistent for the regimen levels and contrasts under correct `GLM`s | SB, PG | p04 (asymptotic, k = 4) |
| P7 | Hajek stays in the outcome range; Hajek and Horvitz-Thompson read a continuous outcome on its own scale, so `q_bounds=` does not move them while it contains the outcome | SB | p08 |
| P8 | `g_bounds=` moves only the diagnostics of g-computation; it bounds the cumulative mechanism of IPW | SB | p08 |
| P9 | the g-formula repeats exactly at a fixed `random_state`; regimens share their uniforms (common random numbers) | PG | p02, p08 |
| P10 | the g-formula reports `result.simulation.monte_carlo_share` and warns `MonteCarloWarning` above 10% | PG | p08 |

## Inference, status and labels

| # | promise | source | check |
| --- | --- | --- | --- |
| P11 | every read model a `GLM`: status `influence_curve`, stacked-curve interval | SB, PG | p06 |
| P12 | a read model with another learner: `adaptive_baseline_plugin`, point estimate only, `std_error`/`ci`/`pvalue` raise `CapabilityError`, diagnostic curve under `plugin_std_error` | SB, PG, LE | p06 |
| P13 | g-computation with a data-adaptive `treatment_learner` keeps its interval (the mechanism enters only diagnostics) | SB | p06 |
| P14 | `weights_estimated=True`: `estimated_weight_plugin` | SB, PG | p08 |
| P15 | a fit is `supported` only on a `G28`/`G29` row's configuration; any learner other than `GLM` on a read model leaves every row | SB, PG Support label | p06, crosscheck |
| P16 | clusters: the cluster is the unit of the curve; the longitudinal floor of 20 positive-mass clusters applies | SB, PG | p05, p08 |
| P17 | the full-refit bootstrap runs and reports the percentile interval under `experimental`; `bca` is refused | SB, PG | p03, p08 |

## Settings and refusals

| # | promise | source | check |
| --- | --- | --- | --- |
| P18 | each row of SB "Settings" and "Refusals" and PG "Refusals" raises the named error and code, before any learner | SB, PG | p03 |
| P19 | `survival_model=`, `targeting=`, `isotonic=`, `cluster_variance=`, `max_memory_bytes=` raise `TypeError` | SB, PG | p03 |
| P20 | PG: "A `GLM` family other than `"auto"` is refused, because the fit chooses the family of each model from its response" | PG Settings | p03 |
| P21 | a prediction through an aliased `GLM` column is refused with `DataError` (g-computation and the g-formula) | SB, PG | p05, tests |
| P22 | a diagnostic mechanism that cannot fit does not stop a g-computation fit; it warns `PositivityWarning` and the diagnostics report `nan` | SB | p08 |
| P23 | PG: a text or category covariate of three or more levels at nodes 2..T is refused before any learner, whatever `covariate_types=` declares | PG | p08 |
| P24 | PG: a categorical covariate model fits any classifier passed as `covariate_learner=` (an untasked `SuperLearner` crashes: X146-F9, owned here) | PG, X146-F9 | X146-F9 repro |

## Diagnostics, assessment and run size

| # | promise | source | check |
| --- | --- | --- | --- |
| P25 | `diagnostics.support().to_frame()` gives one row per regimen and node, with no `epsilon`/`converged` columns for a baseline | SB | p08 |
| P26 | `refute()` and the simulated common-cause surface run on these fits | SB, PG | p08 |
| P27 | `CausalStudy.planned_fits` counts the learner fits before a run | SB, PG | scale cells |
| P28 | the memory guard does not cover these estimators | SB, PG | scale cells |
| P29 | the g-formula's model reliance and support rows for a fixed or rule-set dose | PG | tests (`TestFixedDose`, `TestRuleSetDose`) |

## Common checklist promises (plan section 2)

C2 invariances and path agreement (`n_jobs`, `keep_learners`, save/load, polars/arrow, dtypes,
names, index), C3 edge cases, C7 API surfaces and global state: p02, p05, p07.
