# X427 — Ready for amendment review

Build on main before X413. X385 does not block it. No study rerun or Google job is needed.

- **M1 confirmed.** The missing partner now keeps the corrected [.08398,.17682] interval and reads experimental. I added two further completion checks after a missing response mechanism and a shortened assignment also gained support incorrectly. Same-size reorderings remain undetected.
- **m1 confirmed.** All four old tests failed on the review patch and passed with the revised expectations. Five modules passed 205 tests.
- **m2 confirmed.** The intact derivative ATE moves from experimental to supported, matching the fit.
- **m3 confirmed with a counterexample.** A six-step replay at wider bounds read supported. The amendment keeps its interval and marks it experimental. A converged nine-step replay stays supported. Two capped estimates now differ from their fits in label only.
- **m4 confirmed.** X413 owns the caution tests. Its current branch plus the review patch recovered few_rows but missed not_solved on the capped walk. Section 8 records the handoff.

## Commands and last results

- Start, date -u — Fri Jan 1 21:51:06 UTC 2027
- git clone --filter=blob:none --no-checkout and sparse checkout — library f53face3e, plans 520be3d48
- git fetch origin claude/project-thread-dtx9fx — remote ref missing twice. The exact commit was in the clone. git diff against codex/x427-plan — no plan difference
- git fetch origin codex/x413 — be5b42774. uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project — wcwidth==0.9.4
- python derivative.py — partner removed, experimental with correction. python amend.py --check — exit 0
- python inputs.py — 136 estimates, two label differences. python -m pytest — 205 passed, 72 warnings
- python caution.py and public replay check — few_rows 142.771 restored. git diff --check — clean
- Sites used — GitHub for the specified repositories and PyPI for locked dependencies. Only scratch copies were patched. No commit or push.
- End, date -u — Fri Jan  1 21:59:02 UTC 2027

