# X165 progress

## Current state

- State: fixing. Audit done at tmle 7f92b9e2: promises P1-P34, probes, findings F1-F11, findings review 1, coverage C1-C7 (C6 done at L0 with an estimated R1 learner time).
- Branches: plans `claude/project-thread-295nza`; tmle `claude/project-thread-295nza` (F1 + F2, worktree /home/user/tmle-fix) and `claude/x165-minors` (F3, F4, F5, F7, F9, worktree /home/user/tmle-minors, built on the first).
- Open PRs: cleverly-tmle #1090 (F1 + F2 plus the joint cell rule, head ad7acacc; review remediated) and #1096 (minors, base #1090's branch; review remediated in 6b3cb848). Both wait on red main (`test_note_numbers_come_from_constants` degenerate_mechanism, owned by thread "Fix red main CI").
- Running jobs: none. Scratch: /tmp/audit-X165, /tmp/x165-review, /tmp/x165-planreview, /tmp/x165-implreview, /tmp/x165-minreview (delete at row close).
- Open decisions: F10 severity card to Eric (recommends major, fix after audit phase). Eric rated F1 major, fix after audit phase (card, 2026-12-09).
- F10 constraint: registered SP at n=500 has min k_eff 8.6 (rows/X165/fixes/F10/registered_keff.py); a floor K <= 8 moves no registered study, K = 10 would need an SP n=500 rerun. The F10 fix also moves F1's refusals to DataError.
- Next step: merge #1090 then #1096 on green CI. F10: plan rev 4 (three plan reviews applied, review 3 a sign-off). Next, once Eric answers the severity card: implement the floor and study hook, then the study declaration (it names the implementation commit), Opus design review and runner brief. F6 (G66 id) needs X182's sign-off (it owns `_support_rows.py`). F8 goes with X168-F2 / X183. F11 is X137's (evidence note written); missing SNMM/BP guard noted to X141.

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
