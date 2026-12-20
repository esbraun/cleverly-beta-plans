# Correct-GLM SNMM · first collection and separate readout

**Hold both assignments for independent review and explicit coordinator
release.** [Frozen declaration](../R-sn-correct.md),
[pilot review](../R-sn-pilot-results.md), [approved draw and wiring
code](../probes/R/sn_correct.py), [assignment binding](../probes/R/sn_main_worker.py),
[driver](../probes/R/sn_main.py), [stamps](../probes/R/sn_main_common.py),
[reader](../probes/R/sn_main_read.py). No other study, prior-law data,
confirmation, pilot reruns, threshold changes, retries, or recovery
assignment. One fresh private GCP VM per assignment in sequence. Debian
x86_64, 8 vCPU, 32 GiB, ≥3 GiB free. Start in
`external-review/external-follow-up-audit` at the clean detached full
plans SHA assigned for that job. Library read-only at
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. No extra sparse paths.

## Dispatch contract

The coordinator freezes the full plans SHA REV after review, including
both routes in [short.sh](short.sh). Put the first before `rmain-x165-*`
and the second before `long-*`. Both get locked Python 3.13, dev and
study extras and all six native pools at one. The environment uploads
first. No alternate shell command or direct driver invocation.

```bash
rmain-x165-glm-a)
    export R_DEST="$dest"
    exec "$py" -B -u probes/R/sn_main_worker.py "$root" "$SECONDS" "$@" ;;
long-sn-read)
    one long-sn-read runs/R-sn-main/read 720 -I probes/R/sn_main_read.py "$2" "$3"
    test "$(cat runs/R-sn-main/read.status)" = 0 ;;
```

**Job 1, collection only.** Reserve two hours, internal deadline 6600 s
including setup. Confirm a clean assignment ledger with no prior IDs and
an unused output prefix. No restore variables. Execute once.

```bash
test "$(git rev-parse HEAD)" = "$REV" || exit 64
bash briefs/short.sh rmain-x165-glm-a "$REV" 6600 80 dense tail
```

**Job 2, readout only.** After all collection checks, backups, termination
and complete deposit, the coordinator separately assigns a new VM for
one hour at full plans SHA DEPOSIT containing exactly those records. Pass
the original worker REV as argument three. Keep all study files
unchanged. Verify the original `briefs/short.sh` blob against REV on the
coordinator side. The reader requires agreement across all worker stamps
but permits the later checkout to add unrelated dispatcher routes.

```bash
test "$(git rev-parse HEAD)" = "$DEPOSIT" || exit 64
bash briefs/short.sh long-sn-read "$DEPOSIT" "$REV"
```

## Job 1 details and reconciliation

The pinned [supervisor](R_worker.py) calls the driver in first-fit,
verify and summary modes. It uses the [transport](../probes/R/long_sampling_transport.py)
for its journalled publication primitives only. Source blobs, package versions,
thread limits and the 84-record pilot with all ordered IDs and controls
are checked before each command. Each command reruns the deterministic
finite-law checks. Do not execute the excluded pilot.

| Cell in order | Draw | Attempts | Frame seed | Fit seed | Chunks | Windows |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| dense | iid r=.5 | 2,000 | 73265000+i | 74265000+i | 40 | [0,40) |
| tail | r=1−2d, K≥6 | 16,000 | 73165000+i | 74165000+i | 320 | [0,80), [80,160), [160,240), [240,320) |

Use i starting at zero **within cell**, 50 attempts per chunk.
The approved driver functions generate the exact histories using
d=.0005141505829491666, n=2000 and reconstruct the five-fold partition.
Fit one two-node StructuralNestedMean with the declared Gaussian GLM,
binomial GLM and A1 modifier. Retain all named refusals, both training
and full cell counts, rare W counts, warnings, diagnostic ratios,
status and support explanations. On return keep point, df, public
SE and limits, frame values and diagnostic triple per endpoint.
The wiring reconstruction repeats the disclosed time-two logit fit
for checking, never for replacing a study fit. No performance readout
or selective replacement. A reader hold is still possible after exit 0.

Require five windows of fits and five independent verifies plus two
full-cell summaries. Final paths under `runs/R-sn-main/` are
`main/{dense,tail}/NNNNN.json.gz` and
`logs/rmain-x165-glm-a/` with each command's log (JSONL for summaries),
status and stderr. Environment is `runs/wave-rmain-x165-glm-a.txt`.
Require 360 distinct chunk hashes matching both publication and
verification, 18,000 ordered IDs, twelve matching source stamps,
status 0, empty stderr and all completion events. Reconcile all three
sampler checks, mutations and inventories before performance.
Check original wrapper exit 0 and terminal `finished rmain-x165-glm-a`.
Inflight snapshots do not substitute for final logs.

