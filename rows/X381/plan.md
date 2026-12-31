# X381 plan: the calibration of a score in any unit and at any level

Rev 4, 2026-12-30

Code is cited at cleverly-tmle `fcae02df`, the merge of X345, and `EC` is `src/cleverly/effect_curves.py`. Probes are in [probes/third](probes/third/README.md), [probes/fourth](probes/fourth/README.md) and [probes/fifth](probes/fifth/README.md), with commands. They ran on trial patches of the whole path, not on copied functions. The [second trial patch](probes/fourth/prototype.patch) is the design of this revision. The sweep of 2a.3 compares it with `fcae02df`. The other paired probes compare it with `3e2fe8ff`, which differs in these files only in which cells count as constant.

**What this revision changes**, after the [closing read of rev 3](independent-plan-read-rev3.md) and its [check](independent-plan-read-rev3-check.md): only the rule that refuses a comparison whose difference the fit has lost. It now also reads the error that the lost part can leave (2 "When the difference is lost", 2a.3 "Uneven noise", 3 item 11, T15).

## 0. Sources

No external source supplies a premise. The influence curves are those of `docs/technical-reference/conditional-effects.md:389-411`. What was read here: the [scope](scope.md), the [decision](decision.md) with its two corrections, and the two earlier attempts ([findings](findings.md), [second attempt](second-attempt.md)).

## 1. Scope

**The defect.** `assess_score` builds the calibration design $(1, s)$ in the units of the data. A rank rule (`_pooled_targeting.py:62`, $10^{-10}$ relative) and raw normal equations (`EC:2521-2523`, `EC:2089-2101`, `EC:2561`) then lose the contrast of the score. The result is a wrong slope and interval that read `supported`. It needs no exotic unit: a time stamp in nanoseconds with a spread of one hour gives .0032 (SE .0005) where the slope is .1077 (.0553) in the same coding, `supported`.

**What ships**

1. The calibration is solved in a centred and scaled coordinate on both scales, and converted back exactly.
2. On the log-ratio scale the columns of the risk are centred and scaled too, so no unit makes them vanish into the constant.
3. A row of weight 0 no longer takes part in the span, nor in the checks for equal scores and for a curve fitted on the same rows.
4. The paired row of two scores is formed from their difference, so close or tiny scores keep its interval. When the fit has lost that difference, the comparison is refused.
5. A log-ratio fit whose rounds cycle between two ranks is held at the lower one, instead of failing.
6. A score that is constant up to rounding is refused, and so is one outside $10^{-30}$ to $10^{30}$.
7. The sentences of the documentation that promise too much are corrected.

**What is refused**, all as `DataError`, the first two for the score and for `compare=`:

| input | text | today |
| --- | --- | --- |
| values on the rows of positive weight within 16 roundings of each other | `the score 'S' is constant up to rounding, so it has no calibration slope` | `LinAlgError` when exactly constant, a `supported` slope of about 0 when nearly |
| a value above 1e30 in size, or a largest deviation from the mean below 1e-30 | `the score 'S' has values or a spread outside 1e-30 to 1e30, where the arithmetic of its interval leaves the range of a double; put it in other units` | wrong up to about 1e150, then `ValueError` or `OverflowError` |
| two scores that are equal on every row of positive weight | today's message for equal scores, with "that has a weight" | the targeting step fails |
| two scores whose losses differ by one amount on every row of positive weight | `the losses of the scores 'S' and 'Z' differ by the same amount on every row, so their risk difference has no spread` | a standard error of 0, `supported` |
| two scores whose difference the span does not hold, mostly at a gap of 1e-9 of their spread or less | `the scores 'S' and 'Z' are too close for one fit to tell them apart, so their risk difference has no valid interval; assess each without compare=` | an error down to a tenth of the true one, `supported` |

The last one is decided in the fit, by the rule of section 2. The limits of 16 roundings and of 30 powers are policy. A score of single precision that was converted to double passes, whatever it lost before.

**Out of scope:** working models that refuse a covariate in extreme units ([X388](../../archive/closed/2026-12-31-X388.md)), and the Jacobian of the log-ratio interval ([X392](../X392/scope.md)). No estimand, option, stopping rule or shared tolerance changes. One label rule and one bound change, both for a fit that drops a direction (section 2, "The rank").

## 2. Theory

**Coordinates.** Let $\bar s$ and $d$ be the weighted mean and standard deviation of the score over the rows of positive weight, and $z = (s-\bar s)/d$. With $\varphi_s=(1,s)^\top$ and $\varphi_z=(1,z)^\top$, $\varphi_s^\top\beta = \varphi_z^\top b$ for
$$\beta = Tb,\qquad T=\begin{pmatrix}1&-\bar s/d\\0&1/d\end{pmatrix}.$$
The equations $P_n\varphi_z r = 0$ and $P_n\varphi_s r=0$ are the same two equations. If $J_z$ is the Jacobian in $b$, the curve of $\beta$ is $T J_z^{-1}\varphi_z r = J_s^{-1}\varphi_s r$, an identity in the sample. So $\bar s$ and $d$ are not estimated nuisances. They choose coordinates, and no term is added for them. The same $T$ maps the point, the first-order curve, the corrected curve, the score offset, and the coefficient vector that says which rows decide an estimate.

**Difference scale.** The span of $\{1,s_1,s_2\}$ equals that of $\{1,z_1,z_2\}$. The targeted fit, both calibrations and their intervals are therefore equivariant: results in two units agree exactly, up to rounding.

