Needs another review

0 blockers, 1 major, 0 minor, 0 nits.

## Verified, no finding

Review of 5ffb24d4bb4..235c2b49d6d only. The sole change is in tests/unit/test_atmle_parallel.py.

- CI job 156790967847 lost PID 3141 at selection return and logged loky's worker-stopped warning for that case. The installed loky with psutil records a reference after the first task, then can retire a worker for sustained growth of 300,000,000 bytes after GC. Import in the first task addresses a plausible cause. The warning alone cannot establish the cause.
- All three callers force loky. Shutdown, matching max_nbytes=None through _in_order and map_parallel, single-task batches, the temporary PID barrier and exact cardinality give the intended two fresh processes even with uneven startup. The timeout fails closed. Final reads require both original PIDs and at least one growing high-water mark, as before. This is indirect evidence of reuse. No missing field or retired worker is silently treated as zero.
- For a fixed measurement interval a final VmHWM read covers peaks between polling ticks and after the last tick. Removing the three watchers is sound. The reset now fails on errors.
- The 1,500 by 1,200 solve still charges parent growth and both absolute worker highs. The 3,000 and 60,000 row fits still require the two-selection-worker route and exactly one map return. They take the larger of parent growth to map return plus both worker highs and whole-fit parent growth plus both RSS readings at map return. Inputs, thresholds and route budgets are unchanged.
- Read-only WSL helper probes rejected a missing PID, missing field, absent map observation and no growth. Synthetic inputs made each phase separately determine the maximum (220 and 320). No other unit module uses VmHWM. No exemption, estimator, nuisance, study, documentation map or public interface changed. No suite or study run. The Windows worktree was at an earlier revision, so no worktree docs-impact check was used for this isolated diff.

## Finding

**Major** — tests/unit/test_atmle_parallel.py:262–286. Moving import into ready before resetting worker VmHWM shortens the measurement window in all three tests. Resident package pages still count in full, but any import allocation released before the reset vanishes. Previously a PID-only warmup left package import inside the window. For example, a transient import high of 450 MiB followed by a resting 220 MiB and a solve high of 280 MiB now charges only 280 MiB. The separate worker-base check reads resident memory after import and cannot catch this. Preserve each fresh worker's pre-reset high and charge the larger of that and the final high per PID. Keep the growth assertion against the post-reset baseline using the final reading alone. Verify with a synthetic pre-reset high above a growing final high and a no-growth negative control.

## Remediation

| Finding | Disposition | Verification |
| --- | --- | --- |
| 1 | Fixed in fcc4b2ba633 | Store the pre-reset worker highs. Charge the larger of startup and final highs for each PID, after independently checking fit growth. The synthetic high-startup pair charged 930 plus 20 parent. A larger second phase of 1040 still won. Flat fit readings failed despite high startup. The full module passed 18 tests on Linux 3.11 and 3.13. |
