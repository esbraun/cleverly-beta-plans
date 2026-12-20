# X158 · frozen worker design and proposed operations

**Hold for independent review, smoke and a separate release.** This is the
implementation addendum to [R-dose-main](R-dose-main.md). It preserves
the laws, n, grids, numerical rules, stage sizes and seed streams. Library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Freeze one full plans SHA
containing this text, the scripts, routes, pilot records and approved
remediation. Use it throughout every stage and recovery. No study
regeneration or transfer of excluded observations. See
[the 56-attempt pilot and planning evidence](../R-dose-pilot-results.md).

## Statistical design

Only [the main declaration](R-dose-main.md) and this addendum determine
the statistical reads. The [driver](../probes/R/dose_main.py) reuses
the original [pilot fitting and truth functions](../probes/R/dose.py).
It never enters pilot mode. The label and issuance indicators are distinct.
Both above- and below-floor pairs should issue intervals. The latter remain
experimental. Their actual rationale is captured unchanged, including
[R-104](../R-dose-status.md). The [readout](../probes/R/dose_stats.py)
requires the complete ordered index of a cell before computing any results.

| Stage | Cell order | Attempts per cell | Attempts per checkpoint | Checkpoints per cell |
| --- | --- | ---: | ---: | ---: |
| history | coarse, wrong, fine | 42, 42, 29 | 1 | 42, 42, 29 |
| fresh | coarse, wrong, fine, uneven | 140 each | 1 | 140 each |
| main | a2, a4, contrast, milder | 4,000 each | 10, 5, 10, 10 | 400, 800, 400, 400 |
| confirm | only a cell with a released trigger | 16,000 | same as main | 1,600 or 3,200 for a4 |

- **F2** uses the historical p06 population SD only for a descriptive
  match. Use sample SD for the bias MCSE, fresh ratio and jackknife.
  A zero replicate SD, zero jackknife MCSE, zero leave-one-out SD, a
  maximum absolute leave-one-out change in the ratio above 0.10, any
  missing issue, or failed shortening control leaves that spread decision
  inconclusive. A failed shift control similarly prevents a bias clearance.
  Inspect >0.01 SE paired deviations for each coefficient on all shared
  seeds. Require the +0.10 SE control to exceed 0.01 on every pair before
  clearing that comparison. The last summary in history also reads the
  first 29 coarse draws. In fresh the last summary reads all three
  oracle cells. No coverage judgment on any F2 result.
- **F6** uses a2 for alarm-a-2000 and a4 for alarm-a-4000. On each fit
  preserve the actual support reason, below-floor flag, Kish, window,
  status and issuance, even when one disagrees with expectations.
  Validate intervals and flag label, warning, control and issuance
  discrepancies. Investigate every anomaly or failure before reading an
  alarm as evidence. Require no unresolved instrument errors or
  unexamined selection from failed fits. A fitting refusal remains in R
  and contributes zero to yield. A withheld diagnostic cannot count as
  issued. For each pair report frequencies relative to R, by all returned,
  supported and experimental. Label frequency counts selected fits/R.
  Issuance counts selected and issued/R. Yield counts selected, issued
  and covering/R. Conditional coverage and paired gap use just the
  selected issued count m. Counts of low window alone, capping and below
  floor among successful fits are descriptive. No anchor status is
  inferred from label or warning alone.
- Assess coverage only for the 15 prespecified main pairs conditional
  on supported issuance. Report the two miss directions, the paired
  one-step and control results. A nominal shortfall at a known heavy-tail
  limit requires explicit discussion of that limit. No correction for
  joint testing is claimed. A failed validity or control check blocks
  clearance. A near line still calls for confirmation regardless of the
  control. Retain the alarm-a-2000 interior instrument, density and exact
  order-statistic checks. Require each density mutation to put less than
  half its weight inside 10% on a majority of successful fits, with the
  lower exact 99% rate bound above 0.5. Require the median intervals fully
  on their intended sides. The median interval uses order j and m−j+1,
  where j is the 0.005 binomial quantile for m trials at 0.5. At j = 0
  report unresolved. Failed checks require review and prevent a favorable
  statistical conclusion.
