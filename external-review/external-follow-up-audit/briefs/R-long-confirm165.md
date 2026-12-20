# X165-F10 single fresh tail confirmation

**Hold for independent review and coordinator release.** This is the
one prespecified 4R look under the [sampling declaration](../R-long-sampling.md),
[initial assignment](R-long-sampling-x165.md) and [readout](R-long-read165.md).
Freeze this brief, [binding](../probes/R/long_confirm165_worker.py),
[driver](../probes/R/long_confirm165_main.py), [reader](../probes/R/long_confirm165_read.py)
and dispatch together before collecting any confirmation attempts.
Use only the coordinator ledger, a new private worker per command and the
assigned audit branch. Never run an old job or touch the original deposits.

## Trigger and refusal review

[First readout](../runs/R-long-x165/read165.jsonl) at
`ed043ba98f4079fa1f14bca3a21772c5c33ab1c6`, worker
`89e12e53d3abb79a8ae1d79d8271e8552b6fa438`. Of 4,000 tail attempts,
3,998 issued supported intervals for each target. The cutoff was 3,747.
The two near-line results below exhaust the confirmation request.
Both passed the paired controls.

| Target | Truth | First hits | First signal |
| --- | ---: | ---: | --- |
| `blip[A1:1:intercept]` | 2 | 3,748 | no |
| `blip[A2:1:A1]` | .7 | 3,743 | yes |

The original inventory held two unclassified DataError refusals. Inspection
of chunks 00008 and 00027 showed the following counts in (00,01,10,11) order.

| Data seed | Fit seed | Counts | Minimum information |
| ---: | ---: | --- | ---: |
| 30700406 | 31700406 | 557,432,6,1005 | 5.964392 |
| 30701372 | 31701372 | 526,442,6,1026 | 5.965116 |

Both full samples clear five. Both messages say that all six A1=1,A2=0
observations are in fold 4. Excluding fold 4 leaves its training set without
level 0 where the A1 feature is nonzero. The pinned
`src/cleverly/longitudinal/structural.py` function
`_refuse_unidentified_training_folds` checks exactly this condition before
learning. These are identified split refusals. Keep both original flags,
all attempt counts and the 3,998 issued denominator. No redraw, imputed
miss, change to the first readout or cancellation of either near-line test.
The confirmation checks both raw records and the frozen readout bytes.

## Assignment and dispatch

The coordinator freezes the full 40-hex plans REV after review. Record
SHORT_BLOB from `git rev-parse "$REV:./briefs/short.sh"` in the audit
directory of the coordinator checkout. Record both independently of the
returned data. Library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`,
pilot `9a2998a7e749f1e996e971a58821367f5ae463e3`. Keep the library
read-only, Python 3.13 locked dev and study extras, src only, all six
native pool limits one. The original pilot, check, environment, first
readout, two old chunks and pinned worker sources must be in the checkout.

Use these arms before the broader `rmain-x165-*` and `long-*` matches.

```bash
rmain-x165-confirm-a)
    export R_DEST="$dest"
    exec "$py" -B -u probes/R/long_confirm165_worker.py "$root" "$SECONDS" "$@" ;;
long-confirm-read165)
    one long-confirm-read165 runs/R-long-confirm165/read165 780 -I probes/R/long_confirm165_read.py "$3" "$4"
    test "$(cat runs/R-long-confirm165/read165.status)" = 0 ;;
