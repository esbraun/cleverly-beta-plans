# X381 second attempt

## 1. Reproduction

Confirmed [reproduce.py](probes/reproduce.py) on 3447345d2c14550a38615519bbf6ad4a63f2a50f.
Unit 1 gives .1077466256 (.05534251787), 95% CI [-.0007227162,.2162159675].
At 1e-10, .0001549798 (.0003089019), [-.0004504568,.0007604165].
All supported with only the generic binary notice. Fixed adjustment isolates rank
loss too, .0031610494 (.0005191392). See [first checks](findings.md) for settings.

## 2. Reach

Confirmed [frequency.py](probes/frequency.py). Zero of 80 ordinary fits moved by
more than 1e-8 in slope or SE. All 80 extreme fits lost rank and moved both.
75 excluded the reference point. S1 stands. This measures one law only.

## 3. First choice

Try the number and interval. Keep the shared solve. For each score separately
subtract a positive-row anchor before computing the weighted mean displacement
and weighted RMS deviation d. Solve using z (centred deviation / d), including
both projections, arm calibration columns, Jacobian and correction. Keep
the loss on raw scores, normalizing both log risk arms together for the SVD.
Mask off mass before these operations. On output map calibration by rows
(1,-mean/d), (0,1/d), including the two curves, offsets and deciding vectors.
Retain the original two-cell test on the reported coefficients.
No change to the convergence tests or support policy.

## 4. Truth check

[centred.py](probes/centred.py), six cells (tests/unit/test_score_assessment_tmle.py:298-435).
At 1e-12 and 1e12 the required absolute slope repairs are .10692833 and
1.81283188 on difference, .27682894 and 4.19989786 on log. The same safeguards
with true Q and with the declared wrong Q achieve both, slopes -.18571429
and -.63291631 respectively. Difference SE .29095910 wrong, .28075798
oracle. Log SE .61481134/.68194370/.67966588 wrong at small/one/large,
.67055368/.67189110/.67189543 oracle, experimental. The remaining absolute
converted slope score is below 6e-12. This checks the point, not the rate.

## 5. First attacks

[early.py](probes/early.py). With fixed nuisances, at 1e-12, 1 and 1e12,
the slope times the original observed gap and unit is .10774662562708 within
7e-10 for 1+1e-8 B and within 6e-12 of .10774662562708 for
1.7e18 plus one hour or day in ns times B. Intercepts at unit one are
-10774662.46 (5534251.85), -50880.19 (26133.99), -2119.85 (1088.94).
1+1e-17 B is constant in double precision. Reciprocal units on a pair keep
rank 3 and slopes .02152639, -.25557779 on difference. On log the first
slope ranges from -.49534 to -.49145. Replacing 0 by 1e18 only at zero
weight leaves .11843926 (.06216933) intact. Three fresh fits with JK1
columns 0,1,2 as weights give inverse spreads 6.57330, 6.56234, 6.57819,
negative centre/spread -1.03956, -1.03222, -1.01559 and slopes .13915,
.15903, .12479 each stable to 2e-16. Public refit variance is refused
(study.py:5924-5942). These are separate calls, not a new variance route.

### Stop on the rate required in decision.md, item 2

[log_rate.py](probes/log_rate.py) 500. Even with **known g** and no missing
outcomes a fixed wrong Q need not give a difference smaller in order than
the SE. Units 1 and 10 suffice. This contradicts the requirement on the
wrong-regression arm, leaving intact the claim **at the true regressions**.

Use W uniform on six cells with g and outcome probabilities from
tests/unit/test_score_assessment_tmle.py:298-309. Y is binary and S runs
from .1 to .6. Hold g fixed at truth throughout sampling. Start with SIX_QI.
On the exact table the saturated fitted g equals truth, which the script
checks row by row. For sampling and differentiation the grouped solver uses
the fixed probabilities, never the empirical arm proportions.

Write $x=(1,S)^T$, $e=\operatorname{expit}(x^Tb)$, $c_r=e,c_t=e-1$,
$Q$ for truth and $m_u$ for the population targeted predictions at unit u.
Convert back before comparing. Centring and scaling just reparameterize
the two calibration equations. A change to $uS$ sends the true slope to
$b_1/u$. The risk pair in (t,r) order tends to $(\log 2,\log 2)$ at zero
with linear term $u(-S,S)/2$ and quadratic term $u^2(S^2,S^2)/8$ by
differentiation. At infinity dividing by u gives $((-S)_+,S_+)$ since
softplus differs from positive part by at most $\log 2$. A limiting
column need not describe the limiting span. Even away from the limits
the pair changes the space of the shared fit (src/cleverly/effect_curves.py:2056-2077,2214-2250).

Here is the derivation for full rank, interior fits and exact roots. Define

$$
F(b,m)=x\sum_{a=r,t} c_a\{m_a+1(A=a)(Y-m_a)/g_a\}.
$$

Projection and the two solved residual equations give $P_nF(\hat b_u,\hat m_u)=0$
by addition (effect_curves.py:2080-2101,2555-2578 and _pooled_targeting.py:182-189).
Conditioning on W gives $PF(b,m)=E[x\sum_a c_a Q_a]$ for **every** m,
so the limit has the same unique root b by strict convexity. Its derivative
$J=E[xx^T e(1-e)(Q_t+Q_r)]$ is positive definite. In particular,
differentiating the population equations kills the m derivative even when m
depends on b. For fixed b the fluctuation has positive definite Hessian
because all treatment cells have mass, predictions are interior and its
columns are independent. Its local root is smooth. Substitution therefore
leaves an invertible J for the remaining two equations. On this finite
table the empirical cell frequencies fluctuate at root-n rate. Taylor
expansion of that smooth root gives

