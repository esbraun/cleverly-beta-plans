# X19 implementation review (IPSI over time)

Branch `claude/project-thread-790g2z` at 724e945a. Scope: commits 2eb755b5..724e945a without the
SDR (X4) commits and the merges. Read-only review. The fast tests run:
`tests/unit/test_ipsi_*.py` and `tests/unit/test_longitudinal_incremental_design.py` pass
(202 tests).

Probes (scratch scripts, n <= 8,000, 3 processes). Each one used its own seed stream, so none
reads a declared stream:

| probe | law, n, folds, draws | result |
| --- | --- | --- |
| P-A | A, 8,000, K = 2 and 5, 300 | standardized bias of the S1 primary estimands (table in finding 1) |
| P-B | A, 4,000, K = 1 and 5, plus `MIXED_PLANS`, 400 | `contrast_x2` K = 5: std. bias +0.365 (MCSE 0.05), coverage 0.920; K = 1: -0.166, coverage 0.945; `per_node` +0.112, coverage 0.955; `tilt_then_static`: one draw at 46,795 (truth 6.09), SE ratio 0.153 |
| P-C | C, 8,000, K = 5, 300 | contrasts -0.191 and +0.210. Means at most 0.14. No outlier |
| P-D | D (survival), 8,000, K = 5, 240 | one draw with `risk_regimen[natural course @ t=3]` = -3,170 (truth 0.514), max weight 1e8, raw cumulative 0. Each t = 3 row shows SE ratio 0.065 |
| P-E | A, 5,000, nine-tilt band, 300 | joint band coverage 0.967. No finding |
| P-F | A, 6,000, `DummyRegressor` outcome, 240 | `single_robustness` bias 0.0012 (MCSE 0.0007). No finding |

## Findings

1. **blocker. The S1 primary rows are projected red at n = 24,000.**
   File: `tests/studies/canonical_longitudinal_incremental.py:29-36,66`.
   The primary bias rule passes only when the 99 % Student interval of the mean error lies inside
   ±0.25 empirical SD. At 1,000 replicates the half-width is 2.58/√1000 = 0.082 SD, so a row
   passes only when |standardized bias| ≲ 0.168. The docstring compares a projected 0.14 with
   0.25. That projection is only for the K = 5 `odds x2` contrast. P-A at n = 8,000 measured:

   | estimand | K = 2 at 8,000 | K = 5 at 8,000 | projected at 24,000 (×√(1/3)), K = 2 / K = 5 |
   | --- | --- | --- | --- |
   | `ate_regimen[odds x0.5 vs natural course]` | -0.440 | -0.307 | -0.254 / -0.177 |
   | `ate_regimen[odds x2 vs natural course]` | +0.367 | +0.238 | +0.212 / +0.137 |
   | `ey_regimen[odds x2]` | +0.187 | +0.133 | +0.108 / +0.077 |

   The MCSE at 8,000 is 0.058. The 1/√n scaling of the standardized bias matches the module's
   own sequence (0.48 at 2,000, 0.28 at 6,000) and P-B (0.365 at 4,000, 0.238 at 8,000).
   - Failure scenario: `ipsi_folds_2` fails both contrasts with near certainty (projected pass
     probability below 10 %). `ipsi_folds_5` fails the x0.5 contrast with probability above
     50 %.
   - Impact: under the declared red-cell route a red primary truth row blocks the merge. The
     `npcausal` truth rows go red too, because the estimates are identical. The paired rows stay
     green.
   - Fix, before declaration: re-size from the worst estimand and fold count with the
     interval half-width included.
     - Make K = 2 a pairing-only scenario, with paired rows and reported truth rows. Its bias
       needs n of roughly 110,000.
     - Keep K = 5, or add K = 10, at n ≥ 40,000. The projected x0.5 bias at 40,000 is about
       0.135.
     - Correct the docstring arithmetic in the same change.

