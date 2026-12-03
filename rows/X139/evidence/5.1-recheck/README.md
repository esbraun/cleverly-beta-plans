# 5.1 compare rerun with integer count columns (study review B, S1)

`compare_frames` skipped non-float count columns (`steps`, `converged` stored as integers), so a
step change alone could not flip a study. Fixed in `../equivalence.py`; this folder holds the
compare rerun on the committed CSVs of `claude/x139-equivalence-run` (44ad4e21): base 628f4134
against b2072995 (`compare.json`) and against ed99e875 (`compare-ed99e875.json`). All 13 studies
still give `regenerate: false` with no flips. A planted one-row change in `steps` is flagged.
