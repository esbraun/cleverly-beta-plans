# E width and few-site feasibility pilot only

**Hold for independent design review and coordinator release.** See the [prospective protocol](../E-stress-plus.md) and [pilot script](../probes/E/plus_pilot.py). Library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, read-only. No registered study, production simulation, coverage or bias calculation, repeat or automatic follow-up. Every draw is excluded permanently. No pilot performance statistic may be used to choose a law or threshold.

## Mechanical dispatch

One fresh private Debian x86-64 worker with 8 vCPU and 32 GiB, one hour including setup, transfers, verification and cleanup. Start in the audit directory on a clean detached plans checkout at the reviewed full SHA REV. The lead must first include the following exact arm in [short.sh](short.sh). No extra library paths or study dependencies are needed.

```bash
e-plus-pilot)
    mkdir runs/E-plus-pilot
    one e-plus-pilot runs/E-plus-pilot/pilot 240 -I probes/E/plus_pilot.py pilot "$2"
    test "$(cat runs/E-plus-pilot/pilot.status)" = 0 ;;
```

Run once after release.

```bash
test "$(git rev-parse HEAD)" = "$REV" || exit 64
bash briefs/short.sh e-plus-pilot "$REV"
```

The helper verifies both pins, saves the environment and installs the pinned Python 3.13 dev environment. One fresh isolated serial process. All six thread controls at one as recorded in the environment. GNU time with peak RSS, no child fit workers. The wrapper reserves 3 GiB available and polls every quarter second. Process budget below 2 GiB, time cap 240 s. Planning estimate only, allowing 1 s per attempt plus 30 s for imports and checks gives 101 s. Report startup and per-cell attempt times and observed peak RSS for sizing. This is a feasibility check, outside the scale ladders.

## Expected observations

Expect **75 JSON lines** on success. One start, two deterministic binomial power checks at supported denominators 4,000 and 5,000, then 71 attempts and one complete record. Check the revision, pin, stage 0, critical values and power against the declaration. The first 64 attempts use i=0…7 for each cell in order w25, w125, w250, strong, larger, sites13, flat, sites26. The protocol fixes all data and estimator seeds. Every cell needs ≥7 of 8 supported returns, with the anticipated support row and influence-curve status for each. This count is solely a wiring check. It does not certify expected eligibility or power. All attempts need finite issued intervals, converged targeting, the score, contrast, curve, sign and arm checks in the protocol, and no learner convergence warning. Require at least one nonzero pre-target score per ordinary cell.

Read `seconds` on the start record as elapsed monotonic time from just before scientific imports through the initialization checks. Use GNU time for whole-process duration. Each attempt records cell, index, seed prefix, full data seed, fit seed, elapsed seconds, and an ordered list of warning categories and messages including duplicates. Check the available label, row, reason, limits and inference status alongside `supplies_inference` and `issued`. The latter requires a valid returned interval. An attempt exception emits its partial record with failure phase, exception category and message before propagating. Unavailable dispositions are null. Require null failure on every successful attempt.

The final seven attempts are deliberately constructed, all at i=0. Block 4 uses w25 with the same random ordering of treatment positions. Block 5 uses the 13-site law with alternating treatment by row, identical innovations and only the second site responsive unless specified. They are controls only.

| Case | Change | Required result |
| --- | --- | --- |
| arm159 | 159 treated | experimental sparse_arm_plugin |
| arm160 | 160 treated | supported T01.continuous |
| inside | original sizes | supported T11.in_sample |
| ratio | 141, 69, 5×30, 6×31 | 3.357… times mean with K≥8.5, experimental with influence_curve status |
| below | 140, 74, 9×30, 2×31 | K=8.493… below rounding threshold, experimental few_cluster_plugin |
| absent | original sizes, no responsive site | supported T11.in_sample |
| largeonly | original sizes, largest site alone responsive | supported T11.in_sample |

## Stop and preserve

Keep the session active for the entire assignment with foreground sleeps and checks every few minutes. Return both verified private backups. Commit and push each checkpoint and partial result as received to the assigned audit branch. Preserve the original paths `runs/wave-e-plus-pilot.txt` and `runs/E-plus-pilot/pilot.{jsonl,status,stderr,time}`. Verify hashes and inspect every record, including disposition and any warnings. Require exit 0, terminal `finished e-plus-pilot`, status 0, empty stderr, complete count 71, no surviving process and both verified archives. Report resource totals and gate checks only.

Stop on any failed check, partial or ambiguous attempt, interruption or missing deposit. Preserve partial outputs and the worker if backup is incomplete. After restart reconcile checked deposits and process state before any action. Never repeat a started or ambiguous seed. This single uninterrupted pilot has no safe mid-process continuation. Return any blocked case for a new reviewed assignment. No production release follows from pilot success alone.
