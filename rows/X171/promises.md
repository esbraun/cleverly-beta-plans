# X171 promise inventory (C1)

Pinned cleverly-tmle commit: `4b50873d` (main, 2026-12-10). One line per promise, with the probe
(`probes/pNN_*.py`) or coverage item that tests it. Sources: `docs/technical-reference/continuous-time-longitudinal.md`
(TR, by section), `docs/user-guide/survival.md` "Treatments that change at irregular visits" (UG-S),
`capabilities.md` (UG-C), `run-time-and-memory.md` (UG-R), `refutation.md` (UG-F),
`docs/technical-reference/method-evidence/continuous-time-longitudinal.md` (EV), docstrings of
`ContinuousLongitudinalTMLE` and `ContinuousLongitudinalResult` (DS), and
`continuous_longitudinal_support` (`survival/longitudinal_result.py`). No tutorial is assigned.

## Data and estimand

| # | promise | source | check |
| --- | --- | --- | --- |
| P1 | the UG-S example and the class docstring example run; the docstring's arms are `('never', 'always')` and its labels `experimental` | UG-S, DS | UG-S example run (coverage C1); docstring doctests |
| P2 | input is one row per interval: first row starts at 0, later rows at a visit, last row ends at follow-up with the event code (0 censored); a `decision=` column marks visits where treatment may change, elsewhere it carries forward and no treatment model or rule is read | TR "Data", UG-S | p08 C3 edge cases (decision column, gaps, overlaps, first row not at 0) |
| P3 | within one time: death, then visit, then censoring; a visit at the death time is dropped with a `UserWarning` and counted in `dropped_visits`; visits at or after the last target are not read | TR "Data" | p08; unit tests (design file) |
| P4 | the estimand is each regime's cause-specific risk at each target time, with differences against the reference; the fit targets the capped regime $\psi^{(K^*_r)}$ and warns when the past-cap share exceeds 0.05 | TR "Estimand", "What is refused" | p01 (estimates vs truth; caps recorded by p09) |
| P5 | static levels and declared `Rule(..., rule_kind="known")` regimes; a rule reads a frame of the visits with each covariate by name | UG-S, TR | p01 (rule regime), p08 |
| P6 | hazards fitted on the window up to the last target; an end of follow-up exactly at $\tau$ is not a censoring | TR "Initial fits" | coverage C5 (Fix-21 fix 5 owns the rerun) |

## Correctness and inference

| # | promise | source | check |
| --- | --- | --- | --- |
| P7 | the default cross-fitted fit's influence-curve Wald intervals (logit scale for a risk) cover on law CT at n = 1,000 | TR "Inference", EV | p01 (one fit vs truth); MC smoke p11 |
| P8 | targeting solves every target's standardized score to at most $s_n = 1/(\sqrt n\log n)$; `validate()` fails when a node walk stopped short | TR "Targeting", "Summary" | p11 (`validate`, record); unit tests (exact file) |
| P9 | a regime with one node (no visits before $\tau$) reduces to the point-treatment continuous-time survival TMLE | T8 checklist | unit tests `test_continuous_longitudinal.py` (one-node reduction) |
| P10 | risks lie in [0, 1], are monotone in time within a regime, cause risks sum to at most 1 | T9 checklist | p01, p11 |
| P11 | the ratio reads the log-scale delta method and is `experimental`; `contrast()` and `simultaneous=True` band are `experimental` | TR "Inference", "Labels", DS | p01 |
| P12 | estimates and records are bit-for-bit the same for every `max_memory_bytes` and, at integer `threads_per_fit`, every `n_jobs`; a fixed `random_state` repeats | TR "Cost and memory" | p01 (repeat), p09 (budget and `n_jobs` paths) |
| P13 | `to_frame()`, the mapping and `summary()` agree; `save()`/`cleverly.load()` round-trips; `to_dict()` is JSON-ready | DS | p01 |

## Labels

| # | promise | source | check |
| --- | --- | --- | --- |
| P14 | `supported` only when every condition holds: default libraries (the code reads settings only: X171-F4) and settings, cross-fitted; two causes; n >= 1,000; event share 9.2% to 24.4%; `variance_rel_sd` <= 0.224; followers >= 49; past-cap share <= 0.178; bounded share <= 0.18%; no jump bound; otherwise `experimental` naming every failing condition | TR "Labels", UG-S | p01; unit tests `test_continuous_longitudinal.py` (label conditions) |
| P15 | the label is read against the study as rerun; evidence currently "rerun pending" (Fix-21 fix 5) and the docs say so | TR "Evidence", `reruns-pending.md` | coverage C5 |

## Refusals

| # | promise | source | check |
| --- | --- | --- | --- |
| P16 | stochastic, MTP, odds tilt, continuous treatment, visit intervention: `CapabilityError` implementation gap | TR "What is refused" | p08 |
| P17 | more than two treatment levels: `CapabilityError`; text/category covariate: `DataError` naming the column | TR | p08 |
| P18 | `rmst()`/`rmtl()`: `CapabilityError` API redirection; `restricted_horizons == ()`, `bootstrap_band is None` | TR, DS | p08 |
| P19 | bare callable or non-`known` Rule refused; rule returning an out-of-level value or NaN: `DataError` naming rule, value and count | TR | p08 |
| P20 | target past follow-up, no event of a cause by the first target: `DataError` | TR | p08 |
| P21 | user learner with `cross_fit=False`: `MethodConfigurationError` | TR | p08 |
| P22 | cap below 1 with visits before $\tau$; infinite initial jump; non-finite initial score: `DataError` | TR | p08 (where constructible); unit tests |
| P23 | `refute()`, truncation curve, sensitivity/E-value, `score_equations(tolerance=)`, overlap/weight/balance/calibration/repeat plots refused; `validate()`/`assess()` run and name the refusals; `refit()` refused | TR, DS | p08 |
| P24 | fewer than 30 followers at every decision visit and at risk at the last target: `UserWarning` | TR | p08 (small-n refusals and warnings) |

## Cost, memory and scale

| # | promise | source | check |
| --- | --- | --- | --- |
| P25 | cost about $1.65\,nM$ cells per regime at a few microseconds per cell; linear in n on day-recorded times, quadratic on continuous times | TR "Cost and memory", UG-R | p09 (n ladder, day vs continuous) |
| P26 | the memory guard predicts the peak before any learner, refuses when the streamed peak exceeds the budget, and bounds the traced peak within 1.5x | TR | p09 (guard vs tracemalloc/RSS) |
| P27 | default fit at reference scale (C6 R0/R1, irregular visits at n = 100k): usability class and overhead vs learner time | audit README C6, scope | p09 projection; long cells to a runner brief |

## API consistency (C7)

| # | promise | source | check |
| --- | --- | --- | --- |
| P28 | the result behaves as a `CausalResult` like the other families (members, `fit_warnings`, `diagnostics`, `plot`) | DS, audit C7; X148-F1 left this to X170/X171 | p01, p08 (reading the protocol) |
| P29 | constructor keyword names match `LTMLE` and `ContinuousSurvivalTMLE` where they mean the same thing (`ContinuousSurvivalTMLE` has no regimen keyword) | audit C7 | reading (X171-F3) |
| P30 | `plot()` draws levels and differences at the target times; diagnostics `support()`, `score_equations()`, `nuisance_models()`, `influence()`, `learners()` read the record and refit nothing | TR "Summary, plots and diagnostics" | p01, p08 |