**Log-ratio scale, the risk columns.** The pair of a score's risk is $(\ell_t(s),\ell_r(s))$ with $\ell_t(\theta)=\log(1+e^{-\theta})$ and $\ell_r(\theta)=\log(1+e^{\theta})$. The span already holds the arm constants $(1,0)$ and $(0,1)$. So
$$\Big(\frac{\ell_t(s)-\ell_t(\bar s)}{d},\ \frac{\ell_r(s)-\ell_r(\bar s)}{d}\Big)$$
gives the same span, at every unit and for every sample. For a score $us$ it tends to $(-z,z)/2$ as $u\to0$, and to the centred and scaled $((-s)_+,(s)_+)$ as $u\to\infty$. The raw pair tends to $(\log2,\log2)$, which is an arm constant, and at a large level to $(0,1)\cdot$ constant. That is why it lost a direction. The difference of two softplus values is computed as $\log\{1+\operatorname{expit}(\bar s)(e^{h}-1)\}$ with $h=s-\bar s$ when $|h|<1$, which keeps its digits.

At a calibrated slope of 0 the limiting risk pair equals the slope pair. The rank then falls from 4 to 3 at a unit of about $10^{-12}$, and the equation of the risk holds through the slope's.

**The rank.** Two close scores, or a slope near two special values (`EC:2196-2205`), leave one direction of the span as thin as any cut. When $\beta$ moves it across the cut, the rank changes between two rounds and the rounds cycle. The fallback then repeats them at a fixed, lower rank. It counts down from the rank of the last round, which may already be the lower one. It then skips the only rank that works, and fails. It has to count down from the widest rank of any round.

A looser cut does not help. It moves the failures to other scores (2a.3).

What a dropped direction costs is in the equations. If every numerator $c_j$ lies within a relative distance $\epsilon$ of the kept span, the equation it leaves unsolved is at most $\epsilon\,\lVert c_j\rVert_n\lVert\omega(Y-\bar Q^*)\rVert_n$. That is about $\epsilon\sqrt n$ of the standard error of that equation. At $\epsilon=10^{-8}$ and a million rows this is $10^{-5}$. The usual cut leaves up to about $10^{-9}$ and such fits read `supported` today. So the label follows the distance: a fit reads `experimental` when a numerator is more than $10^{-8}$ outside the span, however the direction was dropped. The ten ordinary fits of 2a.3 that drop a direction have distances from $10^{-5}$ to $10^{-3}$, and the 231 of the study from $7\cdot10^{-8}$ to $2\cdot10^{-3}$; all keep `experimental`. Two scores a constant apart have every distance from $10^{-10}$ to $10^{-5}$, by the size of the constant.

The fallback also refuses a fit with a numerator more than $10^{-3}$ outside the kept span (`EC:2151`). That distance is relative to the length of the numerator, and the raw risk column is long because it holds a constant. Centred, the same distance reads .55 to 2.57 times as large (226 fits of the study). So the bound becomes $3\cdot10^{-3}$, which refuses none of these fits, and draw 977 of section 5 passes again. The rule that judges the unsolved equations in standard errors (`_numerator_score_ratio`) stays as it is, and is the one that protects the interval.

**The paired row.** With $h=s_1-s_2$ the difference of two losses is $h(s_1+s_2)-2h\tau$ on the difference scale. On the log-ratio scale it is $q_t\{\ell_t(s_1)-\ell_t(s_2)\}+q_r\{\ell_r(s_1)-\ell_r(s_2)\}$, each bracket by the same form as above with step $\pm h$. The terms of the best constant cancel exactly. Its loading, plug-in term and curve are linear in these brackets. So the row can be corrected as a parameter of its own, in the unit of its largest curve value, and multiplied back. In exact arithmetic it is the difference of the two risk rows, as today. The plug-in terms of the two risks and of the pair enter the correction as three columns, each divided by its largest value. Without that division the correction drops the variance of a small column beside a large one (`_projection_leverage.py:1524`), and the interval of the smaller score is withheld.

**When the difference is lost.** Two scores that nearly agree can each lie within $10^{-10}$ of the span while their difference does not. The span has then dropped the direction of the paired row. The fluctuation leaves its equation unsolved, and the correction reads only the part of the loading that the span holds. Let $L$ be the paired loading, $PL$ its projection on the span, $H$ the clever covariate that a loading gives, and
$$\delta=\frac{\lVert w\,H(L-PL)\rVert}{\lVert w\,H(L)\rVert}.$$
This does not see the noise. When the lost part stands on the rows with the most noise, $\delta=.009$ can hold 99% of the variance. So the rule also reads the lost part in outcome units. Let $D$ map a loading to the row contributions $w\,H(\cdot)\,(Y-\bar Q^*)$, and
$$U=D(PL),\qquad V=D(L-PL),\qquad \tau=\frac{|P_nV|+2\,\mathrm{SE}(V)}{\mathrm{SE}(\text{pair})}.$$
This $\tau$ is not the effect of the paragraph above. Both errors come from the variance rule of the row: rows, clusters or the replicate design. SE(pair) is that of the whole first-order curve, $V$ included.

*Why this bounds the damage.* The reported error is that of the curve $\varphi_U$ which reads $U$, and the estimate satisfies
$$\hat\psi-\psi_0=(P_n-P)\varphi_U-PV+R,$$
with $R$ the product of the nuisance errors, as for every row. The lost part can therefore do two things.

- *Wrong length.* An SE is a norm on the curves, so SE($\varphi_U$) and SE(pair) differ by at most SE(V). That holds with any covariance between $U$ and $V$.
- *Shift.* $|PV|\le|P_nV|+|(P_n-P)V|$, and the second term is within 2 SE(V) in 95% of samples.

At $\tau\le.02$, SE(V) is at most .01 of SE(pair). For a normal estimate, a 95% interval then loses about .0023 of its coverage by its length and less than .0001 by the shift. These numbers are marginal approximations. They take the reported error for the true one, the condition of every interval, and they are no guarantee among the fits that the rule keeps: a lost part whose $PV$ is a little beyond .02 passes in some samples.

