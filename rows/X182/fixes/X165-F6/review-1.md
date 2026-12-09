# X165-F6 plan review 1 (Opus medium, 2026-12-09, Rev 1 at 67f31f5)

Verdict: not clean (1 blocker, 1 major). Renaming the learned side is right. Disposition in Rev 2:
1. blocker, a slug-defined family test fails on today's registry (G11, G12, AI, T49, T50) and on
   `G47.three_node`: adopted the engine rule (same `key.engine` per first segment, allowlist T49).
2. major, missed sites (study declarations, READMEs, tests, `_support_rows.py` lines) and a wrong
   "artifacts name no row" claim: adopted; all listed.
3. minor, `row_options()` first-segment lookup: noted.
4. minor, the 0.2.10 note stays as shipped; the rename goes in the next notes: adopted.
8. nit, whole-id assertions: adopted.
