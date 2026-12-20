# E width and unequal sites, first look only

**Hold for independent design and implementation review and coordinator release.** [Declaration](../E-stress-plus.md) · [pilot review](../E-stress-plus-pilot-results.md) · [unchanged law and fit](../probes/E/plus_pilot.py) · [inputs and verification](../probes/E/plus_common.py) · [worker](../probes/E/plus_worker.py) · [driver](../probes/E/plus_main.py) · [no-fit reader](../probes/E/plus_read.py). Do not run the pilot again, start a registered study or run a confirmation on this brief.

## Assignment

Use a fresh private Debian 12 x86-64 GCP worker for each job, 8 vCPU and 32 GiB. Start in `external-review/external-follow-up-audit` on a clean detached checkout. Use the reviewed full plans SHA REV for collection and a later full SHA DEPOSIT for the reader. Pin library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` read-only, Python 3.13.18 with locked dev extras. The dispatcher must already contain the following arms, the main one ahead of generic `rmain-*`. Add `e-plus-read` to the helper's process-group survivor check. No extra library paths.

```bash
rmain-e-plus-a)
    export R_DEST="$dest"
    exec "$py" -B -u probes/E/plus_worker.py "$root" "$SECONDS" "$@" ;;
e-plus-read)
    one e-plus-read runs/E-plus-main/read 720 -I probes/E/plus_read.py "$2" "$3"
    test "$(cat runs/E-plus-main/read.status)" = 0
    test ! -s runs/E-plus-main/read.stderr ;;
