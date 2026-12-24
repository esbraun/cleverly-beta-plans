# X314 smoke and sizing pilot

PRIORITY: fix study

This brief covers only the two development streams in [the reviewed plan](plan.md), section 5. A separate run-only agent executes it after a clean design review. The assignment must pin **both** the reviewed library commit on `codex/x314-sparse` and the merged plans commit containing this brief. Never run a moving tip. The same pinned library and locked packages apply throughout. There is no registration run here.

Library declaration: `codex/x314-sparse` @ 970ca1e5a8faba99cc49ff6b897a9ca97e042c82. No run until the review clears this exact tree.

## Placement and limits

GCP only by operator instruction. One Spot VM, index 1 of 1, eight single-threaded workers. The historical estimate of 4.2 CPU seconds per fit at n = 8,000 gives about 40 minutes at eight workers for 4,000 pilot draws plus bypasses. Allow for setup, smoke, 10,000 bootstrap resamples per comparison, snapshots, upload and deletion. Reserve two hours, USD 0.26 maximum launcher estimate before storage and transfer. Time the actual smoke and pilot. If the forecast outgrows the reservation, checkpoint before expiry and report.

Read [the VM guide](../../guide/study-vm.md) in full. On the operator machine read the private settings and use the guide's flags. Privately list all instances, disks and the reservation state. If three slots are occupied, wait. Preview `python tools/study_vm.py x314-pilot-a --shards 1 --hours 2`, check the remaining monthly budget and inventory again, then use the same command with `--launch` only if allowed. Never bypass the launcher, remove a lock, touch another run or retry a failed launch blindly. Inspect the fleet and reservations after any error. Wait for the ready marker of this VM. Use IAP SSH, no GitHub credentials on the VM. No cloud identifiers, private logs or credentials in Git or reports.

## Run

Keep the assignment's full LIB and PLANS hashes and private settings in the runner's private environment. Source it at each new shell. On the VM use a fresh home. Fetch public scripts by commit only.

```bash
set -euo pipefail
git clone -q --filter=blob:none --no-checkout --depth 1 https://github.com/esbraun/cleverly-beta-plans.git "$HOME/ops"
cd "$HOME/ops"
git fetch -q --filter=blob:none --depth=1 origin "$PLANS"
test "$(git rev-parse FETCH_HEAD)" = "$PLANS"
for f in pilot.sh pilot_records.py; do git show "$PLANS:rows/X314/$f" > "$f"; done
git show "$PLANS:tools/wait_run.py" > wait_run.py
bash pilot.sh setup "$LIB"
cd "$HOME/x314/lib"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
.venv/bin/python -m pytest -q tests/unit/test_drtmle_sparse_driver.py tests/unit/test_drtmle_sparse_design.py
```

Require clean exits. [pilot.sh](pilot.sh) checks the checkout and limits threads. [pilot_records.py](pilot_records.py) creates a private reference from the clean locked eight-worker environment and driver schedule, containing just the development manifests and expected metadata. Record its SHA256 from setup privately as $referenceHash. On each replacement require that same hash. Before starting, use the guide's operator PowerShell variables $flags, $c, $vm and actual zone. Set $plans to PLANS and work from the plans clone root. Use fresh owned sibling paths once, then reuse them across attempts.

```powershell
$ErrorActionPreference = "Stop"
$transfer = (New-Item -ItemType Directory ../codex-x314-transfer).FullName
$ckpt = Join-Path (Split-Path (Get-Location)) codex-x314-ckpt
git worktree add --no-checkout -b codex/x314-pilot-ckpt $ckpt $plans
if ($LASTEXITCODE) { throw "Inspect checkpoint branch" }
Set-Location $ckpt
git sparse-checkout set --cone rows/X314
if ($LASTEXITCODE) { throw "Sparse setup failed" }
git checkout
if ($LASTEXITCODE -or (git rev-parse HEAD) -ne $plans) { throw "Wrong checkout" }
$ref = Join-Path $transfer reference.json
gcloud @flags compute scp --zone=$($c.zone) --tunnel-through-iap "${vm}:x314/reference.json" $ref
if ($LASTEXITCODE -or (Get-FileHash $ref).Hash -ne $referenceHash) { throw "Wrong reference" }
```