**The rule.** A fit that dropped a direction keeps its paired row when $\delta\le10^{-2}$ and $\tau\le2\cdot10^{-2}$. Otherwise the call is refused. $\delta$ is still needed: where every residual of the lost rows is 0, $V$ is 0 and says nothing. $\tau$ replaces the check of the paired equation of rev 3, because $|P_nV|$ is what that equation leaves, and it is now read in standard errors of the row. The rule reads the first-order curves, before the leverage correction and the rules for silent cells. These act on a row that the rule has kept.

A fit that dropped no direction holds the paired loading by algebra, and the rule does not read it. A refusal is preferred to a withheld interval, because the point is not targeted either. The two scores' own rows are not affected, and the message says how to get them. A third targeting direction for such pairs would keep the row ([second review](independent-plan-review-repeat.md), finding 1). It is not built: it changes the columns of every pair, or adds a switch, for scores that agree to ten digits.

**What a unit may move on the log-ratio scale.** The fit also targets the risk of the raw score, and $us$ has another risk than $s$. So the span depends on $u$, and the slope can differ between units. With $F(b,m)$ the calibration equation at targeted regressions $m$, the slope has the same limit in every unit whenever either nuisance is right. The gap between two units is
$$-J^{-1}(P_n-P)\{F(b,m_u)-F(b,m_1)\}\;-\;J^{-1}P\,x\sum_a c_a(1-g_a/h_a)(m_{u,a}-m_{1,a})+o_P(n^{-1/2}),$$
with $h$ the fitted treatment probabilities. The first term vanishes against the standard error when the regressions converge. The second needs $h$ to converge as well. Both hold at the product rate, the documented condition of the interval. The [decision](decision.md) has the numbers for each case. The dependence is the one that `compare=` already has, since a second score also widens the span.

**What the interval does not promise.** The curve on the log-ratio scale divides by a Jacobian that reads $\bar Q^*$. With wrong regressions the interval is therefore wrong by an amount that depends on the law, in every unit and today as well. In a law built for it the reported spread is .61 of the true one, and the coverage .73 to .81. That is [X392](../X392/scope.md), and this row neither repairs nor worsens it.

**The line at a high level.** The line at $c$ is $\beta_0+c\beta_1$, and its variance from a reported covariance is a sum whose terms cancel. The relative error grows as the square of the level over the spread: 2e-9 at 2,000 spreads, 2e-7 at 20,000, 3e-5 at 200,000, 3e-3 at 2 million ([zw.py](probes/fourth/zw.py)). The estimates and curves are right. The page says to subtract a constant from such a score before the call. The intercept then is the line at that constant.

**Remainder.** Unchanged: the product of the two nuisance errors. The coordinates and the risk columns are known functions of the fixed score. No regression on an estimated index is involved, so it is not of the linear-remainder form.

## 2a. Early challenge

### 2a.1 Can it work at all?

**Point and interval on the exact law** ([risk_columns.py](probes/third/risk_columns.py)): six cells, known treatment probabilities, deliberately wrong outcome regressions, log-ratio scale, true slope -.6329. "Reported / true" is the spread that the interval reports over the true sampling spread.

| unit | slope today | slope, new | rank with raw risk columns | reported / true | rank with centred ones | reported / true |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | -.6329 | -.6329 | 5 | 1.003 | 5 | 1.003 |
| 10 | not run | -.6329 | 5 | 1.027 | 5 | 1.027 |
| 1e12 | 3.5670 | -.6329 | 5 | 1.000 | 5 | 1.000 |
| 1e-6 | not run | -.6329 | 5 | 1.002 | 5 | 1.002 |
| 1e-8 | not run | -.6329 | 4 | .896 | 5 | 1.002 |
| 1e-12 | -.3561 | -.6329 | 4 | .896 | 5 | 1.002 |

The middle columns are the second attempt's form: calibration centred, risk columns raw. They show where its poor coverage at $10^{-12}$ came from. The fit lost a direction, moved to other regressions, and the reported spread fell to .896 of the true one. **This settles the first added point of the decision: the fit should not drop to one column. The centred columns keep the direction at every unit, and no rule or label is needed for small units.**

**Coverage** ([sixcell.py](probes/third/sixcell.py), [coverage3.py](probes/third/coverage3.py)), 4,000 draws each, simulation error .0035. The gap is the root mean square difference from unit 1 over the spread.

| law and nuisances | rows | coverage at 1e-12 | 1 | 10 | 1e12 | gap at 1e-12 | 10 | 1e12 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| second attempt's law, wrong Q, known g | 4,800 | .952 | .952 | .958 | .951 | .0013 | .0480 | .0057 |
| the same | 38,400 | .952 | .953 | .957 | .951 | .0013 | .0464 | .0055 |
| own law, both fitted and right, not saturated | 1,000 | .951 | .951 | .951 | .951 | .0007 | .0036 | .0044 |
| the same | 4,000 | .948 | .948 | .948 | .949 | .0001 | .0017 | .0020 |
| own law, wrong Q, known g | 1,000 | .952 | .951 | .950 | .950 | .0008 | .0108 | .0143 |
| the same | 4,000 | .949 | .949 | .948 | .948 | .0004 | .0077 | .0101 |

The second attempt had .900 and .920 at $10^{-12}$ on the first law. Bias is at most .07 of the spread and equal in all units. These are two laws. With wrong Q the coverage depends on the law (section 2), so the rows with wrong Q show only that no unit is worse than another. With both nuisances right the gap falls faster than the spread. With wrong Q on the first law it stays, as the theory says.

### 2a.2 Which routes reach the code?

