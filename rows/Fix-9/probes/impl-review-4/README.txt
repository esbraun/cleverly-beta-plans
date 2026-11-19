Probes for impl-review-4.md (commit 2a18f1e2). Run from a `git archive 2a18f1e2` copy with
PYTHONPATH=<copy>/src:<copy> and the repository .venv python. Every probe uses the generic
logistic classifier of tests/unit/test_classifier_policy_steps.py (Logit, OmitLogit), n = 2,000,
5 folds. Outputs (as run on 2026-11-15):

w11b_numbers.py  (r_n, r0) at the W11b held-out maximum, draws 0-9
  shipped [(7.879, 7.366), (12.008, 8.983), (13.307, 12.174), (6.492, 5.402), (13.262, 10.554), (7.674, 6.495), (9.176, 8.281), (13.346, 10.917), (5.786, 5.229), (5.777, 5.733)]
  mutated [(0.038, 7.366), (17.162, 8.983), (0.005, 12.174), (0.019, 5.402), (0.093, 10.554), (10.786, 6.495), (0.001, 8.281), (0.007, 10.917), (0.001, 5.229), (0.044, 5.733)]

t_undeclared.py  law T, Shift(1, cap=4.5), support NOT declared, 10 draws
  shipped   RMSE median 0.1520 mean 0.1539  bottom bias median +0.2383
  parent    RMSE median 0.1121 mean 0.1179  bottom bias median +0.0000
  declared  RMSE median 0.1117 mean 0.1172  bottom bias median +0.0000
  omit      RMSE median 0.1752 mean 0.1760  bottom bias median +0.2223

exp_dose.py  A|W ~ Exp(1 + 0.5 W) >= 0, Shift(0.5) uncapped, no declared support, 10 draws
  shipped   RMSE med 3.6771  mean ratio on a<0.5 (truth 0) 0.517
  parent    RMSE med 0.0719  mean ratio on a<0.5 (truth 0) 0.001
  declared  RMSE med 0.0412  mean ratio on a<0.5 (truth 0) 0.000   (Support(0, inf))
  omit      RMSE med 3.6771  mean ratio on a<0.5 (truth 0) 0.517

rules3.py 20  (fresh seeds 777000+) shipped / parent / lower-only / omit
  G     shipped med 0.0448 mean 0.0456 worst|e| 0.97  parent med 0.0463 mean 0.0702 worst|e| 11.57  lower med 0.0458 mean 0.0474 worst|e| 0.98  omit = shipped
  T_und shipped med 0.1359 mean 0.1418  parent med 0.0974 mean 0.1058  lower = parent  omit med 0.1706
  S     shipped med 0.7852 mean 1.3186  parent med 0.8907 mean 1.5527  lower ~ shipped
  C     shipped med 112.03 mean 135.55  parent med 74.60 mean 117.31  lower med 107.20 mean 129.23 (logistic is badly misspecified on C)
  Gcap  shipped med 0.1470  parent med 0.1461  lower med 0.1461  omit med 0.6602

onesided.py  one-sided observed bound (a side is used only if a training row's image falls beyond it)
  W11b r_n/r0 shipped  [1.07, 1.337, 1.093, 1.202, 1.257]
  W11b r_n/r0 parent   [0.005, 1.91, 0.0, 0.003, 0.009]
  W11b r_n/r0 onesided [1.053, 1.339, 1.042, 1.168, 1.235]
  G     shipped med 0.0497 mean 0.0534  parent med 0.0484 mean 0.0539  onesided med 0.0484 mean 0.0539
  Gneg  shipped med 0.0483 mean 0.0533  parent med 0.0554 mean 0.0781  onesided med 0.0477 mean 0.0533
  T_und shipped med 0.1383 mean 0.1477  parent med 0.0962 mean 0.1044  onesided med 0.0962 mean 0.1044
  S     shipped med 1.5530 mean 2.3064  parent med 1.8752 mean 2.7987  onesided med 1.5545 mean 2.3072
  Exp   shipped med 3.6771 mean 4.6610  parent med 0.0719 mean 0.0737  onesided med 0.0666 mean 0.0690

W11a mutation ratios (mutated / shipped median), with the stale helper and with the helper
corrected to +-inf when bounds is None: image Gcap 3.378 / 3.378; identity T 1.646, Gcap 1.818 /
1.819, Bp2 1.954; support T 1.450; rev3 Gcap 3.345, Bp2 1.797.

New tests against the parent source (tests from 2a18f1e2, src from 9debbd19): 4 fail, as they
should: W11b support-term-true, W11b held-out maximum (draw 0: 0.038 vs 7.37), W11d continuous,
T-A5 classifier.
