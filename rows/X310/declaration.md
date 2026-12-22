# X310: the declaration, and where it differs from plan rev 8

Branch `claude/x310-two-fold` of cleverly-tmle. Modules under `tests/studies/`: `two_fold_laws.py`
(laws, learners, fits, exact curves), `two_fold.py` (gates, controls, outcome table), `two_fold_sizing.py`
(pass probabilities), `two_fold_run.py` (driver). Design test: `tests/unit/test_two_fold_design.py`.
Pilot rows and sizing: `tests/canonical/two_fold/`.

## Differences from the plan

| item | plan rev 8 | declaration | why |
| --- | --- | --- | --- |
| Blow-up gate | cluster-robust score interval, five splits | exact unconditional paired test on split 0 against ten-fold split 0 | the score interval's defect side runs at about twice its level when ten folds never blow up (0.0043 against 0.002); the plan prescribes this replacement |
| Shift gate | mean difference over the SE | mean difference over the SD of the ten-fold error | a conservative or heavy-tailed SE would shrink the measured shift; the SD is the same scale for every estimator |
| `ipsi:ad` first look | 2,500 draws | 4,000 | at 2,500 its SE ratio reads calibrated with chance 0.925 only |
| `tmle:ad` controls | 4,000 draws | 6,000 | power of the 0.08 control was 0.90 at 4,000 |
| Fold-ordering level | 0.01 per cell | 0.001 per cell | 0.01 over ten cells took about 8% off the whole-study chance |
| Whole-study chance | 0.95 per cell | at least 0.90 for all cells and controls together | Eric's choice of 2026-12-22 |
| Law S pilot rows | `results/law-s-probe-rows.csv.gz` | a new 1,000-draw probe on scratch seeds, committed with the pilot rows | the cited file was never committed |

Draw maxima are unchanged.

## What "a right method" means in the sizing

Ten-fold errors with mean 0 and an SE ratio of 1, 95% coverage, no shift, and a true excess variance
of 0, 0.01 or 0.02 at both five and two folds. The study passes when every estimator reads "no K defect",
every cell reads calibrated, no fold reversal is found, and every control returns its verdict.
400 simulations of every cell, both looks:

| true excess | whole study, with controls |
| --- | --- |
| 0 | 0.983 |
| 0.01 | 0.975 |
| 0.02 | 0.930 |

At a true excess of 0.04, the margin itself, estimators mostly end undetermined. At 0.08 none reads clean.
At the pilot's own values: `TMLE` K-sensitivity, `LTMLE`, `SDR` and `IPSI` K-defect, `BlipProjection` no K-defect.

## The blip SE

Plan rev 8 asked for a diagnosis of a blip SE 8% above the exact curve's SD. Refits of 80 fresh draws at two
folds, putting law N's exact nuisances in role by role (means over the five coefficients, as shares of the
exact curve's SD; the error SD uses the exact curve as a control variate; one SE ratio has a standard error
of about 0.034):

| exact nuisances | mean SE | error SD | SE ratio |
| --- | --- | --- | --- |
| none | 1.14 | 1.11 | 1.03 |
| outcome | 1.09 | 1.05 | 1.05 |
| treatment | 1.06 | 1.04 | 1.02 |
| censoring | 1.12 | 1.11 | 1.01 |
| treatment and censoring | 1.03 | 1.03 | 1.01 |
| all | 0.98 | 1.00 | 0.98 |

Learned nuisances widen the estimated curve and the error alike, mostly through the treatment
probabilities, and the SE follows. No defect was found, and the shipped SE is close to calibrated. The first
declaration let `blip:ad` read *conservative*; the design review showed that the pilot does not
support it, so no cell has that reading.

## Expected calibration at ten folds

From the pilot (300 draws a cell; 1,000 on law S), with the exact curve as a control variate. The last column
is the chance that the SE-ratio clause reads calibrated at that ratio.

