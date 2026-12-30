# The rule on the lost difference: laws and limits, fixed before the draws

2026-12-30, committed before any draw of [attack.py](attack.py).

**The rule.** When the span dropped a direction, with $U=D(PL)$ and $V=D((I-P)L)$ the outcome contributions of the held and the lost part of the paired loading:

1. $\delta\le .01$, the part of the paired clever covariate outside the span (rev 3).
2. $\tau=\{|P_nV|+2\,\mathrm{SE}(V)\}/\mathrm{SE}(\text{pair})\le .02$. Both errors come from the row's own variance rule: rows, clusters or the replicate design. SE(pair) is that of the whole first-order curve, $V$ included.

The limits are not to be tuned on the draws. If they fail, the rule fails.

**Where .02 comes from.** The error of the paired row is $(P_n-P)\varphi_U-PV+R$, and the reported error is that of $\varphi_U$. $|PV|\le|P_nV|+|(P_n-P)V|$. With $\tau\le.02$, SE(V) is at most .01 of SE(pair). A 95% interval then loses at most $2\cdot1.96\,\phi(1.96)\cdot.01=.0023$ of its coverage by a wrong length, and $1.96\,\phi(1.96)\cdot.02^2<.0001$ by a shift.

**Laws.** Randomized treatment unless stated. $S=.15+.25X$ and $Z=S+\epsilon(X+\delta_0B)$. The fit holds $X$ and drops $B$ at $\epsilon=10^{-10}$. $\delta_0$ is 3e-6, 1e-5, 3e-5, 1e-4, 1e-3, 3e-3 or .009 (times the size of $X$). 40 draws of each, 4,000 rows, three folds, unless stated. "Loud" is noise of SD 1 where $B\ne0$ and .001 to .01 elsewhere.

| law | what it attacks |
| --- | --- |
| lognormal | loud noise that is centred lognormal, $\sigma=1.5$: the sample SD of $V$ is too small in most draws |
| rare | $B\ne0$ on 1% of the rows |
| one arm | loud in the treated arm alone, treated with probability .1 there |
| cluster adds | 400 clusters of 10; noise and $B$ shared in a cluster: the rows' SD misses it |
| cluster cancels | the same with $B=\pm1$ inside each cluster: $V$ is nearly 0 by cluster |
| cross term | shared noise in a cluster, where the sums of $U$ and $V$ have opposite signs |
| weights | lognormal weights, 20 times as large where $B\ne0$ |
| rare events | binary outcome, probability .5 where $B\ne0$ and .002 elsewhere; both scales |
| wrong regression | $AB$ and $AB^2$ terms that the regression omits; 20,000 rows, 15 draws |
| in-sample forest | no cross-fitting and a forest grown to single rows, so the residuals are too small |
| replicate design | JK1 with 40 sampling units that share noise and $B$ |
| missing | outcomes missing with probability .9 where $B\ne0$, .1 elsewhere |
| smooth | $B=\cos(8\pi X)$, noise that follows $|B|$ and is loud near $X=0$ alone |

**Control.** The same draw with $\epsilon=10^{-3}$, where the fit holds every direction. The paired row there is the best the method gives, so a fit that the rule keeps is compared with it draw by draw. This needs no large number of draws. On the difference scale $\epsilon\,P_nh^2$ is added to both estimates over $\epsilon$, the exact term by which the two estimands differ.

(Changed before any draw: the first version had $\epsilon=10^{-12}$ and the four larger $\delta_0$. At $10^{-12}$ the rounding of the scores alone is a lost part of 3e-5, and with noise this uneven the larger $\delta_0$ are all far beyond the line. The small ones put fits just inside it.)

**Limits for every fit that the rule keeps**

- (a) estimate over $\epsilon$ within .04 of the control's, in the control's standard error;
- (b) standard error within 3% of the control's;
- (c) over each law, coverage within .02 of the control's.

The rule passes when (a) and (b) hold in at least 99% of the kept fits, no kept fit is beyond .10 in (a) or 5% in (b), and (c) holds.

**Practical comparisons.** None of these may be refused: the 204 registered paired draws that dropped a direction, the 2,288 ordinary fits of [ordinary3.py](../third/ordinary3.py), the 2,750 pairs a constant apart in [sweep.py](../fourth/sweep.py), and the 1,200 fits of `ordinary()` in the closing read's [probe.py](../../evidence-review/rev3/probe.py).

**The reported failures.** `bounded.py`, `cubic.py` and `omit.py` of the closing read: no kept fit whose standard error is less than half of the reference.

## First run

[first_run.txt](first_run.txt): 3,745 draws, 2,127 kept. **By the limits above the rule fails**: 82 kept fits are beyond .04 in (a) and 36 beyond .10. (b) and (c) hold.

