# X361 measurements

Run from this directory on 32bbb9355048814c6404222b74656a0e146ff5b7 with tmle/src then tmle on PYTHONPATH and one numerical thread. CSV files use LF. Counts refer to designed draws, never a claim about usage.

## 1. Reproduction

`python reproduce.py` writes repro.csv. Law two, continuous, n=1000, truth 1, paired seeds 36100 through 36299. Default guards and actual pointwise intervals.

| reduction | covered | mean SE / sample SD | passed score check | experimental | no warning |
| --- | --- | --- | --- | --- | --- |
| tree | 141/200 | 0.522 | 200 | 200 | 200 |
| cubic | 191/200 | 1.126 | 199 | 200 | 200 |

Seed 36100 gives 0.62213 [0.37698, 0.87027] against 0.76376 [0.56184, 0.96330]. Both miss. The finding reproduces.

The 0.1074 vs 0.0902 comparison is law two continuous, cubic, Q vs both guards in X359 evidence results.txt:75–76 ([closing note](../../../archive/closed/2026-12-30-X359.md)). The registered D06 comparison uses linear residual regressions, tests/studies/canonical_known_mechanism_drtmle.py:174–186. Distinguish spread from interval width and the two laws.

## 2. Frequency screen

First 40 common binary draws 50100–50139 from screen.py (known and residual), default guards. All 160 ATEs have intervals. The warning category is FutureWarning throughout. Counts by support (covered / shown) are tree 25/40 experimental, cubic 35/36 supported and 4/4 experimental, s100 30/36 supported and 3/4 experimental, r100 22/34 supported and 3/6 experimental. All supported scores pass. s100 changes Q_r alone, r100 g_r2 alone, each from cubic to a quantile spline with 100 constant pieces. This is an S1 signal. Confirm on disjoint draws. The 120/160 fits using flexible reductions here reflect the deliberately balanced screen.

Residual-slot pilot complete. `python screen.py residual 120 50100 known r100`. Among supported intervals the hits are 75/110 for ey0, 49/113 for ey1 and 57/105 for ATE. All pass score_check. Severity S1. Separate streams `screen.py confirm 3000 70000 known tree` and `screen.py supported 3000 70000 known r100` are paired by seed and disjoint from pilots.

## 3–4. Feasibility question before design

Test transfer of X359 to the mean group. With declared probabilities, use guard=() and subtract the nearest-index correction at counterfactual_means, retaining downstream interval safeguards. Compare with the true conditional mean minus targeted regression as the correction regression, and with ordinary TMLE (the zero correction). Compare the earlier shift separately. With estimated probabilities try the actual one-pass solver, preserving two ordinary columns and using unit basis in its size check. Read differences and both levels. A gross failure on one of the three reductions rules out a universal transfer. Look for recovery to at least .92 and mean SE/spread near one, within simulation error. Unbounded binary points, an infeasible shift or a linear term left in a newly claimed interval are independent disqualifiers. No extrapolation from performance on a fitted logistic propensity to an arbitrary estimated mechanism.

Known pilot completed (`screen.py known 200 50100 known tree cubic s100`). Hits out of 200 in ey0, ey1, ATE order, then supported ATE hits / supported count: tree 146,103,125 and 0/0, cubic 191,184,186 and 168/180, s100 170,153,159 and 145/181. Scores pass 200,199,200. Changing Q_r alone also matters.

Estimated pilot complete (`screen.py estimated 200 50100 estimated tree cubic s100`). Correct logistic propensity, outcome GLM omits interactions. Hits in ey0, ey1, ATE order out of 200 and ATE mean SE/SD: tree 145,99,132 and .495, cubic 190,183,186 and .935, s100 169,153,163 and .677. Supported ATE hits tree 0/0, cubic 155/166, s100 136/167 (D07.estimated_g). Both known and estimated s100 have 200/200 passes on score_check. All 1,320 fits across known, estimated and residual have finite intervals at all three targets. See `read.py known estimated residual`.

**2a.1 first reading**. `forms.py known 50100 200 binary` on the same draws as known.csv, ordinary targeting, public interval machinery. Truth by 100-node Hermite integration per coordinate (.49078156, .57431242). Hits out of 200 by ey0, ey1, ATE and ATE SE/SD.

| method | hits | SE/SD |
| --- | --- | --- |
| true conditional outcome correction | 190 185 186 | .960 |
| zero correction | 193 181 188 | .930 |
| nearest tree | 190 181 184 | .927 |
| nearest cubic | 191 184 185 | .926 |
| nearest s100 | 190 179 182 | .868 |
| shift tree | 190 181 184 | .927 |
| shift cubic | 191 181 185 | .922 |
| shift s100 | 192 181 182 | .869 |

Tree ATE needs +59 hits to reach .92, oracle gives +61, nearest +59 and ordinary +63. For s100 need +25, oracle gives +27, nearest and shift give +23. The oracle keeps the arm scores, bounds and reference rules, replacing the fitted reduction by truth minus the targeted prediction at W. It knows more than a function of g. The estimated arm one-pass test uses the actual solve_projection_once source with only its design size term set to one and the arm curve divisor set to the initial bounded mechanism. These are probes of the equations only. No prototype support labels count.

