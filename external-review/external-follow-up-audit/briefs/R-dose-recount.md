# X158-F6 · Independent recount after all three confirmations

**Hold.** No study or launch is released here. This is one read-only GCP
job after *every* main and confirmation deposit has closed, the coordinator
has authenticated and sealed the inputs below, and an independent review
has cleared the final revision. Use only the [isolated recount](../probes/R/dose_recount.py).
No fitting, sampling, historical re-tests, pilot analysis or new tests
of secondary pairs. See the [declaration](R-dose-main.md),
[worker addendum](R-dose-worker.md), [a4 challenge](../reviews/X158-refute.md)
and [contrast challenge](../reviews/X158-contrast-challenge.md).

## Freeze the intake

- Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`
- Production worker `9cd9868c5b4e270359dd25323c74a84317434d9c`
- Full main deposit `46af038537f69f09244401b41b08fb5cf72a218d`.
  The recount pins the entire `runs/R-dose-main` tree
  `bf2577c0bb2644c80ff6397dec58fc56b44b9247` and environment blob
  `fa2fd43e06d3e302a49e18e6854ec1cf167c4388`.

The coordinator must first reconcile all three final assignments with
the archived packet checksums, terminal status, approved targets and
chunk ranges. Resolve every hold before dispatch. For each completed
cell use its own full plans deposit SHA as `REV`. In the audit directory
obtain the commit, checkpoint tree, log tree and environment blob in
that order. The job names below refer to the archived command labels,
independent of VM name shortening.

~~~bash
JOB="rmain-dose-confirm-${CELL}-a"
git rev-parse "$REV^{commit}" \
    "$REV:./runs/R-dose-confirm/main/$CELL" \
    "$REV:./runs/R-dose-confirm/logs/$JOB" \
    "$REV:./runs/wave-$JOB.txt"
~~~

Replace the four placeholders per cell with those four lowercase 40-hex
IDs in the same order. Keep these three lines unique and in order.
Independently verify that the named commits supplied the objects. A
shallow GCP checkout checks the object IDs at its own HEAD and records
the deposit SHAs for provenance. The unfilled block fails closed.

~~~text
seal a2 6f582f1a4111165bd7aa24451e63376ded7e2ecc 8e97c888a011d4086f210171953d52a1d405fb5f 17e76b8ab392a1f42a7b93ce01a88eb2e4593399 fa2fd43e06d3e302a49e18e6854ec1cf167c4388
seal a4 0e29d76b94b65d0ef23b4d69c42e8fcccd4d906c d521351fe88759f8940629b183de7f0c517fece5 e315529035286e88fe0b343ae65a15ff3476c6c1 fa2fd43e06d3e302a49e18e6854ec1cf167c4388
seal contrast 8abd4da3dc8d2430fb8a6e3d6c31c4b7766b7274 332605b301957f079b461ffb97f184556f3f0bed 486c1d90be6743e30999b6863a838a3eb9653c74 fa2fd43e06d3e302a49e18e6854ec1cf167c4388
~~~

The reader accepts one normal assignment per cell, with terminal
publish, verification and summary logs. Any recovery, extra attempt,
interruption, nonzero status, refusal, unissued interval, anomaly or
unresolved validity gate requires separate review. Preserve all files
and resolve the difference before relying on results. No deletion or
denominator change. Commit and push this completed block, script and
dispatcher through the coordinator. After review set `DEPOSIT` to that
full approved plans SHA.

## Assignment

Use a fresh private GCP Debian 12 x86-64 worker, 8 vCPUs, 32 GiB and
one hour including setup and cleanup. Use the standard locked Python
3.13 dev environment, the unchanged library pin and the full audit
subtree including both data trees, all original command logs and wave
files. No additional library paths. Run one isolated process, native
thread limits one, 1,800 s ceiling, estimated memory below 3 GiB with
one cell retained at a time. The wrapper stops below 3 GiB available.
Check the coordinator ledger, unused output and private backup prefixes,
no unresolved starts and clean checkout. Check that `briefs/short.sh`
includes the process-group survivor guard and this arm.

~~~bash
dose-recount)
    one dose-recount runs/R-dose/recount 1800 -I probes/R/dose_recount.py "$2"
    test "$(cat runs/R-dose/recount.status)" = 0
    test ! -s runs/R-dose/recount.stderr ;;
~~~

Run once from `external-review/external-follow-up-audit`.

~~~bash
test "$(git rev-parse HEAD)" = "$DEPOSIT" || exit 64
bash briefs/short.sh dose-recount "$DEPOSIT"
~~~

## Reconciliation rules

| Stage | Cell | Both seeds start at | Attempts | Chunks | Primary indices |
| --- | --- | ---: | ---: | ---: | --- |
| main | a2 | 20,000 | 4,000 | 400 | 1,2,5,6 |
| main | a4 | 40,000 | 4,000 | 800 | 1,2,5,6 |
| main | contrast | 60,000 | 4,000 | 400 | 7,10,12 |
| main | milder | 8,170,000 | 4,000 | 400 | 1,2,5,6 |
| confirm | a2 | 8,200,000 | 16,000 | 1,600 | 5 |
| confirm | a4 | 8,220,000 | 16,000 | 3,200 | 5 |
| confirm | contrast | 8,240,000 | 16,000 | 1,600 | 7,12 |

Check each final command's canonical records, range, targets, stamp,
status and stderr. Inflight backups are outside the terminal ledger.
Check both published and verified compressed SHA-256 against every
checkpoint, canonical payload, metadata, ordered attempts, paired seeds
and eight or eighteen ordered points. Preserve individual hashes in
the original logs. Emit each summary hash and ordered digest of its
chunk hashes, and a final digest of compact JSON entries
`[stage,cell,chunk,sha256]` in table and chunk order.

Reconstruct warnings by counting the exact below-floor siblings. Verify
the label, reason, status, issuance, positive SE, public endpoint order,
window check, cap count and both guards (node Kish and window rows
each ≥ 60 for support). Verify the stored oracle and re-target tolerances,
the inverse-density control, density mutation, exact median ranks and
a2 interior controls. Report eligible Kish range, median, count in
[60,80) and capping descriptively. No post hoc coverage strata. The
saved records cannot reconstruct individual nuisance fits, unrecorded
warnings or score arrays. This job verifies the recorded evidence and
does not independently rerun a public fit.

Independently check smoothed truth by solving the weighted normal
equations in dose units, restricting to the declared window. Use
Legendre orders 160 and 240 with the normal integral over ±10 SD.
Require each value within 1e−10 of the archived truth. Use the archived
value for inclusive endpoint counts. Check all four main summaries,
including descriptive and empty groups. In confirmation check the whole
grid for integrity, warnings and instruments. Recount outcomes **only**
for the four specified supported comparisons. Do not reassess direct
alarms, pool stages, replace draws or open another confirmation.

Verify coverage, both miss directions, shortened intervals, bias and
+2 SD shift, one-step hits and paired difference, MCSEs, exact 99%
Clopper–Pearson endpoints and decisions. Labels and counts are exact.
Reported floats allow 1e−12 absolute or 1e−11 relative rounding error.
No decision tolerance. Check U against .948 and .952 with integer
binomial sums at 237/250 and 119/125. At least 500 supported issued
intervals are required. A direct alarm requires U < .948 with the
quarter-width control losing ≥ .05 coverage and giving U < .948.
Coverage below .95 with U in [.948,.952] triggers once on main and
stays inconclusive in confirmation. Keep A1's 3,000 minimum and
.92/.93 descriptive bins confined to a2 and a4 main.

The required main triggers are exactly those shown in the confirmation
rows. Preserve a4's two direct dose-4 alarms and contrast index 10's
3,750/4,000, 189 upper endpoints below truth, 61 lower endpoints above
truth, 1,446 shortened hits and zero caps. Only indices 0, 5, 6 and
11 account for the contrast warning on those historical draws. Milder
index 6 remains insufficient. No familywise claim. Preserve the
distinction between historical replay and independent draws.

## Completion and recovery

Require exactly 28 JSON lines in order, one manifest, seven cell records
each followed by its primaries (15 main, four confirmation), then one
complete record with agreement true and 8,400 distinct chunks. Earlier
lines remain provisional until completion. Require exit and status zero,
empty stderr, terminal `finished dose-recount`, no surviving processes
and both no-overwrite packets verified. Retain `runs/wave-dose-recount.txt`
and `runs/R-dose/recount.{jsonl,status,stderr,time}` plus untouched
original deposits. Report disagreements and hashes without interpretation.

Poll in the foreground every few minutes through completion and backup.
Keep the session active until cleanup. The coordinator commits and pushes
each checkpoint or partial as received to the audit branch. After
interruption reconcile processes, outputs, packets, checksums and
assignment state first. Resume only demonstrably unstarted work after
separate review. Never repeat a started or ambiguous command. Retain
the worker and spool on incomplete transfer. After verified preservation,
confirm shutdown and removal of the VM and disk. No edits to data,
production code, seeds, thresholds or historical artifacts.