```

**Job 1, collection.** Reserve two hours including setup and cleanup. The internal deadline is 6,600 s including setup. Confirm the pilot terminal marker, verified packets and no survivors, a fresh assignment ledger, no previous starts in stage 1, no restore variables and unused output and backup prefixes. Run once.

```bash
test "$(git rev-parse HEAD)" = "$REV" || exit 64
bash briefs/short.sh rmain-e-plus-a "$REV" 6600 100 w25 w125 w250 strong larger sites13 flat sites26
```

**Job 2, readout.** Only after the first job's successful termination, reconciliation, complete backup and deposit. Reserve one hour on the fresh worker. DEPOSIT must include all final chunks, command logs, statuses, stderr and the original environment. Keep the study dependencies byte-identical. The reader tolerates unrelated new routes in the dispatcher. Verify the recorded worker dispatcher blob against `git rev-parse "$REV:./briefs/short.sh"` in the coordinator checkout. Run once.

```bash
test "$(git rev-parse HEAD)" = "$DEPOSIT" || exit 64
bash briefs/short.sh e-plus-read "$DEPOSIT" "$REV"
```

## Frozen first-stage cells

Each cell has exactly 5,000 attempts indexed i=0…4999. One window of chunks [0,100), each chunk j carrying indices [50j,50j+50). The law uses SeedSequence([20261219,505,1,block,i,0]) for data. The fit seed is the first uint32 from the prefix ending in 1. Paired cells share both. Stage 0 stays excluded and stage 2 is unavailable.

| Order | Cell | Block | n | Dimensions | Change | Population ATE |
| ---: | --- | ---: | ---: | --- | --- | ---: |
| 1 | w25 | 0 | 500 | p=25 | ridge c=1 | .25 |
| 2 | w125 | 0 | 500 | p=125 | ridge c=1 | .25 |
| 3 | w250 | 0 | 500 | p=250 | ridge c=1 | .25 |
| 4 | strong | 0 | 500 | p=250 | ridge c=50 | .25 |
| 5 | larger | 1 | 1,000 | p=250 | ridge c=1 | .25 |
| 6 | sites13 | 2 | 546 | 13 sites | site-dependent treatment response | .06 |
| 7 | flat | 2 | 546 | 13 sites | constant treatment response, markers matched to sites13 | .06 |
| 8 | sites26 | 3 | 1,092 | 26 sites | site-dependent treatment response | .06 |

Use exactly the previously reviewed in-sample ordinary point TMLE, estimated treatment mechanism, complete unweighted data, default 95% pointwise limits and n_jobs=1. The law, estimator and scoring equations are the functions `generate`, `solve` and `inspect_draw` of the pilot. Never enter its stage-zero CLI. Every command checks the library pin, plans revision, source blobs, runtime, all 71 pilot dispositions and seeds, deterministic power, and no-fit arithmetic controls. The latter exercise a clear cell, saturated coverage control, near-line trigger, shifted bias, insufficient count and held clearance on fixed arrays. No new stochastic intermediate job is needed.

Preserve every attempt, ordered warnings and messages including duplicates, support, reason and limits, inference, point, public interval and SE, diagnostic flags, df, leverage counts, multiplier, propensity capping and disposition. Retain failed checks on valid issued intervals. Capping counts rows where either probability changed by more than 1e−12, ignoring complement rounding. For sites record type vector, latent realized contrast, K and inflation. For width record initial residual RMSE and error against the true conditional mean on training rows. Omit the optional independent-test prediction diagnostic. The frozen estimator leaves `keep_learners=False` and exposes predictions on training designs only (`src/cleverly/estimators/base.py:675–682`). No refit, retention change or independent test draw. No performance estimates in the collection logs.

In flat every site's risk difference is .06. Its marker vector and count are `matched_sites13_types` and `matched_sites13_responsive`. All flat summaries stratified by none, any, count or largest-site marker use the matched draws from sites13. These markers have no role in generating flat outcomes. Require `site_marker_source` on these summaries and attempt records.

## Collection safety and intake

[The supervisor](R_worker.py) uses [the existing journal transport](../probes/R/long_sampling_transport.py) and seven spawned workers. One native thread each. Admission requires 8 GiB available. It polls every half second, records group RSS, requires at least 3 GiB free, guards descendants and checks remaining time before commands. The full window fit cap is 900 s per cell, verify 120 s and inventory summary 180 s. The pilot-based projection is 170 s ideal fit time in aggregate. Allow 4× for contention and publication, 8×90 s for pool startup and journalling, 16×30 s for verify and inventory, 24×60 s for transport and 900 s for setup, about 4,220 s total. Eight pilot-sized processes would total roughly 2.2 GiB before launcher and transfer overhead. These are extrapolations. Report actual time, peak memory and transfer behavior.

Require `runs/wave-rmain-e-plus-a.txt` and, under `runs/E-plus-main/`, the following.

- Exactly 800 canonical gzip chunks at `main/<cell>/00000.json.gz` through `00099.json.gz`, containing `meta` and `rows`. Metadata includes stamp, stage, cell, chunk, start and stop.
- Under `logs/rmain-e-plus-a/`, prefixes `<cell>-0`, `<cell>-0-verify` and `<cell>-summary`, each with status zero and empty stderr. First two outputs use .log, the summary .jsonl. Require 24 start and completion pairs, 800 distinct published hashes matching verification and intake, and eight matching inventory events. Commit every inflight snapshot under `logs/rmain-e-plus-a/inflight/` as a mandatory checkpoint. The coordinator verifies names and contents against the private packet inventory. Keep these backups outside the final analysis ledger. No pending files, supervisor status or unexplained extras.
- Wrapper exit 0 and terminal `finished rmain-e-plus-a`. Verify all packets and hashes before cleanup. The supervisor exits directly via the dispatcher's exec arm.

The isolated reader runs under the same environment restrictions with cap 720 s, planned under 3 GiB. It recomputes all 40,000 attempt identities including the seeded fit IDs, validates the exact ledger, metadata, checksums, statuses and matched input fingerprints before performance. The fingerprint covers assignments and W1 plus Y on width cells or site labels and latent types on site cells. It is a pairing check only. No estimator calls or replay of outcomes. Require `runs/wave-e-plus-read.txt`, `runs/E-plus-main/read.{jsonl,time,status,stderr}`, status and exit 0, empty stderr, terminal `finished e-plus-read`, no process-group survivors and one manifest and completion record. Verify the manifest's worker stamp, counts and ordered digest. Confirm all eight flow and decision records, paired results and holds. Never infer clearance from an exit code.

At intake the only permitted top-level entries under `runs/E-plus-main/` are `main/`, `logs/` and the active wrapper's regular files `read.jsonl`, `read.stderr` and `read.time`. The wrapper writes `read.status` after the reader exits. Require both fingerprints for every jointly issued pair. Check all available paired keys, seeds and matched site markers even after a later diagnostic failure. A mismatch holds the readout. Keep every issued interval on its declared denominator.

## Decisions to preserve for the auditor

Apply the [frozen rule](../E-stress-plus.md#prospective-sampling-and-decisions). Count finite estimates and all issued, withheld, invalid and failed attempts. Report supported issuance, support among issued, unconditional supported hit yield, all finite point bias, issued pooled, supported and experimental metrics, warning and site subgroups and paired differences on jointly supported returns. Preserve joint availability codes in first, second order. Means use sample SD/√m, paired changes use the SD of differences. Proportions use plug-in MCSE and two-sided 99% exact limits. Zero denominators have undefined rates. Subgroups and pooled returns are descriptive.

Only issued supported T01.continuous or T11.in_sample within their declared cells receive decisions, requiring m≥4,000. Use inclusive endpoints around .25 or .06. At nominal .95 coverage MCSE is .00345 at 4,000 and .00308 at 5,000. One-sided lower-tail binomial p<.001 alarms. For .0001≤p≤.01, hold for one separately authorized fresh 20,000-attempt stage 2 per triggered cell, requiring at least 16,000 supported intervals and confirmation p<.001. Never combine stages or trigger a third look. A reported numerical zero from the CDF is below floating-point resolution. The separate absolute bias alarm is >3.5 MCSE on the unmodified first-stage errors.

Shorten both endpoint distances to one quarter and require p<.0001 and loss ≥.05. If original coverage is below .05 retain the alarm and flag saturation. Center observed errors, add ±.05 on width or ±.03 on site cells, and require signed alarms in both directions. Report controls, holds and saturation independently. Any failed control, unresolved warning about convergence, malformed return, diagnostic failure, support mismatch or insufficient group bars the corresponding reassurance. Retain actual alarms and mandatory confirmation requests. No automatic finding or dispatch. Reserve contingency for up to eight fresh cells and reviewed chunk assignments separately.

## Recovery for both jobs

The runner stays active with foreground sleep and checks every few minutes through verified backups and termination. The supervisor records each started and completed identity in a flushed journal, uploads private no-overwrite snapshots about every 40 seconds during execution and after each command, and attempts emergency preservation. Verify checksums and commit and push every checkpoint and partial as received to the assigned audit branch. Keep private spool, pending files and worker intact on incomplete backup. After interruption reconcile live processes, journals, stage IDs, cloud packets and ledger. Never repeat a started, failed, ambiguous or completed ID. Resume only demonstrably unstarted work under a separately reviewed recovery. No changes to code, thresholds, thresholds for controls, seeds, cells or artifacts. Confirm all groups stopped and backup integrity before removing the VM and disk.
