# X316 historical rejection mismatch

Base shard 3 stopped at `X316 replay: rejected` before head. The leading
explanation is a change in the inference rule between publication and
**both** replay pins. This is a replay contract problem unless the saved
values show otherwise. The message alone establishes neither a damaged
archive nor a width effect. This static review used source history only.
It did not establish the failed ID, its numerical values or its actual
interval branch. Keep the [declaration](width-design.md) stop in force.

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

Preserve the block, archive, logs and original failed declaration. Check
the saved contrast's interval against zero and truth, and the archived
estimate and SE against the publication Wald rule. For the latter use
inclusive truth coverage and strict two-sided normal p < .05, with the
original arithmetic at boundaries. Compare the same ID to the original
CSV if a conversion discrepancy is suspected. Any unexplained difference
remains a stop.

For a reviewed revision, require exact reproduction of both historical
bits from the publication rule for every original ID, alongside the
declared numeric checks. Separately retain exact base/head current flags
and interval comparisons and capture actual interval scale and p-value.
Report every historical-to-current change with its explanation. Preserve
all IDs, hashes, tolerances and width gates. Historical calibration cannot
by itself establish calibration of a changed interval. Resolve the scope
of the claim and rerun classification before any new launch, registration
or adaptive implementation. No replacement draws or archive edits.
