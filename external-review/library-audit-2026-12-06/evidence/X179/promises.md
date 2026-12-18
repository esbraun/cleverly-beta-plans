# X179 promises (C1)

What the library promises for its nuisance validation tools, pinned at cleverly-tmle main
`87a787f8` (2026-12-07). Each line names its source and the probe that checks it. TR is
`docs/technical-reference/`, UG is `docs/user-guide/`, DS a docstring.

## `result.diagnostics.learners()` and `LearnerAssessment` (X130)

| id | promise | source | probe |
| --- | --- | --- | --- |
| P1 | The default checks are `calibration`, `overfit_gap`, `drift` and `swaps`; a dose fit adds `density` and `ratio_balance`; a point (arm-coded, cross-fitted, unweighted) and a longitudinal fit add `history` | DS `DiagnosticsFacade.learners`; UG methods-learners.md, check table | p02 |
| P2 | Refit counts: `overfit_gap` 1; `drift` 10 to 80 (5 to 40 per share, stopping at a 95% half-width of 0.05 SE), plus 1 on an unseeded fit; `swaps` 3 per learner set plus 3; `subsample` 120 per size; `reassignment` 400 plus 70 model fits | UG check table; TR nuisance-learners.md check table | p01, p02 |
| P3 | `plan_only=True` counts the refits without fitting, and the count equals the refits the run makes | DS; UG | p01, p02 |
| P4 | Without `alternatives=`, `swaps` swaps to the default library and to `GLM` where they differ from the fit's learners | UG methods-learners.md | p01 |
| P5 | No check reports a pass: `flagged` is `True` or `None` for the fail-only checks, and no reading says a learner is adequate | DS `LearnerAssessment`; guide/decisions.md 2026-12-02 | p02 |
| P6 | Refused with the TMLE counterpart named on a non-TMLE fit; dose response refused as an implementation gap; a two-phase or case-control design reached with draws within the design's strata | DS; TR "Checks of one fit's learners" | p03 |
| P7 | Each check states what it measured, what it would show, and what it cannot show | DS `LearnerCheck` | p02 |
| P8 | Readings are in units of the fit's standard error, on its inference scale | TR | p02 |
| P9 | `random_state` makes the assessment reproducible | DS | p02 |
| P10 | A combined report (`result.assess()`) lists the learner checks but leaves them unrun until `learners(checks=...)` | UG methods-learners.md | p03 |
| P11 | `reassignment` is opt-in, runs on a binary treatment with a continuous or binary outcome, and gives a verdict only for the ATE of a cross-fitted TMLE fit | TR | p03 |

## Inverse-weight calibration (X132)

| id | promise | source | probe |
| --- | --- | --- | --- |
| P12 | `inverse_weight_calibration(result, random_state, draws)` returns the same reading `nuisance_models()` carries as `weight_calibration` on a seeded fit or with the recorded seed | TR validation-methods.md "Inverse-weight calibration" | p04 |
| P13 | `passed` is `False` or `None`, never `True` | TR | p04 |
| P14 | Groups read scores and weights, never labels; a row at 0 or 1 that contradicts the null gives `p = 0` under every reference | TR | p04 |
| P15 | Redraw reference `B = max(2000, 400 K)` capped at `2e9` drawn indicators (about 11 s on one thread), then the chi-square fallback with its note | TR | p04, scale |
| P16 | `draws > 0` on a clustered fit raises `ValueError`; `draws` below `20 K` (other than 0) raises `ValueError` | TR | p04 |
| P17 | Each member's p-value depends neither on member order nor on another member's draws | TR | p04 |
| P18 | Omissions `IW_IN_SAMPLE`, `IW_SELECTED`, `IW_FEW_CLUSTERS`, `IW_TOO_FEW`, `IW_NOT_PSD` | TR | p04 |

## Censored PIT and risk calibration (X131)

| id | promise | source | probe |
| --- | --- | --- | --- |
| P19 | `censored_pit(result, bins=10)` reads the survival and censoring curves the fit used, refits nothing | DS `censored_pit` | p05 |
| P20 | A verdict is printed only at the default bin count and where the registered study covers the fit; otherwise `passed=None` with a reason | DS; TR continuous-time-survival.md | p05 |
| P21 | `RiskCalibration` is descriptive: `passed` is always `None`, no interval | DS | p05 |
| P22 | Checks report a fail or nothing, never a pass (plan T12, decision 2026-12-02) | audit plan T12 | p05 |

## Density checks

| id | promise | source | probe |
| --- | --- | --- | --- |
| P23 | `density`: global Monte Carlo p-value at most 0.05, Bonferroni over the factors of a vector dose; local tests say where to look | TR check table | p06 |
| P24 | `ratio_balance`: a moment beyond the Bonferroni-t critical value | TR check table | p06 |

## Common (C2 to C7)

| id | promise | source | probe |
| --- | --- | --- | --- |
| P25 | Unusable defaults are a finding unless the cost is stated first and a cheaper option named (plan section 4) | audit plan | p01, scale |
| P26 | No global state changes (RNG, warning filters, open figures, thread pools) | plan C7 | p07 |
