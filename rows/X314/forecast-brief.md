# X314 predictive calculation and targeted checks

PRIORITY: fix study

This is a deterministic calculation on verified aggregates. No new draws, extension refits, registration, changes to gates, selection or interpretation by the runner. Require clearance of the sizing code and tests, verified final extension and written assignment from the row. The assignment supplies immutable 40-digit Git pins LIB (codex/x314-predictive), PLANS (this merged brief), DATA (codex/x314-extend-ckpt) and raw SHA256 of DATA:rows/X314/extension-data/pilot/summary.json as SHA. Check both repos, ownership, overlapping work and Red main immediately before the wave.

## Operator

Read [the guide](../../guide/study-vm.md). One Spot VM, shard 1/1. Allow up to one hour including targeted checks plus one hour setup and transfer, USD 0.26 at the launcher rate plus storage and transfer. Use a trusted private operator shell at the clean PLANS checkout with Python 3.11+ and Pacific timezone data. Save the four pins as lowercase strings and the following definitions in a private PowerShell file outside Git. Set `X314_ENV` to its absolute path. Keep operator state there across reconnects, including the attempt label, actual zone, instance ID, scratch location and verification records. Never store credentials there or publish cloud identifiers, raw output or private logs.

```powershell
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
function Invoke-Checked($Program) {
    & $Program @args
    if ($LASTEXITCODE -ne 0) { throw "$Program failed. Stop and inspect privately." }
}
$path = if ($env:TMLE_VM_SETTINGS) { $env:TMLE_VM_SETTINGS } else { "$HOME/.config/tmle-studies/settings.json" }
$c = Get-Content -Raw -LiteralPath $path | ConvertFrom-Json
$flags = @("--configuration=$($c.configuration)", "--project=$($c.project)")
$label = 'x314-size-a'
$zone = $c.zone
$vm = "study-$label-s1-of-1"
$wave = @('tools/study_vm.py', $label, '--shards', '1', '--hours', '2', '--zone', $zone)
function Show-Inventory {
    try { Invoke-Checked gcloud @flags compute instances list }
    finally { Invoke-Checked gcloud @flags compute disks list }
}
function Show-Preflight {
    Show-Inventory
    Invoke-Checked gcloud @flags compute operations list '--filter=status!=DONE'
    Invoke-Checked gcloud @flags storage ls "$($c.controls)/"
    Invoke-Checked gcloud @flags storage cat "$($c.controls)/reservations.json"
    Invoke-Checked python @wave
}
```

Preview only. Check the origin is the plans repository and reserve an exclusive shared slot with the coordinator through creation. Confirm this attempt label and artifact prefix are unused. For a reviewed replacement change the label in the private file and use only an approved zone in the same region.

```powershell
. $env:X314_ENV
foreach ($pin in @($LIB, $PLANS, $DATA)) {
    if ($pin -cnotmatch '^[0-9a-f]{40}$') { throw 'Invalid Git pin' }
}
if ($SHA -cnotmatch '^[0-9a-f]{64}$') { throw 'Invalid input digest' }
if ((Invoke-Checked git rev-parse HEAD) -cne $PLANS) { throw 'Wrong plans commit' }
if (Invoke-Checked git status --porcelain) { throw 'Dirty plans tree' }
Invoke-Checked git remote get-url origin
Show-Preflight
```

Immediately before launch repeat the checks below. Privately reconcile the shared study fleet with the X314 orchestrator using the configured project, reservations and pushed run records, including running and pending starts, other assignments, locks, disks, reservations and lagging billing. Count each occupied slot once. Stop if three are occupied before this wave, the slot is unassigned, any lock applies, any state is unknown or the Pacific month could exceed USD 50 before credits including outstanding commitments, USD 0.26 new compute and extras. Ignore any higher private cap. Keep the reservation through creation. Recheck after any delay. Never clear locks or bypass the launcher.

```powershell
. $env:X314_ENV
Show-Preflight
```

Only after those checks pass, launch once. On any error inspect fleet, disks, operations, locks and reservations privately and return to the row. Never repeat the launch to poll.

