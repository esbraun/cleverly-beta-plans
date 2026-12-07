# X156 promises (C1)

The promises of continuous modified treatment policies (MTPs), the density and density-ratio
routes, and the support checks, at cleverly-tmle main `4e57880a`. One line each, with the check
that tests it. The sources are:

- user guide: [policies.md](https://github.com/esbraun/cleverly-tmle/blob/main/docs/user-guide/policies.md) (UG);
- technical reference: [point-treatment-tmle.md "Modified treatment policies" and "Vector treatments"](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/point-treatment-tmle.md#modified-treatment-policies) (TR);
- [scope-and-refusals.md](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/scope-and-refusals.md), "Data-tuned caps", "Vector treatments" and "Density-ratio route" (SR);
- docstrings;
- support rows T21, T22, T-point-shift-learned-density and T-point-mtp-tuning (`_support_rows.py`);
- the tutorials `interventions` and `sequential-pricing`.

Probe ids refer to `probes/`.

## Estimands and policies

| # | promise | source | check |
| --- | --- | --- | --- |
| P1 | `ModifiedTreatmentPolicy` reports the mean under each policy. `ModifiedTreatmentPolicyEffect` reports each policy's difference from the first one by default, or from `reference=`. | UG | p02 C01-C03, C20; p03 |
| P2 | `Shift(0.0, cap=None)` changes no dose; its row is named `natural course`. | UG | p02 C20 |
| P3 | `Shift(delta, cap)`: a shifted dose above the cap holds the row at its own dose. `Scale` is the same with a factor. | UG, TR table | p01 (truth uses the same map; coverage) |
| P4 | `cap=` is part of the policy. A `PositivityWarning` fires when a declared cap is above the largest observed dose and the policy assigns a dose above that maximum. | UG | p02 C16 |
| P5 | Every observed dose lies in exactly one piece of a `ModifiedPolicy`. A declared inverse and derivative are checked, and a non-monotone piece is refused before any nuisance fit. | UG, TR | p02 C07-C10 |
| P6 | A `randomizer=` that is not a `Randomizer` raises `CapabilityError` when the `ModifiedPolicy` is built. | TR | p02 C11 |
| P7 | `policy_kind="known"` is required. | TR | p02 C12 |
| P8 | A tuned cap needs `target=`. `FittedPolicy` refuses `target="population"`. | UG, SR | p02 C13, C14 |
| P9 | On a categorical treatment, a map must return a level. | TR | p02 C05, C06 |
| P10 | A vector treatment with a dose supports `ey_policy`/`ate_policy` through `JointPolicy`, on both routes. Arm readers and a one-column policy raise `CapabilityError`. | TR, SR | p04 |

## Ratio routes and densities

| # | promise | source | check |
| --- | --- | --- | --- |
| P11 | The default `ratio=None` resolves to the classifier route for a policy on a continuous or vector dose. `density_bins=` or `ratio="density"` selects the density route. The summary prints the route and the rule (`Policy ratio`). | UG, SR table | p01 (summary line) |
| P12 | An explicit `ratio="classifier"` beside `density_bins=` raises `MethodConfigurationError`. | SR | p02 C15 |
| P13 | An isolated cluster of doses raises a `DataWarning` on the classifier route that names the dose, rows and range. | UG, SR | p02 C19 |
| P14 | `treatment_support=Support(...)`: an observed dose outside it, or a policy dose outside it, is refused before any learner. | UG, TR | p02 C17, C18 |
| P15 | The density route: equal-mass core of `max(20, ceil(2 n^(1/3)))` bins by default, refined in the outer bins. The ratio is unnormalised. | TR | p01 (density route coverage), C6 cells |
| P16 | Classifier route: the stacked design, with step columns for a capped or piecewise map. The support report gives `min_density`/`unsupported` as `None`. | TR | p01, p05 |
| P17 | The fit is doubly robust in the outcome regression and the density (ratio). | TR | p01 (both nuisances correct: coverage) |

## Results, labels and paths (common checklist)

| # | promise | source | check |
| --- | --- | --- | --- |
| P18 | Labels: T21/T22 (continuous outcome, density route, known density), T-point-shift-learned-density (cross-fitted learned density on 40 bins, Gaussian or bounded outcome). Everything else reads experimental, including the default classifier route (`mtp-density-tails` declared, not run). | support rows, TR | p01 label column |
| P19 | `diagnostics.support()` reports `mean_ratio` and `fold_mean_ratio`. | TR | p05 |
| P20 | Common path agreement: n_jobs, keep_learners, save/load, the same seed. Invariances: row order, names, index, dtype. | plan C2 | p03 |
| P21 | `max_memory_bytes` is refused at a point fit (no guard to budget). | SR "Engine settings" | p03 |
| P22 | `planned_fits` raises the refusal `estimate` would raise, and refusals come before learner work. | plan C4 | p02 |

Tutorials: `interventions` and `sequential-pricing` are run with `scripts/execute_notebook.py --check`.
