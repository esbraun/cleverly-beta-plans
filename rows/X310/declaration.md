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
| 0 | 0.985 |
| 0.01 | 0.978 |
| 0.02 | 0.932 |

At a true excess of 0.04, the margin itself, estimators mostly end undetermined. At 0.08 none reads clean.
At the pilot's own values: `TMLE` K-sensitivity, `LTMLE`, `SDR` and `IPSI` K-defect, `BlipProjection` no K-defect.

## The conservative blip SE

The pilot's mean SE ran 2% to 9% above the error's SD at ten folds and 7% to 10% above the exact
curve's SD. Refits of 80 fresh draws at two folds, putting law N's exact nuisances in role by role
(means over the five coefficients, as shares of the exact curve's SD):

| exact nuisances | mean SE | error SD | SE ratio |
| --- | --- | --- | --- |
| none | 1.14 | 1.11 | 1.03 |
| outcome | 1.09 | 1.05 | 1.05 |
| treatment | 1.06 | 1.04 | 1.02 |
| censoring | 1.12 | 1.11 | 1.01 |
| treatment and censoring | 1.03 | 1.03 | 1.01 |
| all | 0.98 | 1.00 | 0.98 |

With exact nuisances the reported SE is the curve's SD, so no defect was found. Learned nuisances widen the
estimated curve, mostly through the treatment probabilities. `blip:ad` alone may read conservative.

## Results and registration

The gates are frozen in the declaration. A support row can cite only a registered study, so the
results are packaged as a registered study after the run, with these gates and no new ones.
