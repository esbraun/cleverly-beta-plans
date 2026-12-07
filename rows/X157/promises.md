# X157 promise inventory (C1)

Pinned cleverly-tmle main `4e57880a`. One line per promise, with the check that tests it
(probe file in `probes/`, or the coverage item). Sources: docstrings of
`interventions/incremental.py`, `interventions/base.py` (`Stochastic`), `interventions/policy.py`
(`Randomizer`, `RiskRatioTilt`), `study.py` (`IncrementalMean`, `IncrementalEffect`),
`methods.py` (`IPSIMethod`), `longitudinal/ipsi.py` and `longitudinal/estimator.py` (`IPSI`);
`docs/user-guide/policies.md` "Incremental propensity-score interventions";
`docs/technical-reference/point-treatment-tmle.md` "Incremental propensity-score interventions",
"Known treatment mechanism", "Known regimes", "Modified treatment policies";
`docs/technical-reference/longitudinal-tmle.md` "Incremental interventions over time" (IPSI
contract, compositions, choices, refusals, limitations); support rows T20, T23, T31.incremental,
T35.*, G37.*, G43 and the IPSI study rows in `_support_rows.py`; tutorials
`schedules-and-intensity.ipynb`, `weekly-outcomes.ipynb` (roster) and `interventions.ipynb`.

## Declarations

| id | promise | source | check |
| --- | --- | --- | --- |
| D1 | `Incremental(delta)` refuses a non-number, non-finite, zero or negative factor, by `DataError` at construction | `Incremental._check_factor` | p03 |
| D2 | A mapping with no pair or a repeated key is refused | `Incremental.__post_init__` | p03 |
| D3 | Default names: `odds x2`, `odds high x2, low x0.5`, `natural course` when every factor is 1 | docstring | p03 |
| D4 | A scalar on a treatment with other than two levels is refused before any learner (`invalid_declaration`); a key that is not a level is refused naming the levels | policies.md; tech ref table | p03, p05 |
| D5 | Scale free: multiplying every factor by one constant changes nothing; `{level1: d}` equals `d` on two levels | docstring; tech ref | p02 (exact) |
| D6 | Scalar `delta` multiplies the odds of the **second sorted level** | policies.md table | p02 relabel check (exact) |
| D7 | `Stochastic` refuses `density_kind=None`/`"estimated"` at build and again in `TMLE` before any learner; rows of `density_fn` must sum to one | base.py; tech ref "Known regimes" | p04 |
| D8 | `Randomizer` refuses non-positive or non-finite probabilities, ones that do not sum to one, repeated values; a non-`Randomizer` randomizer is refused (X64) | policy.py | p04 |
| D9 | `RiskRatioTilt` is binary only, coded 0 and 1; the typed study requests refuse it and name `TMLE(policies=...)` | policy.py; policies.md | p04 |
| D10 | `IncrementalEffect` compares interventions; `reference=None` uses the first; a reference not among them is refused | study.py | p01 (X157-F1), p01 ref |

## Point estimand and estimator (T4)

