# X219 restricted treatment adjustment

## Current state

Library `audit/x219` @ ecfe96f1382 pushed. [PR #1265](https://github.com/esbraun/cleverly-tmle/pull/1265) mergeable at opening, CI pending. Plans audit/x219. Dependency #1259 merged at bd9cb302d16. PyPI hold ended after verified publication, workflow 51176409112.
Independent implementation, claims and #1257 integration reviews clear. The X217 limit count failure is fixed on main. Both grid cases and both derived cases passed after integration. Docs impact passed with only the index waiver in pr-body.md.
No local jobs. Long studies and tests go to GCP. No study or decision needed. Next, verify CI and main health, merge, check push CI and archive.

## Evidence

Witness 18 failures before, 49 passes after. Focused 850 passes. Evidence 2235 passed, 26 skipped, one X217 failure. All X219 evidence checks passed.
After #1254 at e1c192bdb18, tests on the lean checkout passed 362 with 13 skipped, both option studies restored. CI verifies all artifacts. Ruff and docs impact passed. Mypy passed on 367 files and strict Sphinx HTML succeeded. See TEMP/x219-lean-static/status.txt.
Integrated #1257 and retained both provenance notices. Review 75e98c33bca2 clear. Checks after sync passed including 298 targeted, 13 skipped, 25 prose tests, Ruff, mypy, docs impact and strict Sphinx. Use GCP for any long study or test run per Eric.
Scratch: Windows TEMP/x219-lean-1257, TEMP/x219-static-1257, Windows TEMP/x219-lean, TEMP/x219-lean-static, Windows temporary directory x219-integration and Windows temporary directory x219-repro (cleanup denied), worktrees plans-x219 and tmle-x219.
