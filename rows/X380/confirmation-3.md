# X380 third confirmation, frozen before the first draw

Base `3447345d2c14550a38615519bbf6ad4a63f2a50f`. [Selection](feasibility.md) used earlier draws only.
This file stays fixed. Read all eight designs once in [results-3.md](results-3.md) after they finish.

## Rule

In one call of `src/cleverly/inference/_projection_leverage.py:1559`, take Y, today's corrected
curve after centring factors and any replicate matching, and X, the first-order curve
(`:2160`), with the same pieces, Jacobian and fixed term. Let B, F be their respective
reported covariance matrices (`:1764`). Let T be the sum of the coefficient working variances
of true unit totals (`design.units.total`, `:429`) divided by n². For replicate weights
multiply each unit matrix by the diagonal weight of the replicate form before summation.

Set K = 1/(1−1/√2). Use the largest a in [0,1] such that a(B−KF) ≤ T as quadratic forms.
Report the curve aY + (1−a)√K X. Return today's object exactly if a = 1. Otherwise update
the stored variance used by silent rows if present. Keep today's deciding design, empty and
lost directions, reference rules and all status thresholds. For refitted variances retain the
first-order curve as now. Each split and each separate correction call gets its own a.
Every downstream operation reads the resulting joint curve, including a later contrast.
There is no per-column normalization and no new setting or refusal.

The benchmark comes from `src/cleverly/inference/cluster.py:2572-2636`. With one direction and
pull equal to working variance share p, fitted variance is (1−p) times true variance.
The deciding df formula has reciprocal at least p², so df ≥ 2 implies p ≤ 1/√2.
K is thus a conservative scalar variance multiplier in that benchmark. Its use with many
directions and the allowance of one full working variance for excess are choices under test.
Convexity of the variance of a mixture gives an upper bound KF + T on every contrast.
This safeguard need not preserve finite-sample unbiasedness.

[guard.py](probes/guard.py) specifies the numerics. Scale the diagonal of B+F+T to one
(use scale one at zero), whiten on eigenvalues above 1e−12 times the largest. In this basis
return one on the empty range or when the largest eigenvalue of B−KF is at most 1e−12.
Otherwise use 1/max(1, largest generalized eigenvalue against T). On factorization failure
bisect [0,1] 52 times, retaining the lower endpoint with largest eigenvalue of a(B−KF)−T
at most 1e−12. This is the floating-point convention on the resolved range.

## Samples

4,000 draws **per design**, numbers 70000 through 73999 inclusive. No screening draws of
these designs. All panels use cross-fitted LTMLE with the study's five folds. Both point
fits use stacked TMLE. Sizes are the study labels. Use the laws and `property` streams of
`tests/studies/few_cluster_longitudinal_msm.py` (scaled latents) and
`tests/studies/few_cluster_point_estimands.py`, as in [oracle.py](probes/oracle.py).

| # | Design | Size | Clusters | Mechanism | Link |
| --- | --- | --- | --- | --- | --- |
| 1 | k3_l2_none_end | unequal40 | 10 | estimated | identity |
| 2 | k3_l3_none_end | unequal40 | 12 | estimated | log |
| 3 | k3_l3_censored_survival | unequal40 | 32 | estimated | identity |
| 4 | k3_l2_censored_competing | unequal40 | 30 | known | identity |
| 5 | k3_l3_none_competing | equal40 | 64 | known | logit |
| 6 | k2_l3_censored_competing | unequal40 | 24 | estimated | identity |
| 7 | equal10_share | point | 10 | known | msm_identity |
| 8 | unequal_informative | point | 10 | estimated | msm_logit |

The larger counts are for rare followers with three levels and for two causes.
[confirm3.py](probes/confirm3.py) runs lanes 0, 1, 2 serially within each lane. Each saves
every 25 draws and at completion. Restart only from the saved prefix, with the same numbers.
Log time and SHA-256 separately and wait at least three minutes before the first draw.
No interim reading of statistics. Save refusals and no-correction returns as counts.
A design with fewer than 2,000 completed fits reaching the correction cannot pass.

## Comparisons and four limits

Compare main, X without correction, an oracle, and the guard. The oracle runs main's
correction with the exact conditional score covariance of the observed final Bernoulli
innovation given histories and simulated latent variables. Within one cause every active
final cell reads the same innovation, so use p(1−p)11′. Earlier pseudo-outcomes and projection
residuals retain their working variance. [Feasibility](feasibility.md) gives the limits.
The two diagnostic comparators hold main's interval eligibility and critical values fixed.
Main and guard use public intervals. Refit the identical frame whenever any a < 1.
Keep all completed fits for each method's per-coefficient median, including diagnostics.

Use main's supplied intervals as the comparison population. For guard coverage and jumps
use those still supplied, for main use all supplied. Coverage is the fraction of intervals
containing the study truth for each term, including each cause separately. RMS/SD uses
the same sets and population SD. Test the following in **each design**, on unrounded values.

1. No coefficient's coverage falls by more than .005 from main (arithmetic tolerance 1e−14).
2. At most 1% of all intervals supplied on main are newly withheld.
3. In identity designs no supplied standard error exceeds 10 times its own median. As in
   confirmation 2 only the point identity design exempts a jump already over 10 times its
   own median at first order. Report the unadjusted counts too.
4. No more supplied errors exceed 30 times their own median than on main, over all terms.

Run `confirm3.py read` once. A single miss stops the row without a new plan. No design,
number, rule or limit changes after declaration. No replacement, redraw or omission.

| Probe | SHA-256 |
| --- | --- |
| guard.py | `4822E38BF6C88A8AEDC3A9438751A50A4BF3E124C5484260448FEB4A1DFB452B` |
| oracle.py | `5FCB2B51B3165348E1BE24ADFFE61E180B33AAB7AACDD6D15131485669E5B292` |
| confirm3.py | `B05469E63B7BCFDAA7F85402471413078B4F2FC9B7F7B2AF3A7C25C072D19F6F` |
