# X175 coverage

Pinned cleverly-tmle `4e57880a`. A verdict for every checklist item of plan sections 2 (C1 to C7)
and 3 (T11) over the X175 surface. Promise ids refer to [promises.md](promises.md); probes and
their outputs are in `probes/` and `probes/results/`. Exact (E) or asymptotic (A) as in the plan.

Capability rows that read `deferred` mean the operation runs once the caller supplies a required
choice (`AssessmentStatus` docstring, `src/cleverly/assessment.py:176`). In p06 all 20 such rows
are on a levels fit with no default contrast, and each runs once `estimand=` names a level.

## C1 Promise inventory

Pass: `promises.md`, P1 to P31, each with its check. No tutorial is assigned to X175.

## C2 Correctness

| item | verdict | evidence |
| --- | --- | --- |
| UG example numbers (P1) | pass (E) | p01: every printed number of the guide reproduces |
| bound formula, sigma2, DR nu2, representer from an independent refit (P2, P3) | pass (E) | p02: representer and nu2 equal to 0 difference; bounds to 1e-12 over five (cf_y, cf_d, rho) points including rho < 0 and cf_y = 1 |
| limits (P4) | pass (E) | p02: zero strength at level 0.975 equals the estimate's CI exactly; other limits read the estimate's interval rule (skew-widened t on this continuous outcome), within 0.3% of a hand z-limit as expected |
| robustness value and RVa (P5) | pass (E) | p02: closed form to 1e-15, with `null_hypothesis=1`; RVa equals the root of the lower limit to 1e-14 |
| monotonicity, zero strength, rho scaling (P6) | pass (E) | p02 |
| contour equals single calls (P7) | pass (E) | p02: 400 of 400 cells, lower and upper, rho 1 and 0.5 |
| known truth (P8) | pass (A, k = 2 SE stated before the run) | p03: law with an omitted binary confounder; population Theorem 2 identity holds to MC error (0.4340 against 0.4345); at n = 100k with HistGradientBoosting and cross-fitting, the bound at the true (cf_y, cf_d, abs(rho)) ends at 1.0057 against the true 1.0 (0.71 SE); at rho = 1 it covers |
| paper worked example (P9) | pass (E, to the paper's rounding) | p03: implied S = 128,395; bound [3,433; 12,465] against the published [3,452; 12,460], whose shares are rounded (0.04, 0.03); implied point RV 0.060 above the published RVa 0.045 as it must be. The paper's own primitives come from DoubleML learners on SIPP data, so only the arithmetic from them is checked |
| off-ATE representers and nu2 (ATT, ATC, stratum value, response mechanism) | pass (E) | p12: representer equal to 1.8e-15 and nu2 equal by hand for each; a mutation of each (ATE representer for ATT, fitted share for the arm indicator, share or mask dropped, pi dropped) moves nu2; bounds equal by hand. The stratum sigma2 (0.376) sits below the hand masked residual of the initial Q (0.385) because the library reads the targeted Q* |
| stratum benchmark after the F1 fix (#1028) | pass (A) | p07 and an n = 40,000 rerun: W1's raw rho reads 0.947 in each stratum and 0.947 marginally; the stratum sigma2 gain is about p times the marginal one and nu2 about 1/p times, as the masked definitions require. At n = 1,000 the raw rho of small benchmarks reaches 1.07 and nu2_short can exceed nu2_long (doubly robust nu2 noise); both are clipped as documented and vanish at n = 40,000 |
| benchmark by hand (P14, P15) | pass (E) | p04: psi, sigma2, nu2 of the short model equal a hand fit without W1; gains exact; rho equals Remark 8 in magnitude; its sign follows DoubleML 0.11.5 (short minus long), not the paper |
| planted-confounder cells by hand (P21 to P23) | pass (E) | p05: three cells rebuilt from the latent stream and refitted by hand equal the surface to 1e-12; associations exact; p09: a dose cell (A + 0.25 U) equal by hand |
| calibration rows (P24) | treatment axis pass (E); outcome axis X175-F3 | p05: treatment share-changed equals a hand logistic exactly; the outcome row is the marginal association |
| invariances | pass (E) | p08: row order, non-default index, column order, float32 (2.6e-9), arm relabel (bound negated and swapped), string treatment labels |
| path agreement | pass (E) | p05: facade = module function, same seed bit for bit, `random_state=None` = fit seed; p10: save/load round trip for bound, benchmark and surface; `n_jobs` 1 against 4 identical |
| nonzero witness | pass | the repo's exact-law witnesses (`test_omitted_variable_part_g.py`, `test_simulated_confounding_*`) carry mutation controls; p03's population check is a nonzero witness for rho (bias 0.43, rho -0.85) |
| Monte Carlo smoke | not applicable | the bound's limits carry registered coverage evidence (`ovb-limit-coverage.md`); p03 is a single large-n known-truth check, and no alarm arose |

## C3 Input edge cases

| item | verdict | evidence |
| --- | --- | --- |
| argument ranges, NaN, unknown estimator name, unknown estimand | pass (E) | p08 |
| booleans as strengths, empty or one-point contour, duplicate benchmark names | X175-F4 (nit) | p04, p08 |
| benchmark: empty, unknown, treatment, all covariates, string name, categorical by column, name with a dot or space | pass (E) | p04 |
| benchmark with gain_d >= 1 | pass (E) | p04: `ValueError` naming the gain |
| small n (30) | pass | p08 |
| grid validation | pass (E) | p05 |
| weights, clusters, missing outcome, strata, CDE, multi-arm, randomized | pass, except the stratum benchmark (X175-F1) | p06, p07 |
| clustered planted confounder without `latent_level` | pass (documented `ValueError`) | p06 |
| `latent_level` cluster, mixed and row on a clustered fit | pass (E) | p13: each runs and the zero cell equals the estimate; mixed without `latent_rho`, and `latent_rho` with cluster, refuse by name. The repo's `test_simulated_confounding_point_laws.py` pins the within-cluster constancy and the mixed composition, with a mutation control |
| calibration on a separating covariate | pass | p13: a covariate that separates the treatment reads `NaN` with the reason "no finite unpenalized logistic fit (separation)", and so does every other treatment row of that design, since each conditions on it |
| polars and Arrow inputs, NaN in data | not applicable here | data ingestion is X147's; the operations read the fitted `CausalData` |

## C4 Errors and refusals

| item | verdict | evidence |
| --- | --- | --- |
| refusal table (P10) | pass (E) | p06: AdaptiveIPTW, CTMLE, rr, or, par, paf, ey_obs, longitudinal refuse with `CapabilityError` before computing, each with its reason |
| plug-in learner rule (P11) | pass (E) | p08: random forest point bound runs, `ci_lower` refuses naming the rule; a cross-fitted L2 `LogisticRegression` gets limits with its correction |
| refusals before refits (P17, P28) | X175-F1 | p07: a stratum-value benchmark refits, then raises a false "not requested" refusal |
| regime, MSM and incremental axes | pass (E) | p13: a known-rule regime contrast and an MSM coefficient get a bound (features `regime`, `msm`); a regime benchmark of a covariate the rule reads refuses by name; an MSM benchmark runs; an incremental fit refuses the bound and the benchmark with the tilted-mechanism reason; an inline rule without `rule_kind` refuses at fit time |
| DRTMLE | pass (E) | p13: a cross-fitted DRTMLE fit refuses the bound and the benchmark with the Riesz-identity reason (the DR nu2 equals nu0^2 minus the representer's squared error, so it is too small exactly where DRTMLE guards); `assume_consistent_mechanism=True` gives the point bound; the planted confounder runs |
| planted confounder refusals before the draw | pass | p06 (riesz, natural course, CDE treatment strength, missing outcome without `observation_reads`) |
| capability rows | pass | p06: every `unavailable` row matches a refusing call; `passed` rows that refuse do so on an argument the bare row cannot see (grid, `observation_reads`, `estimand`), as the capability docstring states |
| composition fuzzer | not applicable | X145's fuzzer enumerates estimators, not sensitivity operations |

## C5 Support-label honesty

Pass. The shipped bound asks the evidence registry nothing and prints no support label; its limits
on part G features read `limit_reading` (TR). The surface prints no verdict, interval or label (p01,
p09 summaries). Nothing in the X175 surface reads `supported`.

## C6 Scale

Cells in `probes/scale/specs/`, records summarized in
[`rows/X143/audit-evidence-X175.md`](../X143/audit-evidence-X175.md).

| item | verdict |
| --- | --- |
| bound, RV, contour (no refit) at R0 | pass: 0.14 s |
| plug-in stack at R0 | pass: 3 s, 3.4 designs above the data |
| benchmark per-refit cost at R0 | pass: about 1.0 x the fit |
| 3 x 3 surface per-refit cost at R0 | pass: about 7 s per refit, 0.85 x the base build |
| calibration (`benchmark_covariates`) | X175-F2 (blocker, memory): past 13 GB at R0 with one covariate |
| R1 (CatBoost) benchmark, one covariate | pass, usable: 147 s against a 158 s fit (0.93 x), peak 1.86 GB |
| R1 (CatBoost) 3 x 3 surface | pass, usable: 8 refits (160 learner fits) in 1,334 s, about 167 s per refit against a 187 s build (0.89 x), peak 1.57 GB |
| refit counts | pass: 160 learner fits for 8 refits of a 20-fit route; the guide states the count rule ("a 3 by 3 grid costs 8 refits") |

## C7 API consistency

| item | verdict | evidence |
| --- | --- | --- |
| global state (NumPy RNG, warnings), frame mutation | pass | p01, p05 |
| `random_state` resolution shared with refutation | pass | p04, p05 |
| sibling surfaces (`summary`, `to_frame`, `to_dict`) | pass | p01, p04, p06 |
| `SimulatedConfoundingResult` members on regime, MSM and incremental surfaces | pass (E) | p13: `complete`, `failures` (empty), `successful_cells` (4 of 4), zero cell equal to the estimate bit for bit, `target_measure`, `refit_population`, `population_lines()` (the incremental one adds its refitted-mechanism reading), `summary()`, `to_frame()`, `plot()`. The failed-cell path is pinned by the repo's `test_simulated_confounding.py` |
| `BenchmarkResult.rho` sign | pass (follows DoubleML; differs from the paper's Remark 8 by sign) | p04 |

## T11

| item | verdict |
| --- | --- |
| published worked example by hand | pass (C2 P9) |
| zero parameter returns the centre; monotone widening; contour and grid agree with single calls | pass (C2) |
| simulated confounding, benchmark and calibration use the declared covariates and refits, counted | pass, except F1 and F2 |
| positivity, truncation, balance | not applicable (X177) |
