# Fix-10 progress

One dated entry per step, newest last.

- 2026-11-13: row opened.
- 2026-11-13: diagnosis (`diagnosis.md`); plan rev 1, review (amend then implement), rev 2 and 2.1 (complete OSP regeneration chosen over a targeted one), re-review and study design review (`plan-review-2.md`: implement; study checker fixes folded in, rev 2.2).
- 2026-11-13: base checks of the design review: at `0ffb28e5` the OSP replay diff off the step-bound cell is 0.0, the recomputed `properties.csv` is byte-identical, and a 3-replicates-per-stream property refit matches exactly; `run.log` gives 1,168 s wall at 4 jobs; no flag flipped in 200 paired replicates.
- 2026-11-13: implementation on cleverly-tmle `claude/project-thread-sln0rg` (efe0ca5..3e4c0cf): `_line_step` (brentq on the exact slope, descent check with halving) at both sites; `walk_loss` split into `_walk_weights` and `_walk_terms`; tests 780 + 5,387 targeted passed; hazard replay gate (11 studies, base vs head, rtol 0) all equal; diagnosis law converges in 6, 12, 17 iterations. Checker `check_osp_regeneration.py` with 8 controls (`check_osp_controls.log`).
