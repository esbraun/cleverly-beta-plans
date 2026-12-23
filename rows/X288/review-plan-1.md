Implement

Reviewed X288 rev 1 at plans 421ae916bf3f against cleverly-tmle 6a08da3dad9. Blockers 0, majors 0, minors 0, nits 0.

| Claim | Verdict |
| --- | --- |
| Current grant and omitted inputs | Verified. _support_rows.py:645–663,10682 connects stacked binary to default_fit. estimators/tmle.py:5577–5586,5608–5637 filters before building the band. _support.py:6394–6530 lacks a negative membership or level check. The existing measured_bands branch can restore records, so it cannot enforce this restriction. |
| Evidence boundary | Verified in tests/studies/default_bands.py:57–59,97,307–319,345–365 and default_band_properties.py:187–198. canonical_tmle.py:43–49,246–253 turns splitting off for the enlarged family. canonical_cvtmle.py:133–137,177,207–213 turns bands off by default. Neither licenses the expanded stacked maximum. |
| Theory and scope | Pass. Reordering coordinates preserves each maximum. Recomputing after a deletion or substitution has no such guarantee. A negative check on the returned identities and alpha preserves well-defined numerical results and marginal inference. No change to identification, curves, intervals or remainder, and no reduced regression on a fitted index. |
| Controls | Pass. EFA-105 and DG-reproduction.md support the fixed witness. The reordered anchor, substitution, omission, individual additions, combined expansion, malformed inputs and independent draw and level controls distinguish set matching from length, request or member checks. Preserve existing experimental reasons even with a matching family. |
| Studies | Unaffected under guide/studies.md:264–279 and docs/development/method-benchmarking.md:673–680. Classification follows numerical construction and changes no scored quantity. No fix to a study or invalidated verdict, hence no design, power calculation or run. |
| Displays, plots and assessment | Pass. estimators/_point_summary.py:490–511 currently joins a promise to an experimental caveat. The proposed conditional text and joint record checks address it. inference/multiplier.py:496–521,553–625 already exports the joint record separately. No new plot or assessment surface or support-key value. |
| Documentation | Pass. Both inference guides condition the reading on matching evidence. Include saved point summaries in the planned example review. In particular, docs/examples/interventions.ipynb:539–541 and msm-projections.ipynb:620–622 show the old experimental sentence. Leave unrelated longitudinal displays outside this change. |
| Nuisances and open questions | Pass. LogisticRegression for outcome and treatment reproduces the existing study fixture only. No learner shipped, tracked, certified or recommended. No open questions. |

Source check in cleverly-tmle, read only. The coverage entries agree with the published method evidence at its displayed precision.

~~~powershell
Import-Csv tests/canonical/default_bands/properties.csv | Where-Object cell -like 'default_fit__*' | Format-Table cell,n,replicates,coverage
~~~

~~~text
cell                                 n    replicates coverage
default_fit__pointwise_joint_control 1000 2400       0.86625
default_fit__simultaneous_band       1000 2400       0.9516666666666667
~~~

No findings. No tests or studies run.