```powershell
. $env:X314_ENV
try {
    Invoke-Checked python @wave --launch
    $instanceId = Invoke-Checked gcloud @flags compute instances describe $vm "--zone=$zone" '--format=value(id)'
    if ($instanceId -notmatch '^\d+$') { throw 'Missing instance ID' }
} finally { Show-Inventory }
```

Record the owned ID privately. Poll only the following readiness block until the marker matches. On a missing object verify boot and remaining time privately before polling again. Diagnose other failures immediately.

```powershell
. $env:X314_ENV
$ready = @(Invoke-Checked gcloud @flags storage cat "$($c.artifacts)/$vm/ready.txt")
if ($ready.Count -ne 4 -or $ready[0] -cne $vm -or $ready[1] -ne '8') { throw 'Wrong marker' }
```

```powershell
. $env:X314_ENV
Invoke-Checked gcloud @flags compute ssh $vm "--zone=$zone" --tunnel-through-iap
```

## VM

Use no GitHub credentials. Source ~/pins containing only the four public assignment variables before each command block. Use one worker and a clean locked environment. Include ~/checks in VM scratch. Require the synthetic Linux fixture to pass and report its exit. Run in stages.

```bash
set -euo pipefail
source ~/pins
test "$(nproc --all)" = 8
cd ~
git clone -q --filter=blob:none --depth 1 --no-checkout --branch codex/x314-predictive https://github.com/esbraun/cleverly-tmle.git lib
git init -q inputs
git -C inputs remote add origin https://github.com/esbraun/cleverly-beta-plans.git
git -C inputs fetch -q --filter=blob:none --depth 1 origin "$PLANS" "$DATA"
git -C inputs show "$PLANS:tools/wait_run.py" > wait_run.py
# Independent synthetic Linux fixture in its own scratch. No study inputs.
mkdir -p checks/rows/X314 checks/tools
cp wait_run.py checks/tools/
for f in shard.sh test_shard.sh; do
    git -C inputs show "$PLANS:rows/X314/$f" > "checks/rows/X314/$f"
done
bash checks/rows/X314/test_shard.sh
git -C inputs show "$DATA:rows/X314/extension-data/pilot/summary.json" > summary.json
echo "$SHA  summary.json" | sha256sum -c -
cd lib
test "$(git rev-parse origin/codex/x314-predictive)" = "$LIB"
git show "$LIB:.lean-checkout" | git sparse-checkout set --no-cone --stdin
git checkout -q codex/x314-predictive
test "$(git rev-parse HEAD)" = "$LIB"
state=$(git status --porcelain)
  test -z "$state"
git ls-files --eol 'tests/studies/drtmle_sparse_support*.py' | awk '$1!="i/lf" || $2!="w/lf" {bad=1} END {exit bad || !NR}'
uv sync --locked --python 3.13 --extra dev
mkdir ~/out
```

Run once. Never reuse an output directory. Require the equivalence and forecast tests to pass first. Test fixtures may use synthetic draws. No study driver or separate merge.

```bash
set -euo pipefail
source ~/pins
cd ~/lib
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 SHA LIB
test ! -e ~/run.pid
nohup bash -euo pipefail -c '
  .venv/bin/python -m pytest -q tests/unit/test_drtmle_sparse_*.py tests/unit/test_sweep_coverage.py tests/unit/test_plotting_result_matrix.py
  test "$(git rev-parse HEAD)" = "$LIB"
  state=$(git status --porcelain)
  test -z "$state"
  .venv/bin/python -m tests.studies.drtmle_sparse_support_predictive --summary ~/summary.json --sha256 "$SHA" --output ~/forecast.tmp
  mv ~/forecast.tmp ~/out/forecast.json
  touch ~/run.done
' > ~/run.log 2>&1 </dev/null &
echo $! > ~/run.pid
```

Stay active with foreground checks until finished. Never end the turn mid-run. Short polls for the operator bridge as in the extension. Poll the operator session in the foreground every two minutes while the remote loop runs. Keep the SSH session alive through upload. No intermediate calculation files or cells. Progress is private test output. Exit 0 means running, 10 finished, 11 stopped. Check done marker and output. On failure keep private logs and report sanitized findings. No blind retry. Alert row if forecast exceeds one hour. Back up immediately on completion.

