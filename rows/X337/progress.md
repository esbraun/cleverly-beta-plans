# X337 progress

## Current state

- State: every study, screen and probe is closed. Main (`ad1a0f39`) is merged in, which joins this change with X351. The independent look at that merge reports 2 blockers and 1 minor; a checker is writing a patch.
- Branches: cleverly-tmle `claude/project-thread-mf2t03` at `a40e3fc1`.
- Open PRs: none. Draft body: [pr-body.md](pr-body.md).
- Running jobs: none.
- Open decisions: whether the floor's dependence on how a user codes a discrete column is closed or stated as a limit. A new grouping rule moves working-model fits and needs refits.
- Next step: take the patch, docs check, ask for a merge slot, the PR and full CI. Then tell the coordinator, because X345 and X347 wait.

## Decisions made while building

- The root check tests the solved endpoint first, then 40 Newton steps from the start. It drops columns that are zero on every fitting row.
- Predictions after a step are not clipped to the 1e-12 guard. A C-TMLE floor is cached per set of rows.
- A discrete modifier is a design column with at most 20 distinct values.
- The fixed pair at .9995 stays under "auto" for the pooled fit before a node (the blip projection), whose outcomes are scaled moments, and for treatment mechanisms in the incremental mediation loop.
- Hazard groups are the followers of each regimen, weighted by policy probability, and on held designs each observed baseline level. A bounded node uses event means on the raw scale. The joint stack takes the widest of its two pairs.
- The likelihood check of the hazard walks also runs at an explicit number. It allows a loss up to 0.1% above that of the start (`_LOSS_SLACK`), which is part of the frozen rule. Checked in small samples ([script](evidence/loss_slack_small_samples.py)): 508 fits at n = 100 to 400 with and without the check. Six moved, by .04 to 1.02 SE, all converged both ways. In each, the check led to a solution whose loss is below that of the start. Without it, five ended above the start and one passed above it on the way. For three tree fits the treated risk moved from .24, .28 and .33 to .45, .46 and .49, where the truth is .43 ([roots](evidence/loss_slack_roots.py)). A slack of .01 to .1 lets some of the worse solutions back, so .001 stands.
- Mediation: an explicit number skips the root check. The incremental loop checks once, after its last pass. Strata do not exist there.
- An estimate takes `separated_score_plugin` when its own score column, or one it reads, has no solution on the rows of the solve. A linear program decides. Other estimates of the solve keep their intervals and read experimental, unless the outcome is yes/no and all separated rows lie in arms with one outcome value. A fold-specific fit with one such fold reports `converged=False`, and the same rule withholds.
- Hazard walks clip after every step, so their group tests read the resolved pair and not the estimate.
- The floor of a working model stacked over cells is the smallest over the cells, so it can differ from the per-regimen fits in the start clip.
- The four missing-outcome comparisons with R `tmle` pass .9995. The other comparisons with R `tmle` at its default stay on "auto" until the screen of plan 5.2 shows whether a draw clips. A leg that moves gets the number.

- Few-events label at registered sizes: isotonic-binding (G31.isotonic) at n = 2,000 takes it in 19 of 20 draws, through a visit-2 regression with 1 to 9 events. The label is set for the whole fit, so the visit-1 risk takes it too. The screen counts how many cells lose their label only through another visit. If there are more, set it per estimate before the merge; no number changes.
- T25, T26.*, T27.continuous and T29.* cite cells fitted at .9995. Six draws of each of the 14 primary scenarios, refitted at "auto", are identical ([script](evidence/mar_default_refit.py)). The rows state the number and this check.

