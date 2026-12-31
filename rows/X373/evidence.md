# X373 run log

1. 810f4aebbc2b856677c9b838e4770b27380f66d1, threadpoolctl 3.8.0, torch absent. probes/repro.py seed 0, n=300. The old three-fold fixture raises MethodConfigurationError at src/cleverly/learners/crossfit.py:1680, so use five. Stale fit/predict (2,4), after explicit refresh (2,2), late restores 4 both times. ATE .41 vs .42, no emitted warnings.

2. probes/share.py, seeds 0..9, stale vs explicitly refreshed, late pool always present. Changed count / changed output out of ten each: default None serial 0/0, inherited 1 10/10, explicit 2 shift zero 10/0, explicit 2 shift .04 10/10. Seed 0 explicit stale .40833727 [-1.26897720,2.08965562], refreshed .42256157 [-.50765486,1.32378756], supported, zero emitted or recorded warnings. S3 retained, silent conditional defect. No population frequency available. tests/__init__.py:13 sets 1, so reset it for ordinary default.

3. Keep full inference. Try just a completed-torch identity check on idle entry plus pinned membership and separate native snapshots by ownership. No learner detection or new option.

4. Section 2a Q1 passes. probes/oracle.py, seed 0. Give the outcome spy the correct count 2 directly, with stale controller and all fit safeguards unchanged. Required correction +.01422430 ATE and -.45989181 variance. In-memory candidate and explicit refresh match that oracle exactly including CI and every influence-curve entry. This tests execution, not proximity to population ATE .5.

5. probes/attack.py forced stale root leaves 2 vs 4, overlap (7,9) becomes (3,7) vs corrected (7,9) shared 12, mid-load 4/4/1/4. Zero weights .56443944, clusters .21248120, repeats .31902336, constant 2 -.14014564, tenfold outcome and bounds 4.22561571, saved .42256157, doubled contrast .84512314, refit .63867895. Three folds refused. probes/timing.py warm choose .111 us, 1 idle and 30 nested per fit, scan 2402 us, full block 22.01 to 20.87 us, fit 48.69 to 47.58 ms.

6. probes/studies.py read 251 registered studies, 4258 summary, 421070 property, 999 equivalence and 4258 performance rows. 249 clean, cde-tmle matched registry import only, deep-ltmle-stack uses TDTransformer (6,66,0,6). Zero confirmed numerical moves, one potential exposure, no verdict invalidation. Inventory gives all unfitted rows by table and count. 50.453125 CPU seconds (.01402 CPU-h). probes/race.py passed contended refresh and partial import.

Scope follow-up. probes/native.py measured process scope for vcomp and both pthreads OpenBLAS pools, actual overlap restored (1,1,1). Idle .1732 us, nested .04515 us. probes/scope_check.py explicit wrapper with local setter leaves (2,8) on base vs (8,8) with separate roots. Shared (3,8) both. probes/replay.py 250 profiles unchanged, one outer change across 72 rows, no simulated learner count change. First ambiguous explicit setter .603 ms, warm 2.23 to 4.33 us.

probes/fit_overlap.py ran simultaneous five-fold TMLE fits. A nested fit at 1 returned to 2, the other fit saw 3, and locals returned to (7,9) and (8,10). With an injected learner exception on the first worker, the second still returned .41059107 and both restored.
