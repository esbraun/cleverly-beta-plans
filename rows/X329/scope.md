# X329 Let the learned-rule limit study run again on its S5 cell

Opened on 2026-12-24 by X326 Part A. Not triaged.

## Finding

A rerun of the registered study `learned-rule-ovb-limits` stops at its S5 cell on current main (cleverly-tmle `b10cc1be`). Property replicate 1 raises
`HarnessMismatch("S5 z1: the estimate reads 'experimental', and the cell's role needs 'supported'")` from `check_support`. Of the first 40 property draws of S5, 1 does.
The committed run raised on none, so the label rules changed after it. The committed numbers are not in doubt: the X326 probe refitted 1,000 draws a cell with the check
off, and every estimate and standard error equals the committed one.

## Evidence

[X326 progress](../X326/progress.md), 2026-12-24, and [paired_probe.py](../X326/evidence/paired_probe.py), which turns the check off.

## What to settle

1. Which rule gives these draws `experimental` now, most likely an arm count or leverage rule at one level of the intermediate variable, and which change brought it.
2. Whether the S5 row of the registry still matches what it licenses: it speaks for fits whose estimate reads `supported`, and its cells now hold a few that do not. Compare the coverage with and without them.
3. How the harness should treat such a draw at a rerun: count it and gate the share, as study D (`ovb-limit-default-level`) does, instead of stopping.
