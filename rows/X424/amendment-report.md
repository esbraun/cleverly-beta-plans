# X424 rev 2 — ready for a second independent review

**Pending Google study** — runner-brief-paf.md, 24,000 fits, 0.637 projected CPU-hours. Keep S1. No label change first. X424 ships before X399 and X426. I saved X399 and verified that its files stayed identical.

**Rule in three sentences.** Replace the initial fitted risk on each eligible cut with q for zeros, 1−q for ones, and both endpoints for an empty cut. Recompute both means and the fraction, averaging signed changes across folds before taking the absolute value. Retain the larger of this movement and the slope, credit variance once, and discard only a candidate whose denominator is nonpositive or indistinguishable from zero, or whose arithmetic is nonfinite.

**User effect and evidence.** On extrap draw 6 the PAF stays .271734 and the interval widens from [−.576260,1.090122] to [−.842675,1.347236], covering −.675676. Among 493 supported fits, coverage was .600 on BASE, .884 in rev 1 and .961 in rev 2. Overall rev 2 covered 481/500. In empty groups it covered 187/203 with median length 2.32. Both truth-aware witnesses covered.

**Hard cases and decisions.** A cut holding all of O retained reach .1 through its other direction. A positive remainder of 2⁻⁴⁰ gave a reach near 55 billion. Keep the numerical guard without capping valid changes. Opposing fold changes gave .132006 after averaging signs. The clustered example still misses and belongs with X426. Keep the initial risk because no common targeted surface is recorded on every route.

**Limits.** These are screens. No build or registered study ran. All 13 historical studies stand. The lean checkout lacks individual Parquet rows and the archived X396 plan. The branch history and BASE code were available. X413 must still verify the sparse-cut caution and the subgroup without cautions. Both fold screens had only BASE experimental fits. The new Google study and independent clearance remain pending.

## Commands and last results

Start date -u was Fri Jan  1 20:39:49 UTC 2027. The original shell was available. GitHub was the only network site used in this turn.

- git fetch origin 525e00eea3801a8e05072cc8467942df27285a58 and checkout ended at 525e00eea. Checkout initially failed with lazy fetching disabled, then succeeded with it enabled for that checkout. Library HEAD ab7b9df6a, clean. Import verified from tmle/src/cleverly/__init__.py.
- Python used one numerical thread and the existing review and probe directories on PYTHONPATH. The review pool was replaced by serial map. pole.py extrap 500 ended with supported .600/.884/.992/.961. I stopped the redundant further four-mode runs and checked the remaining laws in paired.py, ending with extrap_mild 486/500.
- reset.py oracle.py ended with invalid 0. attack.py ended with invalid 0. edges.py ended with stratum SEs .434727 and .451238. routes.py with the revised binding ended with [0.5] 0.0.
- fold.py thin ended with .932 and SE ratio .944225. fold.py ordinary ended with .958 and 1.002781. logratio.py 400 ended with ref_p2 rr .3550.
- count.py ended with 13 154600. study.py smoke ended with 5.735377215 0.637264135. Synthetic merge ended with extrap_slope clear True. git diff --check and the X399 comparison were silent.

End date -u was Fri Jan  1 20:51:36 UTC 2027.

