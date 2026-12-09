# X165-F6 plan review 1 (Opus medium, 2026-12-09, Rev 1 at 67f31f5)

Verdict: not clean (1 blocker, 1 major). Renaming the learned side is right. Disposition in Rev 2:
1. blocker, a slug-defined family test fails on today's registry (G11, G12, AI, T49, T50) and on
   `G47.three_node`: adopted the engine rule (same `key.engine` per first segment, allowlist T49).
2. major, missed sites (study declarations, READMEs, tests, `_support_rows.py` lines) and a wrong
   "artifacts name no row" claim: adopted; all listed.
3. minor, `row_options()` first-segment lookup: noted.
4. minor, the 0.2.10 note stays as shipped; the rename goes in the next notes: adopted.
8. nit, whole-id assertions: adopted.

# Review 2 (Opus medium, 2026-12-09, Rev 2 at 4d82d71)

Verdict: not clean (1 blocker). Disposition in Rev 3:
1. blocker, the per-first-segment engine rule fails on D10, G28, G39, G41, G44, G46, G56 (and
   C01, C02, C09 on the full tuple): adopted the reviewer's scoped rule (bare parents only),
   which the reviewer ran on main: fails only on G66 and allowlisted T49, passes after the rename.
2. minor, line numbers off by ~57 and 8409 is a blip site: adopted.
3. minor, binary hits out of scope: adopted.
4. nit (cross-checks plan): full path `docs/user-guide/capabilities.md`: adopted.
The fix applied is the one the reviewer verified by running it, so the plan is clean at Rev 3.