```bash
set -euo pipefail
source ~/pins
pid=$(cat ~/run.pid)
while true
do
  if ~/lib/.venv/bin/python ~/wait_run.py --pid "$pid" --log ~/run.log --done-file ~/run.done --max-minutes 2 --poll-seconds 15
  then
    continue
  else
    rc=$?
    if [ "$rc" -ne 10 ]
    then
      exit "$rc"
    fi
    break
  fi
done
test -f ~/run.done
cd ~/out
test -s forecast.json
sha256sum forecast.json > forecast.sha256
cat forecast.sha256
bucket=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
dest="$bucket/$(hostname -s)/final"
gcloud storage cp forecast.json forecast.sha256 "$dest/" --if-generation-match=0
```

## Checkpoint

Stay active through verified push. Keep the digest printed directly on the VM separately from the downloaded pair. In the same operator session download to fresh scratch and save its path privately. If disconnected inspect the owned process, log, marker, temporary file, output, snapshot prefix, worktree and remote ref before acting. Resume polling a live run. Back up a finished file immediately, recovering the independent digest from the VM or its saved output. Preserve partial uploads and stop for diagnosis if any verification is unavailable. Never rerun completed output. Preemption before output leaves no intermediate checkpoint. Return to the row for a reviewed replacement at identical pins.

Scratch: disposable VM `~/pins`, `~/inputs`, `~/wait_run.py`, `~/summary.json`, `~/lib`, `~/.cache/uv`, `~/.local/share/uv`, `~/out`, `~/forecast.tmp`, `~/run.{log,pid,done}`. Operator `$root` under the private temp directory contains only the pair and `$wt`. Keep the private environment file separate.

```powershell
. $env:X314_ENV
$vmDigest = Read-Host 'Enter the 64 hex digits from VM sha256sum'
if ($vmDigest -cnotmatch '^[0-9a-f]{64}$') { throw 'Invalid VM digest' }
$root = Join-Path ([IO.Path]::GetTempPath()) ("x314-" + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $root | Out-Null
$file = Join-Path $root 'forecast.json'
$sidecar = Join-Path $root 'forecast.sha256'
Invoke-Checked gcloud @flags storage cp "$($c.artifacts)/$vm/final/forecast.json" $file
Invoke-Checked gcloud @flags storage cp "$($c.artifacts)/$vm/final/forecast.sha256" $sidecar
if ((Get-Content -LiteralPath $sidecar -Raw) -cne "$vmDigest  forecast.json`n") { throw 'Sidecar mismatch' }
if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $vmDigest) { throw 'File mismatch' }
@'
import json, pathlib, sys
doc = json.loads(pathlib.Path(sys.argv[1]).read_bytes())
if not (isinstance(doc, dict) and doc.get("summary_sha256") == sys.argv[2]
        and isinstance(doc.get("steps"), list) and doc["steps"]
        and isinstance(doc.get("details"), dict) and "4400" in doc["details"]):
    raise SystemExit("Invalid forecast")
