# X159 progress

## Current state

- 2026-12-10 08:2x: **F1 registration merged** (cleverly-tmle #1092, ef6dffae): the EP label reads the outcome type and the `ep-outcome-types` study is registered. Remaining: CatBoost scale cells, F5 (owner X141), findings review 2.
- State: audit at cleverly-tmle main 4e57880a. promises.md (P1-P22), probes p01-p17, coverage.md rewritten after findings review 1. F1 (blocker, EP outcome-type label) in #1027; F2 (minor) carried by X149's #1017; F3 (blocker, EP schedule label) in #1040 (on #1027's branch); F4 (major, duplicate terms) plus minors (alpha, empty predict, dropped modifier, arm naming, singular heterogeneity covariance) in #1036. EP outcome-types study plan rev 4 (design review clean); study build and CatBoost scale cells (brief-scale-L1.md) are with their threads.
- Scratch: /tmp/audit-X159 (cells, fuzz, fuzz2, specs); delete at row end.
- Branches: plans `claude/project-thread-txmphh` (plans #1423); cleverly-tmle run branch `claude/x159-ep-outcome-types-run` at f984d290 (runners), study code on `claude/project-thread-gp0j9w`. Worktrees removed.
- Open PRs: plans #1423 only (cleverly-tmle #1027, #1036, #1040 merged 12-07).
- Running jobs: fuzz2 (point-weights, /tmp/audit-X159/fuzz2), then interactions R0 cells (run_wide.sh -> wide.log).
- Open decisions: none.
- Merge order: #1010 (X182) -> retarget #1027 to main, merge -> retarget #1040 to main, merge. #1036 is independent (base main).
- Next step: harness crosscheck on fuzz2; read interactions cells; findings review 2; register the EP outcome-types study results and flip labels on evidence.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed by thread "Audit conditional effects and EP learner (X159)".
- 2026-12-07: probes p01-p06; heterogeneity test level smoke (R = 200, n = 2,000) clean at q = 1, 2, 10, 30 and binary q = 2; X159-F1 filed (EP label ignores outcome type).
- 2026-12-07: findings review 1 remediated (probes p03/p05/p06 fixed; p15, p17 added; coverage rewritten). Singular heterogeneity covariance refusal added to #1036. F3 PR #1040 opened.
- 2026-12-07 12:2x: pilot read (C) complex laws predicted red on the mean (EP vs oracle 0.45 and 0.27 at 4k, assurance 0.004 and 0.54, no R fixes it; T-learner 0.03 and -0.13). Decision (row thread): drop (C) from this run, labels stay experimental; diagnosis pilots (nuisance isolation, floor, sieve size, n ladder, score equations) as the row's fix item. (A) and (B) (R = 2,400) go to the design re-review.
- 2026-12-07 13:4x: ep-outcome-types (A)+(B) design re-review and confirming review clean; code pin f984d290 on cleverly-tmle claude/x159-ep-outcome-types-run; brief cleared (from plans f326c8d). Three Sonnet runners requested from the coordinator.
- 2026-12-07 14:3x: (C) diagnosis read: no EP code defect (scores solved; true mu at or below oracle; true g changes nothing); excess from the ensemble's slow mu rate (~n^-0.18) through the log contrast's second-order term. (C) stays experimental; recorded in the plan (rev 4.1).
- 2026-12-07 16:28Z: #1010 and #1027 merged; #1040 retargeted to main (merges clean, CI running).
- 2026-12-07 16:33Z: #1036 merged (F4, F6, minors). Left: #1040 (F3), the outcome-types runners, F5 with X141.
- 2026-12-07 16:38Z: #1040 merged (F3). All X159 code fixes are on main. Waiting on the three outcome-types runners (shard 1 projects about 7 h more) and the CatBoost scale cells.
- 2026-12-07 16:5x: runners slower than briefed (about 130 keys/h after the early cells): shard 1 about 7 h more, shard 3 (with the primary) possibly 20 h or more. Told shard 3 to continue unchanged; re-splitting mid-run would orphan done keys. The pilot's per-replicate cost underestimated the later cells.
- 2026-12-07 18:0x: outcome-types shard 1/3 complete (2,136 keys, 4.3 h, no failures), checkpoint b078551b on claude/x159-ep-outcome-types-run-ckpt-s1.
- 2026-12-07 18:1x: shard 2/3 complete (2,132 keys, 4.56 h, no failures), checkpoint 5e9c1755 on -ckpt-s2. Shard 3 (with the primary) still running.
