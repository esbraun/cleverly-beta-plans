---
priority: S4
title: The interval of a log-ratio calibration divides by a Jacobian that reads wrong outcome regressions
status: registration cleared on 2026-12-31, library pull request open; statistical
owner: the reviewer of the build, cleverly-tmle branch claude/project-thread-fkq6tl
next: merge the library pull request when its CI is green, then close the row
---

## Log

- 2026-12-30: X392 opened, found by the third plan attempt of X381. S4: no supported interval rests on it.
- 2026-12-30: claimed for the plan.
- 2026-12-30: [Stopped before the plan](decision-needed.md). Correcting the curve takes intervals from ordinary trials, even with the true Jacobian weights.
- 2026-12-31: decided: today's safeguards may withhold an experimental interval when the corrected standard error asks for it. They took 5 of 703 intervals in trials with few events, and one came back. They are neither weakened nor bypassed, and the matrix is never chosen by whether it gives an interval. Reversible until the change is merged.

- 2026-12-30: [Rev 1](plan.md) ready for independent challenge. [Second attempt](second.md) includes the route checks and study screen. No plan commit requested.
- 2026-12-31: the [independent review](independent-plan-review.md) of Rev 1: amend, then implement, 0 blockers, 1 major, 5 minors, text only. The rule and the rerun of 63 keys stand. The major that the review found: 5 of 703 is the cost in one design. On the scope's own law 74 of 387 shown intervals go at 120 rows (31 come back), and 5 of 211 at 600. At 9 and 10 clusters slope coverage falls by .5 to 1 point, which is why the rerun is needed.
- 2026-12-31: [built](build-report.md) as codex/x392 at 42b7b1aa. Points, labels and fit status equal the base in 30,920 pairs. Of 27,630 intervals 182 are lost and 47 gained, as the review of the plan priced. The study is written and not run; slope coverage may fall by 0.5 to 1 point at 9 and 10 clusters.
- 2026-12-31: the [independent review](independent-review.md) of the build at 42b7b1aa: cleared, 0 blockers, 0 majors, 2 minors for the registration. A separate version of the rule agrees with the build to rounding on about 30 kinds of fit. Hold lifted.
- 2026-12-31: the study ran (63 keys, 26.6 CPU-hours) and is [read and registered](study-reading.md) on a branch. The entries stay 9 and 10. 48 cells below them turn red through intervals that X319, X336 and X343 withhold, not through this change.
- 2026-12-31: the [independent reading](registration-reading.md) of the registration at 87f12b08: not clear, 2 blockers, 4 majors, 6 minors, all in records, texts and tests. The entries of 9 and 10 clusters hold, and no run is repeated.
- 2026-12-31: the registration is repaired at d1813ba0. A fresh comparison covers all 48 red cells: most of their loss predates this change, and with known probabilities it adds .4 points. This corrects the entry above that put none of it on this change.
- 2026-12-31: the [second reading](registration-repair-reading.md): both blockers closed, 4 majors and 2 minors open in part, all in texts, tests and one diagnostic. The entries hold. The builder takes over.
- 2026-12-31: the [closing run](registration-close-report.md) fixes every open finding. Before and after the change all 25,594 estimates with estimated probabilities are equal, limits included. Open: whether the 48 red cells below the entries go to a review of a suspected defect.
- 2026-12-31: the [last reading](defect-ruling.md) clears the registration at f8ff4d30. The 48 red cells show no defect: with the withheld intervals reported, every one would cover at least .925. They stay below their entries.
