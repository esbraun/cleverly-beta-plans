# X314 frozen acceptance repeat review

**Both should-fixes resolved. Rev 2 can be frozen. The X314 hold stays.**

Analytical review of 32404c7311d6..e2360d12e3d8, limited to the
[responses](frozen-acceptance-review.md#response) and affected parts of
[the declaration](frozen-acceptance.md). No tests, replay, simulation or
candidate readings.

1. **Pairing and resampling.** The schedule cell and draw now identify
   each pair. Filename, run digest, full metadata and sample size must
   match the schedule. The equal-draw swap fixture checks the ambiguity
   created by the shared law S. Indexing the pilot seed map by S or
   S4000 preserves the intended resamples within each size.
2. **Paired coverage.** The margins are unchanged. With 44 selected keys,
   zero discordances gives a zero difference on every defined resample,
   with a two-sided 99% exact upper discordance limit of about 11.3%.
   One discordance gives an observed magnitude of 1/44, below .03.
   Three copies among 43 or 44 selected copies give at least 3/44,
   above .06. Those two events alone have combined probability above
   .005 under the stated law, in the same tail. The fixed-index controls
   now check both decisions. Near-identity is an explicit regression
   requirement. A miss warrants diagnosis alone.

No new finding on these changes. The reader and repair still need review.
This decision authorizes no launch, library merge or hold removal.
