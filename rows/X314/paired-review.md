# X314 paired reader review

Static review of `paired_read.py` and `test_paired_read.py` at `fc54fa7f9a8b`
against [rev 4](frozen-acceptance.md). No execution or clearance. One major
and one minor. Resolve the major before using the reader.

**Major.** `_prepare` (lines 48–55) accepts impossible ATE points. In
`test_fixed_benchmark`, shift the ten X points by +2 alone. All exceed 1,
which a difference of two binary fitted means cannot do. SD is unchanged
up to rounding, coverage uses the unchanged endpoints and both pass flags
remain true. Reject ATE points outside [−1,1] on the full panel, retaining
offsets. Pin the mutation, including outside the selected mask.

Separately, interval ordering alone cannot verify that the supplied limits
belong to the point. For these point-centred, range-logit and MOVER reports
verify lower ≤ point ≤ upper at ingestion or in the reader. For example,
swap the positive and negative intervals in `example(10)`. They still cover
zero but exclude every point. This check depends on the interval construction,
unlike the ATE support check. Allow endpoint equality. Neither check requires
changing a valid fixture. Both induced misses at upper −.01 retain point −.1,
and the masked example's −.2 lies on its lower limit.

**Minor.** Pin a distinct median contrast in `test_reselect_mask_and_recompute`.
The observed median SEs are both .1 and the SD ratio is √7/2, so the median
B ratio must be 2/√7. Current constant-scale assertions would miss replacing
the median contrast with the mean.

**Verified by inspection.** Inclusive H, signed discordance and exact 99%
rate limits, logit and delta SE for both arms, identity ATE, own sample SD
and mean/median/RMS ratios, tail thresholds from full-panel medians,
paired re-selection with repeated indices, invalid resample refusal, linear
percentiles, both margins, gross cutoffs and log component variation agree.
The fixed 44-key discordance moves the lower bound to −2.99/44 while the
observed change stays at −1/44. The .70, 1.40 and .10 controls distinguish
the fixed reference from a common change. Key and panel checks, resample
generation, gross applicability and aggregation belong to the caller.
