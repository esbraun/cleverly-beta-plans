# X392 checkpoints at e49b9c952b3026de6be2016a69c40fd1f954fa05

1. Reproduced 2026-12-30. [Public fit](probes/reproduce.py) and [output](probes/reproduce.txt).
   Slope 1.965456, SE .038742, 95% interval [1.88952,2.04139], experimental, binary outcome warning only.
   Before the risk update the ratio is .612802, normal coverage .770285. By symmetry the cross term is zero.
   The cross product kills both the constant and score-weighted residual moments and
   the calibration equation holds cellwise. This suffices for the projection. The shared risk update moves the assessment slightly (step 4).
2. [Ordinary fits](probes/ordinary.txt) from [this design](probes/ordinary.py).
   All 120 log fits use the plug-in. 60/120 have declared probabilities (balanced by construction),
   including 30 assessments and 30 projections. All give experimental intervals here.
   No usage prevalence inferred. Retain S4 per scope, conditional-effects.md:1129-1143,1239-1244
   and _support_families/_projection.py:122-141. Estimated probabilities already require both limits.
   The unit and paired-risk decisions stay with X381.