[routes3.py](probes/third/routes3.py) runs each route at eight units from $10^{-12}$ to $10^{12}$ and at four levels up to 1.7e18, after a pickle round trip. It compares the slope, its standard error, the line at the score's centre and its error, a contrast of intercept and slope, the offset, the status, the label and both degrees of freedom. "Moves" are in standard errors of the slope.

| route | difference scale, units | log-ratio, units | labels and statuses |
| --- | ---: | ---: | --- |
| independent rows, one binary score | 3e-15 | 1e-14 | equal |
| two scores in reciprocal units, three folds | 4e-15 | .068 | equal |
| weights, some 0 | 2e-15 | 4e-14 | equal |
| 40 clusters, two scores, three folds | 4e-15 | .061 | equal; the degrees of freedom differ by up to .15 of 37 on the log scale |
| replicate weights (JK1) | 4e-15 | 1e-9 | equal |
| missing outcomes | 4e-15 | 1e-14 | equal |
| a constant cell, a cost | 1e-14 | stops at unit 1 too | equal, withheld |
| an empty cell | 1e-14 | stops at unit 1 too | equal, slope withheld |
| few deciding rows with one outcome value | 1e-14 | stops at unit 1 too | equal, slope withheld |

A binary score spans the same space in every unit, so its log-ratio results agree too. A shift of the level moves the difference scale by at most .0014, and only because the shifted numbers themselves are rounded (1 + 1e-12 s). On the log-ratio scale it changes the risk as a unit does, and two scores moved by .034.

[routes4.py](probes/fourth/routes4.py) adds arms 2 and 1 of three, known and clipped mechanisms, a continuous outcome with and without bounds, and few rows in the second score only. It reads the calibration rows of both scores from 1e-12 to 1e12. The largest move is 1e-13 of a standard error, and statuses, labels, ranks and degrees of freedom are equal.

- **Repeats, bootstrap, refit variances, declared stopping, target weights:** refused before this code (`study.py:5924-5942`), unchanged.
- **Direct calls** of `score_assessment` take the same path.
- **Targeting curves** read ranks of the score and do not change (first attempt, 22 readings equal). They share `span_basis`, which is not edited.
- **Saved results.** `ScoreAssessment` keeps its fields. `dumps` refuses it, today and after. A pickle of the same version returns the same numbers.

### 2a.3 Which input would break the rule?

- **Ordinary results** ([ordinary3.py](probes/third/ordinary3.py)). 2,288 fits on both versions: 1,600 of 240 rows, 640 of 800 rows and 48 of the registered study, one and two scores, both scales, all seven rows. No supported interval is lost and no label or status changes. The largest move is 3e-11 of a standard error, apart from nine fits that settle only after dropping a direction. They read `experimental`, today and after, and move by at most .015. One fit of 240 rows that stops today now settles that way and reads `experimental`.
- **Two close or redundant scores** ([sweep.py](probes/fourth/sweep.py)). 28 pairs, log-ratio scale: a constant apart by 1e-1 to 1e-8, affine copies, copies with noise of 1e-3 to 1e-11, two binary scores of one split, and three-valued scores with a function of them. 30 draws of each at 240 rows, 20 at 1,000, and 200 more draws of 18 of them, 5,000 fits on both versions. Today six fail. The trial fails in none of the pairs a constant apart, affine, redundant or with noise above 1e-9. It refuses all 50 copies with noise 1e-10 and with 1e-11, 4 of 50 with 1e-9 and one of 50 each with 1e-7 and 1e-5; 20 of these 106 read `supported` today. The last two and one of the four are one draw of 240 rows, in which the log-ratio rounds settle one direction short at every gap, with $\tau=.0208$. One fit loses its label, a binary score whose copy has noise of 1e-8, and 550 gain it, nearly all because the paired row keeps its digits. The truly redundant pairs have today's rank in every draw. With today's fallback in the new coordinate four fail, at a cut of 1e-10 and at one of 1e-9, at different offsets.
- **How the pairs a constant apart move.** 1,689 fits have the full span of six directions in both versions. No estimate moves by more than 3.5e-7 of a standard error, and no error of a score's own rows by more than 3e-7. The error of the paired row changes by more than 1e-6 in 123, by at most 2%, because today it loses digits. In 435 fits today drops a direction that the trial keeps. That is another targeted fit, and the estimates move, by .39 of a standard error at most. In the other 620 both have the same lower rank, and no estimate moves by more than 6e-5.
- **Scores that differ by almost nothing** ([pair_sweep.py](probes/fourth/pair_sweep.py)). A known law with both nuisances right, 1,200 rows, 40 draws, the second score off by a size from 1e-13 to 1e-5 times one of three functions: a sign, a wave, and a nearly constant one. The rule is off, to see what it has to catch. "Error" is the reported error over the true one, the mean over the draws.

  | function, scale | size | $\delta$ | error | refused by the rule |
  | --- | --- | ---: | ---: | ---: |
  | sign, difference | up to 1e-11 | .99 to 1 | .17 | all |
  | | from 3e-11 | below 4e-6 | 1.00 | none |
  | sign, log ratio | up to 1e-11 | .99 to 1 | .17 | all |
  | | 3e-11, 1e-10 | .011 to .11 | 1.00 | all |
  | | 3e-10 | .005 to .083 | 1.00 | 38 of 40 |
  | | 1e-9 | below .011 | 1.00 | 2 of 40 |
  | wave, both scales | up to 3e-11 | .96 to .99 | .28 | all |
  | wave, log ratio | 1e-10, 3e-10 | .018 to .11 | 1.00 | all |
  | | 1e-9 | below .039 | 1.00 | 13 of 40 |
  | nearly constant, both scales | up to 3e-10 | .078 to .083 | 1.00 | all but one |
  | | 1e-9 | below .011 | 1.00 | none, and 7 of 40 on the log ratio |
  | all three, both scales | from 3e-9 | below .009 | 1.00 | none, but 4 of 40 for the nearly constant one on the log ratio at 3e-9 |

  Nothing lies between .11 and .96. The line at .01 is stricter than the variance needs here, where the noise is even.
