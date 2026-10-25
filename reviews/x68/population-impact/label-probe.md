# X68 N1: support-label probe on the population-impact law

Probe run 2026-10-25 on cleverly-tmle main `fa202b44`, before any prose (plan rule 3.2). The law is
`make_population_impact` (binary top-box outcome, binary 7-day visit, outcomes missing at random
given the offer and the characteristics), at n = 3,000 (seed 5) for the probe and n = 4,000 (seed
2031) on the page. Learners: logistic regressions for the offer, response and visit, and a
logistic regression on all pairwise products for the outcome.

| part | configuration | in sample | cross-fitted (5 or 10 folds) |
| --- | --- | --- | --- |
| current practice | `NaturalCourseMean()` | supported, T25 | supported, T26.binary |
| gain and what current practice achieves | `PopulationAttributableRisk(reference=1)`, `(reference=0)` | supported, T25 | supported, T26.binary |
| shares | `PopulationAttributableFraction(reference=1)`, `(reference=0)` | supported, T25 | supported, T26.binary |
| failure mode | `ATE(reference=0)` | supported, T25 | supported, T26.binary |
| relative scales | `RiskRatio(reference=0)`, `OddsRatio(reference=0)` | **experimental** ("Nearest row: T01.binary, differing on missing") | supported, T26.binary |
| confounder bound | `CounterfactualMean(treatment=1)` | not probed | supported, T26.binary |
| direct effect | `ControlledDirectEffect(intermediate=1.0 or 0.0, contrast=ATE() or RiskRatio())`, `intermediate=` and `missingness=` | supported, T30, no warning | not probed (refused per the plan review probe) |

## Design change from plan section 2.1

The plan says every N1 fit is in sample. Its probe of `RiskRatio` and `OddsRatio` (T01.binary) ran
on complete data. With this page's missing outcomes, both ratios read `experimental` in sample:
no in-sample row covers a ratio with missing outcomes. Cross-fitted, every population part reads
`supported` under T26.binary. So the page fits every population part cross-fitted with ten folds,
the fold count of the three T26 studies, and fits only the controlled direct effect in sample
(T30, whose cross-fitted form with missing outcomes is refused). The direct-effect section says
which setup its study checks. This is a page-design change inside the plan's intent (rule 3.2:
"a part that cannot is redesigned"); the plan text is updated in the same plans PR.

## Other probe findings

- The visit at level 1 is the one the page holds. Both arms reach both levels (visit shares 0.38
  and 0.66 in the population), and neither level printed a `PositivityWarning`. T30's limit, "the
  simultaneous band at z = 0 is red", concerns level 0 bands, which the page does not report.
- On the PAR fit, `robustness_value`, `benchmark`, `evalue` and `refute` refuse: the bound needs an
  arm-indexed linear estimand, the E-value a two-arm contrast, and `refute` an `ate` fit. The page
  therefore bounds `CounterfactualMean(treatment=1)` (today's rate needs no exchangeability), reads
  the E-value of the risk-ratio fit, and refutes the ATE fit. The missingness tilt and
  `tipping_gamma("par")` run on the PAR fit itself.
- `simulated_confounding` refuses every fit with this response mechanism (it reads the offer),
  naming F12. The page states it as a limit.
- Runtime on the page: the notebook executes in 36 s; the three refit cells take 27 s in the slow
  tier.
