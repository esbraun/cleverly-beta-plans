# Fix-2 progress

One dated entry per step, newest last.

- 2026-11-12: row opened; diagnosis (`diagnosis.md`, scripts in `diag/`) and plan rev 1 (`plan.md`) written.
- 2026-11-12: plan rev 2 (review findings M1 to M6, m1 to m14); reconciled with Fix-3's plan (shared `kish_count`, separate df rules, the band keeps its family, D7); `sources.md` applied, common-df arm added (`diag/commondf.py`, `diag/withheld.py`).
- 2026-11-12 22:10Z: Fix-3 accepted D7 as written (through the coordinator). Its PR 2 keeps df-floored estimates in the band on `plugin_std_error`, refuses the band as `"constant_arm_cell"` for a constant arm cell, records which trigger fired on each withheld estimate, and takes `kish_count` with no floor; its plan rev 2 is being written on that basis.
- 2026-11-12: Fix-3 plan rev 2 (plans `f2f73f1`) changed shape after accepting D7: no estimate is withheld on its df; bounded binary-outcome targets take the range-logit interval; the one withheld status, `"constant_arm_cell_plugin"`, refuses the band as `"constant_arm_cell"`. D7's df-floored case is moot.
- 2026-11-12: plan rev 3: the rev 2 re-review (3 majors, 13 minors) addressed; code rows re-read on cleverly-tmle `1702164b`; `diag/heldout.py` planning read of the held-out strata cell (n = 1,000: 0.9345 gated, pass probability 0.70 at R = 4,000; n = 1,500: 0.9565 with the default band already at 0.945); the cell stays at n = 1,000, declared at risk and licensing no row; `diag/withheld.py` withdrawn.
