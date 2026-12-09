# X173 promises (C1)

What the library promises for its generated-outcome refutation tests, pinned at cleverly-tmle main
`828bb2c7` (2026-12-09). Each line names its source and the probe that checks it. TR is
`docs/technical-reference/`, UG is `docs/user-guide/`, DS a docstring. Probes are in `probes/`,
their outputs in `results/`.

## `dummy_outcome`, `simulated_outcome`, `plasmode` (refute.py, `_point_generated.py`)

| id | promise | source | probe |
| --- | --- | --- | --- |
| P1 | Each test makes 400 draws by default and reads the standardized bias, the SE ratio and the coverage; a number passes when its 95% interval lies inside its band (bias within 0.20 SD, ratio 0.85 to 1.15, coverage 0.88 to 0.99) | UG refutation.md "What a pass means" (l. 202-210); DS `EquivalenceBands` | p01 |
| P2 | A sound analysis fails one of the three numbers by chance in roughly one run of fifteen (0.067) | UG refutation.md l. 212-214 | p01 |
| P3 | Fewer than 400 draws print the numbers with no pass or fail; fewer than 10 are refused | UG refutation.md l. 215-216; UG l. 440 "a pass or fail at 400 draws or more" | p06 |
| P4 | `outcome_bands=` takes an `EquivalenceBands` object; `minimum_draws` is "the fewest draws at which the bands are calibrated. Below it a reading prints at L1" | UG l. 215; DS `EquivalenceBands` (`_readings.py:292`) | p06 |
| P5 | Each family takes only its matching process (table); a fit with `q_bounds` takes only the bounded process, one without refuses it; a cross-fitted continuous TMLE needs `q_bounds` | UG refutation.md l. 218-240; TR validation-methods.md "Generated point outcomes" | p05 |
| P6 | Under the logit link, a nonzero effect varies by row, so the held design reads the bias only; the identity link and the Gaussian process read all three; `plasmode` reads all three on a fit with an interval | UG l. 238-246, 391-401 | p01, p06 |
| P7 | Truth is an exact finite sum of `m` over rows (held design: the fit's rows; plasmode: the resampled rows); ratio targets read on the log scale | TR "Generated point outcomes" (l. 4597-4720) | p01, p06 |
| P8 | Fits taken: one-treatment TMLE, collaborative TMLE, DRTMLE, AdaptiveIPTW on differences, means, ratios, natural course, regimes, policies, working-model coefficients; incremental via plasmode only; longitudinal fits print with no verdict; SNMM, continuous-time survival and ContinuousLongitudinalTMLE refused | UG l. 436-445 | p05, p09 |
| P9 | Every refusal happens before any refit | DS `refute` Raises; UG l. 337-339 | p05 |
| P10 | `planned_refits()` fits nothing, raises what `refute()` would raise, and counts the refits a run makes | UG l. 337-339 | p03 |
| P11 | `checkpoint=RefutationCheckpoint(folder)` saves each draw; rerunning the same call resumes and returns the report an uninterrupted call returns; a changed fit, data, seed or setting refuses the folder and names what changed | UG l. 515-527 | p04 |
| P12 | `random_state` makes the test reproducible | DS `refute` | p06 |
| P13 | Power: a pipeline that does not recover the declared effect fails the bias band; a standard error that misstates the spread fails the SE ratio or coverage | UG l. 202-210 ("the analysis recovers the effect, its standard error matches the real spread") | p02 (M1, M2) |
| P14 | Each draw row in `draws` records its seed, estimate, SE, `family`, or the refit failure | UG l. 216-218 | p01, p03 |
| P15 | The result holds only for the declared simulated outcome | UG l. 218 | (statement) |

## `reassignment` (`_reassignment.py`, `_reassignment_test.py`)

| id | promise | source | probe |
| --- | --- | --- | --- |
| P16 | Keeps the rows and outcomes, redraws the treatment from a 10-fold cross-fitted propensity chosen by log loss, imputes the other arm by a reference AIPW; 400 draws plus 70 model fits | TR "The reassignment plasmode" (l. 4061ff); UG methods-learners.md l. 649 | p03, scale R0 (X173-F5) |
| P17 | `passed` is never True: a confident fail or nothing | TR; UG refutation.md l. 564 | p01-p02, p06 |
| P18 | A verdict needs a covering registry row, every refit succeeding, the bands of `EquivalenceBands()`, R ≥ 400 and an interval | TR l. 4100-4120 | p06, p10 (X173-F4) |
| P19 | Binary treatment only; refused with the missing piece named (X130/X82) on 3+ arms, non-TMLE fits, missing outcomes, clusters, weights | TR; UG | p05 |
| P20 | Power: P-mis detected in 27/30 at n=1000 continuous, 30/30 at 4000, 27/30 binary at 4000 | TR l. 4145-4155 | p02 (R_pmis) |

## Declarations (`outcome_processes.py`, `_readings.py`)

| id | promise | source | probe |
| --- | --- | --- | --- |
| P21 | Process declarations validate their fields (link, positive finite precision, mean inside (0,1) or [0,1] on every row, refused otherwise) | DS each class | p05, p07 |
| P22 | `EquivalenceBands` validates its bands | DS `EquivalenceBands.__post_init__` | p06 |

## Scale (C6)

| id | promise | source | probe |
| --- | --- | --- | --- |
| P23 | A 400-draw test "takes tens of minutes on a large fit"; per-refit cost near one fit (T10: at most 1.3x) | UG l. 516 | scale cells, rows/X143/audit-evidence-X173.md |
