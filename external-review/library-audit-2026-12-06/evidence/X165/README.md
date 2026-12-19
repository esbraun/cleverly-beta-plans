# X165 evidence kept after the row closed

Row X165 (learned regimens, separable effects, blip projections and the SNMM; audit wave 4)
closed on 2026-12-18. These files outlive it because findings X165-F1 to F11 cite them, and so do
X137's and X141's evidence files and X137's part 3 study code (`x165_routes.py`).

Its code merged in these cleverly-tmle PRs:
- #1090: F1 (the per-feature level count and joint cell rule, the identification-ratio warning) and F2.
- #1096: the minors F3, F4, F5, F7 and F9.
- #1138: F10, the cell floor K = 5 (study `snmm-cell-floor`).
- #1142: F10b code, the few-fold refusal and repeated cross-fitting.
- #1199: the few-fold decision study `snmm_few_folds` and the D9 learner-failure redraw.
- #1201: the distinct-split rule and the repeated support-key options.
- #1214 (11329cf3): the registered 2 x 11 study `structural-nested-mean-repeated` and support rows
  `G42.repeated` and `G42.repeated_covariate_feature`.

## Files

- `scope.md`, `promises.md`, `coverage.md`: the audit's scope, promise inventory (P1 to P34) and
  the C1 to C7 verdicts at pin `7f92b9e2`.
- `findings-review-1.md`: the findings review that confirmed F1 to F8 and added F9.
- `probes/`: every probe the coverage file and the findings name (`p01` to `p08`, review probes
  `r01` to `r04b`) and `x165_routes.py`, the X145 harness routes that X137 part 3 and X141 p3 reuse.
- `scale/`: the L0 tables behind F11 and `run_r0.sh`, which reruns them from the audit folder.
- `fixes/F1/`: the F1 plan and its review, with prototype probes.
- `fixes/F10/`: the floor plan (rev 6), its plan and design reviews, the pilot gate review that
  split off F10b, the runner briefs, and the `q01` count-against-coverage tables.
- `fixes/F10b/`: the few-fold plan (rev 3), the decision-records plan (rev 3, which chose route
  (d)), the reviews, and the runner briefs of the few-fold study and the 2 x 11 rerun.

The row's progress log is in git history before the close (`archive/INDEX.md` gives the commit).

## How each finding ended

| finding | outcome |
| --- | --- |
| F1, F2 | fixed here, #1090 |
| F3, F4, F5, F7, F9 | fixed here, #1096 |
| F6 | handed off to X182: #1106 renamed the learned three-node row `G47.three_node` (with X182-F15) |
| F8 | handed off to X183 with X168-F2: #1116 |
| F10 | fixed here: floor #1138; F10b in #1142, #1199, #1201 and #1214 |
| F11 | handed off: the history-design memory to X137 (part 3, #1140); the missing outer memory guard on SNMM and `BlipProjection` stays with X141 (`external-review/library-audit-2026-12-06/evidence/X141/audit-evidence-X165.md`) |

## Eric's decisions on this row

These applied to X165 only, so they lived in its plans (guide/decisions.md keeps only decisions that
bind every thread). They are kept here with the plans that carry them.

- 2026-12-09 04:49Z: F1 stays major, not blocker (the findings review put the literal severity
  reading on a card).
- 2026-12-09: F10 is major, fixed after the audit phase.
- F10 cards of 2026-12-09 and 2026-12-10, whose answers the plans do not record: how the floor
  study judges a cell (coverage of the shipped interval, three outcomes: pass, fail, or
  unresolved with one top-up; `fixes/F10/plan.md`, "What changed from rev 4"), and the pilot-gate
  split (F10 gates its floor on the 1- and 10-fold arms, and the two-fold interval defect becomes
  F10b; `fixes/F10/pilot-gate-review.md`, "Proposal"). The declarations implemented the
  recommended option of each, and the F10b option-B card below builds on the split.
- 2026-12-10 17:52Z: F10b option B. Refuse single splits below 5 realized folds and add repeated
  cross-fitting, with `G42.repeated` covering 2 folds x at least 11 splits
  (`fixes/F10b/plan.md`, "Rev 3").
- 2026-12-16 16:06Z (answered in the thread): the few-fold study commits summaries and a slim kept table; raw chunks stay
  on the checkpoint branch, pinned by sha256.
- 2026-12-16 22:49Z: D9 option (b). A repeated SNMM fit redraws a split whose nuisance learner
  fails, within the 3S cap, and records it (#1199).
- 2026-12-17 21:01Z: route (d), the 2 x 11 rerun of `structural-nested-mean`'s licensing cells as
  an ordinary `StudyRecord`, rather than a decision-record evidence kind or documentation only.
  #1201 and #1214 follow the recommended answers to E1 to E6 of
  `fixes/F10b/plan-decision-records.md` section 11 (E6: no decision-record kind was built).

## Follow-ups after the close

- **cleverly-tmle #1216, "SNMM honors n_jobs"** (branch `claude/x165-snmm-njobs`): open at the
  close and not blocking it. X141 found that `StructuralNestedMean` started no workers at any
  `n_jobs`. The X165 thread owns the PR and drives it to merge. Whichever of #1216 and X141's SNMM
  memory guard merges second adds a worker term to the guard, or refuses `max_memory_bytes` when
  `n_jobs > 1`.
- **D7, two-fold single-split coverage in other estimators.** F10b's plan (section 6) asked the
  coordinator to queue an audit of 2-fold single-split coverage at n = 500 for LTMLE, SDR, IPSI,
  TMLE and `BlipProjection`. No TRACKER row or queue item holds it at the close.