- **Coverage beside the line** ([pair_cover.py](probes/fourth/pair_cover.py)): right and wrong outcome regressions, even and uneven treatment probabilities, both scales, the three functions, 250 draws of 1,200 rows. In every setting that keeps more than ten fits, coverage at sizes from 1e-10 to 3e-9 is within .005 of the coverage of the same draws at 1e-6, .928 to .972. On the log-ratio scale the rule refuses 2,997 of 3,000 fits at 1e-10, 2,989 at 3e-10, 581 at 1e-9 and 117 at 3e-9. On the difference scale it refuses the nearly constant function at 1e-10 and 3e-10, and nothing from 1e-9.
- **Uneven noise** ([attack.py](probes/fifth/attack.py), with the laws, limits and all three runs in [laws.md](probes/fifth/laws.md)). The lost direction stands on the rows that carry the noise: heavy tails, 1% or .2% of the rows, one arm, shared in clusters, opposite inside clusters, a negative cross term, heavy weights, a replicate design, rare events, missing outcomes, a wrong regression, a forest without cross-fitting. Nineteen laws, 4,410 draws, and sizes on both sides of the line. Each kept fit is compared with the same draw at a gap of 1e-3, the control, where nothing is lost. The distance of the two estimates is read in standard errors of the control, less the same distance at the smallest lost part ($\delta_0=$ 3e-6).
  - Limits fixed before the draws: this change of the distance within .04, and that of the ratio of the errors within 3%, in 99% of the kept fits, none beyond .10 and 5%, coverage within .02.
  - Result: 1,952 kept fits have a lost part. In the 1,816 whose control holds as many directions at both sizes, the distance changes by at most .037. Three ratios of errors change by more than 3%, none by more than 3.3%. In 130 the control changed its rank, and the near copy itself moves by at most .0025. Six have no reference. The share of intervals (estimate ± 1.96 plug-in errors) that hold the truth differs from the control's by one fit of 72 in one law and not at all in the others.
  - The distance itself, before the subtraction, reaches .48, on the log ratio of rare events with 8 events in the quiet cell. It is as large where almost nothing is lost, and in today's code. There the control solves more equations. So the runs show that the lost part does little, not that a fit agrees with one of another rank.
  - **Two earlier runs did not meet the limits as written.** In the first the comparison fit moved for reasons of its own, equally where nothing was lost. In the second its reference was mostly missing, by a mistake in the design. Coverage held in both. The rule and its two limits were the same in all three runs.
- **The failures that the reads found**, rerun on this rule: all 60 fits of `bounded.py` at 1e-12 are refused, and at 1e-8, where no direction is dropped, 57 of 60 cover. All 15 with its wrong regression, all 30 of `cubic.py`, all 30 of `omit.py` and all 160 of the sign pair in `probe.py` are refused.
- **Practical comparisons.** None of these is refused: 1,200 fits of two learners, rounded, recalibrated and binary scores (`ordinary()` of [probe.py](evidence-review/rev3/probe.py)), 603 of which dropped a direction; the 2,288 ordinary fits; the 2,750 pairs a constant apart; and the 204 draws of the study in section 5.
- **A form that keeps ordinary results bit for bit** exists only as a switch on the size of the score: today's code inside a band, the new one outside. It is rejected. It would leave two estimators and a jump at the band, to save moves in the eleventh digit.
- **Small samples in other units** ([small_units.py](probes/fourth/small_units.py)): 300 two-score log-ratio fits, `S` times $u$ and `Z` over $u$, ten settings each, both scores' statuses. Of 3,000 none fails; today one does. Six lose `supported`, all at 240 rows and units .01 to 100. Three of them drop a direction. In the other three fewer than 40 rows decide a risk of a rescaled score. It goes the other way more often: the five fits that drop a direction at unit 1 keep it in most other settings. At units from $10^{-12}$ to $10^{-4}$ and from $10^4$ to $10^{12}$, and at two levels, none fails and none loses its label. The slope moves by .001 to .07 of a standard error in the median and .42 at most.
- **Seed 4 at 240 rows**, which a separate calibration fit lost, keeps its seven intervals.
- **Narrow spread and high level** ([limits3.py](probes/third/limits3.py)): $1+10^{-8}B$, $1+10^{-12}B$, a stamp in nanoseconds with a spread of an hour or of .1 ms, and $1+32$ roundings of $B$ all give the slope of the plain score, .1077 (.0553), within .1%.
- **Rows of weight 0.** The first form of the trial put such rows at the centre. For a binary score that is a third value, it added a direction, and an ordinary weighted log-ratio fit stopped as singular. The second form repeated a weighted value there, and that row then counted several times in the singular values, so the order of the rows could set the rank. Now both arms of such a row are 0 in the span. Any value there, also 1e200, gives the same bits. Another order of the rows moves a result by at most 1.4e-8 of its standard error, by rounding in the decomposition, and does not change the rank. Today a zero-weight score of .5 or 1e18 stops the fit.
- **One score far larger than the other.** Two forms of the pair lost the interval of the smaller score: the second risk solved as the first less the pair (118 of 300 draws at 1e12), and three columns that are not divided by their size (2 of 300 at 1e4). T13 pins both.
- **The two limits** ([range.py](probes/third/range.py)): from 1e-29 to 9e29, with rows, clusters and replicate weights, slope and error agree with unit 1 to 1e-9. The bound of 30 comes from the degrees of freedom, which use the eighth power of a score.

