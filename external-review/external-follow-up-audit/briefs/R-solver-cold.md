# X154-F2 Ã‚Â· Paired 1,000-row cold solver checks

**Hold until independent review and coordinator release.** Apply the [large-case conditions](R-res-early-large.md) and [fixed protocol](R-res-early.md) in full. The 600-row [pilot](../R-res-early-pilots.md) completed with both encodings. The [path-count review](../reviews/R-res-early-challenge.md) explains why 75 actual learner fits and 60 paths need not imply 6,000 penalties. No fitting or warm observations from the pilot count toward this assignment.

## Execution

Use plans REV 418d5715d59ff8f35f7aecdbc266e605ee5564fc for both commands, library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e and the X154 builder and specification at 880616fc8e7a652db32836902ae1c9bfd5c7a03b with the E harness at 1ca15c3b195c08bf4dbd2c10f4dee542cc291330 fetched by the [shell](../probes/R/res_early.sh). Confirm the manifest matches this brief. Two independent 8-vCPU, 32-GiB private GCE workers, one hour each, sequential in the order below. Verify fleet and budget with the controlled launcher. On each worker execute just its own line via the standard setup and dispatcher from the audit directory. Before invoking short.sh require at least 3,450 seconds of lease remaining. The shell also requires SECONDS < 660 before the task, 25 GiB available memory, clean pins and isolated supervision.

```bash
bash briefs/short.sh res-early-solvercodes "$REV" large solvercodes
bash briefs/short.sh res-early-solvercat "$REV" large solvercat
```

One historical 1,000 Ãƒâ€” 20 pooled trial ATE with source seed 13, data and fit seed 0, binary outcome, one job, five outer folds, L0, 2,400 seconds and 24 GiB address limit per case. The first uses integer codes and the second the archived categorical predictors. This changes the fitted model. Compare resource usage and path behavior, without requiring equality of estimates. Only n changes from each respective 600 pilot. No warm calls, alternate sample sizes, retries, statistical decision or parameter changes.

## Planning and decision

At fixed p use n times the cube of the n-ratio as a planning factor for the solver (factor (5/3)^4), allowing the smaller of rows and dictionary width to grow with n. Allow quadratic growth in resident and virtual memory. This is a scheduling calculation only. Doubling each projection gives the following rounded-up bounds from the observed cases.

| Arm | Pilot GNU wall s | Larger GNU or sampled RSS bytes | Maximum sampled VMS bytes | Twice projected seconds | Twice projected RSS and VMS, decimal GB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codes | 14.23 | 308076544 | 2179973120 | 220 | 1.72 and 12.12 |
| Categories | 21.31 | 351576064 | 2191757312 | 329 | 1.96 and 12.18 |

Allow 150 seconds before dispatch, 300 seconds for setup within the shell, 120 for transfer and 240 for cleanup per assignment. Even at the shell maximum of 659 seconds of setup, 3,450 − 659 − 2,400 = 391 seconds covers 360 seconds of transfer and cleanup. Both projections fit with room for the 2,400-second stop. A deadline, insufficient RAM, different execution path, resource failure, sampler problem or interrupted case gives no full-cost verdict. Inspect the headers, widths, prediction budget and refusals, pre-learner guidance, search count, every path length and their sum, wrapped learner counts and union, fit, solver and residual clocks, warnings, finite experimental report and data, fit, held and report RSS/PSS peaks. Check for 75 completed learner fits, ten searches, 60 serial paths and no unexpected child work. Compare the historical 2,400 s stop only to the categorical arm. The integer arm is the encoding variant. A completed cold run cannot establish a growth rate, warm timing or an algorithmic explanation of the historical timeout.

Keep this session active with foreground sleep-and-check polling every few minutes through completion and removal. Never end a turn mid-run. Save the environment and re-TASK archives immediately and push verified partials and checkpoints through the coordinator to external/follow-up-audit-2026-12-19. Expect runs/wave-res-early-TASK.txt and runs/R-res-early/TASK.{jsonl,status,stderr,time}. Verify hashes, package parity, complete phase sequence, finished record, empty stderr, zero status and GNU exit and dispatcher completion. Verify no surviving processes, then delete worker and disk. On interruption, inspect immutable prefixes, logs and started markers, preserve partials and stop. Never repeat a started or ambiguous case. Resume only untouched work after review. Require first case reconciliation before the second worker.
