# X381: what the repair has to deliver

2026-12-30, by the session that runs the local builds, not by the owner, who can change it until the build merges. It answers the question at the end of [findings.md](findings.md). It is a premise for the plan's independent review, which may attack it.

**One shared fit stays, and both scales are repaired.** Calibration coordinates of the calibration columns change on both scales. The log-ratio fit need not give the same digits in every unit.

Why the trial's second check was too strict:

- On the difference scale the numerators are linear in the score. A change of unit leaves their span as it is, so equal results are a property of the method, and a test must ask for them.
- On the log-ratio scale the shared fit also targets the risk of the score, whose loss is $\log(1+e^{-s})$. Multiplying $s$ by $u$ asks for another risk, not for the same risk in another unit. The span changes with it, and so does the finite-sample fit. The calibration slope targeted beside either risk is the same parameter, and its first-order curve at the true regressions is the same after conversion. With true outcome regressions the standard errors were .6706, .6719 and .6719. With deliberately wrong ones they were .615, .682 and .680. Either fit is a valid targeted estimate.
- So what a unit may move on this scale is a finite-sample amount. What it moves today is the target itself: -.356 and 3.567 for a true slope of -.633.
- A separate calibration fit is rejected. It loses seven supported intervals of an ordinary fit of 240 rows, gives up the shared regression, and moves ordinary results.

What the plan has to show in place of equality on the log-ratio scale:

1. A derivation that the slope, after conversion, has the same limit and the same first-order curve in every unit, with its conditions, and what the risk columns become as $u$ goes to 0 and to infinity.
2. A simulation over units with fitted and with wrong regressions: bias, coverage, and the difference between units beside the standard error, at two sample sizes. The difference has to shrink faster than the standard error when the outcome regressions and the treatment probabilities both converge to the truth at the product rate, which is the documented condition of the interval. Where only one of the two is right, the point has to be consistent, and the difference is measured and reported (corrected twice below).
3. Ordinary scores keep their results up to rounding on the difference scale. On the log-ratio scale, say how far they move, whether a supported interval is lost anywhere, and whether a form exists that leaves an ordinary score bit for bit as it is.

**Corrected on 2026-12-30, after the [second attempt](second-attempt.md).** Item 2 first asked for the faster rate with wrong regressions too. That was wrong, and the attempt shows why. With known treatment probabilities the first-order curve of the slope contains the limit of the targeted regressions, and that limit depends on the unit when the regressions stay wrong. Two fits of the same slope then differ by a fixed share of the standard error (4.6% between units 1 and 10, at 38,400 and at 153,600 rows), and both are consistent. Any two doubly robust estimates with different wrong regressions differ in this way, so it is no fault of a repair. One shared fit stays. Item 1 likewise asks for the same curve only at true regressions.

**Second correction, 2026-12-30, by the session of the third plan attempt, before it planned.** It judged the requirement on its own and reran the second attempt's scripts, and every number repeats. The first correction is right and was one condition short: right outcome regressions are not enough. With them, and wrong treatment probabilities, the fluctuation still moves by an amount of order $n^{-1/2}$ along a span that depends on the unit, and the wrong probabilities pass that into the slope. [units_rule.py](probes/third/units_rule.py) shows it on a law of its own, with numerical derivatives of the whole fit and none of the earlier formulas. The gap between units 1 and 10, as a share of the spread:

| outcome regressions | treatment probabilities | in the limit | 4,000 rows | 16,000 | 64,000 |
| --- | --- | ---: | ---: | ---: | ---: |
| right, fitted | right, fitted | 0 | .0016 | .0009 | .0005 |
| right, fitted | wrong | .0211 | .0212 | .0217 | .0225 |
| wrong | known | .0065 | .0063 | .0059 | .0072 |

In all three rows the slope has the same limit in every unit. With both nuisances wrong it is biased in every unit, by .017 to .018 here. The requirement on the difference scale is right as it stands.

Two points of the second attempt the plan still has to settle:

- **Very small units on the log-ratio scale.** With wrong regressions the difference at $10^{-12}$ is 16% of the standard error, and coverage was .900 and .920 in 500 draws each, against .932 and .954 at unit 1. The two risk columns become one there. Say whether the fit should drop to one column by a stated rule, and what label the result carries.
- **The Jacobian of the reported interval** reads the targeted regressions and not the true ones. With wrong regressions the reported spread was 14.74 and 15.07 where the sampling spread is 14.70 and 14.67. This is there today at unit 1 and does not come from the unit. Check what the documentation promises (`docs/technical-reference/conditional-effects.md:486-490`). When a `supported` interval rests on it, open a row of its own; do not repair it here.

**Location as well as unit.** The scope's own example, a time stamp in nanoseconds, has a large level and a small spread. The witness $1+10^{-8}B$ fails for the same reason. Dividing by the largest absolute value does not help either. Try the centred and scaled score, $z=(s-\bar s)/\mathrm{sd}(s)$ over the rows of positive weight, in the fit, the projection and the correction. The span of $(1,s)$ is that of $(1,z)$. The slope and its curve convert by the spread alone. The intercept converts through $\bar s$ and is badly determined when the level is far from 0; say what is reported then. When the spread is lost in the rounding of the input itself, the score counts as constant.

**Not in this row:** the working models that refuse a covariate in extreme units ([X388](../../archive/closed/2026-12-31-X388.md)).