The VM invokes `.venv/bin/python -u -m tests.studies.drtmle_sparse_support --phase PHASE --output "$HOME/x314/out" --workers 8`. Cells are Dprimary, Dnegative, S4000, S, S16000, SW, D, W, DA and L. Smoke uses two draws per cell with property checks and bypasses. Pilot uses 400 new draws per cell, paired bypass on the first 20. No cuts, other cells or manual merging.

1. Run `bash ~/ops/pilot.sh start smoke` once. Keep the runner session active throughout with foreground `bash ~/ops/pilot.sh check smoke` calls. Never end a turn mid-run. Capture the SSH exit explicitly, including nonzero success code 10. Each check calls pinned wait_run.py for up to two minutes with 15-second polling, PID, private log and success marker. The wrapper handles progress and uploads outside the helper's short transfer timeout. Allow 900000 ms per SSH observation including a 600-second upload and kill grace. Keep at least five minutes for each operator Git push in addition to verification and transfer time.
2. Exit **0** means running at observation, with backup=none or backup=ok. **10** requires process=finished and backup=ok with a fresh phase-finished receipt. **11** means stopped even if backup also failed. **12** means transfer or packaging failure with process state separately printed. Any other error or missing response requires private inspection. A job may exit during a live upload. Check again for a separate terminal snapshot.
3. Verify and push each snapshot below. Require a verified terminal smoke receipt and remote push of exactly 22 files before `bash ~/ops/pilot.sh start pilot`. The driver rechecks smoke. Repeat foreground `bash ~/ops/pilot.sh check pilot` until terminal acceptance with 4,002 pilot files plus unchanged smoke. On driver or test failure preserve private evidence and completed work, stop and report a sanitized diagnosis. Never edit code, seeds or thresholds, retry a failure or rerun to change a result.
4. At the first pilot checkpoint compare new completed draws divided by elapsed fit minutes (exclude restored draws) with 100 draws/minute. Project total fit time from elapsed time plus remaining draws at that rate, including earlier attempts. Report a projection over 60 minutes or no progress immediately to the row even inside the reservation. Track setup, smoke, aggregation, transfers and deletion separately. Checkpoint early if expiry threatens.

## Verify and push

Logs stay outside output. Uploads occur at checks after 20 minutes and after exit. For each new receipt set $snapshot and $sha to its exact name and digest, $phase to smoke or pilot. Keep raw commands, listings, errors and hashes of private files private. From the checkpoint worktree run the following. Use --final only for a finished receipt. The locked VM verifies rows through the driver's validator before packing. The operator checks the exact checksum file and archive, regular unique allowlisted members, canonical bytes, manifests, run and row digests, metadata, summary keys and draw-set digest without fitting or bootstrapping. Failure records stay in private archives and block acceptance. The script checks the prior tree and staged Git blob IDs, including LF bytes.

```powershell
$dir = (New-Item -ItemType Directory (Join-Path $transfer "$vm-$snapshot")).FullName
foreach ($ext in "tgz","sha256") {
    gcloud @flags storage cp "$($c.artifacts)/$vm/$snapshot/$snapshot.$ext" $dir
    if ($LASTEXITCODE) { throw "Download failed" }
}
$archive = Join-Path $dir "$snapshot.tgz"
if ((Get-FileHash $ref).Hash -ne $referenceHash) { throw "Changed reference" }
$final = @()
if ($snapshot.StartsWith("$phase-finished-")) { $final = @("--final") }
python -B rows/X314/pilot_records.py stage $ref --phase $phase --archive $archive --sha $sha @final
if ($LASTEXITCODE) { throw "Hold for review" }
git diff --cached --quiet
$change = $LASTEXITCODE
if ($change -eq 1) {
    git commit -m "X314 checkpoint $snapshot"
    if ($LASTEXITCODE) { throw "Commit failed" }
} elseif ($change) { throw "Index check failed" }
git push origin HEAD
if ($LASTEXITCODE) { throw "Inspect remote before retry" }
$head = git rev-parse HEAD
$remote = git ls-remote --exit-code origin refs/heads/codex/x314-pilot-ckpt
if ($LASTEXITCODE -or ($remote -split "\s+")[0] -ne $head) { throw "Push unconfirmed" }
```

