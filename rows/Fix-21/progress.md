# Fix-21 progress

## Current state

- Plan rev 2.1 (loop ended). Implementation reviews `impl-review.md` and `impl-review-2.md`: ready, minors and nits fixed.
- Eric chose 9.1 option A on 12-07 (16:31Z): merge the code first, reruns follow as verdict-enabling PRs.
- Code: cleverly-tmle `claude/project-thread-u176r5` at 552941f2. X131 Part A (`claude/x131a-window` ca9e94c4) merged in at d7ac2022; its registry and design tests pass (87).
- Rerun-pending mechanism (8445d9b7): `tests/canonical/reruns-pending.md` pins the 11 moved runs by manifest sha256; `tests/unit/test_reruns_pending.py` gates notes and grid labels; the concrete refit test is a strict xfail(AssertionError). Opus review of it running.
- Docs: technical pages, the user guide's exact-times page; docs_impact passes with waivers; `nox -s docs` running.
- Next: review remediation, open the PR (body draft in the session), merge on green, then tell the coordinator, X131 (opens B then C) and X132 (Part C).
- After merge: design checks (Opus medium) and runner briefs (Sonnet medium) for the 11 moved runs, per inventory.md. Bootstrap studies and the concrete phase run on the laptop.
- Running jobs: none.

## Log

- 2026-12-07 02:1x: row opened from X131 Part C P0 finding (coordinator, bugs first).
- 2026-12-07 03:xx: plan rev 2 remediates review 1 (2 blockers: Part A power, PIT scope axis); review 2 implement; code 8d08724e.
- 2026-12-07 04-05:xx: impl review ready; inventory; pinned-test fixes 4ab17caf.
- 2026-12-07 16:3x: Eric chose code first; Part A merged into the branch; rerun-pending ledger and docs.