| cell | estimand | SE ratio, adjusted (SE) | coverage (SE) | chance ratio reads calibrated at first look / last look |
| --- | --- | --- | --- | --- |
| tmle:cs | ate | 1.025 (0.008) | 0.960 (0.011) | 1.00 / 1.00 |
| ltmle:cs | ey_regimen[always] | 1.074 (0.010) | 0.966 (0.005) | 0.00 / 0.00 |
| ltmle:cs | ate_regimen[always vs never] | 1.058 (0.008) | 0.974 (0.005) | 0.17 / 0.75 |
| sdr:cs | ey_regimen[always] | 1.055 (0.009) | 0.965 (0.005) | 0.35 / 0.96 |
| sdr:cs | ate_regimen[always vs never] | 1.063 (0.009) | 0.967 (0.005) | 0.05 / 0.23 |
| ipsi:cs | ey_regimen[double] | 1.015 (0.004) | 0.957 (0.006) | 1.00 / 1.00 |
| ipsi:cs | ate_regimen[double vs natural] | 1.011 (0.005) | 0.965 (0.005) | 1.00 / 1.00 |
| blip:cs | blip_projection[A1:1.0:intercept] | 0.977 (0.031) | 0.883 (0.017) | 1.00 / 1.00 |
| blip:cs | blip_projection[A1:1.0:W] | 1.000 (0.026) | 0.913 (0.016) | 1.00 / 1.00 |
| blip:cs | blip_projection[A2:1.0:intercept] | 0.951 (0.028) | 0.937 (0.013) | 0.64 / 1.00 |
| blip:cs | blip_projection[A2:1.0:L2] | 0.989 (0.025) | 0.938 (0.013) | 1.00 / 1.00 |
| blip:cs | blip_projection[A2:1.0:A1] | 0.984 (0.033) | 0.953 (0.011) | 1.00 / 1.00 |
| tmle:ad | ate | 1.050 (0.024) | 0.962 (0.010) | 0.28 / 0.92 |
| ltmle:ad | ey_regimen[always] | 1.026 (0.021) | 0.955 (0.011) | 0.89 / 1.00 |
| ltmle:ad | ate_regimen[always vs never] | 1.036 (0.020) | 0.950 (0.012) | 0.58 / 1.00 |
| sdr:ad | ey_regimen[always] | 0.996 (0.021) | 0.950 (0.012) | 1.00 / 1.00 |
| sdr:ad | ate_regimen[always vs never] | 0.984 (0.017) | 0.943 (0.013) | 1.00 / 1.00 |
| ipsi:ad | ey_regimen[double] | 1.018 (0.007) | 0.965 (0.010) | 0.89 / 1.00 |
| ipsi:ad | ate_regimen[double vs natural] | 0.979 (0.010) | 0.962 (0.010) | 0.96 / 1.00 |
| blip:ad | blip_projection[A1:1.0:intercept] | 1.019 (0.026) | 0.942 (0.013) | 0.98 / 1.00 |
| blip:ad | blip_projection[A1:1.0:W2] | 1.028 (0.023) | 0.945 (0.013) | 0.91 / 1.00 |
| blip:ad | blip_projection[A2:1.0:intercept] | 1.011 (0.023) | 0.950 (0.012) | 1.00 / 1.00 |
| blip:ad | blip_projection[A2:1.0:L2] | 1.018 (0.018) | 0.960 (0.011) | 1.00 / 1.00 |
| blip:ad | blip_projection[A2:1.0:A1] | 1.033 (0.022) | 0.960 (0.011) | 0.90 / 1.00 |

`ltmle:cs` and `sdr:cs` will probably read over-conservative. At n = 2,000 the reviewer's probe gives 1.00 to 1.02
for them, so the excess fades with n. `blip:cs` covers too little on its A1 coefficients at n = 500 with an SE
ratio near 1; the plan's diagnosis (fades with n, no fold effect) stands. These readings move no K gate. They
withhold the n = 500 claim from that estimator's rows. The chance that every cell reads calibrated is
at least 0.90 for a right method and about 0 with these shortfalls.

| reading | where | route (row X310 owns each) |
| --- | --- | --- |
| K effect | any cell at two or five folds | a finding, reported beside the gates |
| over-conservative | `ltmle:cs`, `sdr:cs`, `tmle:ad`, ratio at most 1.12 | diagnosed; published red |
| n defect | `blip:cs`, SE ratio in [0.93, 1.07], coverage at least 0.88 | diagnosed; published red as under-covering |
| n defect that meets the finite-sample-red rule | any other cell | published red once a diagnosis finds no defect |
| anything else | any cell | a defect suspect, diagnosed before the study registers |

## Results and registration

The gates are frozen in the declaration. A support row can cite only a registered study, so the results
are packaged as a registered study after the run, with these gates and no new ones, under the
`reporting` policy. A cell whose share of withheld or failed fits is above 1%, by its 99% lower bound, licenses no row.
A control, and the repeated fit of the conditional stage, must also keep failed fits within that bound. A control counts
failed fits only, because `sdr:present` withholds the standard error of 58% of its two-fold fits.

A failed fit is a sample that the library refuses. One is known: when every follower of a regimen holds one
outcome value, `BlipProjection` refuses, on 1 of 12,000 draws of `blip:cs` and at every fold count alike. Any other error is kept in the
rows, and `read` refuses it until a diagnosis puts it down to the sample.

## Design review 1 (`design-review.md`) and what was done

| finding | done |
| --- | --- |
| B1 a known refusal stops the run | recorded as a failed fit; a test replays the pilot's draw |
| S1 a kept defect loses its clause | the last look reads the clause whenever a first-look defect stands |
| S2 outcomes without controls | none written, and look 2 and the conditional stage refuse |
| S3 run key | adds the finite-law modules and the pilot rows; `read` needs the drawing code |
| S4 missing fits | every declared fit of every draw is checked |
| S5 `blip:ad` conservative | reading removed |
| S6 expected readings | declared, with the table above |
| S7 publication policy, failure bound, finite-sample red | declared |
| S8 design test | a whole reading from files, refusals, the stopped path, a failing fit |
| N1 to N4 | seed sentence and docstring corrected; law S curves checked in closed form; 400 simulations a control |

Repeat review (same file, last section): R1 the routes above; R2 three tests added, each for a fix that
could be undone unseen; R3 the lower bound stated; R4 no conditional reading without controls; R5 look 2
refuses a reading of another commit; R6 the law S contrast curve checked in closed form.