- For supported issuance m ≥ 500 use upper U of the two-sided exact 99%
  interval. A direct screen requires U < .948, shortened U < .948 and
  loss of at least 5 percentage points on those same draws. Each endpoint
  moves 75% toward the estimate. For coverage below .95 with U in
  [.948,.952], run only one independent 16,000-attempt confirmation
  of the **whole cell**, after separate release. Combine every trigger
  for the cell and judge only those indices. Record both reads and never
  pool them. In confirmation a near result remains inconclusive. Never
  run a second confirmation or a top-up. A nonalarm cannot establish
  equivalence. See the [conditional probabilities](../R-dose-pilot-results.md#exact-planning-checks)
  for the effects of small m.
- Zero-based [indices](../probes/R/dose_plan.py) are fixed by the checked
  bandwidth-major ordering. For a2, a4 and milder, 1, 2, 5, 6 denote
  (0.8,3.5), (0.8,4), (1.2,3.5), (1.2,4). For contrast, 7, 10, 12
  denote (0.5,0.25), (0.5,4.75), (1,0.1). A confirmation command takes
  an ascending comma list of exactly the indices marked request_4R.
  Include even a failed-control near result. The coordinator checks
  completeness of this list against the verified main summary.

## Capacity and supervision

Use the [approved study VM procedure](../../../guide/study-vm.md) on a
dedicated 8-vCPU, 32-GiB worker per assignment, seven spawned processes,
one native thread each. Results stay under the audit directory. Preserve
the audit and both archived X158 plans directories listed in
[the pilot brief](R-dose-pilot.md). Use short.sh with its pinned dev
environment including tests/studies. No wheel comparison. Check Python,
package versions, source cleanliness, processor architecture and thread
limits against the pilot. Each checkpoint embeds package versions,
plans and library SHA, stage, key, primary indices, replicate range,
R, chunk index and seeds. Never combine changed environments.

[The adapter](../probes/R/dose_worker.py) uses the existing
[R supervisor](R_worker.py) and [recovery protocol](R-release.md).
All stage names, assignment prefixes and roots are disjoint. Do not use
the X151 cell list or time caps. The supervisor bounds each fit command
to 900 s, verification and restoration commands to 120 s each, and
summary to 300 s. Start a fit window with ≥1,260 s left or ≥1,650 s if
summary follows its verification. A standalone summary needs 450 s.
Include preflight, transfer and shutdown in the operator's VM reservation.
Keep at least 8 GiB available at admission and stop below 3 GiB while
running. Check actual peak and free memory starting with the first group.
The pilot's 711,588 KiB per-process high water is a planning observation.

Each command covers at most 84 chunks, then a read-only verify command.
F2 therefore fits at most 84 draws, a4 fits 420 and the other curves
840 per command. With seven processes this is up to 12 rounds of work.
The longest extrapolation is the fine grid, ceil(12 × 24.923 × 1.5) =
449 s of fitting plus 9 s startup. The largest curve projection is
ceil(12 × 10 × 2.451 × 1.5) = 442 s plus startup. Allow another 60 s
per command for snapshots, including overlap with fitting. A verification
and its transfer get a separate allowance. These are planning budgets.
See the [original extrapolations](../R-dose-pilot-results.md#capacity)
for separate block forecasts. Reserve two, two and five VM hours for
history, fresh and main respectively. With every curve cell triggering,
allow four hours each for a2, contrast and milder and seven for a4.
Allow separately for smoke, any interruptions and fresh setup on recovery.
No monitor may extend a lease by itself.

Only the parent emits progress logs, one complete JSON line at a time.
Workers use atomic no-overwrite links to publish validated compressed chunks
before the parent marks completion. Publication order can differ from
replicate order. Use file indices and digests for reconciliation. Live
snapshots include the unsent immutable files and in-flight command logs
every 40 s. A separate send watchdog is 28 s. The slowest extrapolated
chunk needs ≤38 s of fitting with reserve. Watch the 120 s unsaved-work
limit during live operation and escalate immediately if at risk. Transfer
failure, low memory, residual processes, command timeout, an unhandled
error or signal stops the assignment. The supervisor attempts emergency
backup including unpublished pending files. Preserve private storage
and the worker spool until verified. Abrupt machine loss can interrupt
an upload. Never discard incomplete work.

## Commands for separate release

Before launch require independent design and implementation review,
then run the synthetic [smoke](../probes/R/dose_smoke.py) on the final
plans SHA. It checks the actual source/truth path without fitting,
assignment ranges, planted decisions, window-only logic in the audit
reader, withholding, controls, publication, restore identity and incomplete
or duplicate records. This does not test the library's behavior on a
window-only sample. Require status zero and terminal `fits=0` plus three
passed records. Confirm the original R supervisor smoke remains applicable
to the unchanged shared supervisor. No production fits with this command.

~~~bash
bash briefs/short.sh dose-smoke "$AUDIT_SHA"
~~~

Subject to separate release, from clean checkouts run each assignment
on its own VM. Limits below leave 500 s outside short.sh for boot and
cleanup. Check the actual remaining reservation before dispatch. If a
worker lacks time the coordinator must use a new attempt for the remainder.

~~~bash
bash briefs/short.sh rmain-dose-history-a "$AUDIT_SHA" 6700 84 coarse wrong fine
bash briefs/short.sh rmain-dose-fresh-a   "$AUDIT_SHA" 6700 84 coarse wrong fine uneven
bash briefs/short.sh rmain-dose-main-a    "$AUDIT_SHA" 17500 84 a2 a4 contrast milder
~~~

History also receives two hours because the supervisor requires at least
3,600 s inside the lease, after allowing for boot and cleanup. Do not
declare a reservation longer than the worker can honor. Initial runs take
16,673 attempts in total across all three assignments. The main command
is for F6 only. Confirmation syntax follows, with all variables supplied
only in the separate signed-off release. Use one distinct attempt name
per cell and replacement.

~~~bash
bash briefs/short.sh "rmain-dose-confirm-$ATTEMPT" "$AUDIT_SHA" "$LIMIT" 84 "targets=$INDICES" "$CELL"
~~~

The study runner runs only the released assignment. Poll in the foreground
every few minutes until the job finishes, including upload and verification.
Keep the session active. The coordinator verifies each private archive,
SHA-256, canonical filenames, environment, numbers of attempts, warning and
status records, then commits and pushes checkpoints to the audit branch
as they arrive. Raw transport logs, credentials, home paths and bucket
names remain private. Report errors immediately. Verify worker and disk
cleanup after the final backup. No code, seed, threshold or data changes.
No retries to change results.

## Resume and full summary

- Use a unique lowercase alphanumeric or hyphenated suffix on the same
  stage prefix. Output roots are `runs/R-dose-STAGE/main/CELL/NNNNN.json.gz`
  and `runs/R-dose-STAGE/logs/rmain-dose-STAGE-ATTEMPT/`. The inner
  directory main is fixed by the shared transport. The outer stage and
  metadata distinguish history, fresh, main and confirm.
- Reconcile interrupted transfers, logs, pending files and actual completed
  checkpoints first. Check every chunk against its command SHA-256. Where
  a completion marker is missing, retain the original archive and validate
  its contents separately before restore. Never use progress text to
  discard a completed draw. Stop on conflicts. For pending bytes, verify
  the exact assigned index, full metadata, canonical encoding and rows
  through dose_main.read in a separate read-only check. A supervisor hold
  needs explicit resolution before continuing. Do not overwrite any file.
- In the approved private restore area stage only verified completed
  chunks named CELL-NNNNN.json.gz with an independently pinned SHA256SUMS
  per [the existing protocol](R-release.md#resume-after-interruption).
  Supply R_RESTORE and R_RESTORE_SHA256. Keep the exact same plans SHA,
  environment, stage and confirmation indices. Restore all completed chunks
  in assigned ranges. Include partial results before starting anything new.
  The supervisor verifies all restored ranges first. The driver verifies
  previously present chunks and schedules only missing ones.
- A token CELL:START:STOP uses half-open **chunk** indices and runs no
  summary. CELL:summary requires full authenticated restoration. Whole-cell
  tokens run complete verification and summary. When recovering the final
  F2 cell include coarse:summary for history, and coarse:summary plus
  fine:summary for fresh, with their complete chunks. Its paired-grid
  summary refuses incomplete comparison inputs. A previous full cell
  is never fitted again to supply comparison rows.
- Treat any nonzero status including admission exit 75 as a hold. Verify
  latest snapshots and assign only missing work. For errors captured in a
  completed checkpoint, preserve the error as an attempt and resolve the
  cause before resuming. No classification until the whole relevant stage,
  all controls, labels, failures and summaries have been reviewed.


## Validation holds

Keep the per-pair screen and any confirmation request even when the
instruments are unresolved. A nonempty validity_holds list prevents
interpreting a result as a conclusion until adjudicated. It names any
attempt anomaly, unresolved gate or density-mutation lower bound at or
below one half, including an unavailable bound. Independently inspect
the paired shortening control. The jackknife ratio check also withholds
a verdict when all deletion estimates coincide to floating-point precision
(range no larger than 64 machine epsilons times maximum magnitude).
Synthetic tests include an exactly symmetric degenerate case and a balanced
case with varying magnitudes. This changes no seeds or statistical cutoffs.
