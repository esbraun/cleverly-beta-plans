# E-plus independent recount of stage one

**Hold until independent review and coordinator release.** This is one deterministic verification of the [first-stage decisions](../runs/E-plus-main/read.jsonl) under the [existing declaration](../E-stress-plus.md) and [main brief](E-stress-plus-main.md). Use [plus_recount.py](../probes/E/plus_recount.py) only. Generate no observations. Fit nothing. No fresh simulation, endpoint, statistical test or confirmation. Never launch collection, the pilot, the original reader or any other job on this assignment.

## Inputs and command

Freeze a full plans revision DEPOSIT containing this brief, the script, the dispatcher, both original environment files, all final chunks and logs, and the original readout. DEPOSIT is the checkout for this verification. Its inputs are pinned separately.

| Record | Revision |
| --- | --- |
| Library | `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` |
| Collection worker | `74da2b23e4106fdc51ba1029af5fbc971ad36504` |
| First collection deposit | `9914ec933a821458e6a1f9fc715d9ba5f71205ad` |
| Original reader output | `8f0efd8ff62fecd46ba6a0b7d8d8078b1b314672` |

Use a fresh private GCP Debian x86-64 worker, 8 vCPUs and 32 GiB, one hour including setup and cleanup. Use the standard locked Python 3.13 dev extras and library source checkout read-only. No extra library paths. The wrapper fixes six thread controls at one. The isolated single-process recount imports no estimator, simulation or production reader code. The original reader took 4.23 s. Allow 720 s for verification, an estimated 1 GiB, and stop below 3 GiB available. Confirm an unused coordinator ledger entry, a clean detached checkout, both unused backup prefixes and no earlier recount files or unresolved starts. Confirm this dispatcher arm and the matching process-group survivor check.

```bash
e-plus-recount)
    one e-plus-recount runs/E-plus-main/recount 720 -I probes/E/plus_recount.py "$2"
    test "$(cat runs/E-plus-main/recount.status)" = 0
    test ! -s runs/E-plus-main/recount.stderr ;;
```

Run once from `external-review/external-follow-up-audit`.

```bash
test "$(git rev-parse HEAD)" = "$DEPOSIT" || exit 64
bash briefs/short.sh e-plus-recount "$DEPOSIT"
```

## Expected reconciliation

The script checks the frozen Git objects, worker stamp and source blobs, 24 command records, all 800 published and verified compressed hashes, ordered SHA256 `9a8db4862ddf0da1e9fd251b64977c8451f20e372c7f9286d22d0f273dad8855`, metadata and ordered identities of 40,000 attempts. Inflight snapshots are outside the final analysis ledger. The eight blocks of 5,000 records are in the declared cell order. Shared seed blocks and matched keys must agree. The only seed computation is deriving each saved fit ID from its stage-one prefix. No outcome or assignment is replayed.

The original reader reported 40,000 valid issued intervals with complete diagnostics. A contradiction holds verification, without changing any denominator. Check the eligibility gates against the stored arm and effective counts, the size vector, inflation, label, row, inference, public reason and limits. Verify recorded diagnostic flags and warning holds. The saved records cannot recover original scores, curves, underlying data, printed summaries or unrecorded warnings. Flat markers refer to the paired sites13 sample only.

Compare all 251 reader records, including flows, group, warning and site breakdowns, paired differences, controls and final decisions. Use inclusive public endpoints around .25 or .06, exact integer binomial sums at .95 for the decision gates, 99% exact intervals, sample SD/√m for bias, the original quarter-distance and signed shift controls, and the original 4,000 minimum denominator. Comparisons allow final-digit numeric differences. The exact gates use no rounding tolerance. The declared .0001 through .01 confirmation window stays separate from the .001 alarm.

| Cell | Supported hits / issued supported | Quarter-distance hits | Coverage / bias |
| --- | ---: | ---: | --- |
| w25 | 4704 / 5000 | 1886 | confirm / no alarm |
| w125 | 4357 / 5000 | 1495 | alarm / no alarm |
| w250 | 3719 / 5000 | 1086 | alarm / no alarm |
| strong | 4604 / 5000 | 1776 | alarm / alarm |
| larger | 4341 / 5000 | 1510 | alarm / no alarm |
| sites13 | 4602 / 4998 | 3047 | alarm / inconclusive |
| flat | 4922 / 4998 | 2630 | inconclusive / inconclusive |
| sites26 | 4502 / 5000 | 2251 | alarm / no alarm |

Expect two matched experimental intervals per 13-site cell, one supported convergence warning in each, all controls effective and w25 alone awaiting separate review for 4R. No confirmation is authorized here. Require exactly 15 JSON lines in order, one inventory, eight decisions, five paired comparisons and one complete record with agreement true. Earlier lines remain provisional until complete. Report discrepancies without interpretation or recovery runs.

## Preservation and termination

Keep the session active with foreground sleep-and-check polling every few minutes until verified backups and termination. Never end the turn mid-job. Preserve `runs/wave-e-plus-recount.txt` and `runs/E-plus-main/recount.{jsonl,status,stderr,time}`. Require exit and status zero, empty stderr, terminal `finished e-plus-recount`, no survivors, and verification of both no-overwrite private packets and checksums. Commit and push all checkpoints and partials as received through the coordinator to the assigned audit branch. Retain the worker and local spool on incomplete backup. After interruption reconcile processes, logs, outputs, packets and assignment state before any separately reviewed recovery. Never repeat a started, failed, completed or ambiguous command. Resume only demonstrably unstarted work. After verified preservation and shutdown confirm the VM and disk are gone. No changes to scripts, seeds, decisions, inputs or original artifacts.
