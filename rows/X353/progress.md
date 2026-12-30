# X353 progress

## Current state

- State: building from plan rev 11.
- Branches: cleverly-tmle `claude/project-thread-qe7h19`, with main `fcae02df` merged. The 358 entries are in `20d12fd2`.
- Open PRs: none.
- Running jobs: `measure_six.py` on the old library `3d1c9e1f` (check of the tool; folder and log are on the build machine).
- Open decisions: none.
- Next step: the verdict of the independent review on the change, and its reading of the repaired tool. Enter the result of the tool's check in section 5a. Then send [floor-measure-brief.md](floor-measure-brief.md) and [study-brief.md](study-brief.md) with their commits.

## What the build found

- **Count of flagged fits (plan, section 8, step 1).** No flagged fit in `option-stopping-ltmle`, `replicate-weight-ltmle`, `longitudinal-calibration`, `long-horizon-ltmle`, `long-horizon-categorical-ltmle` and the two thin-projection studies. They are unaffected. The parity runs of the long-horizon studies were not replayed: they use the same laws.
- **Clustered end-of-study studies.** 40 draws of each cell with 4 to 8 clusters: 2 of 400 fits of `few-cluster-arm-means-cross-fitted-ltmle` and 3 of 400 of `few-cluster-floor-cross-fitted-ltmle` are flagged, all with 4 or 5 clusters. Both get a row in `recorded-before.md`. `cluster-mass-concentration`: none in 90 fits. `few-cluster-cross-fitted-ltmle` and `clustered-crossfit-ltmle` have at least 20 clusters and get no row.
- **`boundary-node-ltmle`.** All 1,000 primary draws at both versions. Coverage .926, .941, .946 becomes .926, .941, .948 (always, never, contrast). SE ratio 1.26, .95, 1.17 becomes 1.66, .98, 1.47. The study stands.
- **Shipped code against the prototype.** 1,542 estimates of 22 families agree. The prototype had one fault: at an earlier horizon it read the mass from the last horizon's state. The code reads each horizon's own state, so the pilots run again.

## Where the build departs from the letter of the plan

1. At an iterated-mean node that does not draw, the weight at the plan takes the cumulative numerator through the node before it. A mutation test covers it.
2. A hazard cell at a follower limit that `_limit_cells` keeps from the shipped list gets no order and no mass either.
3. The mass reads each horizon's own reported state.
4. The study: `primary` also runs as a reported property cell with 1,000 fits, so that all its horizons are published (32,200 fits in all). The driver judges the unseen-history rule again on every draw, not on the first 200. The controls are named `binomial`, `one_cut` and `share_cuts`.

## Log

One dated entry per step, newest last.