`forms.py estimated 50100 200 binary`, SE as if displayed (X359 itself withholds). Counts as above for the one-pass prototype: tree 187 180 186 (.919), cubic 190 184 186 (.944), s100 186 177 186 (.874), r100 184 180 185 (.860). More hits cannot remove the estimated-index term. In particular with g0=.5, W equally ±1, outcome error .1 W and an index .5+t W, the residual centered given g0 is .1 W. Its contribution E[(g0-g_n)/g_n · .1 W] is −.05t/(.25−t²), −.01010 at .05 and −.00501 at .025. This illustrates the linear term in guide/linear-remainder-audit.md:10–25, not a simulation or a bound on other terms.

**Price**, `price.py 200` paired draws. ATE sample spread, mean actual width, and hits out of 200.

| law | both | Q only | ordinary |
| --- | --- | --- | --- |
| two continuous cubic n=1000 | .0915 .41226 191 | .1073 .43792 195 | .1435 .60717 193 |
| registered D06 binary law and learners n=2000 fresh seeds | .0226 .09127 191 | .0227 .09173 191 | .0228 .09260 193 |

The gain is mainly on law two. Removing (10) alone increases width by 6.2% there and 0.5% on D06. Removing both increases width by 47.3% and 1.5%. This does not re-read registered replicate files.

**2a.1 paired confirmation**. `forms.py known 70000 3000 binary`, disjoint from the pilot. Each form estimates the ordinary arm vector first. `summary.py known-binary-70000.csv` gives coverage and ATE SE/SD. Monte Carlo SE about .004–.005.

| correction | ey0 | ey1 | ATE | ratio |
| --- | --- | --- | --- | --- |
| truth | .9543 | .9550 | .9447 | .9994 |
| zero | .9500 | .9507 | .9490 | .9830 |
| nearest tree | .9467 | .9503 | .9430 | .9715 |
| nearest cubic | .9507 | .9513 | .9467 | .9844 |
| nearest s100 | .9293 | .9333 | .9220 | .8916 |
| shift tree | .9463 | .9507 | .9430 | .9713 |
| shift cubic | .9490 | .9510 | .9470 | .9837 |
| shift s100 | .9267 | .9317 | .9203 | .8886 |

Tree is close to oracle. Both s100 ratios miss .93. For r100, the known forms drop the residual regression altogether and therefore give the cubic row. The shift reads the original index. The correction at the nearest site reads the smaller one at a tie. Shift and additive can fail at arm bounds independently of this reading.

**Estimated one pass**, `forms.py estimated 70000 3000 binary`, correct logistic, same seeds. Coverage ey0, ey1, ATE and ATE SE/SD.

| reduction | ey0 | ey1 | ATE | ratio |
| --- | --- | --- | --- | --- |
| tree | .9413 | .9500 | .9460 | .9778 |
| cubic | .9493 | .9557 | .9477 | .9965 |
| s100 | .9293 | .9333 | .9253 | .9038 |
| r100 | .9243 | .9260 | .9197 | .9014 |

At the fitted logistic on this law the tree and cubic readings look good. Both spline ratios miss .93. See estimators/targeting.py:2074–2244, inference/influence.py:6529,6541–6555 and estimators/drtmle.py:904–919 under src/cleverly. The existing estimated projection has no interval. Carrying the solver into an arm fit and scoring its interval here is a diagnostic only.

## 5. Routes and limits

`routes.py` writes routes.txt. On the known tree draw, ATE .016508, SE .032037, RR 1.03324, OR 1.06827, experimental. Only warning seen here is the dependency's C deprecation. Load, refit and same-bound retarget recover the ATE. Direct retarget at [.25,.75] moves it to .072364, or .053533 to .058520 with no guards. The declaration check at estimators/tmle.py:10384–10396 is specific to projections. Do not treat a cut declaration as truth.

Guarded versus ordinary ATE with 25% zero weights −.02215 vs .02777, strata .10258 vs .05500, five folds .05350 vs .05396, pooled reductions .07029 vs .05396, two repeats .05195 vs .05300, 200 clusters .05282 vs .05395. Both keep constant_arm_cell_plugin for a constant treated arm. The 10Y+42 contrast and SE scale by 10. The largest absolute difference between the ATE and subtraction of the two levels is below 8e−15.

Search anchors under src/cleverly. estimators/drtmle.py:857–919,937–974,1160–1226,1503–1552,1856–1957 (guard, slabs, missing routes, refusals), estimators/tmle.py:4460,9976,10140,10412–10421,11635–11663,12030–12047,12950 (refit, retarget, solve, corrections), estimators/reduced.py:241–252,831–852 (term-axis restriction and nearest sites), targets/base.py:742–758 and inference/influence.py:6156–6213 (arm plug-in), _support.py:2023–2032,2441–2458,3035–3043,3166–3187 and _support_families/_drtmle.py:140–174 (spline, guard and D06/D07). Neither projection change nor estimator patch on disk.

## Study exposure of the options

