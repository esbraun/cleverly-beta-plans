# X403 independent review check

Library ab7b9df6ae9d323ca24831803b1a2ad1e06a211b, plans c0033762af8be4a051284bddd2967cfa9b2ed17f. All five confirmed.

1. Major 1 confirmed. review-probes/snm_draws.py, K=2, R=11, n=2000, seeds 0–2. Solo refused 3/3, 198/198 embedded estimates with CI and supported, first 1.026 [0.902, 1.150]. Report digest unchanged after load 3/3.
2. Major 2 confirmed. review-probes/ratio_scale.py, draw 0. OR 1.292, log spread 0.262, own limits 0.772–2.160 versus naive 0.777–1.806. RR upper 1.414 versus 1.353. Both gaps persist with 60 zero weights and 12 clusters.
3. Minor 1 confirmed. test_few_folds._fit with K=2, R=3 for TMLE and LTMLE. Select index 2 from tuple(map(dataclasses.replace, r.repeats)). Identity lookup against r.repeats with default 0 gives 0 instead of 2, membership by identity false instead of true in both. See omitted_variable.py 2009,2500 and longitudinal/estimator.py 16971.
4. Minor 2 confirmed. Three stale remedies found by searching for result.repeats in inference/results.py 1924, estimators/base.py 1190 and longitudinal-tmle.md 3783.
5. Minor 3 confirmed. Search for draw is kept in longitudinal/estimator.py finds 16971 versus rev 1's 16099 (+872). The three remedy lines moved by +166, +2 and +151 respectively.
