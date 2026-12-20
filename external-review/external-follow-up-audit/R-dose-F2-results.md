# R · X158-F2 continuous-dose MSM regression

**Recommendation — close the regression check with no new EFA finding.** The
coarse grid no longer shows the old large SE shortfall. Moving its interior
breakpoint from 2.5 to 1.55 left both coefficients and their SEs stable
on the paired draws. All the intervals issued with an **experimental**
label. These results give no coverage verdict or basis for upgrading it.

| Earlier ID | Still reproduces? | Close variant fails? | EFA ID |
| --- | --- | --- | --- |
| [X158-F2](../library-audit-2026-12-06/findings/X158-F2.md) | No recurrence on the original inputs or fresh spread and bias screens. | No. Neither uneven nor fine triggered a paired inspection. | — |

## What was tested

At 4e57880a the plug-in used a trapezoid sum on the requested grid while
the observed-dose score targeted an integral. On the original coarse oracle
run the empirical SD and mean SE were 0.046 and 0.026 for the intercept,
0.019 and 0.0105 for the slope. Bias against the integral was −6.0 and
+5.3 MCSE respectively. The wrong-Q run also had small SEs relative to SD.
The old fine grid largely removed that discrepancy.

On the [pinned implementation's definition](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/msm-projections.md#L48-L85),
interior doses are quadrature breakpoints. The uniform identity-link
linear projection over [1.5, 3.5] has the same target on every grid.
The [independent calculation](probes/R/dose.py) integrates over both W2
values, normal W1 and continuous dose, with the [driver](probes/R/dose_main.py)
checking orders 80 and 160 to absolute discrepancy below 1e−10.
The old trapezoid projections are included to show how the old target
would move. Only the integral enters the bias decision.

| Projection | Intercept | Slope |
| --- | ---: | ---: |
| Integral | 0.6624357994 | −0.0976971237 |
| Coarse or wrong trapezoid | 0.6371870926 | −0.0896720870 |
| Fine trapezoid | 0.6623382942 | −0.0976632339 |
| Uneven trapezoid | 0.6285634994 | −0.0920713754 |

The [declaration](briefs/R-dose-main.md) and [worker addendum](briefs/R-dose-worker.md)
govern this read. Each fit used 8,000 rows, a binary outcome, five folds
and the historical sieve hazard learner. Coarse used (1.5, 2.5, 3.5),
fine used 41 equally spaced doses and uneven used (1.5, 1.55, 3.5).
All three used oracle Q. Wrong changed only the coarse fit's outcome
regression to a linear logit omitting the sine term. The [source record](R-dose.md)
describes the archived sampler, including clipping outside the integration
window, and the unavailable exact decimal formatting of the historical
fine grid.

The 113 historical attempts and 560 fresh attempts all fit, with both
coefficients issued and experimental in every fit. All seven summaries
show zero errors, refusals, warned fits and review flags. No replacement
draws, pilot observations or pooling across stages enter the read.
Cells share data and fit seeds within stage. Fresh evidence comprises
140 paired draws across four cells.

## Historical witnesses

Data seed 5000+i and fit seed i, starting at i = 0. The ratio is mean
reported SE divided by population SD, matching p06. Bias is mean estimate
minus integral truth. Its MCSE uses sample SD divided by √R.

| Cell | Term | R | Population SD | Mean SE | Ratio | Bias (MCSE) | Max deletion change in sample ratio |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Coarse](runs/R-dose-history/logs/rmain-dose-history-a/coarse-summary.jsonl) | Intercept | 42 | .038046 | .039685 | 1.0431 | −.014119 (.005942) | .12104 |
| Coarse | Slope | 42 | .015644 | .016356 | 1.0455 | +.005787 (.002443) | .10542 |
| [Wrong](runs/R-dose-history/logs/rmain-dose-history-a/wrong-summary.jsonl) | Intercept | 42 | .038299 | .039934 | 1.0427 | −.013270 (.005981) | .11691 |
| Wrong | Slope | 42 | .015756 | .016465 | 1.0450 | +.005410 (.002461) | .10096 |
| [Fine](runs/R-dose-history/logs/rmain-dose-history-a/fine-summary.jsonl) | Intercept | 29 | .040135 | .039030 | .9725 | −.012713 (.007585) | .15052 |
| Fine | Slope | 29 | .016043 | .015997 | .9971 | +.005410 (.003032) | .14475 |

These selected seeds are descriptive only. Every historical sample ratio
had a maximum leave-one-out change above .10, which would block a fresh
spread decision. The different coarse and fine row totals also prevent
using their marginal summaries to judge grid sensitivity. The paired
comparison below uses the first 29 common seeds.

## Fresh spread and bias decisions

