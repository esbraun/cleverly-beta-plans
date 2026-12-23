**Verdict: implement.** All 8 fixes are right. The findings below are small text changes that can be made during implementation. No further plan
review is needed.

# X290 plan review 3

- Plan read: `rows/X290/plan.md` rev 3, plans commit `31ef4d5d6`, against rev 2 (`3facf001b`). Code: cleverly-tmle `ba22c730a`.
- Counts: 0 blocker, 0 major, 2 minor, 1 nit.
- Scope: the 8 fixes and the text they touched. The rest is settled by review 2. Scratch scripts are deleted; their output is below.

## The 8 fixes

| # | fix | result |
| --- | --- | --- |
| 1 | the band's label is combined before the few-rows limit is added | right. `dose:1795` is the only place that combines the pairs' records (check B). One test covers each direction |
| 2 | few-rows text | right. It describes what the df reads, holds for interior rare or heavy-tailed outcomes, and names no side, floor or number |
| 3 | shortfall field and text | right. The sentence is true for a pair that passes on one side, and the advice differs for a joint and a single-pair reading. Below-floor pairs have finite limits, so they can be listed (check C). One existing plot sentence contradicts it (finding 1) |
| 4 | shared predicate without a df | right (check A) |
| 5 | shape of the new record | right against `registry.py`, `schema.py` and `property_verdicts.py` (check D). The reported quantities need somewhere to be stored (finding 2) |
| 6 | Gaussian reading | right. The text says that the arm shows coverage, not a repair |
| 7 | band-limits test | right. Line 483 is the assertion that breaks |
| 8 | median df 64 | right. `strataV1.txt` says 64 |

## New findings

### 1. Minor: the dose plot already gives the opposite advice

`_dose_response` in `src/cleverly/plotting/_curves.py` (about line 2114) prints, whenever the band is drawn: "The simultaneous band is
built to cover every declared pair at once, so read it, and not a pointwise interval, at a bandwidth chosen after looking at this
figure." The new shortfall note says to take the further limit on each side at the listed pairs. §5.6 adds the note and does not
change this sentence, so one figure would tell the reader both. `dose-response.md:17` and `policies.md:347` carry the same advice;
§9 already covers those pages.

The same function draws one stratum (`by=`) and can draw no band (`band='none'`). §6 "surfaces agree" asks the plot notes to name the
same pairs as the frame, which a stratified figure should not do.

Remediation: when a drawn pair is listed, reword the existing sentence to include the further-limit rule. Name only the pairs of the
drawn stratum, as the function's `low` list does, and print the shortfall note only when the band is drawn. Word the "surfaces
agree" test accordingly.

### 2. Minor: the shared property rows cannot hold what §7 says it reports

Property rows have the 12 columns of `REPLICATE_COLUMNS` (`tests/studies/evidence/properties.py:35`): truth, estimate, SE, covered and
rejected, plus the keys. Coverage and the side of a miss can be recomputed from them, because the interval contains the estimate.
These reported quantities cannot: the df, the acceleration, coverage among supported fits, and how often a pair passes its band
slice. If this is found after the 14 core-hour run, it means a rerun or numbers with no artifact.

Remediation: say in "Shape" that each row also carries df, acceleration, a below-floor flag and a past-band flag. Either use extra
columns beside `REPLICATE_COLUMNS`, as `small_sample_columns` does, or a file declared in `property_artifacts`. The smoke run
checks that every reported number is recomputed from the committed files.

### 3. Nit: two pointers in the test and exemption text

- §6 lists `test_dose_response.py:373` and `388` together as shared edits. Line 373 is a pair's evidence and changes. Line 388 is
  the **band's** evidence. It must stay as it is, because it guards the rule in §7 that the band never cites the new record.
- `EXEMPT_STUDIES` is defined in `src/cleverly/_support_rows.py` (the `dose-response` entry is at line 9340). The plan points at
  the test that reads it, `test_support_rows.py:258`.

## Checks

**A. Predicate.** I patched `effective_df` and `_skew_reference` in memory to read one predicate, with a flag on every row but the first
and last (400 rows, exponential curve).

```text
no flag             identity     df None   [0.3012, 0.4988]
flag                skew_t       df 69.77  [0.2995, 0.5091]
flag, clustered     identity     df None   [0.3139, 0.4861]
flag, ratio         log          df None   [0.3624, 0.4415]
flag, bounds (0, 1) range_logit  df None   [0.3064, 0.5015]
gaussian, no flag   skew_t       df 69.77  [0.2995, 0.5091]
effective_df calling _skew_reference (rev 2 wording): RecursionError
```

The flagged and the Gaussian interval are the same, and each excluded case prints no df.

**B. Other readers of the pairs' records after the limit is attached.** No finding. `combine_support` on two measured pairs:

```text
equal limits      -> supported
different limits  -> experimental | This estimate combines estimates of two support rows.
```

- I searched `src/` for `combine_support` and `.support`. After `dose:1795` no dose route combines the pairs again, and
  `DoseResponseResult` has no contrast or band-narrowing method.
- The summary, the plots and `to_frame` read each pair's own label and reason. `to_frame` joins its limits.
- `CausalStudy` copies the result with `replace` and does not touch the estimates.
- `save` pickles the object, so the limits survive.
- `test_band_exports.py:286` splits a band's limits on ";". The new sentences contain none.

**C. Shortfall.** No finding.

- Test fit `_fit(_sample(1200, 3), FIT_CURVE)`: both below-floor pairs read `supplies_inference` True with finite limits, for example
  [0.2711, 0.4393] at (0.6, 4).
- One-pair band, n = 2,000, Mammen, 10,000 draws, 60 multiplier seeds: the critical value is 1.9600 at every seed, and the
  pair is listed in 60 of 60, at df 71 and at df 1,646. So "every fit with one pair" does not depend on the seed.

**D. Record shape.** No finding beyond 2.

- `StudyRecord.replicates` is one number, and `validate_replicates` refuses any other count for the subject. Property cells carry
  their own `n` and requested count, so the 8,000-row strata arm and the three draw counts fit.
- Reported cells have a shared form, `DIAGNOSTIC_ROLE`, and a family's own rule goes in `PROPERTY_RULES`, as the registered dose
  study does for its targeting gain.
- The default gates are as the plan states: coverage floor 0.90, bias within 0.25 SD, SE ratio 0.80 to 1.20. The pilot's mean SE
  ratios are 0.976 to 0.989 over the eight pairs (block means of `pilot/blk`), and its binary coverages are 0.947 to 0.952. The
  primary's failure probability is therefore negligible.

**E. Exemption and citation scope.** No finding. A dose label reads no support row, so the new slug needs an exemption, as both existing
dose records have. The near-floor gates cover an unstratified binary and a Gaussian fit only. The strata arm is descriptive and
no arm measures the band, so neither may cite the record.
