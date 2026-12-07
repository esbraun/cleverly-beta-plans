# X177 promises (C1)

Pinned cleverly-tmle `main` 4e57880a (2026-12-07). One line per promise, with the check that
tests it (probe file in `probes/`, or a coverage item). Sources: the docstrings of the symbols in
the `## X177` section of the symbol map; `docs/user-guide/assessment.md` (Run one check at a
time, Check covariate balance, Balance when treatment repeats over time, Other diagnostics of a
fit over time, The weight-cap curve); `docs/technical-reference/validation-methods.md` (Positivity
and overlap, Covariate balance and its null bands, Truncation stability); `docs/api/plotting.md`;
the capability rows of `SensitivityFacade`; decisions 2026-12-03 (tested balance prints the null
band and redraw p-value).

## Positivity report (`positivity_report`, `diagnostics.support()`, `PositivityReport`)

| # | promise | check |
| --- | --- | --- |
| P1 | read off the stored nuisance fits, without refitting | p01 a (quantiles equal the fit's propensity exactly) |
| P2 | truncation counts units, not cells, by `Propensity.truncate`'s rule; a unit counts once when any arm moves | p01 a, p05 (binary and three arms, by hand) |
| P3 | per-arm Kish ESS from inverse arm weights times observation weights | p01 a, p05 (weighted, by hand) |
| P4 | per-arm overlap read from the structured index for K arms | p05 (three arms) |
| P5 | refuses a continuous treatment (`DataError`) and a fit with no treatment mechanism (`CapabilityError`) | coverage C4 |
| P6 | grades only the truncated fraction and fitted zero support; Kish ratios and top shares are not graded | p05 summary (note [1] "not a test") |
| P7 | `support()` reads `config.g_bounds`; an `att`/`atc` row carries `g_bounds_conditional` and its count differs | p06 (att-only fit) |
| P8 | `PositivityWarning` fires once when more than 5% of units are outside the bounds for at least one arm | p06 |
| P9 | the facade and module return the same `PositivityReport` | p01 a |

## Truncation curve (`truncation_curve`, `diagnostics.truncation_curve()`, `TruncationCurve`)

| # | promise | check |
| --- | --- | --- |
| T1 | point TMLE retargets cached nuisances; no nuisance refit | p01 b (each row equals a fresh fit at that pair, L0, same folds) |
| T2 | the default grid (0.001 to 0.2) includes every exact fitted pair; one fitted marker per parameter; fitted row `delta_from_fitted` 0 | p01 b |
| T3 | a scalar point bound means `(b, 1 - b)`; out of (0, 0.5) refused | p04 (0, 0.6, nan refused with `ValueError`) |
| T4 | an explicit grid is evaluated as requested, never expanded | p04 |
| T5 | `estimands=` accepts a reported parameter or a target name; refuses other names and an empty selection, before the first retarget | p04 (`nope` refused) |
| T6 | `mechanism=True` refused on a fit with no observation mechanism | p04 |
| T7 | `truncated_fraction` follows `Propensity`'s unit rule at the row's pair | p01 b |
| T8 | the facade returns a `TruncationCurve` with `summary()`, `to_frame()`, `plot()`, frame forwarding; the module call returns a frame | p01 b, p04 |
| T9 | longitudinal: explicit grid only; scalar `b` means `(b, 1)`; pairs accepted; fitted-pair replay must match exactly; each row is the full backward recursion at that bound | p03 b (each row equals a fresh LTMLE fit at that pair) |
| T10 | longitudinal score-cell counts: one cell per scored row per contributing node | p03 b (counts printed; pinned by the module's own test) |
| T11 | the curve is descriptive: no preferred bound, no pass threshold | summary read in p01 |

## Covariate balance (`covariate_balance`, `CovariateBalance`, `BalanceRow`)

| # | promise | check |
| --- | --- | --- |
| B1 | SMD = Hajek weighted mean difference over the root mean of the arms' base-weighted (reliability) variances; weights are base weight over the clipped own-arm score (ATE) | p01 c, p05 (unweighted, weighted, three arms, all exact) |
| B2 | bands on cross-fitted or declared mechanisms; none in sample, with the reason | p04 (in-sample: no band) |
| B3 | redraw reference with `B = max(2000, 800 m)`, work cap, large-call normal reference above `n m^2 > 5e7` | scale cells (reference recorded) |
| B4 | `random_state` replays the bands bit for bit | p01 d |
| B5 | `draws=0` gives the SMDs alone | p04 |
| B6 | clustered fits use the normal clustered reference; bands empty below 40 clusters | p04 clusters |
| B7 | `functions=` adds rows; a missing column is refused with a message naming it | p04 |
| B8 | categorical covariates get one row per level including the reference level; a two-level covariate keeps one | p04 (string, categorical) |
| B9 | the summary prints the null band and p-value (decisions 2026-12-03), and the shared "cannot show" sentences, none of the inverse-weight ones | p01 summary |
| B10 | refuses mediation and sequential fits with the reason | coverage C4 |
| B11 | draws run within a 256 MB budget | scale cells (p = 300) |

## Balance over time (`BalanceOverTime`, `TimeBalanceRow`)

| # | promise | check |
| --- | --- | --- |
| BT1 | at each node, covariates so far across the treatment within strata of earlier treatments, weights the cumulative probability up to that node | p03 c (node-1 SMD by hand) |
| BT2 | the summary averages over strata by size; `to_frame()` keeps every stratum | p03 c |
| BT3 | feedback rows carry no band; in-sample factors carry no band with the reason | p03 c |
| BT4 | censoring is checked as one more treatment | p03 c |

## Node weights (`node_weights`, `NodeWeights`)

| # | promise | check |
| --- | --- | --- |
| N1 | `used` equals `1 / cumulative` on a static plan with unit weights; nothing is refit | p03 a |
| N2 | `cumulative` is the bounded `cumulative_unbounded`; the latter is the product of the node treatment and retention probabilities | p03 a (node 1 by hand) |
| N3 | `share_beyond_bounds` is the share of followers the bounds moved | p03 a |
| N4 | `to_frame()` gives one row per unit and node | p03 a |

## `SensitivityFacade.run_all`

| # | promise | check |
| --- | --- | --- |
| S1 | one item per declared sensitivity operation | p02 |
| S2 | refits only with `include_refits=True`; moderate retargets only with `include_retargets=True` | p02 |
| S3 | each item equals the direct facade call | p02 |
| S4 | rows that need arguments defer and say which | p02 |