Data seed 8160000+i and fit seed 8161000+i, i = 0 through 139. Let s be
sample SD, q the mean reported SE divided by s and J the paired delete-one
jackknife MCSE of q. The [frozen readout](probes/R/dose_stats.py) flags
q + 3J < .80 and separately flags absolute bias above 3.5 times s/√140.
The three oracle rows agree at the displayed precision for each term.

| Cell | Term | s | Mean SE | q (J) | Max deletion change | Bias (MCSE) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [Coarse](runs/R-dose-fresh/logs/rmain-dose-fresh-a/coarse-summary.jsonl), [fine](runs/R-dose-fresh/logs/rmain-dose-fresh-a/fine-summary.jsonl), [uneven](runs/R-dose-fresh/logs/rmain-dose-fresh-a/uneven-summary.jsonl) | Intercept | .036872 | .039253 | 1.0646 (.0702) | .02919 | −.004304 (.003116) |
| Coarse, fine, uneven | Slope | .014770 | .016122 | 1.0915 (.0693) | .02513 | +.001633 (.001248) |
| [Wrong](runs/R-dose-fresh/logs/rmain-dose-fresh-a/wrong-summary.jsonl) | Intercept | .036776 | .039421 | 1.0719 (.0709) | .02969 | −.003822 (.003108) |
| Wrong | Slope | .014728 | .016186 | 1.0990 (.0699) | .02560 | +.001424 (.001245) |

All eight spread flags and all eight bias flags were false. Every quarter-SE
control tripped the spread screen and every +2s shift tripped the bias
screen. All SDs, deletion SDs and jackknife MCSEs were positive, no
deletion vector was flagged as degenerate, and the largest change in q
was .02969 against .10. No fresh decision is withheld. Mean SE exceeded
empirical SD in each cell. The one-sided screen targets a severe shortfall
and leaves smaller errors and overestimation unresolved. Bias under wrong
Q alone could not isolate a quadrature defect.

## Paired grid checks

Each entry is the mean of (changed grid − coarse) divided per draw by
the corresponding coarse SE, with sample SD/√R in parentheses. Both
point and SE comparisons use that denominator. The final column is the
largest absolute individual difference across those two comparisons.
The [history fine](runs/R-dose-history/logs/rmain-dose-history-a/fine-summary.jsonl)
and [fresh uneven](runs/R-dose-fresh/logs/rmain-dose-fresh-a/uneven-summary.jsonl)
summaries contain the paired records.

| Stage and changed grid | Term | Pairs | Point difference (MCSE) | SE difference (MCSE) | Max absolute |
| --- | --- | ---: | ---: | ---: | ---: |
| History fine | Intercept | 29 | +9.95e−11 (4.63e−11) | +7.86e−12 (3.24e−12) | 6.31e−10 |
| History fine | Slope | 29 | −9.51e−11 (4.39e−11) | +7.40e−12 (3.02e−12) | 6.00e−10 |
| Fresh fine | Intercept | 140 | −5.40e−11 (2.33e−11) | −4.14e−12 (1.64e−12) | 8.96e−10 |
| Fresh fine | Slope | 140 | +5.14e−11 (2.21e−11) | −3.86e−12 (1.54e−12) | 8.56e−10 |
| Fresh uneven | Intercept | 140 | −1.09e−11 (6.14e−12) | −5.88e−13 (4.63e−13) | 2.11e−10 |
| Fresh uneven | Slope | 140 | +1.00e−11 (5.85e−12) | −5.32e−13 (4.35e−13) | 1.97e−10 |

No draw exceeded the .01 SE inspection line. Adding .10 coarse SE to
the changed point or SE separately crossed it on every matched draw
for each term. No convergence warnings required investigation.

## Limits and provenance

The [T16 rows](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L596-L654)
describe stratified fits with a different calibration design. This
unstratified replay cannot validate those rows, establish equivalence,
separate the effects of all intervening estimator changes or extend to
declared mixed measures. The wider five-dose smoke, F6 curve intervals
and any confirmation decisions for them are outside this read. No F2
coverage assessment or further run is called for.

Read on 2026-12-19 from the verified summaries through plans bdfe3f4f93d.
Execution plans 9cd9868c5b4e270359dd25323c74a84317434d9c and library
e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. Both [history](runs/wave-rmain-dose-history-a.txt)
and [fresh](runs/wave-rmain-dose-fresh-a.txt) used Debian 12 x86_64,
8 vCPUs, 31 GiB reported RAM, seven workers, one native thread each,
Python 3.13.18, source cleverly 0.2.11, NumPy 2.5.4, SciPy 1.18.1,
pandas 3.1.1 and scikit-learn 1.9.1. No wheel comparison or rerun.
