# X182-F5 p13 · Interval issuance and coverage on new draws

All 20,000 fits issued experimental intervals. **None issued a supported interval.** Three of five settings crossed the coverage alarm threshold for all issued intervals. All three recorded the truncation limitation in support metadata and emitted Python warnings. The audit protocol calls for reporting these results in the scorecard. They establish no new supported-interval defect. Calibration conditional on support is still unknown.

## Protocol and provenance

The [original pilot](R-bounds-pilot-results.md) did not pass the support gate. The [prospective decision](R-bounds-prospective.md) preserved that failure. Thirty original pilot attempts, twelve controls and two hundred [new pilot attempts](R-bounds-next-pilot-results.md) remain excluded. The [historical commands](R-bounds-next-history-results.md) form a separate fixed comparison.

The [reviewed brief](briefs/R-bounds-prospective.md), [frozen authorization](briefs/R-bounds-next-release.json) and [worker](probes/R/bounds_next.py) ran on the [GCP environment](runs/wave-rmain-boundsnext-main-a.txt) at library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. From the audit directory the command was

~~~bash
bash briefs/short.sh rmain-boundsnext-main-a 079cee0bfbed8764e76a25c87eb3ca2b9b3052aa 6700 84 tight omit auto autoomit mild
~~~

The coordinator verified 16 packets, all 400 published and independently inspected chunk hashes and all 15 command statuses. The [logs](runs/R-bounds-next-main/logs/rmain-boundsnext-main-a) and [chunk deposit](runs/R-bounds-next-main/main) closed at 312cfb2154d1eba13511f65ae2d68731ec58663f. No holds, errors or replacements. Each summary has a start, review, four group readings and completion.

## What was measured

The target is the population ATE with treatment 1 versus 0. At n = 2,000 the independent standard normal W induces treatment probability expit(2W) and binary outcome probability expit(.5A + 1.5W − .8W²). Independent [quadrature](briefs/R-bounds-main.md) gives 0.5003914760 − 0.4072800813 = 0.0931113947. The largest recorded change across integration checks is below 4 × 10⁻¹⁵. Use this reference for the new draws.

The five settings share 4,000 indexed draws at data seeds 18,262,000 + i and fit seeds 18,362,000 + i, starting at zero. They use in-sample point TMLE with unpenalized logistic regressions. Full adjustment includes W and W². Omission drops W², leaving the treatment model correctly specified. The unbounded W means propensities can approach zero or one. Results describe finite samples on this law. Do not pool the five settings or treat their errors as independent.

## Measurements by setting

Each setting issued 4,000 of 4,000. Its all-issued and experimental groups coincide. Each proportion's denominator is 4,000. The issuance rate is 1 and supported issuance is 0 in each setting. Their plug-in MCSEs are zero at the endpoints. The exact two-sided 99% interval for supported issuance is [0, .001324] per setting. Zero supported observations give no denominator for a conditional coverage estimate. The two automatic settings used sparse-arm inference with the effective-count limitation, as did the mild bound. Both tight settings used influence-curve inference.

| Result and adjustment | Covered | Coverage (MCSE) | Exact 99% interval | Mean error (MCSE) | Fits with Python warnings | Coverage screen |
| --- | ---: | --- | --- | --- | ---: | --- |
| [Tight .30–.70, full](runs/R-bounds-next-main/logs/rmain-boundsnext-main-a/tight-summary.jsonl) | 3,477 | .86925 (.00533) | .85495–.88266 | −.000318 (.000387) | 4,000 | Alarm |
| [Tight .30–.70, omitted](runs/R-bounds-next-main/logs/rmain-boundsnext-main-a/omit-summary.jsonl) | 3,356 | .83900 (.00581) | .82350–.85368 | +.008851 (.000413) | 4,000 | Alarm |
| [Auto, full](runs/R-bounds-next-main/logs/rmain-boundsnext-main-a/auto-summary.jsonl) | 3,866 | .96650 (.00285) | .95847–.97339 | −.000403 (.000483) | 374 | No clear alarm |
| [Auto, omitted](runs/R-bounds-next-main/logs/rmain-boundsnext-main-a/autoomit-summary.jsonl) | 3,785 | .94625 (.00357) | .93640–.95502 | −.007533 (.000533) | 315 | No clear alarm |
| [Mild .05–.95, full](runs/R-bounds-next-main/logs/rmain-boundsnext-main-a/mild-summary.jsonl) | 3,743 | .93575 (.00388) | .92511–.94534 | −.000009 (.000438) | 4,000 | Alarm |

The reported errors are signed estimate minus truth. Only the two omitted models exceeded three bias MCSEs. Both signed controls passed in all five settings. Moving endpoints 75% toward the estimate gave 1,191, 1,109, 1,774, 1,763 and 1,494 hits respectively. Each upper 99% limit fell below .948 and each decline exceeded five percentage points. The original coverage upper limits for both tight settings and the mild one also fell below .948. The automatic setting with omission has a point estimate below .95, but the upper endpoint .95502 exceeds the confirmation window. No group triggered another sample. The two automatic coverage screens supply no positive calibration guarantee.

The sparse-arm and truncation qualifications matter independently of whether a Python warning was emitted. In particular, interpreting the warning counts as the number of experimental results would undercount both automatic settings.

The [independent review](reviews/X182-main-challenge.md) confirmed both signed bias signals, the three experimental-only coverage alarms and the absence of a confirmation trigger. The recorded reasons and warnings were checked without rendering the summaries.
