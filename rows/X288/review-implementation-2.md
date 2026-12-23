Merge after fixes

Blockers 0, majors 0, minors 0, nits 0.

X288 repeat implementation review, cleverly-tmle dbbcf4f142d..64f8af7b961. Static review limited to the prior finding, its resolution and the intervening diff.

## Verified, no finding

- Rev 1 minor resolved. inference/multiplier.py:455–460 now states both conditions where required by the row. The returned family after exclusions and the confidence level 1 - alpha must match the study.
- In the MSM output the treatment-type and effective-row explanation occurs twice in succession. In _summary/_estimates.py:310–318 the first complete matching prefix ends at "supports the interval." The replacement retains one copy and the distinct leverage explanation and count of about 38 (floor 160). The interventions output has no repeated opening and keeps the estimand mismatch. Both notes describe a 95% target for two rows. The shared change affects experimental display only. It leaves the classification, stored reasons and evidence requirements intact.
- test_binary_band_family.py:127–144 adds exact checks through both summaries. Removing the substitution leaves two copies in the first case. A match that ignores the changed decimal or consumes a decimal prefix fails the differing-count cases. No existing assertion, tolerance, tier, exemption, study or learner changed.
- The two notebook diffs change the notes, execution metadata and MSM stdout grouping. Cell source and numerical results are unchanged.

## Findings

None.

## Outstanding verification

The reviewed MSM snapshot records 109c1d350d5 with a dirty worktree and still shows the duplicate. The row thread is regenerating it. Check the replacement provenance, single explanation and retained details before merge. No compute performed here. Targeted checks and the final rendered output remain with the row thread.
