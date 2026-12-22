# Independent review of the step 7 diagnosis (Opus, 2026-12-22)

The reviewer worked out the cause from code and data before opening `result.md`. Scripts:
`probes/review/`.

**Verdict.** The library labels as designed and the safety check reads an incomplete rule. The same
omission sits in rule 3′ (a). Corrected consistently, the study clears safety and fails 3′ (a) on the
ATE and the ATT, so it must not be called a pass. Option A, amended with that disclosure.

| finding | grade | response |
| --- | --- | --- |
| 1. Rule 3′ (a) omits the count floor too; on the label ATE 0.983 (SE 0.0014) and ATT 0.965 (0.0019) miss 0.99. The F_att selection used the same incomplete share | blocker for calling it a pass | adopted: stated in `result.md`, put to Eric as an explicit exception |
| 2. The df hold is a cliff on unweighted clustered fits: EY1 width 11.23 times the uncorrected in [1.9, 2) and 1.76 in [2, 2.1) | major | recomputed and confirmed; disclosed; follow-up |
| 3. 13 replicates and 52 fits were refitted, not 14 and 56 | minor | corrected |
| 4. The factor of 3 is per arm; a contrast's can be lower | minor | corrected |
| 5. Weighted fits can be settled: concentration implies a Satterthwaite count under 2 | minor | adopted |
| 6. The reason text's count is wrong; `1/(2A - B)` is right, and "leverage" should read "variance share" | minor | PR branch |
| 7. A comment and a unit test describe an impossible weighted case | minor | PR branch |

**Checked.** The combined rule matches all 710,000 labels. 599 weighted-cell replicates refitted at
the run commit agree. At the PR branch's head 245 replicates (847 fits) equal the saved results
exactly.

**Not checked.** PR-branch parity in the default-learner and n = 32,000 cells; repeated-draw,
missing-outcome and weighted clustered fits.