```

Start from `external-review/external-follow-up-audit` in the clean detached
plans checkout on one fresh private GCP 8-vCPU 32-GiB VM. Reserve two
hours including setup and cleanup. Only the following assignment is valid.

```bash
test "$(git rev-parse HEAD)" = "$REV" || exit 64
bash briefs/short.sh rmain-x165-confirm-a "$REV" 6600 80 tail
```

The original conditional generator, truth check, extraction, five-fold
StructuralNestedMean and validation run unchanged through the original
`attempts` and `validate` functions. One c=6.4 tail cell conditional on
K≥6, n=2,000 per draw. For i=0…15,999 use data 35,700,000+i and fit
36,700,000+i. No other streams. Exactly 320 chunks of 50, numbered
00000…00319. Four fixed half-open windows [0,80), [80,160), [160,240),
[240,320). Verify each immediately and summarize once across all 320.
No performance analysis during collection.

Use the original [transport](../probes/R/long_sampling_transport.py)
and [supervisor](R_worker.py), including checks of pin, worker revision,
source blobs, environment, private backup and remaining reservation.
Project .181677 s × 1.5 × 16,000 = 4,360.25 worker seconds. At seven
single-thread fitting processes and 12 waves of 50 per window allow
about 164 s per window before startup, checks and transfers. The original
tail chunks took about 7–8 s each in the example publication records.
Projected peak across seven fit processes with reserve is 10.63 GiB.
Collect actual group peaks, elapsed and upload costs. Require 8 GiB
free at command admission and ≥3 GiB during work, polled every .5 s.
Caps are 1,500 s per fit window, 120 s per verification, 300 s for the
inventory. Hold immediately on resource, worker or transport failure.

## Checkpoint and restart rules for both assignments

* Keep the session active with foreground sleep-and-check polling every
  few minutes through completion and cleanup. Never end a turn mid-run.
  Require environment backup first. Each new private per-host snapshot
  uses generation zero with SHA256 sidecar. During collection expect live
  uploads about every 40 s and a terminal upload for every command.
  The coordinator checks archive contents and hashes and commits and
  pushes verified partials and checkpoints to the assigned audit branch
  as received, at least every five minutes during collection and at each
  completed block. Preserve inflight records separately from final logs.
* Under `runs/R-long-confirm165/` expect `main/tail/NNNNN.json.gz` and
  `logs/rmain-x165-confirm-a/`. Require `runs/wave-rmain-x165-confirm-a.txt`,
  nine command completions, zero statuses, empty stderr, no pending or
  supervisor failure marker, wrapper exit zero, terminal
  `finished rmain-x165-confirm-a`, no survivors and independently
  verified backups before deleting the VM and disk. Preserve logs and
  all refusals even if the summary requests review.
* A synced pending journal records each attempt start and result until
  a verified chunk has been published without overwrite. On interruption
  preserve the spool, journals, partial outputs, logs, emergency uploads
  and worker if backups are incomplete. Reconcile IDs and checksums
  against all archives and the ledger. No automatic relaunch or restore.
  Never repeat a started, completed, failed or ambiguous ID. A lost
  interval between backups can be unresolved. Only a separately reviewed
  recovery may assign provably unstarted IDs. Hold a partial readout for
  coordinator review. No code, seed, threshold or artifact changes and
  no retries for a different result.

## Independent readout

After verifying collection the coordinator freezes READREV containing the
reconciled deposit and the unchanged four confirmation files. Give the
reader the recorded worker REV and SHORT_BLOB. On a separate fresh
private 8-vCPU 32-GiB GCP VM reserve one hour, including setup and upload.
One process, native pools one, 780 s cap, 3 GiB free-memory stop floor.
The previous 10,200-attempt readout used 3.12 s wall and 179,572 KiB peak.
Budget under 2 GiB for 16,000 records and bootstrap batches of 100.

```bash
test "$(git rev-parse HEAD)" = "$READREV" || exit 64
bash briefs/short.sh long-confirm-read165 "$READREV" "$REV" "$SHORT_BLOB"
```

Require the environment archive and `long-confirm-read165` archive,
`runs/wave-long-confirm-read165.txt`, and
`runs/R-long-confirm165/read165.{jsonl,status,stderr,time}`. Verify
both checksums, empty stderr, zero probe and wrapper status, terminal
`finished long-confirm-read165`, no survivors and backup before cleanup.
Keep partial outputs and holds even on failure. No fits or new data
draws in this command.

1. The reader imports only the frozen first reader for shared arithmetic.
   Recheck the independent structural contrasts and quadrature. Reconcile
   all nine stamps and command boundaries, both digest ledgers, canonical
   JSON, exact ordered identities, environment, counts and reporting
   inventory. Any missing, duplicated, unsafe or malformed input, crash or
   invalid interval blocks inference. Never analyze an available subset.
2. Count K on all 16,000 attempts before any selection. Independently
   verify P(K=6 | K≥6)≈.8563893691, two-sided exact p>.001 and the
   stuck-at-six mutation p≤.001. Require K≥6 throughout. Recompute the
   minimum cell information and require ≥5 for every return. A sampler
   or floor failure suppresses performance, preserves inventory and exits
   2. Report refusal names, messages, seeds, split candidates, warning
   counts by issuance, support rows, statuses, reasons and review holds.
   For structurally valid data, **retain numerical screens and controls
   despite provisional refusal or reporting flags**. Review any such
   flags before interpreting results. A zero status cannot clear them.
3. Give flow for all four returns. For the two triggered targets only,
   use the exact masks from the first reader, including issued, supported
   issued, experimental issued, plug-in, withheld diagnostics, any or no
   warning and presence or absence of each warning. Only supported issued
   is primary. Never pool targets, stages or masks. Scale acceptance and
   issuance by P(K≥6)≈.00068249227563, including MCSE and exact central
   95% limits. Coverage stays conditional on its own subset. No coverage
   or performance below 500 per mask, including diagnostics. Report m
   and gap. No clearance below 1,600.
4. Follow the [original computations](R-long-read165.md) for inclusive
   coverage, Clopper–Pearson limits, MCSE, bias, SD, mean SE, SE ratio,
   standardized bias and RMSE. Use 10,000 whole-attempt bootstrap draws
   of size 16,000 with default_rng(37,700,000), common indices, masks
   reapplied after resampling, paired differences, bootstrap SD and 99%
   percentile limits. Count undefined draws and suppress affected limits.
   Require shortened intervals to signal, half-SE ratio upper limit <.93,
   and a fixed half-SD shift to yield absolute standardized bias >.1,
   a 99% interval outside [−.1,.1] and increased RMSE. Failure makes a
   reassuring comparison inconclusive and preserves numerical crossings.
5. Require terminal `complete` with 16,000 attempts. Report first and
   fresh results separately. On each eligible primary denominator m,
   h is the greatest count with Binomial(m,.95) lower tail ≤.0002.
   **Only a fresh count ≤h signals**, including for the first target
   whose initial count was just above h. A fresh near flag is descriptive.
   No third look, additional targets, pooling, automatic severity or
   equivalence verdict. Review warnings, documented limits, other first
   look comparators, suppressed denominators and all holds first.
