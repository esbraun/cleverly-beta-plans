# Remaining dispatch after restart

Static recovery from the [handoff](../handoff.md) through the 07:10 Pacific update and [earlier preview index](../briefs/dispatch-0200.md). No live state checked. This list grants no launch or retry. Check current deposits, private prefixes, fleet, quota, spend and expiry before reserving. Reconcile every prior attempt first. Never repeat started or uncertain work. Use one isolated 8-vCPU 32-GiB expiring worker per assignment, one thread per numerical pool, foreground monitoring through transfers, verified checkpoints and partials, process, VM and disk cleanup. The coordinator owns dispatch and Git.

Plans sparse path for these jobs is the full external-review/external-follow-up-audit directory. Work there with the indicated full plans REV. Library pin is e42b72ba6b8aea7dde178f4c02ab8eb85654a62e, read-only. Use the pinned dispatcher for library sparse paths and environment setup. The form is `bash briefs/short.sh JOB "$REV" ARGS` with no extra argument for —. Only Twins substitutes wave.sh. IDs follow the recovery request. Reader numbering is provisional because the briefs name modes without reservation numbers.

| ID | Hours | Job | Plans REV | ARGS |
| --- | ---: | --- | --- | --- |
| 36 | 3 | twins | 396752ff9a78a29ccd0fa7986dff0f5ac9d06336 | — |
| 47 | 2 | rmid-fixed-a | 251857bbd2d5599d0267abddac1e5afbc23a1aac | all |
| 48 | 2 | rmid-choice-a | 251857bbd2d5599d0267abddac1e5afbc23a1aac | all |
| 49 | 2 | rmid-panel-a | 251857bbd2d5599d0267abddac1e5afbc23a1aac | all |
| 50 | 1 | rmid-deep-a | 251857bbd2d5599d0267abddac1e5afbc23a1aac | all |
| 51 | 1 | rmid-cat-a | 251857bbd2d5599d0267abddac1e5afbc23a1aac | all |
| 52 | 2 | rmid-hazard-a | 251857bbd2d5599d0267abddac1e5afbc23a1aac | all |
| 53 | 2 | rmid-walk-a | 251857bbd2d5599d0267abddac1e5afbc23a1aac | all |
| 54 | 2 | rmid-visits-a | 251857bbd2d5599d0267abddac1e5afbc23a1aac | all |
| 59 | 1 | scale-buffer | 7c80c675205b22181127bc3906c55bc72f07fcdb | — |
| 67 | 1 | scale-threads | 7c80c675205b22181127bc3906c55bc72f07fcdb | — |
| 130 | 1 | rcomp-a | d5632673c2085290beda8a86395aacc6a66c12ba | all |
| 142 | 1 | a-availability-supplement | 43cafadcab43c9ce8f36f5cb39e2291454003b7e | — |
| 174 | 2 | scale-grouped-1a-a | 797fdd36643ec836e791cc39135fe9f7f470b32f | 6600 |
| 176 | 1 | res-early-solvercodes | 418d5715d59ff8f35f7aecdbc266e605ee5564fc | large solvercodes |
| 177 | 1 | res-early-solvercat | 418d5715d59ff8f35f7aecdbc266e605ee5564fc | large solvercat |
| 181 | 1 | scale-read-l1 | HOLD for complete verified L1 deposit | L1 |
| 182 | 1 | scale-routes-hfinal-final-a | HOLD for reconciled H2 snapshot and explicit release | final |

## Hard gates and exceptions

- [36](../briefs/A-3.md) uses `bash briefs/wave.sh twins "$REV"`. The pin includes both page 65 status-124 CELL TIMEOUT inputs. Preserve them. Library src, docs and tests/unit. Source and wheel run concurrently, only page 65, 5,400 s per cell and 9,400 s per environment, 3 GiB floor. Check 22 cells each and both planted differences.
- [47–54](../briefs/R-res-mid.md) add library tests/studies in cone mode including tests/parallel.py. The dispatcher retrieves historical blobs. Authenticate both origins. Deep adds CPU torch and cat uses study extras. Require the 90 s meter preflight and the four-child controls where applicable. Shell ceiling 3,300 s for one hour or 6,750 s for two. Require elapsed + 600 below ceiling initially and elapsed + task cap + 180 below ceiling at each start. Check actual lease too. Require 24 GiB available at each start, 16 GiB address limit per process, 20 GiB tree RSS cutoff and 3 GiB floor. Stop on control, status, terminal record or upload failure.
- [59](../briefs/H-buffer.md) and [67](../briefs/H-threads.md) use the replacement pin at handoff line 1074. Both require 5 GiB available per start and 3 GiB reserve. Buffer requires both cold inputs and statuses, control then med and imed, 300 s each. Threads has eight sequential 120 s ceilings, a 3 GiB sampled tree RSS stop and process-group cleanup.
- [130](../reviews/R-complements-preflight.md) uses [four probes](../briefs/R-complements.md) in order binary, point, strata, offers. Library src only. Keep 3 GiB free and elapsed + cap + 240 strictly below 3,300 s.
- [142](../briefs/A-availability-supplement.md) adds library docs/user-guide. Require the prior source and wheel narration and resume map identities. Paired Python 3.13 source then wheel, 180 s each, 13 records per interpreter, final statuses zero, 3 GiB cutoff. Planning only.
- [174](../briefs/H-grouped-1a.md) cleared after [re-review](H-grouped-1a-preflight.md). Require no prior grouped or h1a collision, at least 6,720 s remaining before invocation, prepare checks passed and uploaded first. Raw L0 GL then GS, grouped L0 GL then GS, grouped L1 GL then GS. Recheck after each gate transfer for at least 3,500 s left under 6,600 s, machine and cgroup free memory at least 4 GiB, 3 GiB live floor, strict RSS cap and 3,300 s watchdog. Stop on first discrepancy.
- [176 then 177](../briefs/R-solver-cold.md) require [3,450 s remaining](R-solver-cold.md) at each invocation, shell elapsed under 660 s before case, 25 GiB free, 24 GiB address limit, 2,400 s per cold case. Library src only. Dispatcher fetches historical builder and harness. Release categorical only after successful codes reconciliation.
- [181](../briefs/H-axis-summary.md) needs all 70 L1 terminal cells including eight original pilots at a fresh pushed pin. Require 3 GiB free, 120 s cap, 88 lines. L0 already read.
- [182](../briefs/H-post-final.md) needs all timings stopped and all private attempts, approvals, receipts and dispositions reconciled. Restore original five smoke, 66 pilot and all main pairs and supervisor trees. Require fresh suffix, syntax checks, 600 s cap, 680 lines. Final rejects pending keys. If any remain, hold for separately approved partial mode. The [control review](H-post-final-controls.md) and completed R1 snapshot do not authorize either later mode.
