Queue as is. Zero blockers, zero should-fixes, zero nits.

# X190 repeat design review

Static review of the prior finding, remediation table and X190 diff from 8c593f88e141 to cd468b0ce379. No tests, fits or benchmarks run. The fix affects failure recording across all jobs. The original design calculations carry forward unchanged.

| Gated workload | Replay pass given correct execution | Planted fault detection | Expected smallest training arm per fold |
| --- | --- | --- | ---: |
| H2 profile | 1 | Inapplicable | 2,500 |
| Smoke H1 | 1 | Inapplicable | 500 |
| Smoke fault | 1 | Miss below 4.25e-18 | 500 |
| Full H1 | 1 | Inapplicable | 25,000 |
| Full fault | 1 | Miss below 1.39e-87 | 2,500 |

Across all modes, conditional on correct execution, joint pass probability is at least 1 minus 4.26e-18 by the prior union bound.

## Should-fix 1 resolved

In benchmark.py, checked_estimate rejects nonfinite values before assignment to the row and identifies the value in the error. The worker preserves the first exception even if a second field prevents serialization. It then records the error against the last saved rows, or empty rows before the first checkpoint. The worker argument order matches the subprocess payload. The parent calls archive_interruption before launching a replacement worker, so a recorded error stops the run before any archive or restart.

In test_design.py, test_nonfinite_estimate_blocks_resume covers NaN and both infinities. The negative infinity case adds a second malformed metric to force the checkpoint fallback. The assertions check the original exception, saved error, retained completed row, absence of a final result and unchanged partial after restart refusal. No declaration change.
