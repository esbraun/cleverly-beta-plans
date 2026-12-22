# X219 restricted treatment adjustment

## Current state

Library `audit/x219` @ ba4338c0b8c pushed over X217 d13835f3229. Plans audit/x219. No library PR. Independent implementation and repeat claims reviews clear. Plans #1971 merged, check verified green.
Witness 18 failures before, 49 passes after. Focused 850 passes. Evidence 2235 passed, 26 skipped, one X217 failure. All X219 evidence checks passed.
X217 owner action before merge: tests/unit/test_method_evidence.py::TestTheMethodEvidenceGrid::test_the_limitations_cell_counts_what_the_page_declares[option-outcome-by-arm] fails on X217. Its validation-grid.md:205 must count the five declared limits. Take the fix from X217 when merged, then verify.
Ruff, format, mypy and docs impact against X217 passed. Strict build in .venv/x219-static, focused logs .venv/x219-targeted. Monitor 25431 tracks the X217 dependency. See handoffs/X219.md and pr-body.md.
Scratch: Windows temporary directory x219-repro (cleanup denied), worktrees plans-x219 and tmle-x219.
No studies or decisions for Eric.
Next, Check X217 grid.
