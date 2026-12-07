# X177 progress

## Current state

- State: fixing. Findings reviews clean. F4 plan approved (rev 4); F4 merged as cleverly-tmle #1046 (merge commit 74d12d70, 2026-12-07 16:35Z). Minors F1, F2, F3, F5, F6 open as cleverly-tmle #1037 (`claude/x177-minors`), review READY.
- Branches: plans `claude/project-thread-cv1ur3` (PR #1435); cleverly-tmle `claude/x177-minors`, `claude/x177-f4`.
- Open PRs: cleverly-tmle #1037 (also carries two refusal-scan allow-list entries main needs: #1046's and X178's); plans #1435. Both wait only on CI.
- Running jobs: none. Scratch: /tmp/audit-X177, /home/user/x177-f4-meas (delete at close).
- Open decisions: none. X181 was told (12-07) that #1046 changes the longitudinal balance cost per draw, for X181-F4.
- Next step: merge #1037 and #1435 as merge commits once green; tell the coordinator; add "also seen in X177" to X181-F4 once plans #1426 merges; close the row.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed (thread "Audit positivity, truncation and balance (X177)").
- 2026-12-07: promises.md, probes p01-p09, scale cells (X143 evidence), coverage.md; findings X177-F1 to F5 (F4 major, the rest minor).
- 2026-12-07: findings review 1 (rows/X177/findings-review-1.md): F1-F5 confirmed; F4 understated (105 s default call at n = 300k, m = 6; cost model 2x-16x); F3 reworded; new F6 (DEFAULT_GAMMA_GRID). Remediated in the finding files and coverage.
- 2026-12-07: findings review 2: one major (F4's prototype claim had no committed probe; now `probes/review2/fastpass.py`) and six minors (line numbers, F2 severity reason, coverage rows); all remediated.
