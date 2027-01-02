# X138 harness

No open rule question. Real calibration and capture preflight remain pending.

## 1. Anchors

At f0ab4206ab the §3 library ranges still cover Forest :195, LassoLinear :308, MemberCost.one :481, screened :587 and registry through fit_seconds :685–736. The file blob changed, the old blob is absent locally. Both probe sources and state are unchanged from 24f75d7c8. Both checkout imports verified.
After this patch the reader anchors are learners/_cost.py:195,315,490,597,696. Queue inventory, verification, allocation entry, panel and captures are in p02d_calibrate.py:296,444,526,1936,2237. RF4, LB, record checks, freeze and final are in p03d_fit.py:649,682,1761,1853,2110.

## 2. Queue

Seed-free inventory gives 409 ordinary cells, 12 triples, tests 25/17/19, six thread checks, 1,444 records and 120 fillers per window. The 46 heavy cells include four additions. Median block estimates give 9.5375 h versus 9.5391 using summed old readings, both 9.54 h. The order and full queue digests are generated on Google. The blind file is named blind-d.jsonl throughout.

## 3. Fit

RF4 and LB use one candidate each. V1, both literal readers, retained slots, grid and ledger integrity precede freeze. Final verifies the frozen body and input digests and claims an exclusive open marker before reading blind bytes once.

## 4. Reader

No registry edits. Eight isolated source mutations failed the independent arithmetic tests (mutations.txt). The mutation runner imports the test file from the library root and discards each variant. The initial unit run exposed a mistyped hand calculation, corrected before the final run.

## 5. Google handoff

The brief and syntax-checked checkpoint script use attempt 1 and private snapshots. The 10 h cap binds before the inherited 18 h projection limit. No Google run launched.

## 6. Isolated dry run

Run evidence/harness/dry.py with probes, library src and root on PYTHONPATH. It substitutes a clock, worker, mixed data and captures in a temporary directory, prefixing every stream including optimizer starts. All scheduled slots passed through the parent, state model and fitter. One crash after 30 fits resumed. Two excluded windows led to 218 replacements. Both readers agreed on all three candidates. The synthetic gate counted 25/17/19 and refused both forest thread prices on wall time. No dry verdict qualifies a price.

Missing, duplicate and foreign rows, a changed literal, repeat disclosure, failed fit, V1, slow windows and raw-only failure were exercised. Cut and post-cut replay were checked separately, without a second full VM restart. At the larger panel size, the noisy 1.45× injection now counts five certain exclusions in 14 windows and stops, unlike the smaller rev 7 example. The real state rule is unchanged. An earlier longer virtual run also hit the top-up cut and refused a lost grid addition.

smoke.py ran the actual worker once per pair on 500×12 binary data in a separate namespace. smoke.txt is CPU then wall seconds, in pair order. These timings never enter estimates. Real capture dependencies and the one-hot generator are outside this sparse checkout and require Google verification.

## 7. Checks

87 targeted passes, 60 existing scikit-learn n_jobs warnings. Ruff, formatting and mypy passed. Frozen registry and 540 price or refusal comparisons matched BASE. Static tier had 12,476 passes, one skip and three failures. The broken Git HEAD test passed on both checkouts with temporary repositories outside the working tree. Both red-cell tests failed identically on BASE and here for the omitted continuous_time_longitudinal/longitudinal-rows.csv.gz. No study rows fetched. See checks.txt. No change to _cost_check.py or p02c_state.py.
