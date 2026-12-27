# X348: declare the target of each cell of a point study

Left out of X330 part B on purpose, and opened when that row closed.

**The gap.** A longitudinal support row lists its measured targets, and `tests/unit/test_measured_target_inventory.py` compares them
with the study's cells. 242 point rows declare no targets, so their scope is the family axis of their key. Of the 1,207 passing
calibration cells, 485 are named by no citing row, and 224 of those are point cells that no declaration resolves. (Counted at
cleverly-tmle `36e56a91` by a loose match of names. Count again before planning.)

**The work.** Give each point study a declared target for each cell, as the longitudinal studies have. Then a test can place every
passing cell on a row, or list it as unlicensed with a reason. No label changes. A label that turns out wrong gets its own row.

**Already covered.** `tests/unit/test_support_scope_sources.py` (cleverly-tmle PR 1323) compares the bands, families, ratios, tilts,
policy maps and designs of the rows with their studies. So this row covers only the target of each cell. Its value is small if
the plan finds that the family axis already separates the point targets.

## Triage

Checked on 2026-12-27 at cleverly-tmle `0c2e4d0b`. **S4**: 242 of 251 point rows still declare no targets, but no wrong label is known. The work is declarations and tests, and is not statistical. The count of cells that no row names was not repeated. A label that proves wrong gets its own row and its own severity.
