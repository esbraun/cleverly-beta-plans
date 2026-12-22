Verdict: amend then implement

Plan read: rows/X204/plan.md at f1b6c53cd (rev 1). Code read: cleverly-tmle 4b1b2f40b.
Counts: blocker 0, major 5, minor 6, nit 1.

No row has to leave the batch: none of the five needs a label rule, a fitted number or a study
artifact to change. Finding 2 names a defect outside the five rows that would need one.

## Major

1. **X206: an experimental dose band would still state the pointwise size range.**
   The plan says "Every band support uses the band's limits, also when experimental" and changes
   `dose_response_support` only. The fit does not keep that record when a pair is experimental. At
   `estimators/dose_response.py:1767-1777` it stores
   `combine_support([pair_support, band_configured])`, and `_combine` takes the union of the limits
   of every input. Checked with a band record whose only limit is `BANDLIMIT`: the combination has
   the limits "One law family ...", "Sample sizes 1,000 to 8,000." and `BANDLIMIT`. The summary
   fixture `dose_response.direct()` takes this path today. So a fit with one pair below the floor,
   an in-sample fit or a weighted fit keeps the misattributed size range on its band, and X205
   then exports it.
   Remediation: at fit time, set the band's limits to the band's own after the combination, and
   keep the joined reasons and evidence. Test on a *fit* with a pair below the floor and on an
   in-sample fit that `result.band.support.limits` equals the band limits and does not contain
   "1,000 to 8,000". A test of `dose_response_support` alone passes with the defect present.

2. **X270: the reason for leaving `targeting_curves.py` out is false.**
   The plan says its `status` column "already speaks for the whole curve configuration, its band
   included". `status` is a row status: the row's codes plus the configuration's codes
   (`_TargetingRows.add`, `targeting_curves.py:1602-1650`). The band is one sup-t statistic over
   every grid point below 1 (`:1695-1712`). Reproduced on the summary fixture's law at n = 1,000:
   q = 0.1 reads `experimental` (100 top rows, "which the study does not measure"), while q = 0.2
   to 0.9 read `supported` with an empty reason, beside finite limits of that same band. This is
   the X272 defect. Only `TargetingCurve.status`, which the frame does not carry, reports the worst
   row.
   Remediation: delete the claim. The curve stores no band support, so a label for its band is a
   new label rule and leaves the batch. Say that, and file a follow-up row with this witness.

3. **X270: `LongitudinalResult.curve()` is neither fixed nor excluded.**
   `longitudinal/estimator.py:3654-3881` builds a second exported table of the same estimates with
   `ci_lower` and `ci_upper` and never reads `self.simultaneous`. The plan adds band columns to
   the continuous-time `curve()` only, so after the batch the discrete curve still drops the joint
   limits its fit holds, which is the X270 finding on another method.
   Remediation: add the `band` columns there with the shared helper, and mirror the limits as the
   method mirrors the intervals (`1 - x` for a level, negated and swapped for a contrast). Match by
   `parameter`, not `estimand`, because the survival view renames the estimand. Test the risk,
   survival and repeated-mean views. If it stays out, state the reason and file a row.

4. **X204: the joint-reading sentence claims coverage for an experimental band.**
   The plan keeps the sentence "The band holds for every drawn point at once, so it also holds at a
   bandwidth chosen after looking at this figure" and appends `_band_note`. For an experimental
   band no study supports "holds": with 500 draws, or a pair below the floor, the figure would
   assert joint coverage and then say it is experimental. With the band hidden, "the fit holds one
   over every declared pair" sends the reader to that band without its label.
   Remediation: write a sentence about construction, such as "The band is built to cover every
   declared pair at once, so it, and not a pointwise interval, is the one to read at a bandwidth
   chosen after seeing this figure". `user-guide/inference.md:277-279` already says "built to
   cover". With the band hidden, add that the fit's band is experimental when it is. Say "every
   declared pair", because with `by=` the drawn points are one stratum of the family. Test that no
   note says "holds" when the band is experimental, and that the hidden-band note carries the label.

