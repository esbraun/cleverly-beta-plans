# X337 Keep targeting's outcome floor from biasing intervals under wide bounds or rare outcomes

Opened on 2026-12-25 from the "Existing behaviour" section and finding B2 of the [X133 plan check](../X133/independent-plan-review-check.md). Checked against cleverly-tmle `9d282be4`.

## Finding

Logistic targeting maps the outcome onto [0, 1] with the declared `q_bounds`, then clips the outcome predictions into [.0005, .9995] before the first step and after every step (`InitialFit.shrunk` and `apply_logistic` in `src/cleverly/fluctuation/iterative.py`, `one_step.py`). The floor is a share of the declared range, not of the outcome. With bounds 0 to 1,000,000 every prediction under 500 becomes 500.

The clip replaces the outcome model. When the propensity model is right, targeting repairs the damage. When it is wrong, a correct outcome model no longer protects the estimate, so double robustness fails. A user who follows the settings guide ("give the range the outcome can logically take") reaches this with no warning.

The same floor binds on a binary outcome whose risk is under .0005 for part of the rows. No declared range is involved there.

## Severity

S1: a wrong estimate and an interval that misses, with no warning, on a documented path. The X133 check saw the label `supported` on its fit.

## Evidence

Public `TMLE`, two folds, 50,000 rows, true outcome model, propensity fixed at .5 where the truth is logistic in W. Scripts: [repro.py](evidence/repro.py), [rare.py](evidence/rare.py). Bias in units of the mean reported SE; coverage of estimate ± 1.96 SE. 24 draws per cost cell, 16 per binary cell, so the coverages are rough.

| outcome | declared bounds | propensity | `ey1` bias, coverage | `ey0` bias, coverage | `ate` bias, coverage |
| --- | --- | --- | --- | --- | --- |
| cost, means 2,013 and 1,349 | 0 to 300,000 | wrong | 0.00, .96 | -1.86, .50 | 0.87, .96 |
| the same | 0 to 1,000,000 | wrong | 1.65, .62 | -23.6, .00 | 11.3, .00 |
| the same | 0 to 10,000,000 | wrong | 84.6, .00 | 173, .00 | -14.7, .00 |
| the same | 0 to 300,000 | right | -0.14, .92 | -0.56, .92 | 0.44, .96 |
| the same | 0 to 1,000,000 | right | -0.14, .92 | -0.54, .92 | 0.42, .96 |
| binary, risks .0020 and .0014 | none | wrong | 0.11 | -1.29 | 0.68 |
| binary, floor 1e-9 in place of .0005 | none | wrong | -0.04 | 0.05 | -0.06 |

The cells with 0 to 300,000 and 0 to 1,000,000 raised no Python warning. At 0 to 10,000,000 some fits did.

## What to settle

1. A floor that cannot bias an estimate by a meaningful share of its SE, on both sides of the scale, and that still keeps targeting stable when a learner predicts 0 or 1.
2. Every route that applies the clip: point, one-step, stacked, over time, mediation, dose curve, C-TMLE, DR-TMLE, the EP learner.
3. Whether `submodel_alpha` stays a setting, and what the support rows say about it.
4. The settings guide and the refusal and diagnostic texts.
