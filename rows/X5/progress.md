# X5 progress

## Current state

Plan rev 7.1 (`plan.md`); review 1 (`plan-review.md`: 0 blockers, 4 majors, 10 minors, all adopted); review 2 (`plan-review-2.md`: 2 blockers, 2 majors, 5 minors, 3 nits, all adopted); review 3 (`plan-review-3.md`: 0 blockers, 3 majors, 4 minors, 4 nits, all adopted); review 4 (`plan-review-4.md`: 0 blockers, 1 major, 4 minors, 4 nits, all adopted); review 5 (`plan-review-5.md`: 0 blockers, 1 major, 4 minors, 3 nits, all adopted); review 6 (`plan-review-6.md`: 0 blockers, 1 major, 2 minors, 3 nits, all adopted); review 7 (`plan-review-7.md`: clean, verdict implement; 2 minors and 3 nits fixed in rev 7.1). Implementation of PR 1 next. Scripts behind the plan's numbers: `scripts/plan/`, `scripts/review1/`, `scripts/review2/`, `scripts/review3/`, `scripts/review4/`, `scripts/review5/`, `scripts/review6/`. Sources: `sources.md` (arXiv reads of Díaz et al. 2021 and Hejazi et al. 2023 with supplements, Tchetgen Tchetgen and Shpitser 2012, `medoutcon` @ 307b5767, `medshift` @ 0ae0572f). Published-version locators requested from the local research thread (2026-11-29). No cleverly-tmle branch with commits yet.

## Log

One dated entry per step, newest last.

- 2026-11-29: row opened.
- 2026-11-29: claimed as row 105 (plans #963); sources read first-hand from arXiv; published versions blocked (403), local read requested through the coordinator.
- 2026-11-29: [2] published locators landed (plans #980, `sources-published.md`); [1] published text unreadable (no access). Plan rev 1 written.
- 2026-11-29: plan review 1 (amend then implement), remediated to rev 2.
- 2026-11-29: plan review 2 (2 blockers, 2 majors on study sizing and the M10 witness), remediated to rev 3; study cost now about 54 and 93 CPU-h.
- 2026-11-29: plan review 3 (3 majors: g_slow gate, IPSI max_iter, pilot noise in the consistent-cell rule), remediated to rev 4; IPSI study now about 138 CPU-h (budget 180).
- 2026-11-29: plan review 4 (1 major: IPSI consistent family sized at pilot point means), remediated to rev 5; IPSI study back to about 93 CPU-h (budget 120).
- 2026-11-29: plan review 5 (1 major: the own/eff collapse rule rested on a false no-feasible-R claim), remediated to rev 6; collapse rule dropped, IPSI consistent family at R 4,400, IPSI study about 138 CPU-h (budget 180).
- 2026-11-29: plan review 6 (1 major: re-sizing had no ceiling), remediated to rev 7; R ceilings and a fixed extended-pilot path declared; budgets 250 (IPSI) and 150 (static) CPU-h worst case.
- 2026-11-29: plan review 7 clean (0 blockers, 0 majors); minors folded into rev 7.1. Plan approved for implementation.
