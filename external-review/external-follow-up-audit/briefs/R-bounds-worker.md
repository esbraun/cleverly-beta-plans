# X182-F5 p13 GCP worker and recovery

**Hold.** This is the operational companion to [the preregistration](R-bounds-main.md).
Separate design and implementation approval, [pilot](R-bounds-pilot.md) acceptance,
measured timing projections, smoke acceptance and an explicit release from the
coordinator are required before production. Library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Use a single frozen full plans
SHA containing the pilot JSONL and status, this text and the worker. Check out
the entire audit directory and
`external-review/library-audit-2026-12-06/evidence/X182/probes` on every VM.
The locked Python 3.13 dev environment requires only src in the library checkout.
No wheel, registered studies or p12 commands.

## Assignment

Use the [study VM guide](../../../guide/study-vm.md) on incremental, private
8-vCPU 32-GiB GCP workers. Use one fresh VM per assignment. Keep one native
thread via short.sh. Record OS, nproc, memory, Python and package versions,
thread settings and pins from runs/wave-JOB.txt. Check architecture and
versions against pilot. Before production, run the following from the audit
directory on the frozen SHA.

~~~bash
bash briefs/short.sh bounds-smoke "$AUDIT_SHA"
~~~

No fits here. Require `runs/R-bounds/smoke.status` zero and five JSONL records
including three assignment records and terminal passed true, fits 0. Check
stderr and time. This checks the real environment and accepted pilot provenance,
truth, stage and range adapters, eligibility logic, planted controls, parsing
of an original reference, canonical read, no overwrite, wrong stage, incomplete
and duplicate rows. Use the unmodified R supervisor's existing smoke for
transfer, restore and time limits. Inspect all nonzero exits and partials.

[The adapter](../probes/R/bounds_worker.py) binds
[the shared supervisor](R_worker.py) to [the driver](../probes/R/bounds_main.py).
The inner path main is fixed by transport. History runs one original process
at a time. A fresh block runs up to seven fit processes. The parent writes
progress including independent SHA-256 per file, checks the ordered draw list
and rereads every completed window. A second process verifies the window
before a complete cell is summarized.

| outer stage | cells | fits / cell | fits / checkpoint | chunks / cell | windows / cell |
| --- | --- | ---: | ---: | ---: | ---: |
| history | tight, omit, auto | 200 | 200 | 1 | 1 |
| main | tight, omit, auto, autoomit, mild | 4,000 | 50 | 80 | 1 |
| confirm | released triggered cell only | 16,000 | 50 | 320 | 4 |

For history keep the original script unaltered. It cannot output an intermediate
draw. One original command is a single checkpoint holding stdout, stderr and
exit status. Use only when the projected duration including upload fits the
120 s unsaved-work bound. If interrupted preserve the two pending streams.
Never count an incomplete command as a completed replay or silently rerun it.
A fresh checkpoint stores all 50 attempts including nonissues and any failures,
plus seed starts, group list, stage, indices and provenance. All files publish
with atomic nonreplacing links after validation and are read back immediately.
A fit error or invalid return triggers a hold after checkpointing the window.
Inspect any unexpected withholding and status or reason discrepancy even when
exit status is zero.

## Capacity and commands

Pre-pilot operational budgets are two VM hours per stage assignment,
6,700 seconds inside short.sh plus 500 seconds for setup outside the wrapper
and cleanup. Use these commands only after the coordinator verifies the
projection and reserves enough actual time. Do not extend a lease yourself.

~~~bash
bash briefs/short.sh rmain-bounds-history-a "$AUDIT_SHA" 6700 84 tight omit auto
bash briefs/short.sh rmain-bounds-main-a "$AUDIT_SHA" 6700 84 tight omit auto autoomit mild
bash briefs/short.sh "rmain-bounds-confirm-$ATTEMPT" "$AUDIT_SHA" 6700 84 "targets=$INDICES" "$CELL"
~~~

In the last command the coordinator supplies a distinct lowercase alphanumeric
or hyphenated attempt suffix and **one** cell. INDICES is exactly pooled,
supported or pooled,supported as marked request_4R on the complete verified
main summary. Do not release any other confirmation. Compare the approved
list to the summary before dispatch and before interpretation. Never combine
the stages. No new release on a second near result.

- Use [the pilot forecast](R-bounds-pilot.md) for 200 serial fits or up
  to 12 rounds of 50 fits per seven-process command. Include startup and
  snapshots, separate verification and summary. Review the maximum observed
  single-process RSS × 8 plus VM overhead. Admit above 8 GiB available,
  stop below 3 GiB. Start with the first window and inspect actual resource
  logs. No probe may take over 60 minutes.
- Supervisor caps are 900 s fitting, 120 s verifying or restoring, 300 s
  summarizing. Require 1,260 s remaining for a window, 1,650 s with its
  final summary, 450 s for standalone summary. Upload live snapshots of
  new immutable checkpoints and command logs every 40 s with a separate
  28 s watchdog. Keep each fresh checkpoint projection below 45 s to
  cover detection and upload within 120 s. Preserve local spool and storage
  on an incomplete transfer or attempt. Never change seeds, criteria or
  code during a release.
- Monitor with foreground sleep and checks every few minutes until transfer,
  verification and cleanup finish. Do not end the turn mid-run. The
  coordinator checks checksums, archive members, provenance and progress
  against private storage and commits and pushes each verified checkpoint
  batch to the audit branch as it arrives. Use
  `runs/R-bounds-STAGE/main/CELL/NNNNN.json.gz` and
  `runs/R-bounds-STAGE/logs/rmain-bounds-STAGE-ATTEMPT/`.
  Keep credentials, home paths and transport details private. Check VM
  and disk removal after final verification. Runner makes no finding calls.

## Recovery

Use [the R restore procedure](R-release.md#resume-after-interruption).
Treat nonzero exit, interrupted log, deadline or pending file as a hold.
Preserve every byte and reconcile all available uploads, worker state and
spool files. Match hashes against published markers where available.
Never infer missing work just from a missing progress marker. Stop on
conflicting copies. Check pending compressed files against their expected
metadata, full schema and index using bounds_main.read in separate staging.
Preserve partial historical stdout and stderr independently. Do not infer
success without exit status. The coordinator must resolve any incomplete
command, pending publication or attempt error before resumption.

Use a fresh suffix on the same stage, plans SHA and environment. Restore
all verified completed chunks in the assigned ranges from authenticated
CELL-NNNNN.json.gz files under R_RESTORE and supply R_RESTORE_SHA256 for
the independent SHA256SUMS digest. The supervisor checks each restored
range before fitting. The driver schedules only missing chunks. A whole cell
includes full verification and summary. CELL:START:STOP uses zero-based
half-open chunk indices and no summary. CELL:summary requires restoration
of all chunks for that cell. For confirm retain the same targets argument.
No replacement of observed outcomes. Report both main and confirmation,
all failed or pending attempts, label and warning distributions and control
results to the audit author.