### 2a.4 What ends the row?

"Ordinary" are the fits of [ordinary3.py](probes/third/ordinary3.py) and the pairs a constant apart of [sweep.py](probes/fourth/sweep.py), at unit 1. Any of these stops the build with no change:

- a supported interval of an ordinary fit is lost, or an ordinary fit fails that settles today;
- on the difference scale, an estimate or a standard error of an ordinary fit moves by more than 1e-6 of its standard error;
- on the log-ratio scale, an **estimate** of an ordinary fit does, **when both versions have the full span** (5 directions for one score, 8 for two, 6 for two a constant apart). Standard errors are reported beside it and stop nothing for the paired row, whose digits the row repairs. For the scores' own rows the same limit holds for them;
- a gated verdict of `score_assessment` moves in the probe of section 5.

Fits whose rank differs between the versions are counted and reported on their own, as in 2a.3. [sweep_compare.py](probes/fourth/sweep_compare.py) prints the three groups.

## 3. Code

1. **`EC`, new `_Axis` and `_axis(name, score, weights)`**, beside `_difference_columns` (`EC:2051`). It holds the raw score, $z$, $\bar s$, $d$ and $T$. The mean is the plain weighted mean. The deviations are divided by the largest before they are squared. It makes the first two refusals of section 1. Rows of weight 0 take the first weighted value in the raw score and in $z$, so no later square overflows. The refusal of a missing or infinite value (`EC:2491`) comes first, unchanged.
2. **The span.** In `_target_scores` (`EC:2129`) and in `solve` (`EC:2214`) the columns, of both arms, are 0 on rows of weight 0 before `span_basis` and `arm_span_basis`. Both functions stay as they are.
3. **`_log_ratio_numerators` (`EC:2056`)** takes axes, uses $z$ in the calibration columns and the centred, scaled pair for the risk, with one helper `_softplus_change(centre, step)`. `_alternate_log_ratio` (`EC:2177`) takes axes. The designs of the stopping rule (`EC:2212`) and the projections read $z$. The rule's value is that of the fitted line and does not change.
4. **The fallback (`EC:2249-2269`).** `rounds_from` records the widest rank of its rounds, and `full` is that. `_REDUCED_SPAN_BOUND` (`EC:2151`) becomes $3\cdot10^{-3}$, with the reason of section 2 in its comment. The rest stays: at most one direction a score, `scores_hold`. The reason `reduced_span` (`EC:2623`) reads `span["out_of_span"] > _SPAN_NEGLIGIBLE`, a new constant of $10^{-8}$. The span record keeps `reduced` as the count of dropped directions.
5. **`score_assessment` (`EC:2421`)** builds the axes before `EC:2497` and uses $\varphi_z$ at `EC:2520` and `EC:2559`. The two calls of `_score_block` (`EC:2527`, `EC:2565`) get $Tb$ and the curve times $T^\top$. The risk rows and their loadings read the raw score and do not change.
6. **The paired row (`EC:2581-2589`)** is built as in section 2 and kept as a small record `_PairLoading` (the two loadings, the plug-in term, the size). `_corrected_scores` (`EC:2788`) takes it as one more column, after the $3K$ of the scores, with its loading, a 1 on the diagonal of the Jacobian and a third column of the plug-in piece. All columns of that piece are divided by their largest value on rows of positive weight, and the loading is multiplied by it. `built` reads that column times the size, and the deciding vector is the unit vector times the size (`EC:2680-2691`), so that a combination with other rows keeps its unit. `_SilentScores.paired` reads the loading of the pair.
7. **The corrected record (`EC:2595`).** `Corrected` (`inference/_projection_leverage.py:1249`) gets a method that maps its coefficients: it returns the record with `curve @ R.T`, and `coefficient` then gives the row of $R$ in place of the unit vector (`:1297`). `keeping` (`:1263`) carries the map. $R$ is the identity for the risks and the pair and $T$ for each calibration. `design` stays as it is, so all rules on deciding rows read the same record.
8. **Checks that read a score.** The checks for equal scores (`EC:2492`, `study.py:7769`) and for a curve fitted on the same rows (`study.py:7588-7591`) compare the rows of positive weight. Today a value on an excluded row alone turns a refused copy of a fitted curve into an accepted one. The refusal of a missing or infinite value keeps reading every row.
9. **`_SilentScores.calibration` (`EC:3027`)** builds its design from the raw score. In $z$ the intercept would read both cells of a binary score, and lose its interval when only the other cell is constant.
10. **`_one_step_estimates` (`EC:2309`)**, the study's auxiliary, solves in $z$ and maps back.
11. **The lost difference.** After the size of the paired row is known (`EC:2581-2589`) and when `span["rank"] < span["columns"]`, a helper `_pair_lost` returns $\delta$ and $\tau$ of section 2. The constants are `_PAIR_OUTSIDE_BOUND` $=10^{-2}$ and `_PAIR_ERROR_BOUND` $=2\cdot10^{-2}$. The errors of $V$ and of the row are those that `make_estimate` gives for such a curve, by row or cluster, and `linearized_variance` with replicate weights. If one limit is passed, the call raises the `DataError` of section 1.

`_pooled_targeting.py`, the support tables and `_SilentScores.risk` are not edited. The trial patch has switches (`RISK`, `FALL`, `NEGLIGIBLE`, `MASK`) and a conversion of raw arrays in `_target_scores`; none goes into the change.

## 4. Tests

