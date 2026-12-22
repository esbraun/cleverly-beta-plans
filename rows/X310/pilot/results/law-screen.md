# Finite-law screen, 2026-12-22

`x310_law_screen.py --draws 500`: share of fits that withhold the SE, first / second estimand.
Nothing else was read. 100-draw screens of (1, 1), (0.8, 0.6) and (0.6, 0.6) all failed the 1% rule.

| lam, kap | estimator | k10 | k5 | k2 |
| --- | --- | --- | --- | --- |
| 0.6, 0.4 | ltmle | 0.0% / 0.0% | 0.2% / 0.2% | 1.9% / 2.3% |
| 0.6, 0.4 | sdr | 0.0% / 0.0% | 0.0% / 0.0% | 1.9% / 2.3% |
| 0.6, 0.4 | ipsi | 0.0% / 0.0% | 0.0% / 0.0% | 0.6% / 0.7% |
| 0.4, 0.4 | ltmle | 0.0% / 0.0% | 0.0% / 0.0% | 0.3% / 0.3% |
| 0.4, 0.4 | sdr | 0.0% / 0.0% | 0.0% / 0.0% | 0.7% / 0.7% |
| 0.4, 0.4 | ipsi | 0.0% / 0.0% | 0.0% / 0.0% | 0.1% / 0.1% |
| 0.4, 0.2 | ltmle | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.1% |
| 0.4, 0.2 | sdr | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% |
| 0.4, 0.2 | ipsi | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% |

Chosen: **(0.4, 0.4)**, the least supported candidate within 1% at every K.