'@ | python - $file $SHA
if ($LASTEXITCODE -ne 0) { throw 'Invalid forecast or input pin' }
```

Only after successful validation create a separate sparse plans worktree. Push just the forecast. No PR or interpretation. Allow at least five minutes for push.

```powershell
. $env:X314_ENV
$wt = Join-Path $root 'checkpoint'
$rel = 'rows/X314/sizing-data/forecast.json'
$ref = 'refs/heads/codex/x314-size-ckpt'
if (Invoke-Checked git ls-remote --refs origin $ref) { throw 'Inspect existing checkpoint' }
Invoke-Checked git worktree add --detach --no-checkout $wt $PLANS
Invoke-Checked git -C $wt sparse-checkout set --cone rows/X314/sizing-data
Invoke-Checked git -C $wt checkout --detach $PLANS
if ((Invoke-Checked git -C $wt rev-parse HEAD) -cne $PLANS) { throw 'Wrong base' }
$target = Join-Path $wt $rel
if (Test-Path -LiteralPath $target) { throw 'Existing result' }
[IO.Directory]::CreateDirectory((Split-Path -Parent $target)) | Out-Null
[IO.File]::Copy($file, $target)
Invoke-Checked git -C $wt add -f --sparse -- $rel
if ((@(Invoke-Checked git -C $wt diff --cached --name-only) -join '|') -cne $rel) { throw 'Index mismatch' }
Invoke-Checked git -C $wt commit -m 'X314 checkpoint deterministic forecast'
$commit = Invoke-Checked git -C $wt rev-parse HEAD
function Confirm-ForecastBlob {
    if ((Invoke-Checked git -C $wt rev-parse "$commit^") -cne $PLANS) { throw 'Wrong parent' }
    if ((@(Invoke-Checked git -C $wt diff --name-only $PLANS $commit) -join '|') -cne $rel) { throw 'Wrong paths' }
    @'
import hashlib, subprocess, sys
raw = subprocess.check_output(["git", "-C", sys.argv[1], "cat-file", "blob", sys.argv[2]])
if hashlib.sha256(raw).hexdigest() != sys.argv[3]:
    raise SystemExit("Committed blob mismatch")
'@ | python - $wt "${commit}:$rel" $vmDigest
    if ($LASTEXITCODE -ne 0) { throw 'Blob check failed' }
}
Confirm-ForecastBlob
Invoke-Checked git -C $wt push origin "${commit}:$ref"
```

On server-side `commit_refs` failure check remote state first. If absent, use the operator's GitHub REST Git data API with the exact file bytes encoded as base64 via `git/blobs`, then `git/trees` based on PLANS with only this path (mode 100644), then `git/commits` with sole parent PLANS and `POST git/refs` for the new ref. Stop on any failed response or unexpected existing head. Never force or replace a branch. Fetch the created ref with `Invoke-Checked git -C $wt fetch origin $ref` and set `$commit` to the returned API commit ID. Repeat the following verification for either route.

```powershell
. $env:X314_ENV
$verified = $false
Confirm-ForecastBlob
if ((Invoke-Checked git -C $wt ls-remote --exit-code --refs origin $ref) -cne "$commit`t$ref") { throw 'Remote mismatch' }
$verified = $true
```

## Cleanup

Delete promptly only after verified push and private confirmation of ownership. If preempted or any step fails, run `Show-Inventory` independently even if the instance vanished. Check for surviving disks and report unresolved resources privately. Preserve snapshots and recovery files on error. Never delete another assignment's resources.

```powershell
. $env:X314_ENV
try {
    if ($verified -ne $true) { throw 'Unverified push' }
    $liveId = Invoke-Checked gcloud @flags compute instances describe $vm "--zone=$zone" '--format=value(id)'
    if ($instanceId -notmatch '^\d+$' -or $liveId -cne $instanceId) { throw 'Ownership mismatch' }
    Invoke-Checked gcloud @flags compute instances delete $vm "--zone=$zone"
} finally { Show-Inventory }
```

Confirm the owned VM and disk are gone. Check the absolute paths under the recorded scratch root, remove only the verified clean worktree and the two owned files, then remove the empty directory. Retire the attempt's private environment file once recovery is unnecessary. Leave snapshots to private retention. Before operator cleanup report timing, tests, Git and digest pins, relative snapshot label, VM deletion and private scratch location to the row. Wait for receipt before removing operator files. Confirm cleanup afterwards.

```powershell
. $env:X314_ENV
if ($verified -ne $true) { throw 'Unverified push' }
if (Invoke-Checked git -C $wt status --porcelain) { throw 'Dirty checkpoint' }
Invoke-Checked git -C $wt switch --detach $commit
if ((Invoke-Checked git -C $wt rev-parse HEAD) -cne $commit) { throw 'Wrong worktree tip' }
Invoke-Checked git worktree remove $wt
Remove-Item -LiteralPath $file, $sidecar
[IO.Directory]::Delete($root)
```
