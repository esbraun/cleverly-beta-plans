# X137 progress

## Current state

- State: part 1 (X168-F5, survival fit memory) planned; plan `plan-survival-memory.md` rev 1 in
  Opus medium plan review (2026-12-07). Prototype of parts A-C is bit-identical on the X168
  route at 10k and 30k.
- Branches: cleverly-tmle `claude/project-thread-4ejr6p` @ a91f87c4 (prototype); plans
  `claude/project-thread-4ejr6p`.
- Open PRs: none in cleverly-tmle.
- Running jobs: baseline R0 cells on b8768726 (scratch `/tmp/x137/before`, X145 harness).
- Open decisions: none.
- Guard: X168-F6 adds the pooled term on cleverly-tmle `claude/project-thread-xf4rn5`
  (`pooled_phases()` holds the stack count); this part sets the count after its change and
  refits with X168's `rows/X168/fixes/F6/cal/` scripts.
- Scratch: `/tmp/x137` (baseline records, tracemalloc probe, prototype worktree `/tmp/x137/wt`).
- Next step: plan review remediation, then parts C-D, witnesses, after-measurement.

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: part 1 claimed (X168-F5). Baseline R0 on b8768726: iterated mean 11.1 designs (0.90 GB above data), hazard one step 14.2 (1.14 GB). Prototype A-C bit-identical; plan rev 1 written.
