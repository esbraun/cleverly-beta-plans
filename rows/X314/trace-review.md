# X314 frozen trace review

**Pass for static diagnosis only.** No blocker or major for locating the first displaced production solve. The [second independent review](independent-plan-review-2.md) and hold remain in force. No sample reconstruction, fit, test or launch was performed.

Reviewed [trace_frozen.py](trace_frozen.py) at plans e620f6935236 against plans 11b74042d4ff and library e8935ffeb594. The frozen pilot manifest names b8036ff0f3dc. Comparing the two library revisions, the S generator, estimator, targeting and bounded solve are unchanged. The later harness accepts the sample already drawn, retains the same target fields and factors out interval validation. The one-sided level change does not affect these intervals. Skipping the second bypass fit preserves the ordinary public fit and its prequalification capture.

| S draw | draw seed | fold seed | low untreated / treated | outer rounds | exit |
| --- | --- | --- | --- | --- | --- |
| 7 | 4181668959 | 2131106455 | 5573 / 27 | 4 | stall |
| 35 | 1176412592 | 4018167725 | 5564 / 36 | 4 | stall |
| 44 | 827647145 | 2594739657 | 5574 / 26 | 5 | stall |

All three frozen rows have n = 8,000 and final convergence false. The path and digest encoding match the pilot records. Sample counts use the harness's (v,A) order. Output requires agreement on both target records, full and training split counts, scores, convergence, exit and outer count. These checks establish summary agreement if they pass. The records contain no row-level arrays to verify exact reconstruction.

The binary call in targeting.py at 1849 receives the production treatment indicator and propensity. Both the outer loop and closing pass advance by the returned propensity, checked for continuity. The score observations at 2404 and 3364 follow the corresponding solves. The closing wrapper changes phase before the first closing solve. In fluctuation/mechanism.py the unconstrained return, clipped warm return and hybrid call at 779 match the three route labels. The observers delegate to the originals and preserve their returns.

Read each low-stratum mean relative to the first bounded input. Compare the step input, clipped plain proposal and returned value to distinguish a large hybrid correction from displacement already in the proposal or accumulated across rounds. Calibration is the low-stratum mean of A divided rowwise by bounded g. The frozen and refreshed scores use different covariates. A hybrid call alone says nothing about convergence. The trace localizes changes at solve boundaries only. It does not resolve individual root iterations, measure movement in carried fold arrays or establish which alternative root would be appropriate.
