# R0 harness cell X169-ctmle-R0-probe

Spec: specs/R0-probe-30min.json. Route: x169_route.py (SurvivalCTMLE, study route, 10 outer folds,
default horizons). Run at cleverly-tmle 4b50873d on a 4-core cloud container, 2026-12-10.

| field | value |
| --- | --- |
| status | timed_out (1800 s budget, exit -9) |
| last stage | fit0 (first fit, unfinished at 1790.5 s) |
| stages before fit | import 1.8 s, data 6.1 s, build 0.7 s, plan 1.0 s |
| learner calls | 600, all in the first 20 s of fit0 (L0Classifier on 90,000 x 101) |
| after learner calls | 29.6 min in the greedy selection of outer fold 1, no learner calls |
| peak RSS | 2.33 GB (fit0); baseline after plan 0.50 GB |
| design / frame bytes | 81 MB / 61 MB |
| law | discrete_survival, n 100,000, p 100, 20 intervals, moderate overlap, seed 0 |

What it shows: the default fit does not finish one outer fold of selection in 30 min at R0, in line with
X169-F1's 7.9 d (pairs) to 9.6 d (solves) estimate. The 2.33 GB peak comes from the stage the selection
reached, which fits smaller g2 stacks than the full-fold path at the last horizon, so it tests neither
X169-F2's 5.2 GB single-fit figure nor its 4.7 GB 10-fold figure.
Raw record stayed in scratch and was deleted.
