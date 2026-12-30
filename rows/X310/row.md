---
order: 294
title: [Audit two-fold single-split coverage](scope.md)
status: done, library PR #1373 merged
owner: thread "Prepare two-fold study registration [X310]"
next: merge the library PR when CI is green, then close the row.
---

## Log

- 2026-12-21: X310 opened from X165-F10b D7.
- 2026-12-22: claimed by thread "Build two-fold coverage study (X310)" for the implementation phase.
- 2026-12-22: Eric: a new study is sized so that all its gated cells pass together with chance at least 90% when the method is right. X310 meets it at 0.93 to 0.98 ([declaration](declaration.md)).
- 2026-12-22: design review clean after a repeat and a confirmation ([review](design-review.md)); [runner brief 1](runner-brief-1.md) written.
- 2026-12-22: stage 1 stopped on a sample that the library refuses. The driver now counts it as a failed fit; reviewed twice, and restarted from the start at `feec0717` ([design review](design-review.md), "Driver failures").
- 2026-12-22: stage 1 read ([reading](readings/stage-1.md)). All 18 controls hold. Two folds are a K defect for `LTMLE`, `SequentialDR` and `LongitudinalIPSI` on correct nuisances; `TMLE` passes; `BlipProjection` is open.
- 2026-12-23: stage 2 runs. Google workers pinned to one CPU each after a thread slowdown in `blip:ad`; no number changes ([progress](progress.md)).
- 2026-12-23: cloud part of stage 2 read ([reading](readings/stage-2-cloud.md)). `LTMLE`: two folds a K defect, five folds pass. `TMLE` needs its declared second look.
- 2026-12-23: `TMLE` second look read ([reading](readings/stage-3-tmle.md)). Two folds not shown to cover, five folds pass.
- 2026-12-24: X316 (`codex/x316-risks` @ b8da26d12e79) will add measured targets in `_support_rows.py`. X237 #1303 @ f2bc91d981e4, X310 @ feec0717c49 and X313 @ 03b22e46480 may land ahead of X316. First ready lands first. X316 takes earlier merges before its PR and checks width, fold and exemption changes. No hold requested.
- 2026-12-24: X317 (`codex/x317-targets` @ b8da26d12e79) covers G42 targets. First ready lands first subject to existing dependencies. X317 takes earlier merges and checks shared support labels, inventory and tutorial output before PR.
- 2026-12-24: X325 (fold variance and known ATT mass at b8da26d12e79) may overlap X310 (`claude/x310-fold-axis` @ c7bdc39ac01) on tmle.py and cv-tmle.md. First ready lands first within existing dependencies. X325 takes earlier merges and checks the affected routes before PR. No hold requested.
- 2026-12-24: stage 2 read in full ([reading](readings/stage-2.md)); repeated two-fold fit read for `TMLE` and `LTMLE` ([reading](readings/repeat-tmle-ltmle.md)): not a clean repair.
- 2026-12-24: registration phase opened in a second thread. Main merged into `claude/x310-two-fold`; [registration plan](registration-plan.md) reviewed. `TMLE`'s standard error changed on main after the run (PR #1257), so its reading is being checked against the new one.
- 2026-12-24: plain `TMLE` at five folds declared as `five-fold-cvtmle` in a third thread, reviewed twice, run as is at `668ac528` ([declaration](five-fold/declaration.md), [brief](five-fold/runner-brief.md)). It decides whether the two T02 rows go to five folds.
- 2026-12-24: `five-fold-cvtmle` read: all 33 gated rows pass, so both T02 rows go to five folds ([reading](five-fold/reading.md)). The registration thread takes the artifacts at `3d4d0e98` into the library branch.
- 2026-12-24: Eric: refuse one split of two to four folds for `TMLE`, `LTMLE`, `SequentialDR` and `LongitudinalIPSI`. Built with the registration of `five-fold-cvtmle` on `claude/x310-two-fold` and reviewed ([registration plan](registration-plan.md), section 9). The PR waits for briefs 6 and 7.
- 2026-12-24: [independent review](independent-review.md) of `4860e529` [checked](independent-review-check.md): no blocker. Before the PR, settle findings 5 (what "at least the measured count" assumes, and `G66`) and 6 (the declared `TMLE` run with the present standard error), and fix 2, 4, 7 and 9.
- 2026-12-24: Eric: the G66 rows keep support at more folds than their studies measured, in spite of the fold reversal in `blip:cs` ([plan](plan.md), section 5.2, amended). The review's other findings are answered ([registration plan](registration-plan.md), section 9). `TMLE` gets a second declared round at its present standard error.
- 2026-12-24: `TMLE` runs again at its present standard error, on new seeds ([round 2](round-2/declaration.md), reviewed twice): the refit of the first draws moved a gate, and five folds with adaptive learners were never read at that standard error.
- 2026-12-25: round 2, stage 1 read ([reading](readings/round-2-stage-1.md)): all controls hold, five folds pass every gate in both cells, two folds under-cover against ten with adaptive learners. The declared second look of `tmle:ad` remains ([brief 9](runner-brief-9.md)).
- 2026-12-25: round 2 of `TMLE` read in full ([reading](readings/round-2.md)): two folds a K defect, five folds pass every gate, all controls hold.
- 2026-12-27: repeated two-fold fits of `SequentialDR` and `LongitudinalIPSI` read ([reading](readings/repeat-sdr-ipsi.md)): a clean repair for `LongitudinalIPSI`, not for `SequentialDR`, which withholds 5.8% of its standard errors. The refusal stays as built.
- 2026-12-30: round 1 read in full with brief 6 ([reading](readings/round-1.md)): `BlipProjection` passes at five folds and is undetermined at two. Stored fits checked on today's main: only `BlipProjection` has a new standard error, and its five-fold pass stands.
- 2026-12-30: main `fcae02df` merged, round 1 packed, implementation review of the result clean of blockers (1 major, 5 minors, fixed). The major changed when a refit is refused, so the finished change goes to a repeat independent review.
- 2026-12-30: [repeat independent review](independent-review-2.md) of `962e6322`: 1 blocker, 4 majors, 1 minor, all repaired at `2787f4b8` ([answers](independent-review-2-check.md)). One part of the blocker is answered in text and waits for the reviewer.
- 2026-12-30: X380 (cleverly-tmle PR 1371) moves some `BlipProjection` standard errors. The library PR of X310 owes a row in `recorded-before.md` that names X380, and a note on its evidence page.
- 2026-12-30: [reading of the repairs](independent-review-3.md): 1 blocker, 4 majors, 1 minor. Repaired at `563bd64b`, except saved results (no compatibility is kept) and the records of single splits, which X403 takes ([answers](independent-review-2-check.md)).
- 2026-12-30: [independent review](independent-review-4.md) of `563bd64b`: may merge, 0 blockers, 0 majors, 1 minor (a sentence, fixed). Hold lifted. Main with X380 merged at `82e9be2a`: the refitted `blip:cs` draws hold no outlying standard error and five folds still pass.
- 2026-12-30: library PR #1373 merged at `3896fb6b`. `TMLE`, `LTMLE`, `SequentialDR` and `LongitudinalIPSI` refuse one split of two to four folds, `five-fold-cvtmle` is registered, and `BlipProjection` stays open at two folds. CI on the first head failed about 20 tests that fitted two to four folds or read an inventory without the new study; fixed before the merge.
