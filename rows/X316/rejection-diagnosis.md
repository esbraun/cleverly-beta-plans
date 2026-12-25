# X316 historical rejection mismatch

Base shard 3 stopped at `X316 replay: rejected` before head. The replay
compares decisions under different interval rules. This is a contract
error. Keep the [declaration](width-design.md) stop in force.

The row thread reported checkpoint `ffb443b058e9`,
`shard-base-0003/0044.json.gz`. Its estimate −0.05327539737371478 and
SE 0.027132002123678035 match ID 44 in the original
`35c27d86c80:tests/canonical/point_survival/property-replicates.csv.gz`.
The latter records covered 1, rejected 1. Absolute z is 1.96356307,
so the historical 95% Wald upper endpoint is −0.00009765038. The saved
base interval [−0.10594175056885223, 0.00024715433080915034] contains
zero and the truth −0.06651745003361109, consistent with covered 1,
rejected 0. The endpoint change explains the flag. The source points
to MOVER, though the checkpoint omits its scale. There is no evidence
here of archive damage or a width effect. This static diagnosis makes
no claim about other IDs.

## Where the flag comes from

Paths below use S for tests/studies and L for src/cleverly.

* Original publication `35c27d86c80`, S/point_survival_properties.py:448–465
  and S/evidence/properties.py:320–359 record the positive from the named
  estimate. Coverage includes both endpoints at the truth. Rejection
  tests the **zero** difference using the two-sided p-value below .05.
  These flags answer different questions. L/longitudinal/estimator.py:2279–2295,
  2380–2392 and L/inference/influence.py:665–685,720–730 use the identity
  Wald interval and test with normal reference for this unclustered
  difference. The original property-replicates.csv.gz includes both flags.
* `ac93764f54c` converted rows to Parquet. The later `1fcb07ee059`
  band update changed only the simultaneous band summary in
  tests/canonical/point_survival/properties.csv. Its manifest's exact
  non-band comparison describes siblings of **refitted keys**. The three-arm
  key has no joint band. The unchanged positive summary (coverage .9475,
  rejection .675) is a cross-check, insufficient to prove per-ID identity.
* At base `db5a9683934` and head `4332c5dfc772`,
  S/point_survival_properties.py:273–310,510–534,594–624 calls the same
  row builder. Only survival_t5 requests joint inference. Derived controls
  are concatenated separately and sorting does not recompute the positive.
  S/evidence/properties.py:548–561 and S/evidence/schema.py:87–105 still
  read the estimate's own interval and plug-in p-value.
* Fix-3 `24d8537c467` introduced correlated MOVER for bounded differences.
  At both pins L/longitudinal/estimator.py:6124,6171–6181,6214–6233
  supplies the binary bounds and attaches the two levels.
  L/inference/influence.py:225–246,2413–2430,2458–2492,2532–2558,
  2894–2913,2960–2962 selects MOVER for eligible unclustered contrasts
  and inverts that interval for the test. It reads the arms' range-logit
  intervals and correlation. Thus matching estimates and standard errors
  can coexist with changed rejection **or coverage**. A Wald descriptor
  alone does not identify the interval scale.
* Head S/curve_levels_replay.py:96–152,511–522,601–608,627–628
  compares the fresh owner row to the archived one before pairing sides.
  Only truth, estimate and SE get tolerance. The saved numbers at
  lines 288–297 include interval endpoints but omit the actual interval
  scale and p-value. A failed archive comparison does not establish
  disagreement between base and head.

## Disposition for review

At base, docs/technical-reference/method-evidence/point-treatment-survival.md:3–10
explicitly preserves the symmetric Wald record after the interval change.
The bounded level checks and asymptotic argument for MOVER support that
published judgment. They do not promise per-ID agreement. The entry in
tests/canonical/recorded-before.md:3–20,82 names limits and coverage.
Rejection follows separately from inversion in the code above.

Keep the original failed declaration, block and logs, the evidence page
note and its ledger entry pinning manifest SHA256
`c4a1c6844451d392a555d7e677f728b8f4210ddb5b237f27ab909462f14aec16`.
This single rejection change gives no reason to rerun the owner study.
A change intended to fix that study or strong evidence its pass is false
for shipped code would instead require rerun classification and moving
the entry to reruns-pending.md. Any unexplained difference remains a stop.

For a reviewed revision, require exact reproduction of both historical
bits from the publication rule for every original ID, alongside the
declared numeric checks. Separately retain exact base/head current flags
and interval comparisons and capture actual interval scale and p-value.
Report every historical-to-current change with its explanation. Preserve
all IDs, hashes, tolerances and width gates. Historical calibration cannot
by itself establish calibration of a changed interval. Resolve the scope
of the claim and rerun classification before any new launch, registration
or adaptive implementation. No replacement draws or archive edits.
