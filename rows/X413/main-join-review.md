# X413: reading of the third repair and of the join with main
**Both are clear. No finding is lost and no number moved.** 2027-01-02. Read `a6093fe6` (third repair) and `fe1da10d` (join with main `b325bfca`, [report](main-join-report.md)). Corrections by the reviewer: `b85c8522` and `35cd5d74` on claude/project-thread-eyeqgy.

## Checked

- All 813 numbers, intervals, p-values, statuses, labels and influence curves of the 253 kinds equal main, 0 differences.
- Each conflict was compared with a plain merge. The nine resolutions keep what both sides wanted.
- Rows of weight zero change no caution. 300 such rows were added to TMLE (ate, att, rr) and 200 to LTMLE, with and without clusters. With unpenalized models the clustered fits are the same in every digit, and the others differ by the factor n/(n−1) of the standard error.
- A single split of a repeated fit (X403) has no caution and no interval. The combined result has them.
- The tilt's interval (X399) prints the cautions of its estimates. Its words on studies stay until X414, as the mapping says.
- Three places the builder doubted: few clusters in survival, direct Riesz fits without a count, mechanisms declared known. All three are printed. The tests hold old words.

## Corrected by the reviewer

- The note on the effect on the treated multiplied a weighted share by the whole sample: "About 95 people, all in arm 1" when arm 1 had 20. Notes now give the share and whose it is, without a head count. This replaces the first wording in [switch-texts](switch-texts.md).
- "all intervals: see the warning about too many columns." replaces a list of names.
- For missing outcomes: "so unlikely to have a recorded outcome", with advice about recorded outcomes. It said "unlikely to get observed outcome" and named treatments.
- The tilt's note lists its estimates one by one, so the text is plural.

## Left

25 tests that hold old words or names, with a verdict for each sent to the builder. Two docstrings. Then [the notebooks and the full suite](runner-brief-join.md), X413's pull request, and a new join if other pull requests merge first.