All of the 36 are in two laws, the cross term (up to .11) and the log ratio of rare events (up to .42). There the distance to the control is the same at every $\delta_0$, down to 3e-6 where $\tau$ is 4e-5. So it is not made by the lost part. The control solves one or three more equations than the near copy, on 400 clusters or on 3 to 7 events, and these move the whole fit, the row of the first score alone included. The control was the wrong yardstick for (a).

Within a draw, the distance less the distance at $\delta_0=$ 3e-6 is at most .030. That is a reading after the draws, so it decides nothing. The second run fixes it in advance and takes new draws.

The law "missing" had a wrong response mechanism by mistake, with weights near 4 where 20 is right. It has the largest corrected distance, .030, at up to 2.8 times $\tau$. The bound reads the fitted weights, so it needs the condition that the interval needs: the product of the two nuisance errors is small.

## Second run, fixed before its draws

- The rule and its two limits are unchanged.
- New draws (seeds from 1000).
- $\delta_0$ is 0, 3e-5, 1e-4, 3e-4, 1e-3 or 3e-3. At 0 nothing is lost.
- "missing" has the right mechanism. "missing, wrong mechanism" is the old one.
- Three laws more: **tiny cell**, $B\ne0$ on 8 of 4,000 rows in expectation; **heavy tails**, loud noise from a $t$ distribution with 2.5 degrees of freedom; **positive outcome, log ratio**, a gamma outcome with a loud cell on the log-ratio scale.
- (a) becomes: the distance to the control, less the same draw's distance at $\delta_0=0$, is within .04 in 99% of the kept fits and within .10 in all. (b) becomes: the ratio of the errors, less that at $\delta_0=0$, within .03 and .05. (c) stays. Draws without a fit at $\delta_0=0$ are counted and left out of (a) and (b).
- The first start of this run stopped before it gave any result: one heavy-tailed outcome, 61.7, was outside the declared bounds of 60. That law now has the bounds ±1,000. Nothing else changed.

## Second run

[second_run.txt](second_run.txt): 4,170 draws, 1,863 kept with a lost part. (c) holds: the largest difference in coverage is .013. **(a) and (b) could not be read** in 1,673 kept fits, by a mistake in the design: on the difference scale at $\delta_0=0$ the control holds only two directions, so it is not the control of the other sizes.

In the 190 that could be read, all on the log ratio, 3 are beyond .04 in (a) and one is beyond .10 (.152), so (a) fails as written. In these, and in one more of the kept fits beyond .02, the near copy did not move (.000) from its value at $\delta_0=0$. The control moved, because it went from 5 directions to 7.

The law "cluster adds" was weaker than its name in both runs. Treatment was drawn by row, so the shared noise cancelled between the arms.

## Third run, fixed before its draws

- The rule and its two limits are unchanged. New draws (seeds from 2000).
- $\delta_0$ is 3e-6, 3e-5, 1e-4, 3e-4, 1e-3 or 3e-3, and the smallest is the reference of (a) and (b), as in the reading of the first run. There $\tau$ is about a tenth or less of its value at the next size.
- (a) and (b) are read where the control holds as many directions at both sizes. The other kept fits are counted, and for them the near copy's own move, in the control's standard error, has the limits of (a).
- One law more: **cluster adds, treated by cluster**.
- (a), (b), (c), the 99% and the outer limits are those of the second run.
- The first start of this run stopped before it gave any result, again at one outcome (76.3, lognormal) outside the bounds of 60. All continuous laws but the positive one now have the bounds ±1,000. Nothing else changed.

**Result** ([third_run.txt](third_run.txt)): 4,410 draws, 1,952 kept with a lost part. **All limits hold.**

- (a) No fit of the 1,816 that can be read is beyond .04. The largest change of the distance is .037, in "missing, wrong mechanism".
- (b) Three kept fits are beyond 3%, all on the log ratio of rare events, and none beyond 5%. The largest is 3.3%.
- (c) Coverage equals the control's in every law but "one arm", where one fit of 72 differs (.958 and .972).
- 130 kept fits have a control of another rank. The near copy itself moves by at most .0025 there. Six have no fit at the smallest size.
- "weights" keeps no fit from $\delta_0=$ 3e-5 on, so nothing is shown there.

"rare events, log ratio" has 0 to 8 events in the quiet cell. Its fits lie up to .48 standard errors from the control at every $\delta_0$, because the control solves up to three more equations on so few events. The five largest distances: .48 with 8 events (seed 2014), .37 with 7 (2009), .35 with 5 (2010), .27 with 5 (2038) and .23 with 7 (2012). These are distances, not the changes of (a). Neither the rule nor these runs say which of the two is nearer to the truth there.