5. **X206: a user page keeps the misattribution, and the plan does not list it.**
   `docs/examples/dose-response.ipynb` ("How we know the method works", raw lines 905-907) says the
   study "refit the method on 4,000 simulated datasets for each setting, at 1,000 to 8,000 rows,
   and checked the bias and coverage of each interval and the coverage of the band". The band cell
   is one setting: n = 4,000, 15 pairs, 8,000 replicates (`properties.csv`,
   `binary_curve__simultaneous_band`). X206 requires user guidance to be reconciled. The same
   notebook's band has twelve pairs on another law, so it is an extrapolation.
   Remediation: add the notebook to Docs, and give the band its own sentence with its size, pairs
   and replicates. In `technical-reference/dose-response.md`, also correct lines 395-397 ("sizes
   from 1,000 to 8,000, and each label's `limits` repeat that"), which become false for the band.

## Minor

6. **The CSV contract is not lossless.** An experimental band usually has no evidence, so the
   evidence cell is an empty string. CSV reads it back as null, which the plan defines as "excluded
   row". Also, the dose limit "with declared sieve learners; the default learner library ..."
   contains the `;` that joins the limits, so a reader cannot split them back.
   Remediation: state that `<prefix>_support` alone marks an excluded row, and write the new band
   limits without `;`. The X205 round-trip test should split the cell and compare the parts with
   `result.band.support.limits`.

7. **An existing test breaks.** `tests/e2e/test_ltmle.py:547` asserts that the longitudinal frame's
   columns equal the estimate's `to_dict()` keys, on a fit that builds the default band.
   Remediation: name it in X270, and change it to those keys plus the band columns, not a subset.
   No other column-list consumer of these frames was found. `plotting/_continuous_curve.py` reads
   `curve()` by name.

8. **The JSON records are not addressed.** `ContinuousSurvivalResult.to_dict()` exports the
   bootstrap band with its label and reason but without its evidence and limits
   (`survival/result.py:2232-2260`), and no multiplier band. `ContinuousLongitudinalResult.to_dict()`
   exports no band.
   Remediation: add the two missing support fields to the bootstrap band, and either export
   `simultaneous` in both records or state in the plan and the docstrings why not.

9. **The sweep "over every result family that holds a band" can miss one.** A hand-written list
   passes when a new family is added, which is how these builders diverged.
   Remediation: derive the list from the result classes with a `simultaneous` or `band` field, and
   fail when one has neither a fixture nor a named exclusion. `RieszResult`, both continuous-time
   results, the blip and the structural results must be in it.

10. **The partially covered family needs a named fixture.** The longitudinal summary fixture
    `means()` bands every estimate, so a test on it never reaches a null.
    Remediation: name a longitudinal fit with a member `band_member` leaves out, and assert at least
    one null row and one filled row before comparing. For the match by name, reorder the estimates
    and not the band, and require the limits to differ between rows.

11. **The X206 test must read the measured cell, not only the constants.** Comparing constants with
    the study declaration does not show that `tail` lacks joint evidence.
    Remediation: read `properties.csv`, and require that the `simultaneous_coverage` rows whose cell
    ends in `__simultaneous_band` are exactly `binary_curve__simultaneous_band`, passed, at the
    constant's n. Take the scenario from what `band_fit` fits, not from the cell's name.

## Nit

12. The dose citation `dose_response.py:1311` points past the text: the scenario credit is at
    1302-1303, and the size range is at 1277.

## Checks

- Citations: `base.py:1525-1532` and `:2147`, `multiplier.py:492`, `estimator.py:4041`,
  `blip.py:2852`, `structural.py:4355`, `survival/result.py:1340` and `:1574`,
  `dose_response.py:701`, `_curves.py:2038` and `_support.py:4915` say what the plan says. See 12.
- Acceptance: X272 is met. X204 is not met until 4, X205 until 6, X206 until 1 and 5, and X270
  until 3 and 10.
- X206 attribution: correct. `band_fit` fits the `binary` scenario at `PROPERTY_N` = 4,000 with 15
  pairs, and `tail` declares one pair at n = 1,000. The proposed reason and limits are accurate
  once 1 is fixed.
- X204 label combinations: no finding. An experimental pair always makes the band experimental, so
  three combinations exist.
- `_band_note` keeps the draw-count caveat in full: no finding.

## Remediation (plan rev 2)

| finding | answer | where |
| --- | --- | --- |
| 1 | adopted | X206, limits set after the combination |
| 2 | adopted, new row X311 | X270 |
| 3 | adopted, fixed in this batch | X270 |
| 4 | adopted | X204 |
| 5 | adopted | X206, Docs |
| 6 to 11 | adopted | shared contract, X205, X270, X206 tests |
| 12 | adopted | X206 |
