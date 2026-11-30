## What this changes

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
  below `REPLICATE_DF_FLOOR = 15`, which S1 kept. New withheld statuses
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

## Evidence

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

**Validation study S1 (`replicate-weight-tmle`, gated).** The point `TMLE` arm means and ATE
were fitted on one two-stage survey law at 15, 31 and 63 strata, in sample and cross-fitted,
linearized and refit, under BRR, Fay, JKn, JK1 and bootstrap replicates, with estimated weights in
cell P. There were 1,000 replications per cell at n = 1,240 over two shards, with no failed
replicate. The primary passed 3/3. All 54 gated property rows passed: the SE ratios run from 0.956
to 1.017, and the lowest lower end of a coverage CI is 0.933. Every mutation and witness control
failed its positive, for example the IID control at 0.68 and the refit-path witness at 1.38. No
cell was red, so the df-floor clause did not fire and `REPLICATE_DF_FLOOR` stays 15. The 12 support
rows `T59` are keyed on route, splitting, type and fixed weighting, with `outcome_by_arm=True`.
The bootstrap at 15 strata passed but is below the df floor, so no row covers it. The
estimated-weights cell P (post-stratification, every replicate recalibrated) passed, but no row
covers `weights_estimated=True`. The flag does not say which weighting made the weights or
whether each replicate repeated it, and the sources give no result for raking or
nonresponse-model weights. The non-recalibrated control measured a paired SE ratio of 1.61. The
in-sample JKn rows state that they were measured at two PSUs per stratum only. The fix of the F28 refusal message, which printed a literal
`{floor}`, rides along with a test that fails on the old string.

**What it does not do.** Compositions outside `T59` read experimental. There is no comparator,
since the R `survey` comparison of the variance arithmetic is pending. LTMLE, SDR, IPSI and
binned survival wiring is PR 2.

**Gate.** `tests/unit/test_replicate_weights.py` (114 tests, witnesses and mutation controls),
the replicate kinds of the capability sweep, the plot result matrix, the A/B replay of the
defaults. S1: `test_method_evidence` recomputes the 54 gated verdicts from the committed
artifacts, and `test_support_rows` checks each `T59` case.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4YAeMcUezTt6YwPuG4

## Docs

**Docs.** A method page, `technical-reference/replicate-weights.md`: the super-population
estimand with with-replacement PSUs and no FPC, the two variances and when to choose the refit,
(C2) folds and the `unbalanced_psu_folds` qualifier, (C4), the claim table and the remainders.
The X2 natural-extension verdict, six references (Rust and Rao 1996, unread, removed), the
validation-methods refusals, and the weighted evidence pages' pointers. With S1: the study page,
its validation-grid row, a Validation section on `replicate-weights.md`, an evidence.md
paragraph, a technical-reference matrix row and a capability-map row, and the pending wording
removed from inference.md, data-design.md, scope-and-refusals.md, the roadmap and the X2 verdict.

Docs-waiver: README.md: the overview lists no individual design field, and ReplicateDesign is in the API reference
Docs-waiver: docs/getting-started/quickstart.md: the quickstart fits no survey design and its output is unchanged
Docs-waiver: docs/technical-reference/conditional-effects.md: the projection reads the replicate variance through estimate_covariance, documented in inference.md
Docs-waiver: docs/technical-reference/cv-tmle.md: the PSU-balanced folds apply only to replicate designs, described in inference.md and point-treatment-tmle.md
Docs-waiver: docs/technical-reference/dr-tmle/index.md: the replicate status is stated on supported-estimands.md, which this change edits
Docs-waiver: docs/technical-reference/msm-projections.md: only the reference_df type widened to float; no MSM output changes
Docs-waiver: docs/technical-reference/nuisance-learners.md: no learner behaviour changes; the folds of replicate designs are documented in inference.md
Docs-waiver: docs/user-guide/conditional-effects.md: no conditional-effect output changes without replicates, and replicate fits are covered in data-design.md
Docs-waiver: docs/user-guide/estimands.md: no estimand changes; replicate weights change only the variance
Docs-waiver: docs/user-guide/methods-learners.md: the new Inference field is listed on settings.md, which this change edits
Docs-waiver: docs/user-guide/results-assessment.md: the result objects keep their methods; the replicate record is described in inference.md
Docs-waiver: docs/user-guide/assessment.md: the truncation curve of a refit fit refuses with its reason, which scope-and-refusals.md lists
Docs-waiver: docs/development/pull-requests.md: tests/tiers.py only lists the two new replicate study test modules in the once tier; the CI procedure it documents is unchanged
Docs-waiver: docs/development/testing-strategy.md: the tier rules are unchanged; tests/tiers.py only places the two new replicate study test modules in the once tier as the rules require
Docs-waiver: docs/technical-reference/collaborative-tmle.md: the per-arm stack admits only the default replicate_variance='linearized', the same as its cluster_variance entry, and replicate designs are already refused there as clustered data

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes (targeted tests only in the cloud session; CI runs the suite)
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass (CI)
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings
- [ ] `docs/roadmap.md` is updated: X2 stays open until PR 2 (longitudinal, SDR, IPSI and survival with study S2) lands

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4YAeMcUezTt6YwPuG4
