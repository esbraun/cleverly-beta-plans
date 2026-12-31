# X403 reproduction

At tmle 65054849c4e3a314496f4161411c34eb5f405296, run probes/reproduce.py with tmle/src and tmle first on PYTHONPATH.
It uses tests/unit/test_few_folds.py:49–91. Binary TMLE, five folds, R=3, draw 0
prints `ParameterEstimate(ate=0.060, 95% CI [-0.063, 0.180], binary only, n=240)`.
p=0.3391503. The support record names T05.binary, the solo fit T02.binary.
At two folds draw 0 gives 0.06324146, CI [-0.06364581, 0.18723808],
p=0.3296644, experimental. The report gives 0.04949619. Solo refused.
Only OutcomeTailWarning in both repeated TMLE fits. No warning about one split.