$$
\hat b_u-b= -J^{-1}(P_n-P)F(b,m_u)+O_p(n^{-1}).
$$

The finite dimensional expansion uses fixed units and the same local
root near truth. Any numerical residual must be negligible on that scale.
The point of the counterexample is that even exact solution fails the test.
The converted slope difference has per-row curve

$$
-[J^{-1}x]_2\sum_a c_a(1-1(A=a)/g_a)(m_{u,a}-m_{1,a}).
$$

This has conditional mean zero and can have positive variance. If both
targets converge to truth the term disappears. More generally with
consistent nuisances, negligible empirical substitution error and product
error $o_p(n^{-1/2})$, the common first-order expansion follows by the same
argument. In fact replacing g by h in F adds conditional drift
$x\sum_a c_a(1-g_a/h_a)(m_a-Q_a)$, bounded in mean by the product under
positivity and bounded scores. There is no regression on an estimated index.
Known g removes drift but does not force equal targeted predictions.

At units 1 and 10 both fits have rank 5, no retry, out-of-span below
6e-15 and score norm below 9e-13. Both recover -.63291631. In the first
cell treated predictions are .62916385 and .58792807. Summing over all
24 atoms gives SD 14.696760 for the unit-1 slope curve and **.684554**
for the difference. Thus the SD ratio tends to .046579. The empirical
mean of this nonzero curve has a nondegenerate normal limit after
multiplication by $\sqrt n$ by the iid CLT. Multiplying columns by
nonzero constants or changing the calibration coordinates cannot remove it.

There is also a distinction for the interval. The reported curve uses
a Jacobian at $m_u$ (effect_curves.py:2561-2563), not necessarily J.
The reported per-row curve SD at 1 and 10 is 14.74227 and 15.07118 versus 14.69676
and 14.67482 for the sampling curves. At 1e-12 the numerical span has
rank 4, so use that case as a diagnostic only. The full-rank pair proves
the failure on its own. Check the known-mechanism qualification in
docs/technical-reference/conditional-effects.md:486-490 before relying
on it for log calibration with fixed wrong Q. Known-g log already reads
experimental (tests/unit/test_score_assessment_tmle.py:1050-1065).

### Numerical checks and decision needed

Run probes/log_rate.py 500 as for [the reproduction](findings.md). The grouped
solver uses the same full equations with damped Newton steps, the explicit
iid correction (tests/unit/test_score_silent_cells.py:90-136) and sample
variance (inference/cluster.py:484). This is a rate probe, not an end-to-end
replay of refusals or retries. On the exact table, at all four units, it
matches the centred library trial in slope within 2e-11 and SE within 2e-12.
Perturbing each atom by contamination of ±1e-6 gives maximum absolute
derivative error 5.24e-8 and 4.43e-8 at units 1 and 10.

500 iid draws per n, seeds [381,29,n], same draws across columns.
RMS is the paired slope gap to unit 1. Coverage is a diagnostic count
divided by 500. No coverage verdict or calibration claim from this block.

| Q | n | unit | bias | coverage | mean SE | RMS | RMS / mean SE at 1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fitted cell proportions | 38400 | all | .001729 | .932 | .07412 | 0 | 0 |
| fitted cell proportions | 153600 | all | -.002305 | .950 | .03705 | 0 | 0 |
| wrong | 38400 | 1e-12 | .000115 | .900 | .06797 | .012079 | .1605 |
| wrong | 38400 | 1 | .000885 | .932 | .07526 | 0 | 0 |
| wrong | 38400 | 10 | .001131 | .938 | .07694 | .003453 | .04588 |
| wrong | 38400 | 1e12 | .000854 | .930 | .07500 | .000408 | .00542 |
| wrong | 153600 | 1e-12 | -.002290 | .920 | .03397 | .006155 | .1636 |
| wrong | 153600 | 1 | -.002418 | .954 | .03762 | 0 | 0 |
| wrong | 153600 | 10 | -.002499 | .960 | .03845 | .001747 | .04644 |
| wrong | 153600 | 1e12 | -.002411 | .952 | .03749 | .000208 | .00552 |

The fitted control saturates the cells, so every outcome residual sum is
already zero within treatment and W. It checks arithmetic only. A future
positive rate check should also use consistent unsaturated fits. Timed
simulation 19.70 CPU seconds (.00547 CPU-h), excluding setup and exact checks.

**Recommend** keeping one shared fit and restricting the faster-than-SE
requirement to convergence to true regressions under the conditions above.
For fixed wrong Q and true g require point consistency and measure the
first-order difference instead. Resolve separately what can be promised
for the interval with the plug-in Jacobian. If a common first-order curve
under persistent misspecification is essential, reopen the shared fit
requirement. The first attempt's split solve lost seven supported intervals
at n=240 ([loss.py](probes/loss.py), seed 4). No change is authorized by
this finding. The [decision](decision.md) remains as written.

**Boundary at the stop.** The trial converts both curves and deciding
coefficients together before estimate construction (effect_curves.py:2667-2690),
so the covariance takes T V T' and the offset is the difference of the
two converted means. It leaves the span norm in basis coordinates.
The silent and empty-cell inputs meet X343 at :2710-2730,2849-2867,2917-2943.
The two-value check must read the reported intercept's design at :3032-3039,
beside X345 rev 8 item 11 at :3020-3040 and the status loop :2748-2752.
Neither rule is changed. No complete verification of these paths, ordinary
label retention, saved results, contrasts or neighbouring routes on this
trial. Stopped before a fresh study count or a plan. The five-study census
in [findings.md](findings.md) is for the earlier trial only. No registered
study launched or budgeted. No external source is needed for the derivation.
