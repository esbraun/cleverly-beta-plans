# G · Band-rank production and readout

**Prospective. Hold every launch until independent implementation review and the coordinator's separate release for that phase.** The [rev 2 design](../G-band-plan.md), [excluded pilot](../G-band-pilot-results.md) and this brief govern. Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` stays read-only. Freeze all code, the dispatcher, design and brief together. Use fresh evidence prefixes and separate committed plans revisions for primary fitting, primary readout, any authorized confirmation and confirmation readout. Record full revisions, worker, private prefix, packet, budget and designated evidence branch in each release. The runner only executes and returns records. No local runs, registered study, pilot rerun or automatic progression.

## Statistical commitment

Use the pilot's point and panel laws at n = 2,000, five folds, classifier only. A trial has one original and one public 20-refit clean placebo. The first 100 of 1,250 primary trials per law add a stale call with 20 refits sharing that original, seed and folds. Confirmation uses a fresh 5,000 and its first 400 per triggered law. Seed = 812000000 + 10000000 × phase + 1000000 × cell + 100 × index + stream, phases 1 primary and 2 confirmation, cell 0 PJ1 and 1 LJ1. Streams 0, 1, 2 and 10–29 are sample, fit, refutation and masks in preflight order. No other studies supply trials. Total primary cost is 2,500 originals and 54,000 refits. Each additionally approved law costs 5,000 originals and 108,000 refits.

**No pooling.** Read each law, phase and endpoint separately. Never add pilot or primary observations to a repeat or combine laws. Apply the unrounded binomial upper tail separately against .05 and .10. Primary alarms require fewer than .001 upper-tail probability (at least 89 and 160 rejections respectively). Only [.0001,.01] inclusive triggers another review. Freeze exactly the triggered endpoints per law before any new launch. At most one repeat per law, shared only by its triggered endpoints. Preserve the original decision. Repeat alarms require at least 300 and 568 respectively, with no further trigger. Track confirmed, discordant, repeat-only and two non-alarms. Incomplete eligible clean denominators leave that decision unresolved. Never treat a missing reading or exception as a rejection. A signed detection requires an eligible rejection with positive PJ1 or negative LJ1 mean. Require 80/100 and 320/400 signed plant detections with the full eligible plant denominator. Weak or incomplete plants block favorable clearance. Keep all clean alarms and triggers even if the plant gate fails. Report every wrong sign, descriptive reading, refusal, failure, support stratum and warning. Original support does not gate an eligible L2 reading. Marginal equal-tailed 99% exact intervals and plug-in MCSE use the actual eligible denominators. No subgroup tests.

[Driver](../probes/G/band_main.py) calls the frozen pilot sample, fit and public-check functions directly. The pilot-only entry point is never used. Retain both-pass oracle reconstruction, masks, verified refit treatments, route, learners and deterministic mutations on **all** trials, exceeding the first-pair minimum within measured costs. Each worker starts with boundary controls. A returned statistical failure is recorded once and remains in its trial. A clean failure blocks an unverifiable plant. A stale failure leaves the clean record intact. Stop on supervision, storage or verification errors. Never replace attempts. [Validation](../probes/G/band_records.py) checks source roots, suite digest, pilot package versions, per-record seeds, phase, split, refit vectors, counts, masks, replay, verdict and t arithmetic. [Readout](../probes/G/band_read.py) requires all committed indices, one verification receipt per window and distinct complete phases, and tests all four confirmation outcomes, incomplete denominators, one-endpoint lock, zero/all events and packet coverage.

## Dispatcher contract

Verify these integrations in the reviewed `briefs/short.sh`. Include `rmain-gband-*` and `g-band-read-*` in the `tests/studies` sparse path condition. Include `g-band-read-*` in `one` group cleanup. Keep the existing time-bounded `rmain-*` environment receipt. Keep locked dev Python 3.13 with the library root and src exposed as in the excluded pilot.

