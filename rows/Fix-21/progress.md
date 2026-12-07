# Fix-21 progress

## Current state

- Plan rev 2.1 (loop ended). Implementation review `impl-review.md`: ready; minors fixed (bec76ed1).
- Code: cleverly-tmle `claude/project-thread-u176r5` at 4ab17caf. Targeted run of the continuous-time modules: 29 pinned tests moved; 27 fixed in tests (goldens regenerated, fixtures, seeds, memory controls); second review of those test edits running (`impl-review-2.md`).
- Two tests refit committed study rows and stay red until reruns: concrete `test_the_first_parity_draw_refits_to_its_committed_rows`, Part A `test_a_declared_key_reads_its_record_and_is_licensed`.
- Inventory `inventory.md`: every continuous-time study moves, about 1,600 CPU-h (bootstrap studies 1,060, local only).
- Open decision: plan 9.1 merge order (card to Eric). Under code-first, Part A rows must be withheld ("rerun pending") and the concrete rerun (small) lands in the PR.
- X131 owns Part A's redesign on this branch; Part B registers only after a rerun on the fixed code; Part C rebuilt on bec76ed1. X132 Part C waits for the merge.
- Running jobs: none.

## Log

- 2026-12-07 02:1x: row opened from X131 Part C P0 finding (coordinator, bugs first).
- 2026-12-07 03:xx: plan rev 2 remediates review 1 (2 blockers: Part A power, PIT scope axis); review 2 implement; code 8d08724e.
- 2026-12-07 04-05:xx: impl review ready; inventory; pinned-test fixes 4ab17caf.
