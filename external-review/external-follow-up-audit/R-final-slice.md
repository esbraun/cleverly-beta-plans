# External follow-up audit findings

- Auditor: Codex, R historical recovery
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none in this packet
- Machine: source review only. Capture the worker environment on dispatch.
- Time spent: preparation checkpoint, R

## Summary

The [run brief](briefs/R-final-slice.md) covers ten of 21 blockers and majors
from X173 through X183. [R-scale](R-scale.md) owns ten more, and
[R-continuation](R-continuation.md) records X175-F1. This packet has no
execution results yet. Tests in the [earlier ledger](R.md) remain separate from
these replays. The [dispatcher](probes/R/final_slice.sh) extracts the sources
below for the [driver](probes/R/final_slice.py).

## Regression of earlier fixes

Expectations below apply to the fixed inputs only. Match the stated reason as
well as the label. A different guard can hide a regression. A missing control
signal leaves the corresponding claim open.

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| X173-F1 | Awaiting bands. Ten draws should give no verdict for simulated, dummy and plasmode tests, even with a lower minimum or loose bands. Check the reassignment control too. | Run at the prose n of 400 and extend loose bands to plasmode. Temporarily bypass both gates in memory for one simulated-outcome call. It should issue an L2 verdict. | — |
| X176-F1 | Awaiting gamma. Expect Gamma 1.5 licensed and 3 and 6 descriptive on the original singleton and mixed grids. Read each row and the summary. | Also check 1.500001 paired with 1.5. Copying the first label to every row should wrongly license the second. | — |
| X176-F3 | Awaiting tips. Compare the default risk ratio search and explicit null 1 for point and interval crossing, including the facade. The point crossing should match the ATE zero. | Change only risk to odds ratio. Explicit null 0 should lose the ratio crossing. | — |
| X178-F1 | Awaiting cache. A planted effect in rows 100 through 899 should move the Series answer from near zero to near four as for arrays. | Edit and restore one Series in place. Its printed representation should stay constant while its answer changes and returns. | — |
| X178-F3 | Awaiting units. Check every fluctuation, mechanism and reduced score against the maximum absolute recorded component times the outcome span. Compare validate and assess with the direct verdict. | Repeat the one-step witness with a fixed span at each scale, toggling cross-fitting alone. Dropping the span should break the identity for nonzero records and can reverse a verdict. | — |
| X182-F5 | Awaiting propensity. Expect experimental for fixed 0.1, 0.2 and 0.3 lower bounds in both split settings. Inspect auto and 0.01 controls. | Compare 0.025 on T02 and T01, plus 0.05 symmetric and upper-only narrowing to 0.95. Separate coverage check below. | — |
| X182-F7 | Awaiting missing. A floor of 0.01 should avoid the missingness reason. Both higher historical floors should trigger it in sample and cross-fitted. | Also check 0.010001 on the same fixed frame. | — |
| X182-F10 | Awaiting walk. Compare the converged default with the short walk at 1e-4. Failed nodes should force experimental support with a score reason. | Halve only the step bound. Inspect every reported estimate and all node verdicts. | — |
| X182-F13 | Awaiting clusters. Reconstruct J=200 with one 2,000 and 199 tens, and J=10 with one 18 and nine twos. Both exceed their rows' limits. | Compare equal tens, change 2,000 to 30, and change the nine twos to threes. The latter two remain above T10.unweighted and T11.in_sample imbalance limits. | — |
| X182-F18 | Awaiting assessment. Original direct J=200 call should lose support on count alone. Verify size reasons independently at J=800. | Compare 799 and 800. With 800 groups of five, move one observation between groups. Ignoring the size flag on the direct call should restore support. | — |

### Sources and reconstruction

For X164, X173, X176 and X178 the originals are in
`rows/X<id>/probes/<stem>.py` of the plans history.

| row | plans revision |
| --- | --- |
| X164 | `778d1171348a096761655f646b39b4fef8f806c3` |
| X173 | `c2f65223e88a6a70b074d8bd9080079d46a881ed` |
| X176 | `79d694a8330d0dad68c04386e439529fc579a974` |
| X178 | `29284bb4318cf66d9d3ba0c7940e3d4d8c79a401` |

