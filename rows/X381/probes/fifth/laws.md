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