Pilot-based extrapolation with reserve gives 53 s dense + 4 × 436 s
tail ideal compute. Allow 90 s per fit window for process startup and
journalling, 60 s per verification and summary, 60 s per command for
finishing transfers and 15 minutes for setup. This projects under 4,400 s
for collection. Actual caps are 1,200 s per fit window, 120 per verify
and 300 per summary. The supervisor checks remaining reservation, 8 GiB
at command admission, ≥3 GiB while running and process-group RSS each
half second. Seven workers, projected 3.08 GiB combined before parent,
OS and upload process. Record actual dense and tail elapsed times,
peak RSS and transport overhead. Before dispatch reserve separate
conditional capacity for a potential 64,000-attempt fresh study.
At the conservative cold pilot rate allow four more two-hour workers
of 16,000 each and one one-hour readout. This reservation is planning
only. No confirmation path exists here.

## Job 2 details and decisions

One isolated process, 720 s hard cap including setup within the command.
Allow 3 GiB process memory for parsed rows, batched counts and matrices.
The reader imports no estimator. It uses the pinned statistical helper
functions of [this module](../probes/R/long_sampling_read165.py) without
invoking that module's entry point or reading any of its data.
It verifies environment, stamps, canonical payloads, all logged hashes,
exact IDs, counts and folds. It replays the discrete random uniforms
and permutation with independently factorized probabilities and a ratio
recurrence for K. It does not draw outcomes or fit learners. Mismatches,
nonfinite values, status anomalies, unexplained refusals, unverified
wiring, ratio-warning discrepancies and failed sampler gates suppress
performance. Preserve the original deposits on any hold.

Use all 16,000 tail attempts for the three two-sided exact binomial
checks on K=6, clumping, and W=1 among the pooled hits (denominator sum K
for the last). Each p>.001. The corresponding stuck-at-six, all-clumped
and all-W-zero mutations must each give p≤.001. Compare worker tests
with the independently computed masses and probability-ordering sums.
Require all K≥6 and no invalid acceptance. Reconcile split exclusions
with missing treatment levels on the observed training complements.
Multiply conditional issuance rates, MCSE and exact limits by the tail
mass only for population issuance.

Read unrounded inclusive public 95% limits and reconcile frame hits.
Apply the declaration's flow, exact intervals, bias, SE ratio, RMSE,
paired mutations and bootstrap on each eligible mask. Whole-attempt
bootstrap seeds 75265000 dense and 75165000 tail. Use 10,000 common
resamples per law, in batches of 50, reapply masks and retain undefined
counts. Report coverage differences with paired indicator MCSE.
No coverage rate below m=500 and no clearance below 1,600. Identical
masks share arithmetic within target only. The warning strata, K=6 and
K>6 subsets, dense, node-two intercept and regimen contrast are descriptive.
Only the two full tail supported-issued blips (A1 intercept 2 and A2
modifier .7) receive decisions. Failed controls bar reassurance.

At the exact .0002 lower-tail cutoff h and b=floor(sqrt(.0475m)),
H<h−b signals directly. For |H−h|≤b hold the decision for one separately
reviewed 64,000-attempt fresh run, triggered targets only. Require
that fresh test itself to signal. No pooling or third look. Preserve
every signal and near result. No automatic findings or launch.

Require environment `runs/wave-long-sn-read.txt`,
`runs/R-sn-main/read.{jsonl,time,status,stderr}`, exit and status zero,
empty stderr, terminal `finished long-sn-read` and a complete record with
18,000 attempts. Inspect all controls, insufficient denominators and
confirmation requests. A hold or failed command still needs preservation.

## Both jobs

The runner stays active with foreground sleep-and-check polling every few
minutes until uploads and cleanup finish. Keep every checksum-backed
private packet and verify contents independently. The coordinator commits
and pushes checkpoints and partials as received. The supervisor snapshots
about every 40 s and after commands, with no-overwrite uploads, journalling
started IDs before calling a fit and completed IDs before publication.
Preserve the worker on incomplete backup. After any interruption reconcile
private spool, pending files, partials, checksums, assignment ledger and
live processes. Do not repeat any started, failed, completed or ambiguous
ID. Only a new reviewed recovery may assign demonstrably unstarted IDs.
No changes to code, thresholds, cells, seeds, tests or outputs. Verify
termination, backups and group cleanup before removing a VM and disk.