Push promptly, at least hourly and after each completed phase, even when the final archive duplicates a running snapshot. For server-side commit_refs failure use the REST Git data fallback in the environment guide, verifying the same tree and remote commit. No data-only PR. Retain a private ledger of each attempt, receipt, process state and confirmed commit.

## Interruption and restore

On timeout or lost start acknowledgement inspect privately on the same VM with `ps -eo pid,ppid,args`, `ls -la ~/x314 ~/x314/out ~/x314/out/*` and the phase log and checkpoint log. Match the actual wrapper and driver arguments, phase directory, start guard, PID, success marker and logs. Missing PID alone never authorizes start. If the PID write was interrupted, restore only the uniquely identified live wrapper PID to its missing file. If uncertain, stop for review. On a confirmed upload failure inspect diagnostics privately and run `bash ~/ops/pilot.sh snapshot smoke` or `bash ~/ops/pilot.sh snapshot pilot` with the same timeout. It observes again and forces a fresh name. Never restart fits to recover a transfer.

After any interruption and before advancing or deleting, inventory **every** owned attempt prefix privately with `gcloud @flags storage ls --recursive "$($c.artifacts)/$vm/"`. Reconcile all names against the ledger and any surviving ~/x314/snapshots, including pairs created before receipt append. Ignore only the ready marker. Stop for row review for any failure, stopped process, unknown or unverifiable evidence. For a lone archive after interrupted upload preserve it privately and require review before resuming. For each unaccounted complete pair in creation order download as above, take $sha from the checksum's first field if the receipt was lost, and independently audit on the pinned VM before staging. Check for failures across all attempts before any resume. A running snapshot with a summary is never authority to repeat or advance a completed phase. Require a separate confirmed terminal receipt or row review.

After confirmed preemption inspect instances and disks and account for all prior backups. Use the next fresh suffix with preview, capacity and budget checks, same template and workers. Repeat VM setup and tests, compare reference hashes before restore. Use the following operator transfer for audit or restore with $vm now the destination and $dir the verified download directory. Use a fresh incoming name per archive. Never run the fitting CLI to inspect records.

```powershell
gcloud @flags compute scp --zone=$($c.zone) --tunnel-through-iap $archive (Join-Path $dir "$snapshot.sha256") "${vm}:x314/"
if ($LASTEXITCODE) { throw "Transfer failed" }
gcloud @flags compute ssh $vm --zone=$($c.zone) --tunnel-through-iap --command="bash ~/ops/pilot.sh audit $phase ~/x314/$snapshot.tgz $sha"
if ($LASTEXITCODE) { throw "Audit failed" }
```

After all audits and pushes, restore only the newest verified cumulative pair into empty output with `bash ~/ops/pilot.sh restore "$phase" "$HOME/x314/$snapshot.tgz" "$sha"` on the replacement VM using its original phase, name and digest. The verifier reads bytes directly and rechecks provenance and rows. With a partial manifest and no failure or summary append `resume` to that phase's start command. With verified finished smoke only, start pilot normally. If preempted before the first manifest with no published evidence for that phase, leave its directory absent and start normally. Never repeat a complete phase. Return to the row after two preemptions, changed provenance or any unverifiable checkpoint.

After verified terminal backup and confirmed branch push promptly delete only this VM with the guide's command and verify both instance and boot disk absent. Check surviving owned disks even after preemption. Report relative snapshot labels, Git commit, counts, timing and deletion evidence. Remove only owned operator transfer scratch and checkpoint worktree after push confirmation. VM scratch is ~/ops and ~/x314. No local fallback.
