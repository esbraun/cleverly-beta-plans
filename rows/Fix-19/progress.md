# Fix-19 progress

One dated entry per step, newest last.

- 2026-11-20: row opened.
- 2026-11-20: reproduced on main 1c64e423 (tau 0.1113, NaN, R = 400). Audit pass 1 (32 design test files that import `repeated_sizing`, about 80 caller sites, wrapped by a pytest plugin): no non-finite probability. `score_assessment` sizing and n-rule on the committed pilot: finite. `mtp_study_tools` cannot produce NaN.
- 2026-11-20: plan rev 1, Opus review: revise (`plan-review.md`); rev 2 adds the grid integral, tau and cell-count guards, the explicit-coverage witness and the pilot-script audit.
- 2026-11-20: implemented on cleverly-tmle branch `claude/project-thread-jx5ggs` (30b3f087); 20 new tests, 10 of the guard and witness tests fail on main. Post-fix run of the 32 design test files: 1,441 passed, 5 skipped, so every declared size is unchanged. Implementation review running.
- 2026-11-20: cleverly-tmle #731 merged (main 6e54011d), CI green; final local rerun of 35 design test files 1,532 passed. Audit: no study sized by a NaN; no rerun.
