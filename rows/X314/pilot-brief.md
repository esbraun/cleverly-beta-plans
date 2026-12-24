# X314 smoke and sizing pilot

PRIORITY: fix study

This brief covers only the two development streams in [the reviewed plan](plan.md), section 5. A separate run-only agent executes it after a clean design review. The assignment must pin **both** the reviewed library commit on `codex/x314-sparse` and the merged plans commit containing this brief. Never run a moving tip. The same pinned library and locked packages apply throughout. There is no registration run here.

Library declaration: `codex/x314-sparse` @ 970ca1e5a8faba99cc49ff6b897a9ca97e042c82. No run until the review clears this exact tree.

## Placement and limits

GCP only by operator instruction. One Spot VM, index 1 of 1, eight single-threaded workers. The historical estimate of 4.2 CPU seconds per fit at n = 8,000 gives about 40 minutes at eight workers for 4,000 pilot draws plus bypasses. Allow for setup, smoke, 10,000 bootstrap resamples per comparison, snapshots, upload and deletion. Reserve two hours, USD 0.26 maximum launcher estimate before storage and transfer. Time the actual smoke and pilot. If the forecast outgrows the reservation, checkpoint before expiry and report.

Read [the VM guide](../../guide/study-vm.md) in full. On the operator machine read the private settings and use the guide's flags. Privately list all instances, disks and the reservation state. If three slots are occupied, wait. Preview `python tools/study_vm.py x314-pilot-a --shards 1 --hours 2`, check the remaining monthly budget and inventory again, then use the same command with `--launch` only if allowed. Never bypass the launcher, remove a lock, touch another run or retry a failed launch blindly. Inspect the fleet and reservations after any error. Wait for the ready marker of this VM. Use IAP SSH, no GitHub credentials on the VM. No cloud identifiers, private logs or credentials in Git or reports.

## Run

On the VM set LIB and PLANS to the two full hashes in the assignment. Work in a fresh home. Fetch only the public scripts at the approved plans commit.

```bash
set -euo pipefail
git clone -q --filter=blob:none --no-checkout --depth 1 https://github.com/esbraun/cleverly-beta-plans.git "$HOME/ops"
cd "$HOME/ops"
git fetch -q --filter=blob:none --depth=1 origin "$PLANS"
test "$(git rev-parse FETCH_HEAD)" = "$PLANS"
git show "$PLANS":rows/X314/pilot.sh > pilot.sh
git show "$PLANS":tools/wait_run.py > wait_run.py
bash pilot.sh setup "$LIB"
cd "$HOME/x314/lib"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
.venv/bin/python -m pytest -q tests/unit/test_drtmle_sparse_driver.py tests/unit/test_drtmle_sparse_design.py
```

Only continue on a clean exit. [pilot.sh](pilot.sh) fixes the checkout, output root, five single-thread limits and full commands in each invocation. Each phase calls `.venv/bin/python -u -m tests.studies.drtmle_sparse_support --phase PHASE --output "$HOME/x314/out" --workers 8`. The ten cells are Dprimary, Dnegative, S4000, S, S16000, SW, D, W, DA and L. Smoke uses two draws per cell including property checks and bypasses. Pilot uses 400 new draws per cell, paired bypass on the first 20. No cuts, other cells or manual merging.

1. Run `bash ~/ops/pilot.sh start smoke`. Call `bash ~/ops/pilot.sh check smoke` in the foreground until finished. The script uses the pinned wait_run.py with PID, log, success marker, count and checkpoint command. The two-minute limit implements the operator's short polling requirement. Keep the session active throughout, never end a turn mid-run. On an observation timeout recheck this same handle. A missing SSH response does not mean the job stopped.
2. Verify the smoke snapshot and push as below. Require wait exit 10, no failure file, 20 complete draw files, manifest and summary. The pilot driver rechecks smoke before fitting. Stop on any failed check. Never fix code, edit thresholds, change a seed or rerun to change a result.
3. Run `bash ~/ops/pilot.sh start pilot`, then foreground `bash ~/ops/pilot.sh check pilot` until finished. Exit 0 means running, 10 finished, 11 stopped, 12 checkpoint error. Check the actual PID, done marker and snapshot list after an interruption. Recover a failed upload under a fresh name with `bash ~/ops/pilot.sh snapshot pilot` only after confirming the driver's state. Never start a duplicate. Expect 4,000 pilot draw files, manifest and summary, and the 22 smoke files. Check exit status and counts independently.
4. On a driver or test error preserve the failure and completed work, return a sanitized diagnosis to the row and leave scientific decisions to it. No retry of a recorded failure.

## Snapshots, recovery and deletion

Scratch: VM `~/ops` and `~/x314` (checkout, venv, logs, output and archives), operator `codex-x314-transfer` and separate plans checkpoint worktree `codex-x314-ckpt` beside the plans clone. Keep logs outside the output. Remove only these owned paths after verification.

The script uploads only atomically published JSON files every 20 minutes and at each phase end, with checksum last. Track every entry in `~/x314/snapshots`. At each new snapshot use the guide's operator-side download to a fresh directory, compare SHA256, inspect tar members before extraction (regular files under smoke/ and pilot/ only, no traversal, links or duplicates), and verify filenames, provenance and counts. Push each verified partial and final snapshot promptly, at least hourly and at each finished phase. In a separate lean plans worktree on `codex/x314-pilot-ckpt` created from the pinned PLANS commit, add only the unchanged JSON files under `rows/X314/pilot-data/{smoke,pilot}/` with `git add -f --sparse`. Require exact equality for any previously pushed file. Use X314 in every commit title and push origin HEAD. No PR for a data-only checkpoint branch. For a server-side commit_refs failure use the REST Git data fallback in the environment guide. Keep public results free of machine details and sensitive output. Report each final relative snapshot name, git SHA, counts, time and deletion evidence.

After verified preemption, inspect instances and disks. Use the next fresh label suffix with preview and capacity checks, same approved commit, image and worker count. On the fresh VM run setup and restore only the latest verified files to the otherwise empty out directory. For an interrupted phase with its manifest and no failure record, append `resume` to its start command. The driver verifies the manifest and completed draws. Never repeat a complete phase. If smoke completed, restore it and run only the missing pilot phase. Never resume on changed provenance. If preempted twice or a checkpoint cannot be verified, return to the row.

After verifying the backup, promptly delete only this VM with the guide's delete command and verify both instance and boot disk absent. Check for a surviving owned disk even after preemption. Remove owned operator scratch after confirming the checkpoint push. No other cleanup. No local fallback.