X182 Python files are under `evidence/X182/probes`, the two Markdown sources
under `findings`, both relative to `external-review/library-audit-2026-12-06`
at the approved plans revision. Library helper files use the header pin.

| source | stem | checked Git blob |
| --- | --- | --- |
| X173 | `_law` | `5a245b63f46c8171d74ab9b81488ad07e48cb1c8` |
| X173 | `p06_bands_edges` | `17b00e41e21b4324f1aba9c3b97babaec77d2c30` |
| X176 | `p06_sh_license_gamma` | `8439a3b58f85564e090209a25a771c19f866d6a3` |
| X176 | `p11_tipping_ratio_null` | `5ba709653bbc0e6818b7873229faa4b567275832` |
| X178 | `p04_cache_key_collision` | `bfa37ac234c747837eb106812631ca7985e5bf37` |
| X178 | `p01_score_units` | `abe85d8341e9d9f88061e57ede515184afa92113` |
| X178 | `p02_score_units_witness` | `c18b3fefcf1f0bc3b411c05b91a1cdbcce2ae168` |
| X178 | `p12_score_units_drtmle` | `a331f789f484804735799756a361c8c32f7fe815` |
| X178 | `p13_score_false_failure` | `9747e04da23713b3e86dcb521e464008d194497f` |
| X182 | `p12_g_bounds_label` | `da8f101c3345223752a63ff8b284844c6e0e36db` |
| X182 | `p15_nuisance_bound_label` | `df475afea70077fc568deb55e9f237e29ee729a6` |
| X164 | `q03_step_bound_labels` | `1762fb9685c79e86fcd6539a446d7c0d95e497c2` |
| library tests | `discrete_law_longitudinal_horizon` | `bfba69c5c9d46b4ad6049e87b0d41046ea2e6740` |
| library tests | `longitudinal_horizon_plans` | `1139df6ad90b5f7e8395de9777d7ef5dd4cea350` |
| library tests/studies | `support_cases` | `8eae9d45a327bcac0edd0be0fd8007c04b22bdcf` |
| finding | `X182-F13` | `7ccc7f9c21e3d3aeee4b476f3270cac448b7a446` |
| finding | `X182-F18` | `329e7abb509eab140efed2aa690791d3780a0f0e` |

- X173 p06 section 1 uses n=1,000. The finding describes n=400. Keep both
  inputs distinct. Skip path and file writes, later sections and the ratio-only
  branch. The ten internal draws expose a deterministic verdict rule. This
  packet makes no judgment about false-fail rates or power.
- X176 p06 retains the fit and all three grid arguments. The old table-wide
  reading moved to individual rows. Print the rows, table and summary at each
  grid. P11 retains the original tilted direction and both null comparisons.
- X178 uses all five scripts with extra observations. The one-step comparison
  declares bounds of ±50 times the positive outcome multiplier on both paths,
  since cross-fitting continuous outcomes needs bounds.
- X182 p12 and p15 keep every original setting and add boundary checks.
  X164 q03 is the cited F10 repro. Use no bootstrap and replace its old direct
  score display with `r.diagnostics.score_equations()`. Both helper blobs also
  match the original library revision `7f92b9e2`.
- X182-F13 gives no script. The library branch object `4d3fc8bb` was unavailable
  locally. The unweighted `frame` draw at the pin agrees with merged #1099
  (`3b2c9c21d63a557ae90b244b3be630eade2337a7`). Extract only that function.
  Use seed 0, logistic outcome regression with C=1e6 and 1,000 iterations,
  binomial GLM treatment regression, five folds where enabled, ATE only.
  Those details complete the underspecified witness using the support tests.
  X182-F18 gives the complete direct call. The two added external-score fits
  use this same sampler, score 0.1 + 0.2 W1 and two logistic regressions.

## Coverage

X182-F5's additional `p13_g_bounds_smoke.py` is a simulation and remains
unrun. The earlier command used 200 in-sample draws at n=2,000, seeds 1000–1199,
with lower bound 0.3 and correctly specified GLMs. The finding also discusses
auto bounds and omitting the quadratic outcome term. A coverage claim needs
a separately reviewed declaration with independent truth, controls, Monte
Carlo errors and alarm rule. The p12 label check cannot settle it.
