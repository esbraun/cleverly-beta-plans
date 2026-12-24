# X314 operational review

**Verdict — blocker. Hold launch.** Static review of plans 939d17f9fc5e and library 970ca1e5a8f. Scope covers pilot.sh, pilot-brief.md, tools/wait_run.py, guide/study-vm.md, the runner guidance in guide/studies.md and tests/studies/drtmle_sparse_support.py. No cloud access, fits, studies or live shell trials.

## Blocker — a finished process can mask a failed backup

In wait_run.py, only the periodic checkpoint failure sets state to ckpt-failed. The terminal branch updates ckpt but returns the original 10 or 11. With a two-minute check, push_timeout is just 30 seconds. A slow terminal transfer can therefore print finished with ckpt=failed and exit 10. The check arm in pilot.sh then prints the previous snapshot if present and itself returns 0 for either 0 or 10, or 1 for 11 or 12. The brief describes these inner codes as exits. A count check alone cannot prove a new upload succeeded.

Make the wrapper report process and backup outcomes separately. Require a successful terminal upload with a fresh receipt for this phase, verify that exact archive off the VM and confirm the branch push before advancing or deleting. Preserve a stopped process as stopped even if upload also fails. Give a manual fresh-name upload path for either phase with a generous timeout and private diagnostics. Never relaunch a fit to recover a transfer. Test with a stub failed final upload and a stale receipt.

## Blocker — a live archive can contain a summary with missing draws

The driver atomically publishes individual files via _write, but snapshot walks the changing directory with find before sorting. A walk can miss some new draws and see a later summary.json. Sorting cannot repair that set. The driver's _restore expressly rejects a summary with missing draws. A similarly timed failure record must stop recovery. An interrupted upload can also leave a checksum-complete object pair before the local snapshots append. Preemption destroys that list.

Capture terminal file presence before enumerating draws. Include only terminal files already present then, and take a separate final snapshot after exit. Check each phase for a matching manifest and require all scheduled draws for any summary. Account for every uploaded pair under the owned attempt prefix after interruption, including any newer than the last pushed commit. Check for failure evidence before resuming. Stop for row review on failure or unverifiable evidence. Never silently drop a failure or strip a summary. Exercise the publication boundary with synthetic files.

## Should-fix — make verification and restore mechanical

The brief requests provenance checks but gives no executable acceptance procedure. The guide's archive hash checks transport. The driver checks restored records on resume and rechecks smoke before pilot, but those checks do not independently verify the downloaded final pilot. Provide a pinned, read-only verifier or exact commands before any push. Require safe normalized regular members with exact allowed names, canonical bytes, pinned environment and schedule, manifest digest as run, expected draw metadata, row digests and validation, complete summary key sets and draws_sha256. Check 22 smoke and 4,002 pilot files at successful completion. Preserve failure records separately from successful acceptance. Reject omissions or changes against the preceding pushed tree. Verify staged blob bytes and restore from verified archive or Git blobs without Windows newline conversion. Give the exact fresh-VM transfer and restore steps, including the no-manifest case before first publication. Never use the fitting CLI as an inspection command on partial data.

## Should-fix — cover rate and interruption decisions

At the first checkpoint compare measured throughput with the forecast and report a projected overrun above 50 percent as required by guide/studies.md, even if still inside two hours. Specify the observation timeout including the final transfer and allow at least five minutes for the operator Git push. On lost start acknowledgement inspect the actual command, phase directory, marker and log privately even if no PID file exists. The background launch precedes writing the PID. Missing PID alone cannot authorize another start.

## Controls retained

The launcher preview, fleet and budget checks, separate operator worktree, pinned checkout, thread limits, external output, explicit smoke gate and owned disk cleanup agree with the intended one-VM workflow. The driver binds resume to environment and schedule and rejects a recorded failure. Archive inputs exclude transient files and logs. Keep raw command output, checkpoint logs, cloud identifiers and credentials private. Publish only verified declared records and sanitized evidence.

## Remediation

| Finding | Decision | Change |
| --- | --- | --- |
| Terminal upload | Adopted | c56b13c97cbf distinguishes process outcome from transfer outcome and requires a fresh receipt. ba37fe31ec80 documents the exit codes and both phases. Scientific declaration unchanged. |
| Publication race | Adopted | c56b13c97cbf validates an immutable set of complete records, with the terminal state checked separately. |
| Verification | Adopted | c56b13c97cbf adds the pinned VM reference, archive audit and operator staging checks. ba37fe31ec80 specifies restore and comparison with prior pushes. |
| Timing | Adopted | ba37fe31ec80 specifies throughput, overrun notice, upload time, push time and lost-start recovery. |

Offline tests used synthetic records and a stub transport. Three cases passed, including failed terminal uploads and stale receipts. Synthetic Git checks preserved LF and rejected missing or changed prior records. No study ran.
