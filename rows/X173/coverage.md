# X173 coverage

Verdict for every checklist item (plan sections 2 and 3, T10 and C1 to C7) over the X173 surface:
`dummy_outcome`, `simulated_outcome`, `plasmode` and `reassignment`, the outcome processes,
`EquivalenceBands` and the reassignment law, at cleverly-tmle `828bb2c7`. Probes are in
`probes/` (shared law in `probes/_law.py`), their outputs in `results/`, findings in the plan's
`findings/` folder. Probes ran with BLAS on one thread on a 4-core cloud box. "Repo witness"
names an existing cleverly-tmle test relied on instead of re-deriving.

## C1 Promise inventory

| item | verdict |
| --- | --- |
| Promises listed with a check each | pass: [promises.md](promises.md), P1 to P23 |
| Tutorials | not applicable: the roster assigns X173 no tutorial |
| UG examples run as written | repo witness `tests/unit/test_documentation_runtime.py` (the refutation page's examples); not rerun |

## T10 Refutation: generated-outcome tests

| item | verdict |
| --- | --- |
| Level within the Monte Carlo bound (P1, P2: about 1 in 15) | pass on five of eight laws, 200 runs of 400 draws each (p01): Gaussian sim 0.070, Gaussian dummy 0.065, plasmode 0.070, binary sim (bias only) 0.065, Gaussian sim at n = 200 0.060. Three alarms below |
| Alarm: binary `dummy_outcome` | 22/200 = 0.110 against 0.067 (about 2.4 Monte Carlo SE high, one-sided p near 0.01); 12 SE-ratio and 10 bias fails. With control H below, filed as part of **X173-F6** |
| Alarm: bounded `simulated_outcome`, cross-fitted, linear outcome learner | 123/200 = 0.615, every fail on the bias. The standardized bias varies across data sets with SD 0.214 (0.05 on the other laws) around a mean of -0.03: the held design keeps `A` and `W`, so a misspecified outcome model (a linear learner on the bounded process's logit-linear mean) has a conditional bias of the order of the SE in each data set, even though the TMLE is consistent with the correct propensity. The guide's "a sound analysis fails ... in roughly one run of fifteen" does not say that "sound" means a correct outcome model in the held design. Control H (the same route with `adjustment_scale=0`, so the linear learner is correct) brings the bias SD back to 0.050 and the bias fails to 10/200: **X173-F6** (minor, docs) |
| Control H, the bounded process with a correct learner | 24/200 = 0.120, 14 of them on the SE ratio; with the binary dummy alarm it shows the SE ratio varying between held designs on non-Gaussian processes. Folded into **X173-F6** (the one-in-fifteen rate is a Gaussian figure); a level study on those laws decides any change to the bands |
| Power against the documented alternative (P13) | pass, every control detected at 400 draws, n = 1,000 (p02, fresh seeds). M1 (constant nuisances on a confounded law; the bias must fail): `simulated_outcome` 20/20 (standardized bias about 14), `plasmode` 8/8 (about 10.7; SE ratio stays near 1.0, as it should when only the mean is wrong). M2 (in-sample random forests for both nuisances; the SE is too small): `simulated_outcome` 6/6 (SE ratio about 0.39, coverage about 0.52), `dummy_outcome` 4/4 (SE ratio 0.22, coverage 0.32, bias inside), `plasmode` 4/4 (SE ratio 0.38, coverage 0.52). Each mutation fails the reading its documented alternative names |
| Reassignment power (P20) | pass: the registered P-mis pipeline on law L1 at n = 1,000 is detected in 8/8 fresh samples (the TR states 27 of 30); `passed` is False in each, never True (p02 `R_pmis`) |
| `planned_refits` equals the refits made (P10) | pass: 20 refits planned and made for each test, in-sample and cross-fitted; learner fits equal the plan for the three generated tests (plasmode plans one extra preparation fit, an upper bound). Reassignment counts 70 preparation fits, of which the user-learner counter sees 30 in sample and 10 cross-fitted: the rest are the library's own candidates and reference learner (p03) |
| Checkpoint resume gives the same result (P11) | pass for all four tests: a stopped run resumes to identical draws; a changed process or bands refuses the folder with the change named (p04). Wording **X173-F3** item 1 |
| Unsupported families refused (P5, P8, P9, P19) | pass: 31 cases (p05), every refusal before any fit; reassignment's refusals of three arms, non-TMLE, missing outcomes, clusters and weights name X130 or X82; the runs promised at L1 (missing outcomes, clustered plasmode, three arms, AdaptiveIPTW) run at L1 |
| Verdict only at 400 draws (P3, P4, P18) | **X173-F1** (major): a lowered `minimum_draws` gives rung L2 and a pass or fail at 10 draws, a certain fail on the default bands and a certain pass on wide ones. Reassignment withholds correctly (p06) |
| Reassignment verdict at R ≥ 400 (P18) | **X173-F4** (minor, docs): a covered fit resolves to L2 at exactly R = 400 and to L0 at 399, 401 and 800, the only mismatch named being the repeat count (p10); the TR and `evidence.md` say "at least 400" |
| Fits taken reach a verdict on the default bands (P8) | pass: with `EquivalenceBands(minimum_draws=10)` as a licensing oracle, every fit family the guide lists resolves to L2 on its readings: TMLE ATE on all three generated tests, collaborative TMLE, DRTMLE, AdaptiveIPTW, a mean, RiskRatio, three arms, natural course, a regime, a policy, MSM coefficients, and incremental through plasmode; incremental through `simulated_outcome` is refused with the plasmode route named (p09) |
| Longitudinal fits print with no verdict; SNMM, continuous-time survival refused (P8) | repo witnesses: `tests/unit/test_structural_refutation.py:456-461` (SNMM), `tests/unit/test_continuous_survival_refute.py:443` (continuous time), `tests/unit/test_longitudinal_generated_outcomes.py` (longitudinal rungs) |
| Reassignment level (P17) | repo witness `tests/unit/test_learner_assessment_reassignment_run.py` and the TR's registered rows; p01 does not rerun reassignment's level (400 refits of a 10-fold library per run) |
| Per-refit cost at most 1.3x a fit | see C6 |

## C2 Correctness

| item | verdict |
| --- | --- |
| Truth and scale of ratio targets (P7) | RiskRatio and OddsRatio run on all four tests at 10 draws with no verdict (L1, reassignment L0); the declared effect and mean estimate agree to within the 10-draw noise (p06 `ratio-*`). Log-scale truths: repo witness `tests/unit/test_point_generated*.py` |
| Logit-link readings (P6) | pass: binary `simulated_outcome` reads the bias only; `dummy_outcome` and plasmode read all three (p01, p06) |
| `random_state` reproduces (P12) | pass: same seed equal draws, another seed differs (p06) |
| Draw records (P14) | pass: each draw row carries seed, estimate, SE and family (p03) |
| Monte Carlo smoke (at most 200 runs) | p01, above |
| Truth formulas and vanishing terms | repo witnesses: `tests/unit/test_generated_point_families.py:205-229` (finite-sum truths; `covariate_part_vanishes` has a nonzero logit witness at l. 217) and the deliberate-mutation controls at `tests/unit/test_generated_outcome_refutation.py:203` (treatment term removed and similar must fail) |
| Same seed twice gives identical reports | pass for all four tests at n = 500, 10 draws (p11) |

## C3 Input edge cases

| item | verdict |
| --- | --- |
| n = 40 and n = 80 | pass: the generated tests run at L1, reassignment at L0 (p06) |
| `EquivalenceBands` inputs | **X173-F2** (minor): impossible bands accepted |
| `ReassignmentLaw` inputs | pass: folds 0, 1, 2.5 and above the smaller arm, an unknown effect, NaN, a non-classifier member are all refused before any refit with the fix named; an empty library selects the fit's own learner (p08) |
| Process declarations | pass: link, NaN or infinite terms, non-positive precision refused at construction (p07) |
| Data-level edges (NaN, dtypes) | not applicable: X182's surface |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| Every refusal before any refit | pass (p05, p08) |
| `planned_refits` raises the same refusal | pass on the cases checked (p05, p08 `effect=0.5`) |
| Message wording | **X173-F3** (nits) |
| Bad band input fails late | **X173-F2**: `coverage="ab"` raises a TypeError after every refit has run (p10) |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| Verdict needs registered evidence | **X173-F1**: the user's `minimum_draws` and bands license rung L2 (the guard `_refuse_generated_rule` checks only the type of the bands) |
| `passed` of reassignment is never True (P17) | pass in every run (p01-p08) |

## C6 Scale

Evidence: [rows/X143/audit-evidence-X173.md](../X143/audit-evidence-X173.md), harness cells
R0 (100k x 100) for each test plus an n ladder of 10k, 30k and 300k on `simulated_outcome`.

| item | verdict |
| --- | --- |
| Memory at R0 | pass for the three generated tests (peak at most 1.43 GB, at most 2.82 designs above the data); **X173-F5** (blocker): `reassignment` raises MemoryError at R0, the default library's pairwise member asks for a 42.4 GiB dense array in `select_propensity` |
| Per-refit cost at most 1.3x a fit | pass: 0.98x, 0.94x and 0.74x of one fit for `simulated_outcome`, `dummy_outcome` and `plasmode` |
| `planned_refits` against fits made | pass in every completed cell (400 = 400; plasmode plans 401) |
| n exponent at most 1.3; 1M rows at most 8 GB | pass: overhead slopes 1.20, 1.09, 0.99 over the ladder; 1M rows extrapolates to about 5.7 GB |
| R1 (1M x 100) | runner brief `rows/X143/x173/brief-R1.md` (plasmode, sim; reassignment after the F5 fix); pending |

## C7 API consistency

| item | verdict |
| --- | --- |
| Declarations frozen, equal after a pickle round trip, hashable, with a readable repr | pass for all eleven public classes (p07) |
| Docstrings | **X173-F3** items 3 and 4 |
| No global state touched | pass: NumPy's global RNG, Python's `random` state and the warning filters are unchanged after each of the four tests (p11) |
