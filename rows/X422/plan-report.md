# X422 — Stopped

Both proposed replacements failed the check I set before comparison. On the same well-overlapped sample, BASE solved in 11 rounds, centring needed 25 and joint calibration needed 30. **The owner decision is whether to accept a change in convergence behaviour for origin invariance.** The extra rounds changed the last estimates by less than 0.0000001 here. This is a failure of the score check, not evidence of materially worse estimation.

## Rule in three sentences

Subtract the weighted mean of observed outcomes before fitting the reduced regression and tilting, then add it back once per arm mean. For the joint alternative use the same centred basis and also solve the 1/g score. Reject a replacement if it newly misses the relative tolerance of 1e-10 at the default 20 rounds on an ordinary fit, then retry to 1000 to distinguish delay from failure to converge.

## What the user sees

No library change. Keep S3 for now. Adding 7 changed the ATE by more than 1e-7 in all 40 ordinary fit pairs on 20 common draws at n=600, overlap coefficient 0.5. The change exceeded 0.01 in 7/20 declared and 1/20 estimated fits, with maxima 0.02383 and 0.01252. Every declared SE moved. These are frequencies for this design only, with the cap raised to 1000.

* Ordinary draw 0, declared, influence_curve, experimental, no warning. ATE 0.97851 became 0.97655, SE 0.15386 became 0.15149 and the interval moved from [0.67030, 1.28298] to [0.67202, 1.27624]. Estimated, estimated_mechanism_plugin, experimental, no warning, 0.97928 became 0.98395 with no interval.
* Weak overlap, n=200, coefficient 2. The move exceeded 0.01 in 14/20 declared and 16/20 estimated pairs. Draw 0 had 44 probabilities outside the default bounds and was refused. With bounds [1e-8, 1−1e-8] as in all declared probes, sparse_arm_plugin, experimental, no warning, 0.99718 [0.19811, 1.85630] became 1.05996 [0.17358, 2.05296]. Estimated with default bounds, 1.02585 became 1.06761 with PositivityWarning and no interval.
* Ordinary draw 4, declared probabilities 0.157–0.881. In the paired linear prototype BASE gave 0.936084 with relative score 4.29e-11. Centring gave 0.948086 with 2.52e-9 and joint gave 0.946782 with 3.53e-8. At convergence their errors against 1 were −0.05191 and −0.05322 versus −0.06392 for BASE. Curve SEs were 0.14178, 0.14685 and 0.14066 respectively. One draw cannot measure SE error.

## Evidence and limits

On weak draw 0, centring through the public fit gave 1.06943 [0.16489, 2.12732] at both origins. For v=W1−W2/2, normal conditioning gives means 0.8v and −0.4v and conditional variance 0.8 for W2. The true initial reduced mean is therefore a+0.8v+0.8+0.16v². Freezing it, with the same bounds and 20 rounds, left a 0.01888 shift in the original loop. Centring reduced that to below 1e-14 and joint to 1.84e-9. Both missed tolerance there too. The oracle knows the initial regression, not the conditional law after each tilt.

The repository describes a single logistic fluctuation along Q/g in WP302. BASE refits Q and iterates. Its separate one_step is an initial score subtraction. I could not open WP302, the journal article or the external implementation. The source description rests only on docs/references.md:2896–2919 and docs/technical-reference/adaptive-iptw.md:114–118. No claim of journal equivalence. See src/cleverly/estimators/iptw.py:755–768,1613–1614,1651–1693,1867–1877 and src/cleverly/estimators/tmle.py:2459–2460.

For an arm indicator I, true probability p, conditional mean μ and fitted probability g, put F=q+I(Y−q)/g. Conditioning gives E(F)−Eμ=E[(p−g)(μ−q)/g]. The targeted mean equals the sample mean of F plus the residual score of q/g. With centring by m the same identity holds with q restored to original units and residual score (q−m)/g. Joint calibration also kills the mass residual, so changing basis by a constant leaves the span fixed. For one frozen fluctuation along h the remaining score uses q/g−h after the solved h term drops. It too needs control.

Thus all forms have the same conditional route to root-n behaviour. With positivity, negligible residual and empirical replacement error at root-n scale, and L2 errors whose product is little-o of n^−1/2, Cauchy–Schwarz removes the drift and the ordinary sample mean limit applies. A reduced q can differ permanently from μ, leaving linear drift. A known initial p does not by itself prove that the tilted drift vanishes. The population equation is doubly robust for the full μ or true g, not for an arbitrary correct reduced regression with wrong g. This does not prove doubly robust inference. At g=p the curve differs from the full-mean curve μ−Eμ+I(Y−μ)/p by (1−I/p)(q−μ). Its conditional covariance with the full curve is zero by conditioning on W and I, so excess variance is E[(1−p)(q−μ)²/p]. The full curve represents outcome perturbations by the weighted residual and covariate perturbations by the centred mean, and is orthogonal to treatment scores. Neither replacement guarantees efficiency or a new interval.

## Decision and unfinished work

I recommend retaining the documented algorithm and explicitly stating the dependence pending an owner decision on extra iterations. Keep X415's known failure and passing scale control (rows/X415/plan.md:240–243). No label work. X413 meets the cap warning at iptw.py:1867 and the recorded convergence flag at :2293 for not_solved, with policy contrast few_rows separate (rows/X413/mapping.md:50).

I stopped at the second failed rule. No plan, registered study, rerun, Google job or runner brief. The frequency probe took 0.0088 CPU-hours and the attack 0.0019. I did not complete the route attacks, registered-row count, paired study-law RMSE and SE comparison or published-form pilot. No claims about those results. Lean replicate data were absent and X396's plan was absent at the pinned revision. I checked branch logs only for overlap. No commit or push.

## Commands and last results

* date -u began Fri Jan 1 20:07:47 UTC 2027.
* git clone --filter=blob:none --no-checkout for both repositories, sparse-checkout set --no-cone --stdin and checkout --detach ended at f53face3e and 69a500d3f.
* uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project ended with wcwidth==0.9.4. The import resolved to the checkout's src/cleverly.
* Python probes/base.py ended with estimated 1.067613, PositivityWarning. probes/share.py ended with 16/20, maximum 0.17889925. probes/tilt.py ended with joint 1.03171616 at round 20. probes/attack.py ended with joint 7.23e-11 at round 30.
* Network destinations requested were github.com for the two named repositories and the Python package index through uv. No external papers or search.
* date -u ended Fri Jan  1 20:13:44 UTC 2027.

