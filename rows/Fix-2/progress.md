# Fix-2 progress

One dated entry per step, newest last.

- 2026-11-12: row opened; diagnosis (`diagnosis.md`, scripts in `diag/`) and plan rev 1 (`plan.md`) written.
- 2026-11-12: plan rev 2 (review findings M1 to M6, m1 to m14); reconciled with Fix-3's plan (shared `kish_count`, separate df rules, the band keeps its family, D7); `sources.md` applied, common-df arm added (`diag/commondf.py`, `diag/withheld.py`).
- 2026-11-12 22:10Z: Fix-3 accepted D7 as written (through the coordinator). Its PR 2 keeps df-floored estimates in the band on `plugin_std_error`, refuses the band as `"constant_arm_cell"` for a constant arm cell, records which trigger fired on each withheld estimate, and takes `kish_count` with no floor; its plan rev 2 is being written on that basis.
- 2026-11-12: Fix-3 plan rev 2 (plans `f2f73f1`) changed shape after accepting D7: no estimate is withheld on its df; bounded binary-outcome targets take the range-logit interval; the one withheld status, `"constant_arm_cell_plugin"`, refuses the band as `"constant_arm_cell"`. D7's df-floored case is moot.
- 2026-11-12: plan rev 3: the rev 2 re-review (3 majors, 13 minors) addressed; code rows re-read on cleverly-tmle `1702164b`; `diag/heldout.py` planning read of the held-out strata cell (n = 1,000: 0.9345 gated, pass probability 0.70 at R = 4,000; n = 1,500: 0.9565 with the default band already at 0.945); the cell stays at n = 1,000, declared at risk and licensing no row; `diag/withheld.py` withdrawn.
- 2026-11-12 22:38Z: Fix-3 agreed to split its withheld status for its rev 3: `"constant_arm_cell_plugin"` (constant cell, and contrasts that inherit it) and `"out_of_range_plugin"` (on or outside bounds). The band refuses only on the first; out-of-range keeps the existing logit refusal and the identity band.
- 2026-11-12: plan rev 3.1: the rev 3 re-review (2 majors, 4 minors) addressed; `diag/sizing.py` gains control-clause draws (`--plan`); declared R is the larger of the 11-cell and red-shape pooled rules with clauses (5,200 on planning values); the held-out cell becomes a reporting row.
- 2026-11-12 23:20Z and 23:30Z: Eric chose D2 (b), keep the owner until the default flips, and D1 (a), option first.
- 2026-11-13: implemented on cleverly-tmle `claude/project-thread-obrtl5` (b80a8749 to 2ae81881). The design review found 1 blocker and 4 majors, all fixed; the re-review reads "ready for pilot". The held-out cell became the reporting study `band-t-reference-held-out` (plan rev 3.2). The deviations are in `implementation-notes.md`; the pilot brief is `pilot-runner-brief.md`.
- 2026-11-13 01:45Z: pilots done (cleverly-tmle b5feea18, 30 min on 4 cores). t band 0.950 / 0.941 / 0.955 on the red cells (normal 0.945 / 0.933 / 0.946); held-out 0.9575 with 1.1% constant cells. The declared sizing found no R up to 8,000 (the gain clauses), which is the declared stop.
- 2026-11-13 03:28Z: Eric chose "gate coverage only" (plan rev 3.3, a11bcf62); R = 5,600. Main run brief: `run-runner-brief.md`.