[test_score_units.py](probes/fourth/test_score_units.py) is a draft of all tests but T7 and T9. All 56 cases pass on the trial. [mutants.sh](probes/fourth/mutants.sh) puts 28 faults into it, one for each step of the design, and each fails at least one case. The build moves the tests into `tests/unit/test_score_assessment_tmle.py` and `test_score_silent_cells.py`.

| test | asks for | faults it catches |
| --- | --- | --- |
| T1 | the exact six-cell law with wrong outcome regressions: intercept and slope at six units from 1e-12 to 1e12, both scales | no spread, no intercept row in $T$ |
| T2 | difference scale, three values, rows and clusters: slope, error, curve, degrees of freedom, label, deciding vector, at six units, two levels and a nanosecond stamp; the line at the centre and its error at the units and at the level 1,000 | no centre; the curve or the deciding vector not mapped |
| T3 | log-ratio, exact law: rank 5 and one standard error, within .1%, at 1e-12, 1e-9, 1e-6 and 1e-2 | raw risk columns, the softplus difference by subtraction |
| T4 | rows of weight 0 with a score of .5, 1e18 or 1e200 change nothing, both scales; the order of the rows moves two scores 2e-6 apart by less than 1e-4 and leaves the rank; two scores that differ only there are refused | no mask, no fill |
| T5 | for each of the two scores: 16 spacings refused and 17 accepted, with the slope right on the difference scale; 1e30 accepted and the next double refused; a deviation just above and below 1e-30 | a limit of 8, a bound of 1e31 |
| T6 | two scores in reciprocal units | the two maps swapped |
| T7 | `test_the_unit_of_a_score_moves_no_label_of_its_calibration` (`test_score_silent_cells.py:260`) made strict: equal statuses at every unit | today's code, at 5e-11 and 1e10 |
| T8 | the substitution equals the one-step at the targeted fit (existing T8), also at 1e-10 and 1e10, and on the difference scale for $1+10^{-4}S$: slopes in the score's unit, risks over max(1, u²) on the difference scale and max(1, u) on the log scale, limit 1e-8 | item 10 left out. In raw coordinates the last case is off by .25, and the others pass |
| T9 | ordinary results: the first committed draw of each group of `score_assessment` gives its committed estimates to 1e-8 of a standard error, every parameter | anything that moves an ordinary fit |
| T10 | the paired row of ±uB at 1e-8, 1e-20 and 1e-29: point, error, variance of the deciding rows, their count and the label equal those at unit 1, both scales | the loss from separate scores, the curve as a difference, the deciding vector without its size |
| T11 | four draws of two scores a constant apart settle and read `supported` | the fallback from the last rank, a label by the count of directions |
| T12 | two binary scores of one split: rank 4, no failure, and the same line | |
| T13 | a score at 1e-12 or 1e12 leaves the three rows of the other as they are, difference scale; one log-ratio draw at 1e4 keeps the interval of the smaller score | the plug-in terms in two columns, or not divided by their size |
| T14 | draw 977 of the study's group `paired_crr_dr_4k` drops two directions and settles, `experimental` | the bound of the distance left at 1e-3 |
| T15 | two scores 1e-11 apart by a sign are refused on both scales; at 1e-8 the point and error are those at 1e-6, scaled. With less than 1% of the clever covariate lost, four more are refused: the lost part holds the noise (the law of `bounded.py`), the bias of a wrong regression, noise shared in clusters, and noise that is opposite in the two units of a stratum. A lost part whose residuals are 0 is refused by $\delta$ alone. One that changes nothing is kept, with the right error | no line on $\delta$; no line on $\tau$; $\tau$ without its mean, or without its error; errors by row in place of cluster; errors by unit in place of the replicate design |
| T16 | a copy of a fitted curve that differs from it only on rows of weight 0 is refused | the check on all rows |

`test_a_constant_cell_of_a_binary_score` already fails when item 9 reads $z$ (tried).

**Existing tests that change.** The 53 test modules that touch this code were run on the trial, 3,576 tests. These read an internal that changes or meet the new refusal. No threshold changes.

- Seven in `test_score_assessment_tmle.py` (T7 mutation c, T8 and T9 there) hand raw arrays to `_target_scores` and are adapted to pass axes. They pass when the trial converts the arrays itself.
- `test_the_score_loop_stops_on_the_calibrated_scores` (`test_projection_fold_rank.py:591`): its spy reads $z$, and its witness reads the coefficients mapped back. `test_the_calibration_of_a_score_moves_as_its_projection` (`test_projection_pull_factors.py:242`): it maps the reported coefficients to the design it saw.
- `test_t7_mutation_b...` (`test_score_assessment_tmle.py:536`) breaks the span on purpose and reads the wrong estimate. The new rule refuses that fit, so the test switches the rule off. `test_a_paired_row_of_two_scores_that_nearly_agree` (`test_score_silent_cells.py:158`) expects the refusal at a distance of 1e-10 on the log-ratio scale.
- `test_each_curve_is_the_explicit_correction` (`test_score_silent_cells.py:141`) asserts that the deciding vector of the pair is the difference of two others. The pair now has a column of its own, so it asserts that this combination has the same count of deciding rows.

The adaptations of all but the first group are in the trial patch. After the last change of the trial the four modules named here were run again: 286 tests pass.

## 5. Studies

No study is new. The estimator is the same one in better coordinates, and T1 and T2 pin that.

**`score_assessment`.** All 32,400 registered draws of its three log-ratio groups were refitted with the trial, and 11,000 of its six difference-scale groups ([replay.py](probes/fourth/replay.py)). Each of the 229,000 rows is matched to its committed row by property, cell and replication. The comparison ([replay_gates.py](probes/fourth/replay_gates.py)) builds the set of draws from the declared groups and caps. It stops when a draw is missing or failed, and when the rows are not exactly the committed rows of those draws, so no committed value can stand in for a missing one. The study's own code then computes every verdict on the replaced rows, coverage and rejections included. **No fit fails, and none of the 49 cells changes a verdict.** The committed standard errors are older than two corrections of the interval, which `tests/canonical/recorded-before.md` records. So the largest change of a coverage, .005, is theirs: the fits that the trial moves change no coverage against today's code (below), and 360 other draws agree with it to 5e-10. The largest change of a standardized bias is .0001.

