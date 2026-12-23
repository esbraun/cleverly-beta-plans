merge after fixes

# Red main #1268 implementation review

Blockers 0 · majors 0 · minors 0 · nits 0

Reviewed red1268-plan.md rev 1 and its review against cleverly-tmle bd9cb302d16ffbb8e61541a8710fbd8e29763fac through a22a1306ad1d163a21b69140104efd90b3a7eb83. No fixes required. Merge remains contingent on green checks.

## Verified, no finding

- Scope and necessity. The three-file diff changes scheduling, tests and documentation. Both independent cd.refit(0) calls remain at tests/unit/test_rm18_comparator_density_diagnostic.py lines 66 and 172, with movement, reproduction and estimate/SE assertions intact. Both face the same pre-fit refusal. Sharing the existing lock excludes overlap with listed peaks as well as the other refit. The reported shortfall alone cannot identify the competing allocation.
- Shared list and enforcement. tests/memory_budget.py lines 130–160 and 211–232 strip the final group from a refit ending in @rm18, acquire the existing lock before sampling and yielding, release the pool and close in finally, even with reporting off. A suffix [a@b] stays part of the ID and misses. HEAVY single and family matching, Linux fallback, reporting and check are unchanged. No new exemption, reduced floor, retry or skipped assertion. The PR draft discloses the scheduling change.
- Pins and controls. tests/unit/test_memory_budget.py lines 19–64 and 101–108 independently pin the exact set, top-level definitions without decorators or ordinary arguments, event order, near misses, grouped IDs and rise boundary (1536 passes, 1537 fails). I ran two in-memory negative controls on this head. Replacing _needs_lock with heavy failed the first refit's hook test. Forcing heavy true failed the second refit's eligibility test. The author reports five failures before implementation. I did not repeat the parallel fit run.
- Documentation. Running python -m tests.docs_impact --worktree --body-file ../cleverly-beta-plans-x218/rows/X218/red1268-body.md passed. testing-strategy.md lines 239–247 describe the Linux lock and budget. The pull-requests.md lines 155–159 waiver is accurate because shard reporting and enforcement remain unchanged. No map edits.
- Invariants. No changes to public API, compatibility, provenance, numerical tolerances, scientific claims, study outputs, plots, assessment or support. Diff search found no learner or nuisance reads. No learner addition, tracking, certification or advice. The new matching and test code uses Python 3.11–3.13 features common to those versions.

## Findings

None. Verify both fits and the memory gate on Linux CI before merge. Windows tests can establish hook ordering through mocks only. Actual exclusion requires workers sharing a writable lock path. Unlisted tests and retained memory can still reduce headroom.