~~~bash
    rmain-gband-*)
        export R_DEST="$dest" PYTHONPATH="$root:$root/src" VECLIB_MAXIMUM_THREADS=1
        exec "$py" -B -u probes/G/band_worker.py "$root" "$SECONDS" "$@" ;;
    g-band-read-*)
        export PYTHONPATH="$root:$root/src" VECLIB_MAXIMUM_THREADS=1 G_BAND_ROOT="$root"
        mkdir -p runs/G-band-read
        one "$job" "runs/G-band-read/$job" 600 probes/G/band_read.py "${@:2}"
        test "$(cat "runs/G-band-read/$job.status")" = 0 ;;
~~~

## Primary fit assignments

Run from `external-review/external-follow-up-audit` in the clean detached plans checkout. Use one unused eight-vCPU 32 GiB private Linux GCP worker per released command under the budget launcher. Assign unique unused attempt names and private prefixes. Check remaining budget and fleet before each. Use a two-hour lease for setup, packet, receipts and cleanup. The hard packet limit is 55 minutes from dispatcher entry including setup. Keep each job foreground with active sleep-and-check polling every few minutes through transfer and removal of worker and disk. Never end a turn while the worker is active. Each line below is a separate launch on a fresh worker. REV is the same full approved primary SHA for all three.

~~~bash
timeout -k 40 3260 bash briefs/short.sh rmain-gband-primary-p0 "$REV" PJ1 0 1250 both
timeout -k 40 3260 bash briefs/short.sh rmain-gband-primary-l0 "$REV" LJ1 0 625 both
timeout -k 40 3260 bash briefs/short.sh rmain-gband-primary-l1 "$REV" LJ1 625 1250 both
~~~

The [worker](../probes/G/band_worker.py) uses the [R supervisor](R_worker.py) for fresh isolated fit and verify groups, write-once uploads and emergency handling. One fit process pool per worker with at most seven persistent serial slots. Slot j owns positions j, j+7, … relative to the window start. At most 179 originals and 15 plants per PJ1 slot, and 90 originals and 15 plants per LJ1 slot. Use one thread per math library. Require ≥26 GiB available on admission. At half-second polling stop at 3 GiB remaining or tree RSS reaching the smaller of 24 GiB and initial availability minus 2 GiB. Preserve foreground setup and memory logs, including the sampled tree peak. Fit ceiling 2,670 s, verification 180 s, supervisor reservation includes 240 s additional overhead. The outer timeout bounds stalled startup. After any timeout check for isolated groups still alive, stop them and retain partial logs. The [timing projection](../G-band-pilot-results.md) allows twice measured setup and work plus 60 s transfer and verification. Expected packet totals are 18.5, 37.4 and 32.7 minutes respectively. Review slower sustained timing before any further release. Keep sample counts and seeds frozen.

## Backup, verification and recovery

**Fresh packets only at this release.** The [independent review](../reviews/G-band-main-review.md)
holds all recovery. Before scheduling a missing index, independently check
the committed recovery manifest against *every* restored producer's wave file
and recorded approval. Require one approved producing revision per worker,
including the original freeze among producers. Check pending files and
conflicting transports outside the canonical glob as well. Save that
verification before dispatch and leave the suite unchanged. The final
readout's revision check happens too late to authorize a recovery.

Each job writes `runs/wave-<job>.txt` and a fresh `runs/G-band-<phase>/<CELL>/<job>/` subtree. Preserve the exact paths. Under it, `main/<lowercase-cell>/<five-digit-index>.json.gz` is one atomic trial with warnings, timings, small vectors and digests. `logs/<job>/` contains fit and verify logs, stderr and statuses. Keep inflight snapshots separately as uploaded. Retain the progress log with resource measurements. The worker snapshots newly published trials and logs every 40 s and at each command end with the existing 28 s transfer guard. For each archive verify the saved SHA-256 against the downloaded bytes and check paths, unique member names and receipt limits before accepting. Save and push verified checkpoints and any partial evidence to the assigned branch after each packet. Check both statuses, stderr, final `finished` and successful end uploads. A zero exit alone does not establish statistical clearance.

