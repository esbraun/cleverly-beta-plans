# X158 · Excluded pilot and planning calculations

The [pilot](runs/R-dose/pilot.jsonl) at plans 7956b9081a8211ce0807d8f1ace4e8edd73caeee
and library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e completed all 56
attempts. The [read-only verifier](probes/R/dose_check.py) read all 73
records, including eight truth and eight timing records. Its
[output](runs/R-dose/check.jsonl) at 0d419b232bf shows no alerts. All
pilot draws remain excluded. This checks wiring, controls and capacity.
The two historical statistical findings remain open.

## Wiring

All 350 point estimates issued an interval. The 56 MSM coefficients were
experimental. Of the 294 curve pairs, 198 were supported and 96 experimental.
All 96 downgrades had node Kish below 60. The smallest observed window had
73 rows. The independent window counts matched, but none directly exercised
the window-only guard. The counts in warnings matched the downgrades.
These experimental intervals still issued with low_dose_support_plugin.
Their reasons reproduce [R-104](R-dose-status.md). No coverage rate was
computed in the pilot.

| Curve | Supported / issued | Supported at dose 4 for h = 0.8 and 1.2 | Median density error | Largest relative Kish discrepancy |
| --- | ---: | --- | ---: | ---: |
| alarm-a-2000 | 28/56 | 0/7 and 0/7 | 0.607% | 1.12e-15 or less |
| alarm-a-4000 | 37/56 | 6/7 and 3/7 | 0.060% | 1.00e-15 or less |
| contrast | 98/126 | Dose 4 absent. All three primary pairs supported throughout. | 0.117% | 1.12e-15 or less |
| milder | 35/56 | 5/7 and 2/7 | 0.352% | 1.89e-15 or less |

Dropping inverse density changed at least one point by over 0.006 on
every curve fit. Multiplying the density by 1.5 tripped the independent
check on all 28. Observed and node Q discrepancies were at most 2.23e-16
and public re-target discrepancies at most 1.67e-16. At the alarm-a-2000
interior pair the median absolute difference in paired SE units was
0.01252, increasing to 0.65031 without the residual and 1.28617 on sign
reversal. Quadrature doubling changed the independent truths by at most
9.44e-15. All MSM grids shared integral intercept 0.6624357994240341 and
slope −0.09769712365700535. The original coarse trapezoid slope differed
by 0.00802503669.

## Exact planning checks

For a single primary comparison let m count issued supported intervals.
The [main declaration](briefs/R-dose-main.md) uses the upper two-sided 99%
Clopper–Pearson endpoint U. The verifier inverted binomial tails and
checked both integer neighbors using beta quantiles for each m from 500
to 16,000. Under independent identically distributed attempts, conditional
on m, the hit count is binomial with the conditional coverage p.

| m | Clear through | Request confirmation at | Illustrative fresh m | Fresh clear through | Fresh near region |
| ---: | ---: | --- | ---: | ---: | --- |
| 500 | 459 | 460–462 | 2,000 | 1,869 | 1,870–1,878 |
| 3,000 | 2,811 | 2,812–2,824 | 12,000 | 11,312 | 11,313–11,362 |
| 4,000 | 3,754 | 3,755–3,771 | 16,000 | 15,094 | 15,095–15,161 |

The fresh run always uses 16,000 **attempts**. Its eligible m can vary.
Below are exact binomial planning probabilities rounded for display at
fixed m and 4m. The final screen probability is direct plus trigger times
fresh direct, **before** control and validity gates. These are per-comparison
operating characteristics, with no joint claim across dependent pairs.
They model repeated draws from the law. Historical seeds selected on earlier
versions only speak to recurrence on those inputs.

| m | Assumed p | Direct | Trigger | Fresh direct given trigger | Final screen |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 500 | .897 | .9510 | .0326 | 1.0000 | .9835 |
| 500 | .930 | .1669 | .1565 | .7964 | .2915 |
| 500 | .940 | .0281 | .0543 | .1613 | .0369 |
| 500 | .950 | .00155 | .00612 | .00131 | .00155 |
| 3,000 | .897 | 1.0000 | <.0001 | 1.0000 | 1.0000 |
| 3,000 | .930 | .9398 | .0544 | 1.0000 | .9942 |
| 3,000 | .940 | .2547 | .3769 | .8948 | .5919 |
| 3,000 | .950 | .00091 | .01719 | .00016 | .00091 |
| 4,000 | .897 | 1.0000 | <.0001 | 1.0000 | 1.0000 |
| 4,000 | .930 | .9851 | .0144 | 1.0000 | .9995 |
| 4,000 | .940 | .3540 | .4229 | .9661 | .7625 |
| 4,000 | .950 | .00068 | .02028 | .00009 | .00068 |

At eligibility 0.125, the probability of obtaining at least 500 eligible
observations on 4,000 attempts is only .50715. Integrating both stages
over binomial eligibility gives final screen probability .49991 at
p = .897 and .15284 at .93. At eligibility .75 and p = .93 the analogous
probability is .99422. Thus 500 is a minimum for interpretation, with
limited sensitivity to small misses. No top-ups or pooling across pairs.
See all 27 scenarios in the output. The field final_if_loss20 models the
hypothetical independent loss of 20% of hits when narrowing intervals.
Actual controls use the observed paired hits. The field fresh_inconclusive
counts only the near region, excluding small samples and control failures.

## Capacity

The [worker](runs/wave-dose-pilot.txt) had eight CPUs, 31 GiB reported
RAM, Debian 12, Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4, SciPy
1.18.1, pandas 3.1.1 and scikit-learn 1.9.1. The [timer](runs/R-dose/pilot.time)
recorded 183.96 s elapsed. Largest individual process high-water mark
711,588 KiB. No aggregate peak claim.

| Cell | Seven-draw wall s | Slowest attempt s | Initial planning budget s | Conditional 4R budget s |
| --- | ---: | ---: | ---: | ---: |
| coarse | 33.21 | 24.38 | 636 historical + 2,120 fresh | — |
| wrong | 32.51 | 23.71 | 630 + 2,100 | — |
| fine | 33.70 | 24.92 | 535 + 2,140 | — |
| uneven | 32.37 | 23.60 | 2,100 fresh | — |
| alarm-a-2000 | 10.51 | 1.85 | 2,982 | 11,714 |
| alarm-a-4000 | 13.61 | 4.86 | 5,556 | 22,001 |
| contrast | 11.34 | 2.45 | 3,497 | 13,772 |
| milder | 10.77 | 1.97 | 3,077 | 12,095 |

All budgets are extrapolations. The verifier used independent blocks of
7 MSM or 210 curve attempts with 50% runtime reserve, 9 s startup and
60 s transfer allowance per block. This gives 10,261 s MSM, 15,112 s
curve, and at most 59,582 s additional if all four curve cells trigger.
The [worker plan](briefs/R-dose-worker.md) batches commands and checkpoints
more frequently inside them. Allow separately for provisioning, validation,
summaries and any recovery. No launch or confirmation is authorized here.
