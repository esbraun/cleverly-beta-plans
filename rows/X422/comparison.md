# X422 comparison, rev 2

The independent comparison supersedes the earlier decision rule. With scaled
directions and a cap of 200 rounds, 12 designs used 500 fresh pairs each
(250 at n = 5,000). Neither method consistently wins on error. With weak
overlap and estimated probabilities, centring increases bias. At n = 200
RMSE falls from .413 to .395 while bias rises from .139 to .191. At
n = 1,000 RMSE rises from .214 to .225 and bias from .044 to .070.
Centring takes more rounds. With good overlap at n = 200, 31 versus 161
declared and 13 versus 104 estimated fits passed 20 rounds out of 500.
Coverage differed by at most .02 in these comparisons.

The ordinary failures came from the inner absolute tolerance of 1e-12
against a relative outer criterion. Scaling eliminated all four centred
misses in 160 CN draws. Weak-overlap misses remained for both methods.
X429 owns the solver. Joint calibration showed no consistent error gain
either. Keep the shipped values and document the choice of origin.
See independent-plan-review.md and independent-review/{pairs,inner_tolerance,joint}.py.

## Earlier descriptive screen, superseded

Compare B (BASE
iteration) with C (subtract pooled observed weighted Y mean before reduced
least squares and tilt, restore once per mean). No joint calibration.
Use the previous retry limit 1000 for both, well beyond the observed 25,
same relative tolerance 1e-10. Record crossings of 20, final failures,
new failures among B solves and CPU seconds inside each loop, including
a separate clock for rounds beyond 20. No tolerance relaxation.

32 unshifted pairs per design. These describe and do not calibrate.
Reuse draws, weights, initial mechanisms, bounds, reduced model and stopping
rule. Refit on each updated design. In-sample linear regression with intercept
on g throughout, including numeric indicators, isolates the change of origin.
Test laws, not the full registered learner or split configurations.
Use the canonical adaptive_iptw samplers and truths at 600 units, CL units
are clusters. PD, WT, CL, ST and P declared ATE, P also estimated.
VL0 and VL1 estimated treated mean. M and C l3 estimated low-arm mean,
C l1 and MA estimated ATE, CN observed course, RM deterministic d.
Use estimated logistic event probabilities on baseline features (saturate
finite W), including observation when needed. ST marginal contrast.
Witness ATE at (n,o)=(200,.5),(200,2),(1000,.5),(1000,2),(5000,2)
both declared and estimated. Declared bounds 1e-8 to 1−1e-8, estimated auto.
Use fresh integer seeds 7422937180000 + 10000*design + replicate,
designs numbered from 1, replicates from 1. Never use study key builders.

Report RMSE against truth and, where declared, absolute difference of
mean curve SE and empirical SD (ddof 1) divided by that method's SD.
Use cluster sums for CL. Include capped iterates, count exceptions and
unsolved pairs separately. Investigate if C RMSE exceeds 1.10 times B or
C SE error exceeds B by 0.10 SD. Inspect paired squared losses, outliers,
bounds and scores. Recheck flagged designs on 128 fresh pairs starting at
replicate 101. Report both blocks.