- 2026-12-28: row opened.
- 2026-12-28: defect measured on `supported` policy fits, six bounds compared, plan rev 1 written.
- 2026-12-28: plan review: 1 blocker, 4 majors. Rev 2 with new pilots (1,000 fits a cell) and replays of the other survival studies.
- 2026-12-28: repeat review: 1 blocker, 4 majors. Rev 3 orders the cuts by weight; all pilots run again.
- 2026-12-28: second repeat: 1 major. Rev 4 orders by the chance before the bound; no pilot changes.
- 2026-12-28: third repeat: 1 major, closed in rev 5. Plan sent for the independent challenge.
- 2026-12-28: independent challenge checked: 0 blockers, 5 majors, 4 minors. No hold.
- 2026-12-28: plan rev 6. Static cell piloted (1,000 fits), eight pilots run again, pass probability .94.
- 2026-12-30: second round of the challenge: 1 blocker, 3 majors, all confirmed. Rev 7 with all pilots run again on cleverly-tmle `3447345d`; a fresh check closes the blocker and the majors.
- 2026-12-30: claimed for the build.
- 2026-12-30: count of flagged fits done, none found. Library change `f0ef35a8` and its tests `af7ba8c3` pushed.
- 2026-12-30: `boundary-node-ltmle` refitted at both versions: it stands. Study modules written; the pilot runs.
- 2026-12-30: pilot of the study with the shipped code done: every gate passes, joint chance .92. `rare_mid` gets 4,000 fits instead of 2,400, because it alone is below .98. Implementation review in; plan rev 8 adds section 5a.
- 2026-12-30: section 5a changed before any replay: step B reads the static entries only; a shared entry of X385 rises where the screen leaves it at risk. The screen script (`probes/floors/screen.py`) reproduces the committed standard errors on 9 configurations tried for timing.
- 2026-12-30: findings of the implementation review fixed (`1cc8ce36`), 1,367 targeted tests pass. With 4,000 fits for `rare_mid` the pilot gives the study a joint chance of .96. A raise in `ENTRY_RAISES` now also lifts the identity working-model entry (`06f4f26a`), as the review of X385 asked; section 5a gets that sentence together with the findings of its own review. The smoke of the study (two shards of 40 draws and their merge, 520 fits, 0.39 CPU-seconds a fit) found one defect, a sample size named twice, fixed after it. The brief of the run is [study-brief.md](study-brief.md).
- 2026-12-30: [independent review](independent-review-5a.md) of section 5a: 2 blockers, all 9 findings confirmed ([check](independent-review-5a-check.md)). Rev 9 measures on the shipped library.
- 2026-12-30: rev 10. The change cannot move an end-of-study interval, and only those read `supported` below 40 clusters. The 200 curve entries read 40, not measured, and nothing is measured before the merge. Main `fcae02df` merged, 624 targeted tests pass.
- 2026-12-30: rev 11 after the second review of section 5a. New tool `measure_six.py`, library marks 358 entries, `outcome-floor-targeting` refitted (604 draws, no gate turns).
- 2026-12-30: rev 12 after the independent review of the finished change. Library, study and tool repaired; new pilot of the study (24,000 fits); 8,818 neighbouring tests run, 7 failed and pass after two test files followed the floors of rev 11.
- 2026-12-30: second independent review complete, its two minors written in (`71d6b412`, with main merged; 12,236 static checks pass). The tool for the six floors reproduces the committed run: 39 keys, 314 looks, 3,096 pilot cells, all equal; no damaged record got through.
- 2026-12-30: the study ran, 37 of 37 gates pass. Third independent review of the floor tool: 7 findings, all repaired and tried (`5555df3d`). The brief of the six floors names its commits.
- 2026-12-30, moved here from `row.md`:
  - 2026-12-30: Library change and tests pushed. No flagged fit in the studies not yet replayed, and `boundary-node-ltmle` stands after a refit of its primary at both versions ([progress](progress.md)).
  - 2026-12-30: `outcome-floor-targeting` refitted where its intervals move: no gate turns.
  - 2026-12-30: the finished change asks for its independent review, with the design of the study and the tool for the six floors. Held until the review is checked.
- 2026-12-30: A session that did not build the change read the [third review](independent-review-3.md) and the repairs `ff246d6b..5555df3d` of `measure_six.py`, and narrowed the hold: the run of the six floors may start. The review holds the run until its gaps are closed. It does not say in its text that no further reading is needed, so this reading stands for it. The repairs close the three majors and change no draw, look, limit or gate. On `71d6b412`, two short pilot keys (24 draws) and one short property key (40 draws) give the same files with and without the new checks, apart from the run times, and a stale checkpoint is not read.
- 2026-12-30: the study is registered at cleverly-tmle `76bac3d8`: evidence page, grid row, two audit screens, 5 clause bindings. The property differential reads 35 of the 86 cells (17 with a verdict and the rule rows that the status gates read), 901 kinds, none disagrees with the rule. The static tier passes (12,250), and so do the study's tests and the docs build. [pr-body.md](pr-body.md) holds the study's result; `SIX_RESULT` and `CHECKS` are still open. What the study shows beyond its gates is on the page's limitations: too low coverage with a wrong hazard model and few treated rows (F31).
- 2026-12-30: the six floors ran (106 property keys, no error) and all 912 gated cells pass, so [all six keep their number](six-floors.md). Waits for the one reading of the short diff and the six verdicts.
- 2026-12-30: [closing reading](independent-review-4.md) of `ff246d6b..5555df3d` and of the six verdicts. The 912 cells, recomputed apart from the tool, give the same decisions, and none is missing. Corrected in [six-floors.md](six-floors.md): the closest ratio bound rests on 1,000 draws, not 8,000. Two minors on the tool stay open for its next use: swapped draws escape the check when an estimate has no kept row, and the ranges are checked when the record is read, not before the seal. Neither occurs in this record.
