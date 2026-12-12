# X165 progress

## Current state

- State: fixing. Audit done at tmle 7f92b9e2: promises P1-P34, probes, findings F1-F11, findings review 1, coverage C1-C7 (C6 done at L0 with an estimated R1 learner time).
- Branches: plans `claude/project-thread-295nza`; tmle `claude/project-thread-295nza` (F1 + F2, worktree /home/user/tmle-fix) and `claude/x165-minors` (F3, F4, F5, F7, F9, worktree /home/user/tmle-minors, built on the first).
- Merged: cleverly-tmle #1090 (F1 + F2 + joint cell rule, 86cadf0c, 12-09), #1096 (minors, 6bf876bf, 12-10) and #1138 (F10 cell floor K = 5 with its registered study, 039eb2e5, 12-11). and #1142 (F10b refusal + repeated cross-fitting, bc294897, 12-11). No open tmle PR.
- Running jobs: none. F10 primary finished 12-11 (results 8c202b3a): K = 5, all bands pass, boundary holds; registered in #1138.
- F10: DONE. Merged as tmle #1138 (039eb2e5); branch claude/x165-f10 deleted. CI fixes on the PR: legacy seed-root entries for 2026120901/02 (shared with inverse-weight-calibration-families), `population_fit` moved out of the oracle file into tests/studies/structural_nested_mean_laws.py, two modules added to the study-import tier.
- Open decisions: Eric chose "Split into floor + 2-fold fix" on the split card (12-10 17:53Z), as implemented. Two older cards (how K is judged; close-call cells) still open, recommended options implemented. Eric rated F1 and F10 major, fix after audit phase (cards, 2026-12-09).
- F10b (2-fold interval defect): plan rev 3 at `fixes/F10b/plan.md` (Eric chose B 12-10 17:52Z: refuse single splits below 5 realized folds + `repeats` with the median rule, valid at 2-4 folds with repeats >= 11). Implemented on tmle `claude/x165-f10b` (worktree /home/user/tmle-f10b, from c9da6c5a; tests need `PYTHONPATH=src` with the tmle-f10 venv): part A c9ec73ed/dc995be6, part B 97ccad95/5c1a4b78/2da4de85, review remediation 224f047a. Implementation review 1 at `fixes/F10b/impl-review-1.md` (0 blockers, 1 major, 8 minors, all fixed). Repeated fits read experimental until the few-fold study registers (then add a `G42.repeated` row). BlipProjection draws its own folds (not covered; D7). PAUSED (Eric 12-10 20:59Z: stop work not needed for the next PyPI release): the few-fold study (declaration `tests/studies/snmm_few_folds.py`, design review, runner brief, plan section 5 / Rev 3) waits until after 0.2.11. The code ships in 0.2.11: after the F10 PR merges, open the F10b tmle PR (stacked on claude/x165-f10; merge main, targeted tests, docs-impact waivers: pull-requests, testing-strategy, technical-reference/index, refutation, results-assessment) stating the 5-fold threshold rests on Remark 3.1 plus the measured 10-fold arms and that repeated fits read experimental until the study registers. D7 asked of the coordinator.
- Scratch: /tmp/audit-X165, /tmp/x165-review, /tmp/x165-planreview, /tmp/x165-implreview, /tmp/x165-minreview, /tmp/x165-f10-designreview{,2,3}, /tmp/x165-f10-remed, /tmp/x165-f10-remed2 (delete at row close, with worktrees /home/user/tmle-fix, /home/user/tmle-minors, /home/user/tmle-f10, /home/user/tmle-f10b).
- F10 constraint: registered SP at n=500 has min k_eff 8.6 (rows/X165/fixes/F10/registered_keff.py); a floor K <= 8 moves no registered study, K = 10 would need an SP n=500 rerun.
- TRACKER: X165-F10 is row 9n, X165-F3..F9 row 9o (renumbered after X162 took 9k/9l and X164-F6 9m).
- Next step (PAUSED until 0.2.11 ships, Eric 12-10 20:59Z): the F10b few-fold study: declaration tests/studies/snmm_few_folds.py, Opus design review, runner brief, run, then a `G42.repeated` support row and drop the experimental label on repeated fits; then close the row. Worktrees and scratch are deleted; start from tmle main. F10b release notes are in docs/development/release-notes-0.2.10.md (the file merged PRs since 0.2.10 use for the next notes). F6 (G66 id) with X182. F8 goes with X168-F2 / X183. F11 is X137's; missing SNMM/BP guard noted to X141. D7 cross-estimator check is queued with the coordinator (after 0.2.11).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-09: claim moved to thread "Deliver audit row X165"; audit started against tmle main 7f92b9e2.
- 2026-12-09: probes p01 to p07 run (SNMM, blip projection, learned regimen, separable): smokes show no alarm; candidate findings noted for promises/findings step.
- 2026-12-09: findings F1-F9 filed; findings review 1 remediated; F1 plan rev 2 passed plan review 1.
- 2026-12-09: F1 + F2 implemented. Implementation review (Opus) said ready after remediation, and its findings were fixed in 714adec5. Notebook model-based-over-time re-executed. Opened cleverly-tmle #1090.
- 2026-12-09: minors implemented; implementation review (Opus) found F3 too broad and F9 advising a fold change, plus F7 narrowing; all fixed (6b3cb848); opened cleverly-tmle #1096.
- 2026-12-09: r04b on the fix: count rule refuses 153 of 200 reps; the 47 survivors cover 0.68 on the A1 blip and node-1 intercept, 12 warned. Filed F10 (major proposed).
- 2026-12-09: C6 ladders done (SNMM, blip, learned, separable); overhead passes, memory breaches filed as F11 (owner X137); evidence notes for X137 and X141.
- 2026-12-09: F1 joint cell rule (all-level complement, one-hot reference, three-level joint sets) added to #1090 after an Opus review (ad7acacc).
- 2026-12-09: F10 plan rev 2 and rev 3 after plan reviews 1 and 2 (k_eff floor, registered laws' k_eff table, study redesign).
- 2026-12-09: F10 plan review 3 (sign-off of rev 3, ready with changes) applied as rev 4.
- 2026-12-09: Eric rated F10 major, fix after audit phase. Floor implemented (a5053278); study, driver and design test written; study design reviews 1 to 3 (Opus) remediated through 561b3cd6; plan rev 5. Cards to Eric on judging K and close-call cells.
- 2026-12-10: #1096 package check failed on scikit-learn 1.10 (C deprecation); merged main with the <1.10 cap (#1120), all 33 checks green, admin-merged (6bf876bf).
- 2026-12-10: F10 tune + pilot run (10.3 CPU-h); pilot stopped at the gate (rule review): only the 2-fold arms bind, a 2-fold interval defect, not the floor ([pilot gate review](fixes/F10/pilot-gate-review.md)). Split card to Eric.
- 2026-12-10: F10 branch merged main; floor family gated on 1- and 10-fold arms, resize stage (R = 2,400), design review 4 (Opus) remediated (c9da6c5a); plan rev 6; primary brief 2.
- 2026-12-10: plans #1545 merged (F10 rev 6, primary brief 2). F10b plan rev 1 (Opus high) and plan review 1; rev 2 recommends a few-fold refusal plus a measured 5-fold arm; repeats is option B on a card.
- 2026-12-10: Eric chose F10b option B; plan rev 3; implementation started on tmle claude/x165-f10b.
- 2026-12-10: F10b plan rev 3 merged (plans #1549). Parts A and B implemented on tmle claude/x165-f10b; implementation review 1 (0 blockers, 1 major: refuter refits of valid clustered fits were refused) remediated in 224f047a.
- 2026-12-10 21:05Z: Eric paused non-release work. F10 primary keeps running; F10b code lands for 0.2.11 after the F10 PR; the few-fold study is paused until after the release.
- 2026-12-11: F10 primary passed (K = 5); registered; tmle #1138 merged (039eb2e5) after three CI fixes. F10b merged main, 1,436 targeted tests pass, docs-impact passes with three waivers; tmle #1142 opened.
- 2026-12-11: tmle #1142 merged (bc294897) after two CI fixes (seed-site audit entry; a history-rows witness fit moved to in-sample). Release work for X165 done; few-fold study waits for 0.2.11.
