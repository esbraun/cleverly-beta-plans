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
2. A simulation over units with fitted and with wrong regressions: bias, coverage, and the difference between units beside the standard error, at two sample sizes. The difference has to shrink faster than the standard error.
3. Ordinary scores keep their results up to rounding on the difference scale. On the log-ratio scale, say how far they move, whether a supported interval is lost anywhere, and whether a form exists that leaves an ordinary score bit for bit as it is.

**Location as well as unit.** The scope's own example, a time stamp in nanoseconds, has a large level and a small spread. The witness $1+10^{-8}B$ fails for the same reason. Dividing by the largest absolute value does not help either. Try the centred and scaled score, $z=(s-\bar s)/\mathrm{sd}(s)$ over the rows of positive weight, in the fit, the projection and the correction. The span of $(1,s)$ is that of $(1,z)$. The slope and its curve convert by the spread alone. The intercept converts through $\bar s$ and is badly determined when the level is far from 0; say what is reported then. When the spread is lost in the rounding of the input itself, the score counts as constant.

**Not in this row:** the working models that refuse a covariate in extreme units ([X388](../X388/scope.md)).
