# X175 promises (C1)

Pinned cleverly-tmle commit: `4e57880a` (main, 2026-12-07). Surface: the `## X175` section of
[symbol-map.md](../../external-review/library-audit-2026-12-06/symbol-map.md). Sources:
`docs/user-guide/sensitivity.md` (UG), `docs/technical-reference/validation-methods.md` sections
"Omitted-variable bounds, robustness value, benchmark, and contours", "Standard error of the
omitted-variable bound", "Plug-in limits and the learner rule", "Simulated common-cause stress
surface" (TR), the docstrings of `omitted_variable_bounds`, `robustness_value`,
`sensitivity_elements`, `contour_data`, `benchmark`, `BenchmarkResult`, `SensitivityElements`,
`simulated_confounding`, `ConfounderStrengthGrid`, `SimulatedConfoundingResult` (DS), the
capability rows of `result.sensitivity`, and the paper the bound implements: Chernozhukov,
Cinelli, Newey, Sharma and Syrgkanis, "Long story short", arXiv:2112.13398v6 (read first-hand,
2026-12-07; Theorem 2, Theorem 4, Definition 2, Appendix E.5 Remark 8, Tables 1 to 4). No
tutorial is assigned to X175 (roster); the tutorials' sensitivity cells belong to their rows.

Each line: id, promise, source, check (probe in `probes/`), exact (E) or asymptotic (A).

## Omitted-variable bound

| id | promise | source | check | kind |
| --- | --- | --- | --- | --- |
| P1 | the UG example prints the numbers shown (ate 1.463, CI [1.338, 1.588]; bound [1.359, 1.566], limits [1.254, 1.671], RV 0.509, RVa 0.480; W1 benchmark 0.995 / 0.016, range [1.205, 1.721]; E-value 3.41 / 3.17) | UG | p01 | E |
| P2 | bound = psi -/+ abs(rho) sqrt(cf_y cf_d / (1 - cf_d)) sqrt(sigma2 nu2) (Theorem 2, eq. 14) | TR, DS | p02 | E |
| P3 | sigma2 = E[R (Y - Q*)^2]; DR nu2 = E[2 m(alpha) - alpha^2]; representer A/g - (1-A)/(1-g) on the ATE | TR, DS `SensitivityElements` | p02 (independent refit) | E |
| P4 | limits: Theorem 4 curve psi -/+ s IF_S, read through the estimate's interval rule; at zero strength and level 0.975 they equal the estimate's CI | TR "Standard error", DS `_limit` | p02 | E |
| P5 | robustness value: the equal strength at which the bound reaches `null_hypothesis` (closed form); RVa: where the limit reaches it (Definition 2) | UG, TR, paper | p02 | E |
| P6 | bounds monotone in each strength; zero strength returns psi; `rho` scales the bias | T11 | p02 | E |
| P7 | `contour()` equals single calls cell by cell; `bound` in {lower, upper} | DS `contour_data` | p02 | E |
| P8 | known truth: on a law with an omitted binary confounder, the bound at the true (cf_y, cf_d, rho) puts its far end at the true effect (Theorem 2 is an equality at the true rho) | paper | p03 | A |
| P9 | the paper's worked example (Table 2, nonparametric 401(k)) follows from the library's strength formula, to the paper's rounding | paper | p03 | E |
| P10 | refusals: DRTMLE, selecting CTMLE, AdaptiveIPTW, longitudinal, rr/or/par/paf/ey_obs, and the other table rows refuse with `CapabilityError` before computing; rr/or name `evalue()` | TR refusal table | p06 | E |
| P11 | `nu2_estimator="plugin"` limits only for a known or qualifying `LogisticRegression` mechanism; other learners raise `CapabilityError` naming F26 on `ci_lower`; riesz_tmle refuses plugin | UG "plug-in", TR "Plug-in limits" | p08 | E |
| P12 | argument validation: cf_y in [0, 1], cf_d in [0, 1), abs(rho) <= 1, level in [0.5, 1), unknown nu2_estimator -> ValueError | DS | p08 | E |
| P13 | the bound reads the stored fit and makes no refit; cost within the no-refit threshold | T11, plan section 4 | scale `bound`, `bound_plugin` | E |

## Benchmark

| id | promise | source | check | kind |
| --- | --- | --- | --- | --- |
| P14 | one refit without the named covariates (a categorical by its column drops its block); gains `gain_y = sigma2_short/sigma2 - 1`, `gain_d = nu2/nu2_short - 1`, clipped to [0, 1] | TR table, DS | p04 | E |
| P15 | `rho` is the debiased correlation of Remark 8, `delta_psi` the move when dropped | DS, paper E.5 | p04 | E |
| P16 | `benchmark=` hands cf_y and cf_d to the bound unchanged; refuses another estimand, another fit, explicit cf_y/cf_d, gain_d >= 1 (`ValueError`) | TR, UG | p04 | E |
| P17 | request order: names checked first (`DataError`), then the refusal table, then `benchmark_refusal`, all before the refit; a refused fit pays for no second fit | TR order table | p04, p06, p07 | E |
| P18 | a stratum value benchmarks a covariate that is not a stratum | TR "Second mechanisms and strata", `_stratum_benchmark_refusal` alternative | p07 | E |
| P19 | `random_state=None` uses the fit's seed and records it | DS | p04 | E |
| P20 | per-refit cost <= 1.3 x the fit | plan section 4 | scale `benchmark` | E |

## Simulated confounding

| id | promise | source | check | kind |
| --- | --- | --- | --- | --- |
| P21 | binary treatment flips on U >= Phi^-1(1 - k_A); Gaussian outcome Y - k_Y U; continuous treatment A + k_A U; binomial outcome tail flip; one latent and one refit seed for the grid | TR "How" | p05 (cells rebuilt by hand) | E |
| P22 | the zero cell equals the original estimate exactly; each nonzero cell is one refit (3 x 3 grid = 8 refits) | UG, TR | p05, p06 | E |
| P23 | `induced_treatment_association` is the correlation of U and the cell's treatment | DS | p05 | E |
| P24 | calibration: treatment axis = share of rows whose predicted class changes when the covariate is set to its mean (unpenalized logistic, standardized); outcome axis "how much the outcome changes per standard deviation" of the covariate | UG, TR | p05 | E |
| P25 | `random_state=None` reproduces the fit's folds; same seed repeats bit for bit; facade = module function | UG "More on the planted confounder" | p05 | E |
| P26 | grid validation (zero required, flip in [0, 0.5], finite, no duplicates) | DS | p05 | E |
| P27 | per-family behaviour of the UG table "The planted confounder on other fits" (ratios on log scale, ATT/ATC fraction, strata, multi-arm pair, clusters need `latent_level`, missing outcome needs `observation_reads`, CDE holds the treatment) | UG, TR | p06 | E |
| P28 | refusals come before the latent draw or any refit, and `capability("simulated_confounding")` reads the same fit-wide check | UG | p06 | E |
| P29 | per-refit cost <= 1.3 x the fit; calibration (no refit) within the no-refit threshold | plan section 4 | scale `simulated`, `calibration` | E |

## Common

| id | promise | source | check | kind |
| --- | --- | --- | --- | --- |
| P30 | no frame mutation, no global RNG change, no warning on the default path | plan C7 | p01, p05 | E |
| P31 | `summary()`, `to_frame()`, `to_dict()` agree with the attributes | DS | p01, p04, p06 | E |
