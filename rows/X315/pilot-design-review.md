# X315 independent pilot design review

Queue as is for sizing only, subject to the separate forecast-boundary review,
driver clearance and final source pins. No additional blockers or should-fixes.
Read-only review of plans 320715c43d3c and library 313156dc4c8. No fits or
pilot keys opened. The separate [forecast repeat](pilot-forecast-repeat.md)
covers the boundary corrections in fbbda62f121.

| Laws | Smallest informative expected cell | Power or resolution |
| --- | --- | --- |
| 11–13, 15 | 36.4 low treated, 32.76 training, 3.64 validation | M1 z 11.1/10.6, derived z 36.80/37.68 under stated models |
| 14 | Same low treated, 108 high controls per typical training split | Retain empty validation regions and pooled outcome fit |
| 16 | 36.4 low treated, 15.97 nonevents | Reporting only, separated-block protection |
| 17 | 162 arm 2, 61.4 nonevents, 42 low | Reporting only |
| 21 | 288 arm 2, 109.2 nonevents, 168 low | Five full and two changed paired readings |
| 22 | 560 per arm, 227.25 less frequent outcome | Two changed readings, marginal/pooled effective counts 273.53/328.94 |

Independent integrals give means .416637874489, .561251786276, .620898012867
and both weighted effects .14511898320249. Minimum propensities are .0065,
.013, .03, .12 and .2142. Law 22 separation/rank bound is 1.836×10⁻¹¹.
The fixed B1 veto mutation has power one, with squared norm changing from
2222.22 to 816.33 per arm. Explicit controls check swapped carriers,
irrelevant arm movement and relabeling.

No stochastic pilot gate or joint acceptance probability applies. At 400,
nominal coverage clears the projected single gate with probability .377067.
At .30 changed share, P(m≥100)=.988378 and joint ≥.95351. At m=120,
zero losses occur with probability .78644 under .002.

Recomputed support misses 1.726×10⁻⁷ and 1.601×10⁻⁷, changed-count miss
.000295085 and coverage cutoffs 233/246/403. The conditional benchmark
clears .969 calibration and .939 whole. Zero stops in 400 imply only a
.011447 upper rate at 99%. Residual 5×10⁻⁷ still requires independent
justification before acceptance. Keep X313 pending and reconcile any
path changes. All reporting and ownership limits stand.
