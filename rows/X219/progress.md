# X219 restricted treatment adjustment

## Current state

Library `audit/x219` @ 5d4e15c2d64 pushed over X217 d13835f3229. Plans audit/x219. No library PR. Independent implementation and repeat claims reviews clear. Plans #1971 merged, check verified green.
Witness 18 failures before, 49 passes after. Focused 850 passes. Evidence 2235 passed, 26 skipped, one X217 failure. All X219 evidence checks passed.
X217 fixed the failed check in `audit/x217` @ d0b4feaac9c. tests/unit/test_method_evidence.py::TestTheMethodEvidenceGrid::test_the_limitations_cell_counts_what_the_page_declares[option-outcome-by-arm] failed on d13835f3229. The new grid counts five limits. Take the fix from X217 when merged, then verify.
Ruff, format, mypy and docs impact against X217 passed. Strict build passed in .venv/x219-static, focused logs .venv/x219-targeted. X217 updated to 7c274e0354b after its local run. Await merge. X219 has no test process running. See handoffs/X219.md and pr-body.md.
Post-sync with main 88b48c4a05f, 426 targeted checks passed, mypy clean, Ruff clean and docs impact passed. Remove the inference waiver when X217 leaves the diff.
After #1254 at e1c192bdb18, tests on the lean checkout passed 362 with 13 skipped, both option studies restored. CI verifies all artifacts. Ruff and docs impact passed. Mypy passed on 367 files and strict Sphinx HTML succeeded. See TEMP/x219-lean-static/status.txt.
Integrated #1257 and retained both provenance notices. Review 75e98c33bca2 clear. Checks after sync passed including 298 targeted, 13 skipped, 25 prose tests, Ruff, mypy, docs impact and strict Sphinx. Use GCP for any long study or test run per Eric.
Scratch: Windows TEMP/x219-lean-1257, TEMP/x219-static-1257, Windows TEMP/x219-lean, TEMP/x219-lean-static, Windows temporary directory x219-integration and Windows temporary directory x219-repro (cleanup denied), worktrees plans-x219 and tmle-x219.
No studies or decisions for Eric.
Next, verify X217 merge and integrate the grid fix.