2. **major. The S1 calibration cells at n = 4,000 are expected red because of the same
   second-order bias.** File: `tests/studies/longitudinal_incremental_properties.py:107`.
   The calibration rule needs the 99 % Clopper-Pearson coverage interval inside [0.92, 0.98]
   (`calibration_verdicts`).
   - `contrast_x2__correctly_specified` (K = 5, n = 4,000) measured std. bias +0.365 and
     coverage 0.920 (P-B, 400 draws). The predicted coverage with SE ratio 0.968 is 0.925. At
     2,000 replicates the cell passes only when observed coverage is at least about 0.935.
     The pass probability is about 5 %.
   - `mean_x2` and `simultaneous_coverage` read the same fits, and their bias is smaller. P-E
     found the band clean.
   - `root_n_and_efficiency` `n_24000` (positive, 700 replicates): the projected std. bias is
     0.137. The bias interval half-width is 2.58/√700 = 0.097, so the effective threshold is
     0.153. The red probability is about 1 in 3.
   - The design decision moved the primaries to 24,000 for exactly this bias, yet these cells
     stayed at 4,000 and 24,000. The fix is to raise `CALIBRATION_N`, or declare these cells
     `reporting`, and to re-size the root-n rungs (for example 24,000 as control and 48,000 and
     96,000 as positive rungs), before declaration.
   - S2 at n = 8,000 is marginal but plausible: P-C contrasts are ±0.2, with predicted coverage
     about 0.94. State that margin in the design test.

3. **major. `G_BOUNDS = (1e-8, 1.0)` lets one degenerate cell-mean nuisance put weight 1e8 on a
   held-out row.** Files: `tests/studies/longitudinal_incremental_common.py:58-60` (and `:239-242`,
   which silences every warning); `fallback_bound` at `:385-414`.
   - The comment says that no bound binds. That holds for the true law, not for the cell-mean
     estimates. When every training row of a sparse history cell takes the other arm (label
     node), or drops out (censoring), `CellMeans` returns π̂ = 0 or ω̂ = 0. The factor is then
     floored at 1e-8.
   - Witnesses:
     - P-B, `tilt_then_static` (label node 3), seed 777137, n = 4,000: estimate 46,795
       (truth 6.09) at row 709 (true π₃ = 0.43, out-of-fold cumulative 0). The rate is 1/400,
       about 5 expected per 2,000 declared draws.
     - P-D, law D survival, n = 8,000: risk -3,170 (truth 0.514), max weight exactly 1e8.
       The rate is 1/240, about 4 expected per 1,000 draws.
   - Failure scenario: `tilt_then_static__correctly_specified` (S1) and
     `survival_contrast_x2_h3__correctly_specified` (S2, n = 8,000) fail the SE-ratio and
     efficiency rules with near certainty. One such draw among the 1,000 S2
     `survival_folds_5` primaries at 24,000 drives the SE-ratio interval out of [0.80, 1.20].
     Its rate at 24,000 is unmeasured.
   - The design test's fallback bound cannot see this. It multiplies the read mass by the
     *true* minimum propensity and retention (`node_ratio`, `minimum_retention`), not by
     1/π̂ or 1/ω̂.
   - Fix: use the shipped default `(0.01, 1.0)`. On every study law the true non-tilt product
     is ≥ 0.25 × 0.85³ ≈ 0.15, and the tilt factor is outside the product. So the bound never
     binds at the truth, and the npcausal pairing (no censoring, tilts only) is unchanged.
   - Also add a design-test term for P(a held-out read meets π̂ = 0 at a label arm, or ω̂ = 0),
     and stop suppressing the bound warning on laws other than Ax.

4. **minor. `CausalStudy` refuses `ipsi` for a plan set without a tilt, which the engine
   supports.** Files: `src/cleverly/study.py:3263-3271`; `src/cleverly/assessment.py:1263-1267`
   (docstring "IPSI refuses a plan set with no tilt").
   - Verified: `IPSI({"always": 1, "never": 0}, ...)` fits, and `IPSI({"nc": Incremental(1.0),
     "always": 1})` fits. The plan (Q3), the class docstring and `longitudinal-tmle.md` all
     say a plan with no tilt node is accepted.
   - Fix: either list `ipsi` as available there, or refuse static-only plan sets in the engine
     too, and make the docs and docstring agree.

5. **minor. Three refusals are not pinned, and one message gives the wrong reason.**
   - Unpinned, verified by grep:
     - the `RiskRatioTilt` branch of `IPSI._resolve_tilts` (`estimator.py:4547-4556`). It
       fires before any learner (probe).
     - a tilt at a continuous node (`regimen.py:1132-1135`).
     - the held-design refusal (`estimator.py:~4540`).
   - The continuous-node text reuses `tilt_mix_message`: "IPSI estimates no density ratio for
     a modified treatment policy or a risk-ratio tilt, so a plan that mixes them with an odds
     tilt...". That text does not explain a tilt *at* a continuous node, and `LTMLE` and `SDR`
     emit it too.
   - An `IPSI` plan with only a `Shift`, and no tilt, also gets "mixes them with an odds tilt".
   - Fix: add one pre-fit test per refusal, and give the continuous and no-tilt cases their
     own text.

