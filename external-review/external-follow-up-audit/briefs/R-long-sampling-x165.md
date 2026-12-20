# R X165-F10 historical attempts and main SNMM sampling

**Hold for independent review and coordinator assignment.** This is the
first production assignment. No X164, pilot rerun, registered study,
confirmation or automatic restart. Keep the library read-only at
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The coordinator freezes
a full plans SHA REV after review. Use that exact checkout for the run.

[Declaration](../R-long-sampling.md), [verified pilot](../R-long-sampling-results.md),
[unchanged fit and draw functions](../probes/R/long_sampling.py),
[worker binding](../probes/R/long_sampling_worker.py),
[driver](../probes/R/long_sampling_main.py),
[checkpoint transport](../probes/R/long_sampling_transport.py),
[supervisor](R_worker.py). Pilot revision
`9a2998a7e749f1e996e971a58821367f5ae463e3`, driver Git blob
`bfb42743442f0d096e0ca3a26e24571dd2324cf3`. The driver imports
the original functions, never the pilot entry point. It checks their
blob, the supervisor, pilot and verifier deposits, runtime versions,
thread pools and the library and plans pins before each command.
No additional sparse paths. Start on a fresh private GCP 8-vCPU, 32-GiB
worker in the clean detached plans checkout at
`external-review/external-follow-up-audit`. Reserve two hours including
setup, polling and shutdown. Exactly one assignment under the
coordinator's ledger, one worker only. No other thread may run these IDs.

```bash
test "$(git rev-parse HEAD)" = "$REV" || exit 64
bash briefs/short.sh rmain-x165-a "$REV" 6600 80 weak tail milder dense
```

`short.sh` uses the locked Python 3.13 dev and study extras, native
pools fixed to one and a separate environment backup. The dispatcher
exports R_DEST from its private per-host destination and execs
`"$py" -B -u probes/R/long_sampling_worker.py "$root" "$SECONDS" "$@"`.
Confirm the environment transfer before considering progress. No alternate
ranges, restore variables or substitutions. Don't execute the driver by hand.

## Frozen streams

The driver uses n=2,000, the r04b law and two-node blip specification
in the declaration, five folds, GLM outcome and binomial GLM treatment.
Each chunk contains 50 attempts. i is zero-based within a row.

| cell | stream | data seed | fit seed | attempts | chunks |
| --- | --- | --- | --- | ---: | ---: |
| weak | original c=6.4 unconditional | 500+i | i | 200 | 0…3 |
| tail | c=6.4 conditional on K≥6 | 30,700,000+i | 31,700,000+i | 4,000 | 0…79 |
| milder | c=4 unconditional | 30,800,000+i | 31,800,000+i | 4,000 | 0…79 |
| dense | c=0 unconditional | 30,900,000+i | 31,900,000+i | 2,000 | 0…39 |

The two independent quadratures and four structural contrasts are
rechecked. Capture every named refusal and all available returns,
including labels, statuses, warning counts and examples. No conditioning
on successful fits when sampling. The tail inventory first checks all
4,000 realized counts. Require K≥6 and use the declared two-sided exact
binomial test of P(K=6 | K≥6)≈.8563893691, with all 4,000 set to six as
the mutation. At .001 the actual count must not reject and the stuck
sampler must reject. A failing gate holds interpretation. Preserve all
observations. A flagged refusal or report also requires review. A zero
process status alone cannot settle these checks.

## Timing, transport and stop rules

The serial pilot projection including 50% reserve is 54.51 worker
seconds for weak and 2,024.89 for the three fresh cells together.
The longest window, tail, projects at most 12 waves of 50 attempts
at .181677 s × 1.5, about 164 s idealized before startup and transfers.
These are extrapolations. The first 200 mandatory attempts run before
the other windows and expose parallel timing, memory and checkpoint
costs. Expect at most seven fit subprocesses per window and four on
weak. Record supervisor peak KiB, command time and upload times.
The 10.63 GiB seven-process projection includes 50% reserve on the
larger serial high-water RSS. The supervisor checks the reservation
before commands, 8 GiB available at admission, a 3 GiB stop floor every
half second, and process-group RSS including children. Per window hard
limits are 1,500 s for fits, 120 s to verify and 300 s for inventory.
Stop on any timeout, exit failure, surviving group, backup failure,
unresolved pending file or signal. Do not launch another worker to
replace a stopped window.

Each of the four windows writes into `runs/R-long-x165/main/<cell>/`
as five-digit zero-based `.json.gz` chunks. Logs go to
`runs/R-long-x165/logs/rmain-x165-a/`. Each attempt has a start record
in a private pending journal before calling the estimator. The next
record preserves its result. Validate ordering, metadata, counts and
all expected names before publication. Publication links a complete
file with no overwrite, verifies it, then retires the pending journal.
Every window is reread by a fresh verify command before the full cell
inventory. Check all 204 chunk digests and exactly 10,200 attempts.
Expect four fit, four verify and four summary command completions,
including cell-summary.jsonl logs with inventory and complete markers.
Keep the original and fresh streams separate.

The supervisor uploads new completed chunks and logs about every 40 s
during work and at every command end. Each compressed private snapshot
has a SHA256 sidecar and uses generation zero. The coordinator verifies
the checksums and exact contents, commits and pushes partial checkpoints
as they arrive to the assigned audit branch, and preserves the final
environment and logs. Keep the session active with foreground sleep-and-
check polling every few minutes until uploads and cleanup finish. Do
not end the turn during the run. Require wrapper exit zero, terminal
`finished rmain-x165-a`, no remaining worker processes and verified
independent backups before deleting the VM and disk.

On interruption reconcile the private spool, inflight logs, verified
archives, pending journals and ledger. The emergency packet includes
pending files when recoverable. Preserve the worker if backup is
incomplete. Never repeat a started, failed, completed or ambiguous ID.
An abrupt loss between uploads can leave unresolvable IDs. Hold those
for the coordinator and report the gap. Only a separately reviewed
continuation may assign provably unstarted IDs. No changes to code,
thresholds, seeds, labels or outputs, and no retries to obtain a result.

## Handoff for independent readout

Report raw logs, all chunk hashes, discrepancies, timings and the sampler
inventory. No statistical judgements by the runner. After global ID
reconciliation the auditor applies the full declared readout, including
10,000 whole-attempt bootstrap resamples, exact limits, warning strata,
mutations, and the .0002 lower-tail rule on the eight prespecified
tail and milder targets only. No coverage number below 500 observations
on its own denominator, even for plug-in diagnostics. A primary alarm
requires ≥500 **supported issued** intervals for the exact target and
cell. No clearance below 1,600. Keep the historical 200 as flow only.
Any declared near-line result needs one separate approved fourfold fresh
confirmation with the original seed offsets, reported separately. Hold
the corresponding budget before dispatch. No confirmation in this job.
