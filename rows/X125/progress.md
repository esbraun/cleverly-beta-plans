# X125 progress

One dated entry per step, newest last.

- 2026-11-25: row opened.
- 2026-11-26: claimed (cloud thread "Deliver next docs review rows"). Reading brief `reading-brief.md` sent to the local research thread; verdicts come back in `sources.md`.
- 2026-11-26: study design drafted in `design.md` (outcomes A and B; probes in `probes/`); not declared or run. Waits on `sources.md`.
- 2026-11-26: design rev 2 after the design review and `sources.md`: BH experimental (outcome B); step-down max-T from the joint influence curves becomes the default (code PR first); study at n = 4,000, R = 3,200; runner briefs in `runner-briefs.md`.
- 2026-11-27: pilot run and committed (`claude/x125-max-t` `69e2ad302`); the design stopped: no R up to 4,800 sized the family (0.834).
- 2026-11-28: thread "Redesign X125 variable importance study" took the row. Diagnosis probe (`probes/coverage_rev3.py`, 3,200 fresh draws per configuration): the binding X1 in-sample arm reads 0.943 coverage and 0.981 SE ratio (pilot 0.935, 0.949). Design rev 3 (§9a): pilot extension to 4,000 draws per calibration arm, then the arm-pooled predictive rule; forecast R = 6,000. Replicates record split by configuration.
- 2026-11-28: rev-3 design review (`reviews/design-review.md`, rev 3 section): queue after fixes, 1 blocker, 3 should-fix; all fixed at cleverly-tmle `6cfe8d16c`. Forecast R 5,600 to 6,800, R_primary 1,600. Next: brief 1b (pilot extension) on a cloud runner, then the declaration commit and its re-review, then brief 2.
- 2026-11-28: brief 1b ran (`287cbcf8c`, 35 min): the extension stopped the declaration (no R up to 8,000; cross-fitted X5 SE ratio 1.040 on 4,000 draws; in-sample FWER of `nulls_beside_signals` 0.061 at 0.05, under its 0.075 ceiling). Eric chose a second extension to 8,000 fresh draws (brief 1c, code `85a65e77a`) before sizing.
- 2026-11-28: extension 2 (`6098a9d86`, 8,000 draws): cross-fitted X5 SE ratio 1.034; the rule gives R = 12,000 (pass 0.954). Declared at `763bb356b`; declaration re-review: run after fixes (0 blockers, 2 should-fix), fixed at `013b36b86`. Next: brief 2 on a cloud runner (about 60 vCPU-hours, 15 h).
