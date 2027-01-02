# X401: independent review of the finished change

**Verdict: clear.** 0 blockers, 0 majors, 2 minors, both repaired by the reviewer at cleverly-tmle `b403ec48`
(branch `claude/project-thread-0cqvqd`, one commit on `457edcfb`). That commit waits for its own independent reading.
Scripts are in [review/build/](review/build/).

## What was checked

| check | result |
| --- | --- |
| the 3,000 panels of the plan, both trees (`t1.py`) | the same 105 exposed; before: 105 shown, 29 cover; after: none shown, either coefficient. Estimates, standard errors and diagnostic limits equal |
| own detector from the raw data and an independent inverse (`sweepb.py`): 90 fits, 390 coefficients, SDR and IPSI, 3 horizons, clusters, weights with zeros, logit link, modifier and saturated designs | 49 expected hits, no wrong one in either direction; no estimate, curve, standard error or diagnostic limit moved |
| five deliberate mistakes of my own (`mut.py`) | a lost record in a transform is caught. A missing second withholding under replicate weights, in the fit and in the replay, was not (finding 2). Two guards (`smooth_contrast`, `ratio_contrast`) can go without a failure: projection coefficients carry no level record there, so they only protect |
| shared test `test_positive_weight_nodes.py:288` | the edit is right. Only rows of weight 0 show an event there, so it is the case this row withholds. It now names the hit, and its positive control fails if the rule withholds too much. LTMLE's expectation is unchanged. No threshold moved |
| departure: withhold after the cluster or replicate step | right. Earlier, the variance and its reference would change |
| plan amendments | 1, 2, 4 and 5 taken. 3 (X417's cutoff) waits for the join, and the tests stay clear of both cutoffs |
| study | none is needed: no interval is newly licensed |
| static tier | 2 failures, both on a study file absent from a lean checkout, as in the build report |

**The Google run is not needed.** The first line of the table is that run, done here in under two minutes, with the expected result.

## Findings

1. **Minor, repaired: a false sentence.** When every follower has the event by the last visit, the regression of an earlier visit also reads only 1, because a
   certain later event is carried back. The note then said "visit 1, every follower with positive weight had the event" where 20% had it (`extra.py`).
   It now says "was predicted to have the event" at a visit before the horizon. No status changes.
2. **Minor, repaired: an untested route.** With replicate weights the withholding is applied again after the replicate variance. Without that
   step the interval would show, and all 27 tests still passed. `test_weights_design` now reads the status of the fit, the split and the replay, and fails for both mistakes.

## Before the merge

The join with X417 (`codex/x417`) changes `_row_support`, `estimator.py` and `sequential.py`. Its reading needs `test_msm_event_visits.py` and `sweepb.py` on the joined tree.