On interruption stop, preserve local and remote logs and staged files and inventory all receipts before cleanup. Never start a second copy of a live command. Reconcile duplicate transports byte-for-byte, retaining a single canonical copy of each trial and the separate receipt trail. Conflicting copies, unverified completion, orphaned pending files or missing terminal proof require coordinator review. No blind retry, replacement of failed attempts or change to the statistical design. A separately approved missing-only recovery needs a clean committed checkout containing the verified prior records under original paths, the unchanged suite, a fresh job tag and an unused prefix. Use the same range and targets, the recovery checkout as the second dispatcher argument, then explicitly supply the lock (`-` for primary) followed by the original fit freeze SHA as the final argument. The driver validates the existing nonempty proper subset before scheduling only missing indices and verifies the entire window afterward. No external restore transport. A fully deposited window without verification needs a separately reviewed verify-only repair. Do not refit it.

## Primary readout

After all canonical trial files, wave receipts and logs are committed, freeze a new READ_REV. Use the same approved source suite. Each readout is a separate fresh worker with the same locked environment, one-hour lease, single process and no fitting. Keep the same active supervision, backup, status and cleanup requirements. The common wrapper limits the reader to 600 s. Use the original REV as the fit freeze.

~~~bash
bash briefs/short.sh g-band-read-primary-p0 "$READ_REV" primary PJ1 "$REV" both
bash briefs/short.sh g-band-read-primary-l0 "$READ_REV" primary LJ1 "$REV" both
~~~

Commit and verify `runs/wave-<read-job>.txt` and `runs/G-band-read/<read-job>.{jsonl,status,stderr,time}`. Expect one record per readout. Check attempts, eligible denominators, all error indices and warning strata, exact tails, plant flags, receipt digests and any trigger. Any discrepancy affecting a reading blocks interpretation pending review. Keep all original records regardless of decision. Return to the coordinator for statistical review. **Stop here.**

## Conditional confirmation only after a new review and release

For a law with a trigger the coordinator supplies a new pinned CREV containing the verified primary readout, an endpoint lock `TARGETS` of `nominal`, `gross` or `both` exactly as triggered, and `LOCK` set to the original relative `runs/G-band-read/g-band-read-primary-p0.jsonl` or `...-l0.jsonl`. The stage validates the lock and its digest, source suite, original tails, triggered set and complete clean denominator. A weak plant alone cannot cancel a required confirmation. Use the same resource, supervision, backup and recovery rules and a fresh attempt name for each command. No second repeat.

| CELL | Half-open windows in order | TAG for each window |
| --- | --- | --- |
| PJ1 | [0,1250), [1250,2500), [2500,3750), [3750,5000) | p0 to p3 |
| LJ1 | [0,375), [375,1000), [1000,1625), [1625,2250), [2250,2875), [2875,3500), [3500,4125), [4125,4750), [4750,5000) | l0 to l8 |

Set START and STOP from one [approved window](../probes/G/band_windows.py) for the released law. The largest PJ1 packet uses ≤179 originals and 58 plants per slot. LJ1's first uses ≤54 of each and subsequent packets ≤90 originals and four plants per slot. Even the 54-pair packet projects below 38 minutes with the doubled allowance. Each invocation is independent.

~~~bash
timeout -k 40 3260 bash briefs/short.sh "rmain-gband-confirmation-$TAG" "$CREV" "$CELL" "$START" "$STOP" "$TARGETS" "$LOCK"
~~~

After committing and verifying all records of the triggered law, separately approve CREAD_REV and a unique read tag READ_TAG. Reuse that law's original lock and CREV. Retain both phases' separate readouts and evidence.

~~~bash
bash briefs/short.sh "g-band-read-confirmation-$READ_TAG" "$CREAD_REV" confirmation "$CELL" "$CREV" "$TARGETS" "$LOCK"
~~~
