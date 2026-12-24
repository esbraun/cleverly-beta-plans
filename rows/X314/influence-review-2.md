Merge after fixes for this scope. 0 blockers, 0 majors, 0 minors, 0 nits.

# X314 correction and influence repeat

Static repeat of [I1 and I2](influence-review.md) with responses at plans `1475af2b5758`. Reviewed the remediation at `1161afd7909` on `codex/x314-treatment` against `fd1564b05b0`. Excluded intervening transaction work and merged main changes. This review leaves the outside hold in place.

## Verified, no finding

- I1 resolved. Short and full summaries describe observed activity. The contract explains the legacy labels without inferring empirical support, coverage or solver identity. A free fit can flag the fitted reduced regression alone. An accepted numeric production update can flag targeting with interior final margins. Training, evaluation, zero-mass blocks and hypothetical reference groups cannot trigger that flag.
- I2 resolved. The held endpoint witness has zero final margin even when readout changes zero rows. Full detail reports the margin, with 0.25 as the interior control. The update witnesses distinguish four exact upper contacts with no clipping from four clipped values. The summary uses an activity flag and avoids counting contacts across arms. Correction arithmetic stays intact.
- Both shared edits are necessary. `test_drtmle_fit.py` pins the additional targeting stage in the ordered labels and public note while retaining the ordinary control, clipping floor, signed margin and score checks. `test_equation_summaries.py` checks both splits for the free or numeric format and the reduced margin. No threshold, floor, exemption or accepted failure changed. List both edits in the eventual PR.

## Findings

None. The parent reports 33 deterministic checks passed. No tests, studies or traces run here. Both shared simulated checks remain pending clearance.