| id | promise | source | check |
| --- | --- | --- | --- |
| E1 | `Incremental(1.0)` is the natural course, whose mean is E[Y] (q = g exactly) | docstring | p02: estimate equals mean(Y) to targeting tolerance once both score equations are solved (exact), and the reported SE equals sd(Y)/sqrt(n) (exact up to tol) |
| E2 | Identification needs no positivity; the clever covariate lies in [min delta / max delta, max delta / min delta]; `IncrementalSupport.guaranteed` reports that interval | tech ref | p02 (exact on support report), p05 weak overlap |
| E3 | Efficient influence function and the TMLE that solves both the outcome and the mechanism equations; `score_check()` reports two rows | tech ref | p02 score equations at tol (exact) |
| E4 | Known-truth: the estimate targets Psi(delta) = E[sum_a q_delta(a|W) Q(a,W)] | module docstring | p06 known-law smoke (asymptotic, k = 4 SE) |
| E5 | Categorical tilt: q_delta(a|W) = delta_a g(a|W)/D; rows of `IPSISet.values` sum to one; two levels keep the logistic submodel bit for bit | docstring; tech ref | p02 (exact), p05 three arms |
| E6 | Known mechanism: with a declared g0, the incremental fit equals the `Stochastic(density_kind="known")` fit at q_delta(g0), with no mechanism term (T31.incremental) | tech ref "Known treatment mechanism" | p04 (exact) |
| E7 | `treatment_adjustment=` beside `incremental=` is refused; strata lacking an arm refuse before any learner | tech ref | p05 |
| E8 | Not doubly robust: interval reads conditional on g being right; no DR fallback | tech ref | read only (no promise to measure); p06 records a wrong-g bias |
| E9 | Support labels: T23 (binary incremental odds, binary outcome, in sample), T31.incremental (known g), T35.* (three arms, continuous or bounded outcome), T15 (strata); any other composition reads `experimental` | `_support_rows.py`; policies.md | p07 label grid (C5) |
| E10 | `RiskRatioTilt` reports `ey_rr_tilt` and `ate_rr_tilt`, doubly robust; delta = 1 is the natural course | policy.py | p04 |
| E11 | Randomized policy: the mean is sum_e p(e) E[Qbar(d(A,H,e),H)], linear in the known weights | policy.py | p04 (exact: a Randomizer over two identical branches equals the plain policy) |

## Longitudinal IPSI

| id | promise | source | check |
| --- | --- | --- | --- |
| L1 | `IPSI` (Kennedy Algorithm 1, Kim et al. dropout weights) is the method for `IncrementalMean`/`IncrementalEffect` on `LongitudinalTreatment`; `tmle`/`sdr` list their reasons | tech ref "IPSI compositions" | p08 |
| L2 | Cross-fitting: default `n_folds=10`; `n_folds=1` in sample; estimate pools every row | tech ref | p08 |
| L3 | Delta = 1 at every node is the natural course (E[Y]) | docstring | p08 (asymptotic, and exactness reported) |
| L4 | Fluctuation settings, `ratio_trim=`, `ratio="classifier"`, `density_bins=` refused with named reasons; cluster jackknife and policy-weighted variance refused | methods.py; tech ref | p08 |
| L5 | Repeated outcome: one mean per tilt and horizon, names `ey_regimen[odds x2 @ t=2]`; horizons refused on a point design | tech ref; study.py | p08 |
| L6 | Clusters: 3-19 clusters read `few_cluster_plugin` experimental t interval; below 3 the interval is withheld | tech ref | p08 |
| L7 | `ratio()` refuses log scale at or below 0, odds/logit outside (0, 1); `ParameterSpaceWarning` on an out-of-range level | tech ref | p08 |
| L8 | `diagnostics.support()` reports each tilt node's factor range, mechanism-term share, degenerate-propensity share; `score_equations()` is `not_applicable` | tech ref | p08 |
| L9 | Support labels: G37.* (repeated outcome, 3 binary nodes), G43 (two three-level nodes, cross-fitted), the longitudinal incremental studies; others experimental | `_support_rows.py`; tech ref | p07 |
| L10 | Refusal table of "IPSI refusals" (LTMLE with estimated mechanism, SDR tilt node, scalar at a non-binary node, unknown key, MTP or RiskRatioTilt node in an IPSI plan, continuous node, point container) each before any learner | tech ref | p08 |
| L11 | IPSI at 5 nodes, 100 baseline + 10 time-varying per node at 100k rows (scope extra focus) | plan section 4 | C6 cells, X137 evidence |

## Results and surfaces (C7)

| id | promise | source | check |
| --- | --- | --- | --- |
| R1 | `summary()`, `to_frame()`, `plot()`, `save()`/`load()` on every incremental result, study path equal to the engine path | results-assessment | p02, p01 |
| R2 | `planned_fits` matches fits made and refuses what `estimate` refuses | plan C4 | p05 grid |
| R3 | Tutorials `schedules-and-intensity` and `weekly-outcomes` run and their stated numbers match | roster | p09 (notebook execution) |
