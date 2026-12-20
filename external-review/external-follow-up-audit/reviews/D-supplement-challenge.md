# G10 categorical efficiency caveat appears on continuous treatment

**Candidate S3, evidence attribution.** The static route and the measured quantities are confirmed on `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Public return values await a [fixed probe](../probes/D/scope_g10.py). The [original location index](../runs/D-scope/cells.jsonl) links both keys through the generic citation `interval_calibration`. The source reader identifies the actual law for each quantity.

## Two independent cross-checks

1. In `tests/studies/longitudinal_mtp_properties.py` lines 146, 298–299, 538–545, 611–618, 731–739 and 776–779, the categorical cell samples the finite law and reads `ate_regimen[minus one vs natural]` from `fit(frame, CATEGORICAL)`. This is the categorical primary fit too. `tests/studies/canonical_longitudinal_mtp.py` lines 78–81 attribute the finite-sample efficiency issue to the six-level law and explicitly exclude binned density. Lines 373–430 select cell probabilities and no continuous nodes for that law. Continuous primary fits use a dose hazard and mark both nodes continuous. The continuous calibration instead reads the two-plan `up` contrast with `both_correct` nuisances, per `longitudinal_mtp_properties.py` lines 220–225, 490–496 and 824–827.
2. `tests/studies/evidence/support_dispositions.py` lines 552–560 assign `interval_calibration/categorical_mtp__correctly_specified` to `G10.continuous` as a Wald limit. `src/cleverly/_support_rows.py` lines 2973–2979 repeat the categorical numbers under that continuous key. The [expanded keys](../runs/D/grid_rows.jsonl) show a limit with this text for continuous/continuous and empty limits for 6/6. In a supported return `src/cleverly/_support.py` lines 3504–3510 propagate the matched row's limits. `src/cleverly/longitudinal/estimator.py` line 5941 routes inference support through that function. A policy-variance limit specific to continuous treatment has separate evidence and should remain there.

| Canonical subject at n=2,000, R=2,000 | Coverage and 99% bounds | SE ratio bounds | Empirical efficiency bounds | Reported efficiency bounds | Verdict |
|---|---|---|---|---|---|
| `tests/canonical/longitudinal_mtp/properties.csv` line 8, categorical | 0.9430 (0.9283–0.9555) | 0.9432–1.0214 | 1.0746–1.1643 | 1.0948–1.1006 | Failed |
| Same file line 23, continuous up | 0.9505 (0.9366–0.9622) | 0.9786–1.0620 | 0.9418–1.0213 | 0.9955–1.0041 | Passed |

All four bound pairs in the public continuous limit match line 8. The nearby design history quotes an earlier coverage 0.9435. Use the deposited table to identify the current figure. Both corresponding primary contrasts pass in `performance-tests.csv` lines 3 and 9, at R=1,000. The issue is the attribution of a finite-sample limitation. It does not establish failed coverage, a faulty point estimate or a need to retract both rows. Check the applicability of the caveat on the categorical result and its absence on the unrelated continuous result. Route both the disposition and the displayed text consistently, with a test of both keys and their treatment levels.

## Public reproduction and operator brief

The [probe](../probes/D/scope_g10.py) exercises the same public LTMLE constructor and fit via the pinned study wrappers. The essential categorical reading is

~~~python
from tests.studies import canonical_longitudinal_mtp as s, longitudinal_mtp_properties as p
frame, _ = s.draw_from_seed(s.CATEGORICAL, 2000, 712)
e = p.categorical_fit(frame)[p.CATEGORICAL_NAME]
print(e.psi, e.ci, e.support)
~~~

For the continuous controls use `s.draw_from_seed(s.CONTINUOUS, 2000, 712)` and read `p.UP` separately on `p.continuous_fit(frame, "both_correct")` and `s.fit(frame, s.CONTINUOUS)`. The design has two fixed samples and three calls, using fit seed 0. No search, fresh validation study, repeated experiment or inference about coverage. Inspect actual levels, labels, row IDs, study names, complete limits, exceptions and warnings. A refusal, experimental result or unrelated row leaves public propagation unconfirmed for that arm. Require the expected keys for the supported cases. A blank, missing or failed record cannot substantiate the public finding.

After independent design and implementation review, use a fresh GCP worker per [the operator guide](../../../guide/study-vm.md), the full coordinator-assigned plans commit containing the new arm, and the clean pinned library. From the audit root run

~~~bash
bash briefs/short.sh support-g10 "$REV"
~~~

Expect three JSON records in `runs/evidence/scope-g10.jsonl` and the usual execution files. Require absent files before dispatch, ordinary assertions, one native thread and 300 seconds. Keep existing deposits intact. Capture source revisions, timestamps, warnings, exits and checksums. Push the checkpoint including inconclusive or failed output to the assigned audit branch as available. Keep the worker session active by foreground polling every few minutes until completion. After a restart reconcile snapshots with the coordinator and relaunch only an unstarted part on a uniquely named worker. Do not change any source, declaration, threshold, seed or prior artifact. Verify source cleanliness, backup and deletion of the worker and disk.
