# X176 promises (C1)

Pinned cleverly-tmle main: `4e57880a`. Sources: `docs/user-guide/sensitivity.md` (UG),
`docs/technical-reference/validation-methods.md` sections "E-value", "Marginal sensitivity model
bounds", "Missingness tilt and tipping gamma", "Targeted missingness tilt" (TR), the docstrings
of `sensitivity/evalue.py`, `marginal.py`, `missingness.py` and the `SensitivityFacade` methods
(DS), the capability rows in `assessment.py` (CAP), and the evidence registry rows
`evalue_limit`, `msm_bound_limit`, `missingness_tilt_interval` in
`validation/_interpretation.py` (REG). `_rule_bound.py` serves the learned-rule omitted-variable
bound (X175's public surface); its promises are the TR "bound of a learned-rule value" sections.
X176 checks the module's closed forms in p13 (coverage C7); the public bound is X175's.

Tutorials: the roster assigns no notebook to X176. The E-value, marginal bounds and tilt appear
in tutorials owned by other rows (plots, twins, survey-nonresponse); their claims are checked by
those rows.

| id | promise | source | check |
| --- | --- | --- | --- |
| E1 | E = RR + sqrt(RR(RR-1)); RR < 1 inverted; E(1) = 1; E(2) = 3.414 | TR, DS `evalue_from_rr` | p07 (RR 3.9, limit 1.8: 7.26 and 3.0, the values recalled for the VanderWeele and Ding 2017 example; the first-hand check of that example is open, `sources.md` pending) |
| E2 | the limit E-value reads the limit nearest the null and is 1 when the interval covers the null | TR, DS | p07, p08 |
| E3 | default estimand prefers a reported RR; a binary ATE or OR fit retargets to the exact RR (no refit) and marks it exact | TR table | p08 (ATE-derived RR equals the RR fit's RR bit for bit, both exact) |
| E4 | explicit OR uses sqrt(OR), approximate | TR | p07 |
| E5 | Gaussian ATE/ATT/ATC: RR = exp(0.905 d), d by the observed (weighted) sd(Y); missing-outcome fits use the MAR plug-in sd | TR, UG | p07 (UG example 1.998 / 3.41 / 3.17 reproduced by unit tests; formula read in code) |
| E6 | fixed-baseline conversion refuses an unstable baseline and a nonpositive implied risk; truncates the lower RR limit at 0 and records it | TR | unit tests `test_evalue*.py`; code read |
| E7 | refusals: longitudinal (F16), learned rule (F27), ATT/ATC binary (F34), natural course and PAR/PAF (different estimand), several contrasts (deferred), status without inference (unavailable) | TR tables | fuzzer output (X145) and p07 |
| E8 | CDE: per-arm product, E-value of sqrt(RR) | TR | unit test `test_evalue_part_g.py`; code read |
| E9 | limit readings: only `stratum` and `time_to_event` rows licensed, everything else descriptive | REG, TR | code read; C5 |
| E10 | `EValue.plot()` draws B(x, y) = RR curves meeting the diagonal at the E-value | TR | X180/X181 own the plot; unit test `test_plotting_evalue.py` |
| M1 | MSM bounds of Tan (2006); tau = G/(1+G) quantile; arm bounds sharp; ATE ends componentwise | TR | p04 (Gaussian closed form), p08 (binary closed form) |
| M2 | Gamma = 1 gives the cross-fitted AIPW estimate (lower = upper) | TR, UG, DS | p04, p07, p08 |
| M3 | bounds widen monotonically in Gamma | DS example | p04, p07, p08 |
| M4 | default grid (1, 1.5, 2); unsorted or repeated grid sorted; gamma >= 1 finite | TR, DS | p07 |
| M5 | binary closed forms for q and rho; continuous quantile/tail cross-fit with split halves; default learners selected by out-of-fold loss | TR | code read; p03 profile |
| M6 | set interval: union bound, each side's own interval shape; clustered and repeats rules | TR | p04, p08 (coverage of the identified set) |
| M7 | breakdown and limit_breakdown: smallest grid Gamma containing the null | TR, UG | p02 output, code read |
| M8 | compositions (multi-arm, att, atc, rr, or, weights, strata, missing outcome, refit mechanism) | TR table | p07 (att, rr, or); unit tests `test_marginal_sensitivity_compositions.py` |
| M9 | scope refusals (longitudinal F16, continuous treatment, AdaptiveIPTW, per-arm CTMLE, att on 3 arms, or on Gaussian, rr with negative outcome, inference gap) | TR scope table | fuzzer output (X145) and unit tests |
| M10 | limits licensed only by study SH: continuous/binary, TMLE, 5 folds, n >= 8000, <= 0.0025 columns per row; every other fit descriptive | TR, UG, REG | p06 (finding X176-F1) |
| M11 | `n_jobs > 1` runs continuous sides in workers with identical results; warnings replayed | code comment | p07 |
| M12 | capability row: execution "refit", cost "moderate" | CAP | p02, p01 (finding X176-F2) |
| T1 | SRR tilt expit(logit Q + gamma) for unobserved outcomes; gamma = 0 reproduces the MAR estimate | TR, DS | p05 |
| T2 | targeted tilt: arm means, contrasts, att, atc, rr, or, ey_obs, par, paf re-targeted with their own interval; registered for binary, 2 arms, n >= 1000, GLM learners | TR | p05 (coverage 189/200 at the true tilt) |
| T3 | regime, MSM, DRTMLE, CTMLE rows publish `plugin_` spread off gamma = 0 | TR | unit tests `test_missingness_tilt_part_g.py`; code read |
| T4 | `arm_gamma` must name every arm | DS | p07 |
| T5 | refusal order of `fit_wide_tilt_refusal` (riesz, longitudinal, adaptive IPTW, learned rule, no missing outcome, continuous, incremental, untiltable) | TR | fuzzer output (X145); p07 (no missing outcome) |
| T6 | `tipping_gamma`: smallest-|gamma| crossing, None when none; `use_ci=True` follows the limit and returns 0 when the interval covers the null; refuses plugin-only rows | TR, DS | p05, p07 |
| T7 | a bare `tipping_gamma()` with several tiltable parameters reads deferred | TR | p07 |
| T8 | default tilt grid -2..2 (11 values) | DS | p02 |
| C | no frame mutation, global RNG or warning filters untouched; repeat bit-identical | plan C7 | p07 |
| S | scale: no-refit analyses within max(60 s, 0.5 x fit) at R0/R1; refit analyses per-refit <= 1.3 x fit | plan section 4 | p01, p02 ladder |