- Frozen while the study and the screen run at `12fe60a9` on `claude/project-thread-31bgud`: no change that moves an estimate or an interval. A label per estimate is allowed.
- Before the merge the docs must name one limit, from the study's reported cell `visits_fixed` (two visits, an outcome nearly fixed by a covariate, risks .0002 and .9998, n = 20,000). Pilot: ATE bias .36 SD, coverage 78 of 100. Without the residual term 1.37 SD and 52 of 100. Every fit takes the few-events label. If the label is set per estimate, a test must show that this case keeps it, for both risks and the contrast.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-25: triage, pilots and plan rev 1.
- 2026-12-25: plan review answered with pilots; plan rev 2.
- 2026-12-25: repeat review answered with pilots; plan rev 3.
- 2026-12-25: second repeat review answered; plan rev 4.
- 2026-12-25: third repeat answered; plan rev 5 sent for independent review.
- 2026-12-25: independent review answered with pilots; plan rev 6.
- 2026-12-25: review of rev 6 answered; plan rev 7.
- 2026-12-25: repeat review of rev 7 answered; plan rev 8.
- 2026-12-25: code, tests and docs pushed at `9d41f90b`; implementation review started.
- 2026-12-25: implementation review: 4 blockers, 5 majors, 6 minors, 2 nits; all fixed, B2 in part ([table](implementation-review.md#remediation)).
- 2026-12-25: repeat review: 2 blockers, 1 major, 2 minors, all fixed ([table](implementation-review-r2.md#remediation)).
- 2026-12-25: third round: 1 blocker, 3 minors, all fixed. Waiting for independent review.
- 2026-12-25: main merged with the split registry. The study phase has its own thread and branch: size pilot, study, screen, and the rows C10, G27 and G39.ltmle.
- 2026-12-25: independent review: 1 major and 7 minors fixed at `dea6004e`. Docs build and docs check pass.
- 2026-12-25: study phase: harness, size pilot, screen tool, study list and label rows on `claude/project-thread-31bgud` ([study phase](study-phase.md)). Pilot brief and the rerun of `ctmle-derivative` filed.
- 2026-12-25: the stored hazard-walk record of a synthetic case moved under the likelihood check. The test now compares it without the check. Branch at the test-only commit after `dea6004e`; the studies keep `dea6004e`.
- 2026-12-25: size pilot read, sizes settled; briefs for the study (3 shards) and the screen (4 shards) at `12fe60a9` ([study phase](study-phase.md)).
- 2026-12-25: label tests and limits of the missing-outcome rows at `dde3195d`, on top of the study branch at `41303f43`.
- 2026-12-27: rerun of `ctmle-derivative` read and registered at `e59fdeb8` of the study branch; queue item 86 done ([study phase](study-phase.md)).
- The few-events limit stays at 10. The red cell sits at about 13 effective events, where the influence curve of the true nuisance functions covers .9385, and .9505 at four times the rows. The docs state the limitation, and the roadmap ledger owns it as `X337-few-events`.
- G39.ltmle.tau2 and tau5 cite the price cells of outcome-floor-targeting at "auto" beside mtp-policy-variance, so the study is no longer exempt from the support rows. Its red cell has a disposition: experimental, since the pooled hazard fit matches no row.
- 2026-12-28: declared study merged and registered at `8ae8ec3f`: 106 of 108 gates, one red cell from few events. Screen shards 1 to 3 read; probe brief filed ([study phase](study-phase.md)).
- The few-events label belongs to an estimate in longitudinal fits without a working model. A risk reads the solves of its own regimen, cause and horizon, a contrast both regimens, an isotonic level its whole curve, and a band everything. Before, a competing risk lost its label through the other cause (canonical-ltmle-competing). Point fits and working models keep one label. No number changes. The first per-cell counts of the screen are void: they marked a cell when any estimator of its key took the label.
- 2026-12-28: screen shard 4 and probe shard 1 read, probe shards 4 to 7 filed; 31 studies recorded as standing at `60ba3cf3` ([study phase](study-phase.md)).
- 2026-12-28: probe shards 2 and 6 read, shard 3 nearly; the probe found that the likelihood check of the hazard walks breaks fits with node bounds. The merge waits for the fix ([study phase](study-phase.md)).
- 2026-12-28: probe shards 3 and 7 read. The node-bound defect is fixed and its 300 draws refitted. `longitudinal-mtp` needs a rerun: its overfitting control failed only through the old clip ([brief](brief-rerun-mtp.md)).
- 2026-12-28: label per estimate reviewed (weak tests, fixed at `c4a21b71`) and reviewed independently ([evidence](evidence-review/label)): clear. Two tests of that check are taken. An older gap it found is X363.
- 2026-12-28: the probe found 28 of 300 `survival-node-bounds` fits that did not converge. The likelihood check read the quasi-binomial loss, which climbs steeply near a declared bound, and refused right steps. At a bounded node it now reads the likelihood of the hazards and allows 5% (`_BOUNDED_LOSS_SLACK`); without a bound the 0.1% limit and the loss are as before. All 300 draws converge and equal the library before the change. The same holds for 4,101 simulated samples in 9 other bounded settings.
- 2026-12-28: review of the first version of that fix: 3 majors, 1 minor, all fixed at `d6dc58b6`. Repeat: 0 blockers, 0 majors, 3 minors, taken at `3c04a6b5`. One stays a stated limit: a bounded group about 400 times the size of a group at a free node can hide a false solution there. That fit reports `converged=False`.
- 2026-12-28: `longitudinal-mtp`, `in_sample_control`: over 300 draws its SE ratio moves from .66 to 1.18 and its coverage from .65 to .96. The learner repeats every outcome in sample, and the old clip at .0005 turned that fit into false residuals. The cross-fitted cell does not move and no support row cites the pair. It is rerun.
- 2026-12-28: probe shards 4 and 5 read, so the probe is closed. Only the rerun of `longitudinal-mtp` holds the merge.
- 2026-12-28: independent review of `d6dc58b6` checked: no blocker or major left, no estimate moves, no repeat due. Its patch (a sentence on the fallback without a limit, and tests that read the likelihood) is taken unchanged at `ad53fe10`.
- 2026-12-28: the rerun of `longitudinal-mtp` is registered at `70b16911`: the in-sample overfitting control is red (SE ratio 1.199, coverage .9604), and nothing else changes. The study phase is finished.
- 2026-12-28: rerun of `longitudinal-mtp` registered: the in-sample overfitting control has lost its power (SE ratio 1.199, coverage .960). Owner on the roadmap: `X337-overfitting-control`, margins unchanged.
- 2026-12-28: main merged at `3267dcb4`. The coding-free solves of X351 take the resolved floor and the check for a score without a solution. Six studies new on main are screened: five do not move, `few-cluster-longitudinal-msm` moves in one of 25 draws by 4e-5 SE.
- 2026-12-28: own review of the merge: 0 blockers, 0 majors, 3 minors. A clustered estimate without a solution keeps its status, so no plug-in interval shows (`a40e3fc1`). The third point is older and is X374.