`studies.py` streams the committed summary and property tables of all 250 registry entries. A universal change to complete declared guarded arm fits reaches seven studies. Counts of exposed summary rows (primary / property) are 9/3 known-treatment-mechanism-drtmle, 3/3 drtmle-one-wrong, 0/3 clustered-arm-reference, 0/7 refuter-calibration-point, 0/88 few-cluster-floor-tmle, 0/336 few-cluster-arm-means and 0/3472 few-cluster-point-estimands. Excludes the last study's 420 natural-course rows and 392 projection rows and projection-methods' 11 known projection rows. These are exposures including controls. They do not measure actual changed bytes. Large files are sparse (S) in all seven, including replicates.parquet in the two primary studies. No small table missing.

Source mapping under tests/studies: canonical_known_mechanism_drtmle.py:174–196, drtmle_one_wrong.py:399–401,431–473, clustered_arm_reference.py:449–465, refuter_calibration_point.py:516–538, few_cluster_floor_tmle.py:571–585 and few_cluster_point_estimands.py:354–355,621. Declared fits with missing outcomes or projections are out. The screen does not justify changing any existing calibration claim.

**Registered cubic comparison.** `price.py 200` includes the distinct q_wrong_g_known primary of drtmle-one-wrong, law L, n=4000. ATE spread / average width / hits for both guards .0155 / .05961 / 192, Q alone .0157 / .06044 / 190, neither .0165 / .06291 / 189. Width cost 1.4% or 5.5%. CPU on 200 draws per guard, both/Q/neither in seconds, L 63.33/19.89/5.42, D06 28.66/13.83/7.53, two 32.23/15.25/3.83. Combined 0.080 CPU hours. These are paired smokes, not declarations.

## Stop at two failed rules

`limits.py`, 260 binary observations. The declared treated probabilities .04, .05, .50 have 150, 10, 100 rows and 0, 1, 50 treated. Both outcomes occur in both arms. At the ordinary fit the treated predictions are .99, .5, .5. The treated score vanishes since the weighted residual sum is 10 + 2(20−25) = 0. With one event at the middle site and 20 at the last, the cubic interpolates residual means .5 and −.1.

1. X359 nearest. Mean C = ((20−160)·.5 + (100−100)·(−.1))/260 = −.269231. Ordinary .782692 minus C = **1.051923**. The interval status changes from sparse_arm_plugin to out_of_range_plugin. ATE .554060 against today's .271366. A bounded binary arm mean is needed before a log odds contrast can even be defined.
2. Earlier shift. The possible score Pn[I/g (Y−Q)] ranges only from −60/260 to +60/260, inclusive even granting exact 0 and 1. The raw cubic C is −.275057 and even the nearest C is below −.230769. No coefficient solves this equation.

The library today gives .769229 and ordinary TMLE .782692, both sparse_arm_plugin. This example concerns the point, independently of interval support. Neither transfer is a universal repair. Stop without a plan. An owner decision is also needed before taking supported labels or intervals from the estimated fits. No study rerun requested, no new claim or code.

## Confirmation of severity

`screen.py confirm 3000 70000 known tree` with `read.py confirm`. Current tree coverage .6997/.5127/.6680 for ey0/ey1/ATE. ATE SE/SD .502, all 3000 have intervals, all experimental, all pass score_check, all show only FutureWarning. The .92 floor requires +.252, the oracle gains .2767, nearest .2750 and ordinary .2810. CPU .865 h.

`screen.py supported 3000 70000 known r100` with `read.py supported`. Current residual spline coverage .6633/.3700/.5543 and ATE SE/SD .426. Of 3,000 finite ATE intervals, 2,597 (86.6%) read supported. 1,429/2,597 cover (.5503, Monte Carlo SE .0098), mean SE/SD .420. All 2,597 pass the score check, none issues a convergence warning. Only the C deprecation appears. The treated mean covers **998/2752** among supported fits. Seed 70000 ATE .074018 [.015333,.131900]. CPU 1.015 h. The 3,000 pairs were drawn independently of the pilots. There is no estimate of usage frequency across users.

[Compact results](readings.txt) come from `record.py` after all commands above, plus `forms.py estimated 50100 200 binary`. To reproduce, run the named scripts from probes, with OPENBLAS_NUM_THREADS, OMP_NUM_THREADS and MKL_NUM_THREADS set to 1 and PYTHONDONTWRITEBYTECODE=1. CSV checkpoints resume by file name. The four largest finished files are omitted after aggregation. ATE SE ratios in the screen use the library's plugin_std_error. The shift and nearest prototypes change the means and curves at the target hook and use the ordinary downstream interval machinery. They do not rebuild diagnostics or test a released implementation. The two large prototype comparisons used about .36 CPU hours together.

**Decision requested.** Prefer the ordinary TMLE interval for complete, declared, flexible in-sample cases and retain low-dimensional fits pending a decision on the efficiency cost. The dividing condition would need to be a defensible theory condition independent of the observed result. The probes do not establish a cutoff. For estimated mechanisms do not transfer a solver together with a new interval claim. Tightening the in-sample condition would cost supported labels, including 167/200 estimated s100 pilot ATEs if all such splines fail it. Decide that cost before planning. Changing only a label leaves the measured intervals on display.
