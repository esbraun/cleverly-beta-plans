# Call audit at 3447345d

Paths relative to src/cleverly/longitudinal. Grep finds 18 calls plus the
definition at sequential.py:5419. The survey column below means *refit*, not
the linearized route. estimator.py:8010,8046,8099,8143,8197 restrict it to
the TMLE support engine, one fold, no repeats, no joint or learned regimen,
and eligible learners. The inner fit uses the column's own data, fixed split
and seed. Empty positive follower sets fail before the fit. Linearization
reuses the original fit. No multiplier is a training split.

| call | sample and training route | survey column |
|---|---|---|
| sequential.py:4256 | regression on followers intersected with optional training rows (:4201), also per-arm :4424, learned.py:848, baselines.py:138, sdr.py:324, ipsi.py:394 | recompute on refit for eligible TMLE |
| :4900 | default score shortcut, same initial equality subset, in-sample :5858, pooled :6779, fold-specific solve :6854 | recompute |
| :4998 | rescaled shortcut before root test, equality again, delegates at :5041 | recompute if bounded |
| :5144 | ruled score and equality on solve rows | recompute if ruled |
| :5284 | whole step, stitched regression target where available, never union of constant folds, hazard and IPW dispatch :5277 | refit fit.obs_weights |
| :5321 | same for boundary cells, units already filtered :5398 | same |
| :6262 | plan_recursion, horizon only, training complement or full, earlier counts upper bounds | planning only, no inner fit decision |
| :6331 | fold flag from its training recursion :6310 before held-out slicing | no cross-fit refits |
| msm.py:718 | each live stacked cell, pooled after stitching or in sample, actual pseudo-outcome, refusal :723 | same on eligible TMLE refit |
| joint.py:636 | each train intersect followers, overrides held predictions, stacked union :736 | excluded |
| ipsi.py:442 | own regression training set then slice and stitch :649 | excluded |
| sdr.py:397 | own regression training set then slice and stitch :846, :897 | excluded |
| baselines.py:666 | IPW cause term, pooled followers, no outcome regression | excluded |
| :667 | same, all-cause check too | excluded |
| :672 | same, scaled final outcome | excluded |
| frequency.py:545 | present rows only :534, count-weighted bootstrap :605, unweighted single fold estimator.py:11586 | separate route |
| ../riesz/longitudinal.py:502 | node solve and equality :541, observation weights :675, after initial fit | engine gate :983, only analytic weighted logistic has TMLE key |
| ../validation/longitudinal.py:1835 | saved result's full trained mask :1820 and actual regression target | diagnostics on returned fit, no column report |

The proposed comparison uses current observation mass, never model.weights,
clever, score loss, propensity, or fitted class probabilities. Keep X347's
:3846,:3882 support guards and hazard dispatch. X345 rev 8 on plans
codex/x345-build-3 and library codex/x345 insert constant_last_outcome before
sequential.py:5257 and read it at estimator.py:7133,7380,7559. Its scored
cost check excludes zero clever too. Do not conflate with regression support.
Its warning and status consumers will see any change in constant_nodes.

For L31 the earlier target is the fitted probability (:5254), not another
binary event. Every full-path follower also follows at decision one.
A finite intercept logistic root (:4888,:4919) with positive mass in both
classes cannot give all such predictions 0 or all 1 since their weighted
mean equals the weighted event fraction. Thus zero changes at a solved
first node as well. This is a screen, not an assertion that every numerical
solve succeeded. utils/bounds.py:87 can round to 1.
