# X118 progress

One dated entry per step, newest last.

- 2026-11-25: row opened.
- 2026-11-26: part (b) `randomized-pilot` started by cloud thread "Review randomized pilot notebook"
  on branch `claude/project-thread-i9dhgd` (both repos). Plan `plan-b.md` rev 1. Findings
  re-checked at cleverly-tmle `3f6dea23`: RP-2 and RP-3 already done by X108; the sweep rerun puts
  RP-1's count at 58 of 200. EC-34 (survival DR-TMLE) is left to X120 (b), which decides it.
- 2026-11-26: part (b) plan review (implement with changes; rev 2 in `plan-b.md`) and
  implementation review (merge after fixes; all applied) done. cleverly-tmle PR #827 opened from
  `claude/project-thread-i9dhgd`: new Go deeper lessons (draw check, sensitivity, ATT/ATC/RR),
  exact `att`/`atc` truths, balance wording for declared chances. Waiting on CI.
