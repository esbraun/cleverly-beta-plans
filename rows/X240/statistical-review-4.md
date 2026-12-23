# X240 independent statistical claims review

Reviewed dc95503af..27cfd798b by static inspection of the integrated tree, the declarations, canonical summaries, diagnostic and support paths. No tests or studies run.

## Major finding in existing text on the edited page

The introductory formulas in docs/technical-reference/method-evidence/case-control-known-prevalence.md lines 4–8 misstate both per-control weights. Design I inverts population odds and design II omits division by J. With case weight one before normalization, a control weighs (1−q₀)/(J q₀) in design I and (1−qₘ)/(J qₘ) in design II, where qₘ is prevalence conditional on the matching level and J counts controls in that set. See src/cleverly/estimators/two_phase.py lines 597–629 and docs/technical-reference/point-treatment-tmle.md lines 753–773. At prevalence 0.1 and J=1, the relative weight is 9. Correct the introduction and recheck. This affects the description only.

## Revised claims

- The reciprocal statement holds. For positive risks, swapping arms negates log RR and its influence curve. The variance stays fixed and the interval [L,U] maps to [1/U,1/L], preserving the coverage event. The two case-control RatioCell entries admit RR only. point_ratio_study checks reference, pair, configuration and 95% level. _point_ratio requires qualifying parents and _same_log_interval checks sign, centring, leverage, reference and endpoints against the native result. Reversal supplies no independent study evidence and preserves limitations. OR and custom contrasts lack that route.
- Canonical summaries support 12 primary passes at both sizes, with coverage 0.9367–0.9675 at 2,000 cases and 0.9500–0.9808 at 500. The smaller record adds no support or calibration. The larger has 40 passing controls and nine passing positives out of 12, with eight descriptive diagnostics. Design I ey0 at J=1,3 and log RR at J=1 have upper SE-ratio bounds 1.0975, 1.0837 and 1.0760 against 1.07. Their coverage intervals are inside the band. All four matched positives pass. Control directions, extrema, scales and paired diagnostic means agree with properties.csv and the X315 reading and aggregation.
- The restrictions on targets, exact prevalence, binary treatment, in-sample fitting and matched limits agree with the support rows. Both txshift comparisons are confined to two-phase shift draws at 1,200 pairs each. The two-phase pending notice agrees with the ledger.

No further findings on the revised claims.

## Remediation

| Finding | Resolution |
| --- | --- |
| Both per-control weights | 35779d531 gives each Design I stratum its population mass divided among its observations before normalisation. Design II divides conditional control odds by J relative to case weight one. |

Fresh repeat at 35779d531 verified the two normalised stratum weights,
the matched-set control count, the cancelling prevalence factor and both
variance descriptions against the estimator and reference. No findings.