6. **minor. The one-fold decision differs between the studies, and the docs overstate its
   source.**
   - S2 moved one-fold fits to a reported family because of plug-in-order bias. S1 keeps
     `contrast_x2_in_sample__correctly_specified` as a positive verdict cell.
   - `longitudinal-tmle.md` ("IPSI limitations", first row) says a one-fold fit carries about
     0.2 SD "at n = 4,000 to 8,000" and that "`in_sample_fit` reports it". The only source is
     an 8,000 law-C probe, and S1 still gates it.
   - P-B measured -0.166 at 4,000 on law A, so the S1 cell will probably pass. The decision
     and the docs still disagree.
   - Fix: pick one rule for both studies, and source the sentence.

7. **nit. Stale or loose text.**
   - `tests/unit/test_longitudinal_incremental_design.py:8-9` says the S1 primaries were raised
     "to n = 6,000". They are at 24,000.
   - `discrete_law_longitudinal_incremental.py:53` is fine. The S1 docstring's "against the
     0.25 gate" ignores the interval width (finding 1).
   - The docs do not say which level an odds tilt multiplies on a node with non-0/1 labels. It
     is the second sorted code, `tilt_propensities` reads `[:, 1]`.
   - Plan 3.4(5) asked the runner to assert a SuperLearner coefficient of exactly 1. The
     runner does not, although G1 at 1e-10 would catch a drift.

## Areas checked with no finding

| area | what was checked |
| --- | --- |
| IPSI recursion (`ipsi.py`) | carried tilted mean; `W_t` (non-tilt product bounded, tilt product after the bound, never q/π); mechanism term with `W_{t-1}` including censoring through t-1, zero off the at-risk rows and at known nodes; survival and competing pseudo-outcomes through the shipped `_fit_node_regression`; `following` and `at_risk` masks after an event; pooled weighted mean; `IC = w(φ-ψ)` (same as the shipped LTMLE and SDR); the cross-fit reads fold k's mechanism at both training and held-out rows |
| SE convention | `std_error` equals sd(IC, ddof = 1)/√n (probe), the same as `npcausal` sd/√n |
| contrasts, band, clusters, MSM, bootstrap | stacked IC and multiplier band (P-E covers at 0.967); cluster-summed curve with grouped folds; `project_sdr_cells` reads the stitched φ; bootstrap never licensed (`kind = None` unless the estimator is "tmle") |
| LTMLE known-tilt translation | the translated plan passes through `preflight_known_mechanisms`, which refuses where the bound moves a declared factor, as the docs state |
| R adapter | fold statement replaced as a language object, with a whole-body deparse check; `SL.cellmeans` block fallback equals per-node `CellMeans`; the long design partitions match; the un-recycle formula is correct; the SE matches |
| refusals R1, R2, R3, R5, R6, R7, R8 and the Shift case of R4 | pinned with exact strings and a learner that raises |
| `single_robustness`, `mechanism_term_necessity`, `type_i_error`, `power`, nine-tilt band designs | sound (P-E, P-F) |

## Verdict

The engine looks statistically correct. The recursion, influence function, dropout weights,
cross-fitting, cluster, MSM and known-mechanism paths match Kennedy (2019) and Kim et al. (2021),
and the exact-law, longhand, `npcausal` and Kim transcriptions back them. The R adapter is
faithful apart from the fold draw.

The declared studies are not ready to run:

- On the projected bias, the S1 primaries at n = 24,000 fail the bias-equivalence rule at
  K = 2 and probably for the x0.5 contrast at K = 5. The size argument checked only one
  estimand at one fold count, and it left out the 99 % interval half-width.
- The S1 calibration cells at n = 4,000 carry the same documented bias and are expected red.
- The near-zero `G_BOUNDS` turns rare degenerate cell-mean nuisances into weight-1e8 draws,
  which will redden the `tilt_then_static` and survival calibration cells.

Fix all three before the declaration commit. After that, a run should test the estimator
rather than the design.
