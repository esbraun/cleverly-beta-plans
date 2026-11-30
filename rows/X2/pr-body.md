Read survey replicate weights as a variance of the tilted estimand (X2, PR 1)

**What was wrong.** A survey that ships replicate weight columns (BRR, Fay, JK1, JKn, bootstrap)
could not use them: the package refused replicate weights, so a user either dropped the design's
stratification or ignored the replicates and reported the PSU cluster variance.

**What changed.**

- `cleverly.ReplicateDesign` declares the columns, `replicates=` on `PointTreatment` and
  `CausalData.from_frame` / `from_arrays` resolves them (`cleverly.data.replicates`): multipliers
  `w_r / w`, the type's constants, PSU groups from `id=` or from the zero or Fay pattern, the
  structural design df, and every invalid-declaration refusal of the plan. JKn without `strata=` or
  `rscales=` refuses, rather than guess one stratum's rscales. The groups become the
  data's clusters, and `subset` carries the replicate rows and refuses repeated ones.
- `cleverly.inference.replicate`: the linearized replicate variance and covariance of a curve,
  the estimate df (with the bootstrap's `nu_eff`), the refit covariance, and the stamping of
  point TMLE estimates. `ParameterEstimate.replicate` records it, `variance_source` reads
  `"replicate"`, and every interval takes a t reference on the design df.
- `replicate_variance="refit"` (TMLE and `Inference`) refits the in-sample TMLE once per
  column, reusing the jackknife's learner rule and construction refusals through a `route`
  argument. It refuses cross-fitting and `n_bootstrap`, and refuses a design or baseline stratum
  below `REPLICATE_DF_FLOOR = 15` (provisional until S1). New withheld statuses
  `replicate_refit_plugin` and `replicate_refit_floor_plugin`.
- Contrasts, `covariance()`, transforms, the heterogeneity test, the score assessment,
  `retarget`, the tilt readers, the omitted-variable and marginal-bound limits read the replicate
  operator. Under `"refit"` the limits, truncation curve and tilt refuse (F28).
  `simultaneous_bands()`, `median_bands()` (each split from its own replicate covariance) and the
  effect-curve band draw a Gaussian process with the replicate (or refit) covariance, with the
  critical value on the design df. The targeting curve, whose draws ignore the design, refuses
  (`inference_gap`, X2).
- The stamping checks each estimate's $|t_0|$ against the stopping rule's contrast-weighted
  per-column bound and warns, naming the estimate, above 1.01 times it. The summary's t-reference
  note names the design and its df on a replicate fit.
- PSU-balanced folds within design strata (`psu_balanced_folds`; a stratum with fewer than two
  positive-weight PSU groups refuses as `invalid_declaration`), the support key's
  `replicate` / `replicate_below_floor` dependence, `replicate_type` and `replicate_variance`
  options and the `unbalanced_psu_folds` qualifier.
- Refusals: successive-difference, JK2, `fpc=`; the jackknife, `n_bootstrap` and fold evaluation
  beside replicates; `AdaptiveIPTW` and the baselines (`api_redirection`); the bootstrap
  refutations; dose-response curves (X95); the interim X2 refusal on `LongitudinalTreatment`,
  binned `TimeToEvent` and `LongPanel`; `TimeToEvent(grid="continuous")` (X6) and
  `TrialWithExternalData` (F40). A guarded DR-TMLE with an estimated mechanism withholds
  (`reduced_regression_plugin`).

**Point-path audit.** Every site of the 201 that read `data.cluster`, `influence_variance`,
`multiplier_critical_value`, `estimate_covariance` or the cluster status (longitudinal and
survival excluded, since they refuse first):

| category | sites | under `replicates=` |
| --- | --- | --- |
| fold, learner and cross-fit groups (`_nuisance`, `ctmle`, `reduced`, `policy`, `learned`, marginal side folds, the mechanism stack, the outcome moments) | grouping only | PSUs as clusters, correct |
| `make_estimate`'s cluster variance | stamping | replaced by the replicate variance, kept as a diagnostic |
| `estimate_covariance`, contrasts, ratios, `covariance()`, heterogeneity | variance | the replicate operator through the shared replicates |
| simultaneous, median and effect-curve bands; `study._narrow_bands` | critical value | replicate covariance, design-df t |
| sensitivity readers (omitted-variable, marginal, tilt, truncation) | variance | `variance_operator`; refused under `"refit"` |
| "clustered" features and labels (marginal, missingness, summaries) | labels | descriptive, unchanged |
| bootstrap, fold evaluation, dose-response, `AdaptiveIPTW`, bootstrap refutations | resampling or no replicate form | refused |
| targeting curve | half-sample draws | refused |
| `ctmle.logistic_plugin`, validation nuisance diagnostics | diagnostics only | unchanged |
| `exposure_ranking` | takes no `replicates=` | unchanged |
| EP | no band (`no_interval`) | unchanged |

**What it does not do.** No study is registered, so every replicate fit reads experimental.
LTMLE, SDR, IPSI and binned survival wiring is PR 2.

**Docs.** A method page, `technical-reference/replicate-weights.md`: the super-population
estimand with with-replacement PSUs and no FPC, the two variances and when to choose the refit,
(C2) folds and the `unbalanced_psu_folds` qualifier, (C4), the claim table and the remainders.
The X2 natural-extension verdict, six references (Rust and Rao 1996, unread, removed), the
validation-methods refusals, and the weighted evidence pages' pointers.

**Gate.** `tests/unit/test_replicate_weights.py` (114 tests, witnesses and mutation controls),
the replicate kinds of the capability sweep, the plot result matrix, the A/B replay of the
defaults.

Docs-waiver: README.md: the overview lists no individual design field, and ReplicateDesign is in the API reference
Docs-waiver: docs/getting-started/quickstart.md: the quickstart fits no survey design and its output is unchanged
Docs-waiver: docs/technical-reference/conditional-effects.md: the projection reads the replicate variance through estimate_covariance, documented in inference.md
Docs-waiver: docs/technical-reference/cv-tmle.md: the PSU-balanced folds apply only to replicate designs, described in inference.md and point-treatment-tmle.md
Docs-waiver: docs/technical-reference/dr-tmle/index.md: the replicate status is stated on supported-estimands.md, which this change edits
Docs-waiver: docs/technical-reference/index.md: the toctree gains the method page; no validation-grid row is added until the replicate study registers
Docs-waiver: docs/technical-reference/msm-projections.md: only the reference_df type widened to float; no MSM output changes
Docs-waiver: docs/technical-reference/nuisance-learners.md: no learner behaviour changes; the folds of replicate designs are documented in inference.md
Docs-waiver: docs/user-guide/conditional-effects.md: no conditional-effect output changes without replicates, and replicate fits are covered in data-design.md
Docs-waiver: docs/user-guide/estimands.md: no estimand changes; replicate weights change only the variance
Docs-waiver: docs/user-guide/methods-learners.md: the new Inference field is listed on settings.md, which this change edits
Docs-waiver: docs/user-guide/results-assessment.md: the result objects keep their methods; the replicate record is described in inference.md
Docs-waiver: docs/user-guide/assessment.md: the truncation curve of a refit fit refuses with its reason, which scope-and-refusals.md lists

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4YAeMcUezTt6YwPuG4
