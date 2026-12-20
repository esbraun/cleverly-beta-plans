# X158-F6 · independent fixed-input public replay

This §2.3 review checks the public pointwise output behind the archived
F6 readings. No new samples, registered study, coverage calculation, hit
selection, threshold, endpoint or decision. The [frozen main design](R-dose-main.md)
and its [operating rules](R-dose-worker.md) still govern. The separate
recount handles coverage and uncertainty.

Use library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The archived
runs identify plans `9cd9868c5b4e270359dd25323c74a84317434d9c`.
[The standalone probe](../probes/R/dose_witness.py) shares only the
original A1 data law, curve declaration and oracle learners with the
frozen fits. It imports no other audit probe, patches nothing and uses the
public `DoseResponseTMLE.fit` defaults with the original data and fit seeds.

## Fixed inputs

Use indices 0, R/2 and R−1, zero-based, in each stage and cell. This
selects the first, middle and final records by location only. Preserve
all failures without substitution. Add each index to the indicated seed.

| cell | n | main start (R = 4,000) | confirmation start (R = 16,000) | main indices of pairs | confirmation indices of pairs |
| --- | ---: | ---: | ---: | --- | --- |
| contrast | 2,000 | 60,000 | 8,240,000 | 7, 10, 12 | 7, 12 |
| a2 | 2,000 | 20,000 | 8,200,000 | 1, 2, 5, 6 | 5 |
| a4 | 4,000 | 40,000 | 8,220,000 | 1, 2, 5, 6 | 5 |

Keep every sibling on the same curve. Match all 204 pair records against
the frozen checkpoint inputs and pointwise outputs, including the complete
pair order. Require estimates, standard errors, both endpoints and node
Kish sizes to agree within `math.isclose` absolute and relative tolerances
of 1e-10. Require exact label, reason, issuance, inference, floor status,
window and capped count. Check `to_frame()` against the public point and
support records, including limits and experimental reasons. Its ordinary
influence-curve rows may omit the inference code.

Recompute the expected label from the rule that either window count
or node Kish below 60 triggers experimental status. Compare the resulting
warning count and text with the archive, caught Python warnings, recorded
fit warnings and result notes. Keep the full default summary text, band
label, all pair reasons and limits. Inspect whether a caution actually
addresses the supported pair. A warning about a different pair or the
joint band cannot establish such a caution. In copied readings, raise
the first selected upper endpoint by .01, flip the label separately,
then drop a warning or plant one when none occurred. Each comparison
must reject the corresponding mutation. A failed control, missing
record or unexplained mismatch prevents a clean reproduction.

## Operation

After verification of the archived deposits, run on a fresh private GCP
worker with one hour reserved. From the audit directory on the coordinator's
reviewed plans commit, use `bash briefs/short.sh dose-witness "$AUDIT_SHA"`.
The supervisor records the environment, locks thread counts at one, checks
memory and bounds the sequential probe at 900 seconds. The excluded pilot
took 11–14 seconds per seven concurrent F6 fits including extra instrument
checks. Allow several minutes for these 18 direct fits and setup. Preserve
the wave file and `runs/R-dose/witness.{jsonl,time,status,stderr}`, including
partials. Require status 0, empty stderr and 19 JSON lines ending in 18
fits, 204 pairs and no failures. The coordinator handles dispatch, foreground
monitoring, preservation, upload verification and cleanup. No other launch.

## Interpretation limits

Use these inputs to check what a user sees. They provide no independent
coverage evidence. The technical reference requires a uniform positive
conditional density bound over each kernel. The bounded treatment mean
in contrast and fixed positive normal scale give that bound on [0, 5].
The unbounded normal covariate in a2 and a4 can shift the conditional
treatment mean arbitrarily far away. Those laws stress the label outside
that condition. Distinguish them from contrast when weighing the known
heavy-tail caveat in `docs/technical-reference/dose-response.md`, Support.