| group | draws refitted | full span: largest move of an estimate against the committed one, in SE | fits that drop a direction, new and committed |
| --- | ---: | ---: | ---: |
| `single_crr_4k` | 15,200 of 15,200 | 3e-9 | 27, 27 |
| `paired_crr_4k` | 15,200 of 15,200 | 4e-9 | 49, 49 |
| `paired_crr_dr_4k` | 2,000 of 2,000 | see below | 155, 155 |
| the six difference-scale groups | 2,000 each, 1,000 of `power_cont_2k` | 7e-11 | 0, 0 |

234 log-ratio fits drop a direction or differ from the committed estimate by more than 1e-7. All 234 were refitted with today's code too. Trial and today differ by at most .046 of a standard error, by more than .01 in four fits, and no interval changes whether it covers. A few of these draws of `paired_crr_dr_4k` differ from the *committed* estimate by up to .31, with today's code as with the trial. Their rounds stop at another point since the study was recorded. The probe behind the ledger row (3,600 intervals) saw no estimate move, and the build corrects that sentence.

The first replay found one fit that settled in the study and failed in the trial, draw 977. It led to the bound of section 2, and T14 keeps it. The refitted draw is in the compared set. No other draw depends on the bound: [bound_draws.py](probes/fourth/bound_draws.py).

**The rule on the lost difference changes no registered draw.** It reads only fits that dropped a direction. Of the 17,200 paired log-ratio draws 204 did, and no difference-scale draw. All 204 pass ([pair_draws.py](probes/fourth/pair_draws.py)): $\delta$ is at most 1.9e-3 and $\tau$ at most 8.9e-3, .0015 at the 99th percentile. So the replay above, made before $\tau$ was added, holds for this revision.

| study | class | judgement |
| --- | --- | --- |
| `score_assessment` | stands | the replay above. Extend its row in `tests/canonical/recorded-before.md` and its **Recorded before** note |
| `score_assessment_compositions`, `conditional_projection`, `working_model_few_events`, `replicate_thin_projections` | unaffected | difference scale only, or no score; moves by rounding, 7e-11 at most in the groups above |

**This judgement is for the trial.** Before the pull request the build repeats the replay on its own code: all 32,400 log-ratio draws and 1,000 of each difference-scale group, 3 CPU-hours. It uses the strict comparison, and stops the row if a fit fails or a verdict changes.

## 6. Plots and assessment

Nothing is added: no estimator, engine, target, option, result class, support key or label. `ScoreAssessment` has no plot of its own, and its summary and frame print the same fields. The capability sweep and the plot matrix do not change. Refutation, validation and sensitivity operations read no score assessment.

The span record keeps its keys. `rank`, `out_of_span` and `reduced` are now read on the centred and scaled columns.

## 7. Docs

- `docs/technical-reference/conditional-effects.md`
  - "The TMLE" (`:411-427`): the coordinate, the centred risk columns, and that the difference scale is equal in every unit while a log-ratio score in another unit is another score with another risk. An intercept far from the scores is an extrapolation, so its interval is wide. For a score whose level is more than about 100,000 times its spread, the variance of the line cannot be computed from the reported covariance: subtract a constant from the score first.
  - `:446-448`, on `compare=`: the two fits have the same influence curve when both nuisances converge, not always.
  - The paragraph on collinear directions: the fallback, the 1e-8 rule of the label, and $3\cdot10^{-3}$ in place of $10^{-3}$ (`:429`).
  - `:489-490`: with a known mechanism any outcome regression will do for the risks and for the difference scale. The interval of a log-ratio calibration also needs the regressions to converge, because its Jacobian reads them. With wrong ones its coverage can be far too low, at any unit.
  - Refusals (`:1054-1055`): the five rows of section 1.
- The docstrings of `_alternate_log_ratio`, of `score_assessment` (`EC:2449-2450`: the same influence curve only when both nuisances converge; "Raises") and of `assess_score` in `study.py` ("Raises").
- `docs/technical-reference/method-evidence/score-assessment.md`: the **Recorded before** note.
- No roadmap entry exists for this row.

Then `python -m tests.docs_impact --worktree` and `nox -s docs`.

## 8. Order of work

1. X345 has merged. X334 does not touch these files.
2. The code of section 3 with T1 to T16, then the replay of section 5 and the comparison of 2a.3 on the final code.
3. The docs, the ledger row, the independent review of the finished change, the pull request.

## 9. Open questions

None that holds the build. Choices a reviewer may attack:

- **1e-8 as the limit of a harmless dropped direction.** Section 2 gives the bound. Any limit below 7e-8 gives the ordinary fits the same labels. For two scores a constant apart it decides from which offset on a dropped direction is reported.
- **The two limits of a lost difference.** Section 2 derives $\tau\le.02$ from the coverage that it can cost, about .0023 for a normal estimate. The draws of the study stay a factor of 2 below it, and of 5 below the line on $\delta$. A looser $\tau$ of .05 would cost about .006.
- **16 roundings as the limit of a constant score.** Below it each value may be off by a sixteenth of the whole spread or more. A larger noise passes and gets an honest, very wide interval in units of 1.
- **No label for extreme units on the log-ratio scale.** The study measured scores of ordinary size. Under the documented condition the simulations of 2a.1 give .948 to .951 at every unit, so no reason for a label was found.
