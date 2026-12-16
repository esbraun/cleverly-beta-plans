# X170 progress

## Current state

- State: implementation phase, thread "Speed up continuous-time survival fits (X170)" (the X136 thread, 12-16). 0.2.11 shipped with F3 open.
- Code branch: cleverly-tmle `claude/project-thread-8jhxx3-x170` (worktree built on X171-F5, PR #1180, which it merges in). Commits: S2 cherry-picked, S1 (final pass on kept times), memory model (`_variation(n, J, M, G, Q)`), C1 (walk priced in `planned_fits`, `CostWarning` before any learner, `tests/unit/test_continuous_survival_cost.py`), C3 docs (TR "Run time", budget sentence, user guide).
- Plan deviations (plan-f3.md): S1's NaN fallback dropped (a mutation test showed NaN spreads identically on both grids); S4 skipped (0 retry trials in the 6k profile); n_jobs gives no walk speedup (calibration-c1), so the price passes none.
- Calibration: [scale/calibration-c1/](scale/calibration-c1/README.md).
- Open decision: card to Eric 12-16 on how F3 closes (amend threshold and state cost, recommended / new linear-cost estimator / keep open).
- F4: X171-F6's 2 GiB default cap is on main (#1144); verify at R0 in the re-measure.
- Implementation review (Opus medium) done and remediated on 9cfc0cd6: bootstrap replicates priced on their workers, one-pass arguments kept for the fit, memory-test term, fixture, docs.
- Re-measure: [brief-remeasure.md](brief-remeasure.md), design review (Opus medium) remediated; read rules registered in the brief. Runner (Sonnet medium) requested from the coordinator; results to plans branch claude/x170-remeasure.
- Re-measure done (plans #1655) and read: [scale/remeasure/reading.md](scale/remeasure/reading.md). F4 fixed (R0 peak 1.86 GB; cap cost inside the line on default walks; long-walk trade-off stated in the TR). F3: 7% faster fit at 10k, still quadratic; R0 walk unfinished at 3 h. Open decision: Eric's card on F3's close.
- Code merged: cleverly-tmle #1191 (74db1283, 2026-12-16), after X171-F5 #1180. F4 closed (fix-table 9s dropped).
- Next: Eric's card on F3 (9r). Amend: record the amended threshold in the finding and close the row. New estimator: plan a linear-cost route (binned walk on a data-driven grid) as a new part. Keep open: leave 9r with this evidence.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-10: audit restarted at f29d9f85; probes law.py, p01, p02 committed.
- 2026-12-10: probes p03-p06, tutorial refit, promises.md, coverage.md; findings F1, F2, F3; scale pilots 10k/30k and the 1 GB budget cell; runner brief; plans PR.
- 2026-12-10: findings review remediated (F1, F2 corrected; F3 to blocker on the overhead line; F4 filed); p ladder, influence-curve cell, probes p07 (study API, global state) and p08 (preview refusals, dtypes); runners A/B skipped for the release; fix rows 9r, 9s.
- 2026-12-10: impl phase. Minors PR tmle #1135. F3 plan written and its Opus review remediated. Decision card; Eric chose to ship 0.2.11 with F3 open. S2 parked on tmle claude/x170-f3. F4 is covered by the X171-F6 2 GiB cap (pending verification).
- 2026-12-11: runner C registered (plans claude/x170-scale-C). R0 killed at 3 h inside its first fit: F3 confirmed. R0 peak 8.9 GB: F4 settled as major.
- 2026-12-16: resumed in the X136 thread. S1, memory model, C1, C3 on tmle claude/project-thread-8jhxx3-x170; calibration-c1 recorded.
- 2026-12-16: implementation review remediated (tmle 9cfc0cd6); re-measure brief written, design-reviewed and pinned (plans 13347602d); R0 price from the plan alone recorded.
- 2026-12-16: re-measure cells registered (plans #1655) and read; TR states the cap's measured cost.
- 2026-12-16: cleverly-tmle #1191 merged; 9s closed; 9r waits on Eric.
