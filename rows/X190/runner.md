PRIORITY: fix study

# X190 paired assessment runner

Run only after coordinator release of these exact pins, independent design and
implementation clearance and a landed plans brief. Eric selected GCP only. No
local study execution, other clouds or concurrent work on the VM. One unsharded
serial job (1/1) on one Spot VM for both revisions, smoke and full. No measured
rate yet. Budget one CPU-hour for measurement plus one hour for setup, checks and
upload, two VM-hours total ($0.26 launcher estimate). Recheck time remaining at
smoke. Report pressure early, never truncate or split. The launcher deadline
deletes the disk.

Follow [declaration](declaration.md) unchanged. H2 once (baseline, 10k),
then H1 and fault in each revision at smoke (2k, two iterations) and full
(100k and 10k respectively, four iterations). Both revisions run default and
no_refits, candidate also deferred, preview and recovery. Driver sets order,
controls and all gates. No code, artifact, threshold or seed edits, no rerunning
for better numbers. Send any failure to the owner. Keep identifiers, logs, paths,
settings and credentials private. Only declared JSON goes to Git after inspection.

## Operator setup

Use the assigned private operator with the bootstrap and transport scripts in
`$ops`, a new private scratch directory `$scratch`, and a clean plans checkout on
landed main. Use PowerShell 7. Stop on any native or shell failure except the
documented wait codes and readiness polling. Set up two independent worktrees
before launch. Resume existing branches on recovery. Preview then launch exactly
once after checking the shared cap, pending jobs and Pacific month boundary per
[VM guide](../../guide/study-vm.md). Never bypass a block. Inspect partial
launches privately before any retry.

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$helper = (Resolve-Path rows/X190/checkpoint.py).Path
$ck = Join-Path $scratch ck
$result = Join-Path $scratch result
git fetch origin main
git worktree add --no-checkout -b codex/x190-results-ckpt $ck origin/main
git worktree add --no-checkout -b codex/x190-results $result origin/main
foreach ($tree in @($ck, $result)) {
    git -C $tree sparse-checkout set --no-cone '/rows/X190/'
    git -C $tree checkout
}
$run = "x190-" + (Get-Date -Format yyyyMMddHHmmss)
$vm = "study-$run-s1-of-1"
python tools/study_vm.py $run --hours 2
# After preview
python tools/study_vm.py $run --hours 2 --launch
$settings = if ($env:TMLE_VM_SETTINGS) { $env:TMLE_VM_SETTINGS } else { "$HOME/.config/tmle-studies/settings.json" }
$c = Get-Content -Raw -LiteralPath $settings | ConvertFrom-Json
$flags = @("--configuration=$($c.configuration)", "--project=$($c.project)")
$zone = $c.zone
gcloud @flags storage cat "$($c.artifacts)/$vm/ready.txt"
```

Wait for this VM's ready file, polling privately. Use the assigned zone throughout.
For VM Bash blocks use IAP SSH or send LF scripts via the private transport
(`& "$ops/x190ops.ps1" -Action Send -Vm $vm -Zone $zone -Script $file`).
Prepend the following to the private bootstrap script in a scratch copy and
send it. This checks the exact upstream branches codex/x190-redraw and
codex/x190-benchmark, baseline `6a08da3dad963ac066f1ece5abcb7a0e8b53be9c`,
lean worktrees and locked candidate Python 3.13 with psutil. No credentials on VM.

```bash
export WORK_ROOT="$HOME/x190"
export CANDIDATE_SHA=854900158a17539bb84bbca8910a3e4f5932b497
export PLANS_SHA=e02e4b8d4ab0ba492c9652e57a4c81eb0d9f3c72
```

Install only the reviewed helper outside the clean driver checkout.

```powershell
$file = Join-Path $scratch install.sh
$payload = [Convert]::ToBase64String([IO.File]::ReadAllBytes($helper))
[IO.File]::WriteAllText($file, 'set -eo pipefail' + "`n" + 'printf %s ' + $payload + ' | base64 -d > "$HOME/x190/checkpoint.py"' + "`n")
& "$ops/x190ops.ps1" -Action Send -Vm $vm -Zone $zone -Script $file
```

VM initialization once, then source the file in each new shell.

```bash
set -euo pipefail
cd "$HOME/x190"
echo "4582f15731de5fce74e39c6d6ea7181fbdf2519b500c3795200a6182bc9d28da  checkpoint.py" | sha256sum -c -
mkdir out snapshots
cat > env <<'EOF'
set -euo pipefail
export R="$HOME/x190"
export BASE="$R/base" CAND="$R/library" O="$R/out"
export PY="$CAND/.venv/bin/python" PYTHONDONTWRITEBYTECODE=1
export CAND_SHA=854900158a17539bb84bbca8910a3e4f5932b497
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1
unset PYTHONPATH
cd "$R/plans"
EOF
source "$HOME/x190/env"
nproc --all
git sparse-checkout add '/rows/X190/' '/tools/wait_run.py'
test -z "$(git status --porcelain)"
test "$(git rev-parse HEAD)" = e02e4b8d4ab0ba492c9652e57a4c81eb0d9f3c72
git ls-files --eol rows/X190/*.py
# Require w/lf for each
"$PY" rows/X190/test_design.py
cat > "$R/save" <<'EOF'
source "$HOME/x190/env"
bucket=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
export DEST="${bucket:?}/$(hostname -s)"
cd "$R/snapshots"
PYTHONPATH="$R/plans/rows/X190" "$PY" "$R/checkpoint.py" upload
EOF
```

## Run, watch and push

First use smoke. Only after clean exit, PASS smoke, 15 verified finals and
inspection of the smoke JSON, repeat with `stage=full` on the same VM and output.
Use a fresh attempt directory each time. Save its basename privately.

```bash
source "$HOME/x190/env"
stage=smoke
D=$(mktemp -d "$R/$stage.XXXXXX")
echo "$D" > "$R/current"
nohup bash -c '
  "$PY" rows/X190/benchmark.py --base "$BASE" --candidate "$CAND" --candidate-sha "$CAND_SHA" --output "$O" --stage "$1" && touch "$2/done"
' _ "$stage" "$D" > "$D/log" 2>&1 </dev/null &
echo $! > "$D/pid"
```

Start the blocking wait immediately after launch. Use a 3300000 ms timeout.
If unavailable or paused use 9 minutes and 600000 ms and report that.
Repeat on 0. Code 10 requires ckpt=ok and PASS for that stage. Any other
exit or checkpoint failure requires immediate private inspection and escalation.
Never start another driver while the process or any worker survives.

```bash
source "$HOME/x190/env"
D=$(cat "$R/current")
rc=0
"$PY" tools/wait_run.py --pid "$(cat "$D/pid")" --log "$D/log" --done-file "$D/done" \
  --progress-cmd 'wc -l < "$R/snapshots/sent"' --checkpoint-cmd 'bash "$R/save"' \
  --checkpoint-every 0.1 --poll-seconds 2 --max-minutes 50 || rc=$?
echo "wait exit $rc"
test "$rc" = 0 || test "$rc" = 10
```

**Keep the runner session active throughout.** Never end a turn mid-run.
Even during bootstrap, upload or a long wait command, foreground sleep and
check every 1-2 minutes (poll the outstanding call, then use a second private
session). Cloud session restarts kill jobs. Check elapsed time, logs and new
snapshot labels, drain all pending labels immediately in sent order. Stop
advancement on errors. The wait helper invokes save for changed partials and
each finished cell, including at exit. A fresh immutable archive and SHA-256
sidecar use create-only writes. If interrupted, first check for a surviving
waiter. When none remains run `bash "$R/save"` once after sourcing env, then
reattach wait if the driver lives. Never run two uploaders together.

```bash
source "$HOME/x190/env"
D=$(cat "$R/current")
tail -n 3 "$D/log"
if test -f "$R/snapshots/sent"; then cat "$R/snapshots/sent"; fi
```

On the operator for each new `$tag` with corresponding `$digest` from sent,
download once, verify against both digests, inspect privately for sensitive
content and only then commit. The helper reads only named JSON members,
checks pins, jobs, ordering and immutable finals and retires superseded partials.
The checkpoint tree is dedicated solely to these files. Use the same downloaded
archive on retries after verification. Keep a private record of pushed labels.

```powershell
& "$ops/x190ops.ps1" -Action Download -Vm $vm -Zone $zone -Snapshot $tag
$archive = Join-Path $ops "$vm-$tag/$tag.tgz"
if ((Get-FileHash $archive -Algorithm SHA256).Hash -ne $digest) { throw "Digest mismatch" }
tar -tzf $archive
$rel = 'rows/X190/evidence'
python -B $helper $archive "$ck/$rel" checkpoint
# Inspect before pushing
git -C $ck add -f --sparse -A -- $rel
git -C $ck commit -m "Checkpoint X190 $tag" -- $rel
git -C $ck push origin HEAD:codex/x190-results-ckpt
```

Skip duplicate commits only for identical verified trees already pushed.
On server-side commit_refs failure use the REST Git data fallback in
[environment](../../guide/environment.md). Push during the run at least
hourly and after each cell, including partials. No routine checkpoint messages.
At PASS smoke additionally run `python -B $helper $archive "$ck/$rel" smoke`
on its last archive. At PASS full verify 29 finals and any interrupted JSON
using its last archive, then publish the exact set.

```powershell
python -B $helper $archive "$result/$rel" full
git -C $result add -f --sparse -- $rel
git -C $result commit -m "Record X190 paired assessment measurements" -- $rel
git -C $result push origin HEAD:codex/x190-results
git -C $result rev-parse HEAD
```

## Recovery and handback

On a stop preserve all JSON and private logs. Keep errors private if unsafe
for publication, report and stop on failed checks or errors, never clear them.
Only for a confirmed interruption without a correctness failure, after checking
the logs, absence of all workers, unchanged environment, clean trees and pins,
resume the interrupted stage on the **same live VM**. Prefer its newest intact
output. If necessary restore the latest verified cumulative archive into a
fresh empty output directory there (`sha256sum -c "$tag.sha256"` beside the
verified archive then `tar -xzf "$tag.tgz" -C "$O"`, only after operator
inspection). Preserve any newer files and reconcile with the owner before
rollback. Repeat the launch and wait blocks. The driver rechecks finals and
archives interrupted partials before restarting that process cold. If the
machine is lost or time runs out, stop and report the last verified label,
stage and cell for a reviewed decision. No cross-machine continuation.

Report safe labels, counts, gate status, interruptions and result commit to the
row owner for review and results PR coordination. No shard merge. Hand the
live VM directly back for the coordinator's separate checks outside measurement.
The operator deletes it immediately after that work is backed up, or immediately
if no checks remain, and verifies no residual instance or disk even on failure.

```powershell
gcloud @flags compute instances delete $vm "--zone=$zone"
gcloud @flags compute instances list
gcloud @flags compute disks list
```

Scratch: VM `$HOME/x190` including out, snapshots, logs, environments and lean
trees plus disposable tool caches on the deleted boot disk. Operator `$scratch`
including transport scripts and worktrees, and `$ops/$vm-$tag` per snapshot.
After verified pushes and handback, remove clean worktrees with git worktree
remove and delete these task-specific temporary directories, retaining the
private review copy through signoff. Never delete the shared operator kit.
