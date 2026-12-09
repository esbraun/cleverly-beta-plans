# X136 audit evidence from X161 (learned and optimal treatment rules)

X161 measured the point learned-rule value (`LearnedRuleValue`, binary treatment and outcome)
through the study API with the X145 harness on cleverly-tmle `7f92b9e2`, 4 cloud cores, 15 GB.
Data: the harness point law (100 covariates expand to a 285 MB design at 100k). Figures are warm
medians of 3 fits at L0. Route, specs and tables: `rows/X161/probes/rule_routes.py`,
`rows/X161/scale/`. R1 (CatBoost) cells are pending under `rows/X161/scale/brief-R1.md`.

## Chokepoints in scope

| X136 chokepoint | at 100k x 100 | ladder | verdict |
| --- | --- | --- | --- |
| point TMLE holds several copies of X | plug-in rule: 0.89 GB above the input (3.13 designs), against 0.30 GB (1.05) for the ATE on the same commit | n 10k to 300k: 2.9 to 4.7 designs (4.7 at 10k, where fixed costs dominate); p 20 to 300: 2.9 to 3.3 | worse than the ATE by two designs: the plug-in rule's fold-rule evaluation builds each arm's counterfactual design whole (`estimators/_nuisance.py:3244-3254`). Extrapolates to 8.5 GB above the input at 1M x 100, over the 8 GB line: filed as major [X161-F1](../../external-review/library-audit-2026-12-06/findings/X161-F1.md), owner this row (X136 scope). The rule learners sit at 0.5 to 0.7 designs |
| no byte preflight on point estimators | not measured: shared with every point fit (X150's evidence) | | not re-filed |
| `n_jobs > 1` copies | pending (R1 `n_jobs=4` cell) | | |

## Other measurements

- Overhead at R0: 7.2 s (plug-in, either report, and the contrast with `Static(1)`), 1.9 s in
  sample, 23 s for the blip and classification rule learners (130 fits), 100.5 s for the EP rule
  with its default size step (620 fits). Exponents 1.03 in n at the largest rung and 0.99 in p.
- `planned_fits` equals the counted fits on every cell.
- The plug-in rule predicts every fold's outcome model at every row and arm (24n predicted rows
  against 4n for the ATE); at L0 this is under a second.
