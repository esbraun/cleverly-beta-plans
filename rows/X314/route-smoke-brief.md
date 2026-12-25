# X314 nine-route smoke operator

Rev 2, 2026-12-25

PRIORITY: fix study

**No dispatch by this document.** Separate run-only assignment, GCP only.
Read both repositories' working rules, the [VM guide](../../guide/study-vm.md),
[declaration](route-availability.md) and [VM half](route-smoke-vm.md) first.
Require the focused outside repeat resolved with no outstanding probe loss,
clean design, implementation and operations reviews, effective hold clearance
on plans main and explicit smoke assignment pinning the merged brief commit
(BRIEF) and these unchanged sources. If any condition is missing, stop.
Use plans READER `b5444a071bd6ba960feccdd7393b495a6b7c38d2` for all driver
and reader operations. BRIEF and the current launcher are separate from READER.

Run R, D, C in order, one role at a time. All nine declaration routes,
indices 0 and 1, 18 fits each, 54 total, eight single-threaded workers.
No other fit, full phase, local fallback, merge, PR, registration, study
decision or change to code, keys, seeds, thresholds, tests or outputs.
Never rerun to change a result. Stop for any known defect or loss.
Only commit and push the declared manifest and sanitized JSON envelopes
to plans `codex/x314-route-smoke-ckpt`. Keep reports separate for review.
No raw CLI output, logs, private paths, cloud identifiers, settings,
credentials or personal information in Git, CI or messages.

## Placement and first checkpoint

The operator requires Google Spot for every study, including smoke.
Other compute and local queues are excluded. Allow the actual wait for
an operator and a shared slot, then 75 minutes to a confirmed final push
and cleanup. This includes 60 minutes for boot, locked environments,
snapshots, three role pushes, report and cleanup. No shard merge.
[Review 4](independent-plan-review-4.md) reports 360 route calls in about
five minutes on three cores (about 72 fits per minute). This is a proxy
only. No Google rate exists yet for this exact reader. The remaining
15 minutes for the three collections include worker startup, capture
and polling. Reserve two hours after launch. Recheck at the first
checkpoint using newly completed keys per elapsed collection minute
and actual overhead so far. Record the measured rate by role for later
planning. If running with no progress, or if projected time from launch
exceeds 112.5 minutes (50% over estimate), report immediately for
reassessment while continuing monitoring and backup. Escalate earlier
if verification and deletion time would be at risk. Never extend the
reservation or launch a second copy.

## Operator setup

Use private PowerShell on a configured machine with Git, Google CLI, Python
3.11+ with Pacific tzdata and an available CPython 3.13.18 for offline
integrity checks. Use a clean current plans main worktree of the one lean
clone. Start each session by restoring the same private variables, paths,
receipts and ledger. Stop at any error or denied permission. Never bypass
a guard. Read the fresh row at every step and immediately before each
launch, including replacement. On hold, back up already running work only.

```powershell
$ErrorActionPreference = "Stop"
$main = (Get-Location).Path
$brief = $env:X314_BRIEF
$reader = "b5444a071bd6ba960feccdd7393b495a6b7c38d2"
$branch = "codex/x314-route-smoke-ckpt"
$base = Split-Path $main
$ck = Join-Path $base codex-x314-route-smoke-ckpt
$ro = Join-Path $base codex-x314-route-reader
$transfer = Join-Path $base codex-x314-route-transfer
$py = uv python find 3.13.18
if ($LASTEXITCODE -or $brief -cnotmatch '^[0-9a-f]{40}$') { throw "Check assignment" }
function Confirm-X314Row {
    git -C $main fetch origin main:refs/remotes/origin/main
    if ($LASTEXITCODE) { throw "Fetch failed" }
    $row = git -C $main show origin/main:rows/X314/row.md
    if ($LASTEXITCODE -or !$row -or $row[0] -ne "---" -or ($row -match '^\s*hold\s*:')) { throw "Missing or held row" }
    $row
    git -C $main merge-base --is-ancestor $brief origin/main
    if ($LASTEXITCODE) { throw "Unmerged brief" }
}
Confirm-X314Row
```

Read the assignment against the fetched status and verify both brief
files at BRIEF still apply. First setup only, require no pre-existing
branch locally or remotely and no reused paths. On restart reuse this
clean worktree or fetch the confirmed remote tip and attach the same
sparse checkout there. Never reset an unconfirmed push.

```powershell
New-Item -ItemType Directory -Path $transfer | Out-Null
git -C $main worktree add --no-checkout --detach $ro $reader
if ($LASTEXITCODE) { throw "Reader checkout" }
git -C $main worktree add --no-checkout -b $branch $ck $brief
if ($LASTEXITCODE) { throw "Checkpoint checkout" }
foreach ($tree in $ro,$ck) {
    git -C $tree sparse-checkout set --no-cone '/rows/X314/route_*.py' '/rows/X314/route-data/smoke/**'
    if ($LASTEXITCODE) { throw "Sparse checkout" }
    if ($tree -eq $ro) { git -C $tree -c core.autocrlf=false checkout --detach $reader }
    else { git -C $tree -c core.autocrlf=false checkout $branch }
    if ($LASTEXITCODE) { throw "Checkout" }
}
```

## One Spot VM, index 1 of 1

Reserve two hours including setup, transfer and deletion, USD 0.26 at
USD 0.13/h plus storage and transfer. Use the current launcher's preview.
Check spend and reservations privately, including billing lag, the shared
USD 50 Pacific month cap, the USD 40 stop and at most three concurrent
VMs project-wide. Never raise limits, cross the month, clear locks, use
on-demand, start another shard or touch another run. Missing access goes
to the coordinator. No direct creation or blind retries.

```powershell
$path = if ($env:TMLE_VM_SETTINGS) { $env:TMLE_VM_SETTINGS } else { "$HOME/.config/tmle-studies/settings.json" }
$c = Get-Content -Raw -LiteralPath $path | ConvertFrom-Json
$flags = @("--configuration=$($c.configuration)", "--project=$($c.project)")
$zone = $c.zone
$label = "x314-route-smoke-a"
$vm = "study-$label-s1-of-1"
$wave = @($label,"--hours","2","--shards","1","--zone",$zone)
function Show-X314Inventory {
    gcloud @flags compute instances list
    if ($LASTEXITCODE) { throw "Instance inventory" }
    gcloud @flags compute disks list
    if ($LASTEXITCODE) { throw "Disk inventory" }
    gcloud @flags storage cat "$($c.controls)/reservations.json"
    if ($LASTEXITCODE) { throw "Reservations" }
}
Set-Location $main
Show-X314Inventory
Confirm-X314Row
git pull --ff-only origin main
if ($LASTEXITCODE) { throw "Refresh launcher" }
python tools/study_vm.py @wave
if ($LASTEXITCODE) { throw "Preview blocked" }
```

After checking the preview and current clean main, launch once only.
Inspect reservations, instances and disks privately after any failure.
Wait for this attempt's ready marker before connecting. Recheck only
readiness on normal boot delay. Keep GitHub write access off the VM.

```powershell
Show-X314Inventory
Confirm-X314Row
python tools/study_vm.py @wave --launch
if ($LASTEXITCODE) { throw "Inspect launch state" }
```

```powershell
gcloud @flags storage cat "$($c.artifacts)/$vm/ready.txt"
if ($LASTEXITCODE) { throw "Check readiness privately" }
gcloud @flags compute ssh $vm --zone=$zone --tunnel-through-iap
```

Follow [VM steps](route-smoke-vm.md). Cloud sessions restart if idle and
can kill background jobs. Keep the session active in foreground two-minute
wait_run checks throughout, never end a turn mid-run. Snapshot on every
live check, after each role, on stop and well before expiry. Return to
PowerShell for each receipt, then reconnect. A running snapshot can race
exit. Require a distinct successful terminal observation and push before
the next role, even if all keys were already present. Record elapsed
minutes, role counts, state and receipts privately. If progress stalls
or the remaining time cannot cover verification and cleanup, preserve
work and report immediately.

## Verify every cumulative snapshot

Set $snapshot and $sha from the VM receipt and $role and $state from the
observed role and process state. Preserve private logs independently on
every check, including when upload or marker publication fails. Use a
fresh directory even on retries. Inspect every stderr and exit privately.
Any marker (even truncated), failure on stderr, failed collection or
ambiguous process state blocks advancement and retry. Preserve the whole
failed archive including markers privately, never remove a marker to
stage a subset. Report for diagnosis. If either transfer fails, still
attempt the other independent backup.

```powershell
$dir = (New-Item -ItemType Directory -Path (Join-Path $transfer ([guid]::NewGuid().ToString()))).FullName
gcloud @flags compute scp --recurse --zone=$zone --tunnel-through-iap "${vm}:x314/private" $dir
$logExit = $LASTEXITCODE
```

```powershell
if ($snapshot -cnotmatch '^[a-z0-9][a-z0-9T-]{1,79}$' -or $sha -cnotmatch '^[0-9a-f]{64}$') { throw "Bad receipt" }
foreach ($ext in "tgz","sha256") {
    gcloud @flags storage cp "$($c.artifacts)/$vm/$snapshot/$snapshot.$ext" $dir
    if ($LASTEXITCODE) { throw "Download failed" }
}
if ($logExit) { throw "Preserve archive and recover logs" }
```

After clean VM audit and private review for failure and sensitive content,
run the following on the operator. This reads only the pinned stdlib
validator. It never imports the library or fits. Compare counts with
the VM audit. A fresh tree must contain every prior committed file,
identically, with additions only in the observed role. No unpacking by
archive paths, overwrite, manual merge or reserialization.

```powershell
$verify = @'
import hashlib, io, platform, subprocess, sys, tarfile
from pathlib import Path
folder, name, sha, ro, pin, ck, branch, role, state = sys.argv[1:]
def check(ok):
    if not ok:
        raise SystemExit("Stop and preserve for diagnosis")
def git(*args):
    return subprocess.check_output(["git", "-C", ck, *args])
check(platform.python_version() == "3.13.18" and not sys.flags.optimize)
check(name.startswith(role.lower()+"-"+state+"-"))
check(role in ("R","D","C") and state in ("running","finished"))
check(git("branch","--show-current").decode().strip() == branch)
check(not git("status","--porcelain","--ignored","--untracked-files=all"))
sys.path.insert(0, str(Path(ro)/"rows/X314"))
import route_driver as d
d.checkout(Path(ro).resolve(), pin)
p = Path(folder)
data = (p/(name+".tgz")).read_bytes()
check((p/(name+".sha256")).read_bytes() == f"{sha}  {name}.tgz\n".encode())
check(hashlib.sha256(data).hexdigest() == sha)
root = p/"verified"
root.mkdir()
jobs = d.schedule("smoke")
roles = "RDC"[:"RDC".index(role)+1]
dirs = {".","./smoke"} | {"./smoke/"+r for r in roles}
allowed = {f"./smoke/{r}/{j}" for r in roles for j in [*jobs,"manifest.json"]}
seen, files = set(), {}
with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
    for m in archive:
        check(m.name not in seen)
        seen.add(m.name)
        if m.isdir():
            check(m.name in dirs)
            continue
        check(m.name in allowed and m.type in (tarfile.REGTYPE, tarfile.AREGTYPE) and not m.sparse)
        dest = root/m.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        raw = archive.extractfile(m).read()
        check(len(raw) == m.size)
        with dest.open("xb") as f:
            f.write(raw)
        files["rows/X314/route-data/"+m.name[2:]] = raw
rows = d.load_records(root, pin, "smoke", 8)
check(all(len(rows[r]) == 18 for r in roles[:-1]))
check(state != "finished" or len(rows[role]) == 18)
base = "rows/X314/route-data"
old = set(git("ls-tree","-r","--name-only","HEAD","--",base).decode().splitlines())
check(old <= files.keys())
for k in old:
    check(git("show","HEAD:"+k) == files[k] == (Path(ck)/k).read_bytes())
new = files.keys() - old
check(all(k.startswith(base+"/smoke/"+role+"/") for k in new))
for k in sorted(new):
    path = Path(ck)/k
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(files[k])
if new:
    git("-c","core.autocrlf=false","add","-f","--sparse","--",*sorted(new))
check(set(git("diff","--cached","--name-only").decode().splitlines()) == new)
for k in files:
    check(git("show",":"+k) == files[k])
print({r:len(v) for r,v in rows.items()}, len(files), len(new))
'@
$verify | & $py -I -B - $dir $snapshot $sha $ro $reader $ck $branch $role $state
if ($LASTEXITCODE) { throw "Hold for review" }
git -C $ck status --short --ignored
if ($LASTEXITCODE) { throw "Inspect index" }
```

Push each verified change immediately, at least hourly, and confirm
the tip even on duplicate receipts. Allow at least five minutes per push.
Never stage the report or transport tree.

```powershell
git -C $ck diff --cached --quiet
$change = $LASTEXITCODE
if ($change -eq 1) {
    git -C $ck commit -m "X314 route smoke $role $state checkpoint"
    if ($LASTEXITCODE) { throw "Commit failed" }
} elseif ($change) { throw "Index check failed" }
git -C $ck push origin HEAD
if ($LASTEXITCODE) { throw "Reconcile push privately" }
$head = git -C $ck rev-parse HEAD
if ($LASTEXITCODE) { throw "Unknown HEAD" }
$remote = git -C $ck ls-remote --exit-code origin "refs/heads/$branch"
if ($LASTEXITCODE -or ($remote -split '\s+')[0] -ne $head) { throw "Unconfirmed push" }
```

For a server-side commit_refs failure only, follow the [REST Git data
fallback](../../guide/environment.md#cloud-sessions) using blobs, tree,
commit and non-force ref creation or update. Verify the identical tree,
fetch and reconcile the confirmed remote commit before continuing. No
force push. Record receipt, counts and confirmed SHA in the private ledger.

## Recovery and close

On restart reconcile before acting. Check actual collector, lock, logs
and status as in the VM half. A surviving collector stays on its VM.
Inventory every owned attempt prefix, including after interrupted upload
and before advancement or deletion. For each $vm use its original zone.

```powershell
Show-X314Inventory
gcloud @flags storage ls --recursive "$($c.artifacts)/$vm/"
if ($LASTEXITCODE) { throw "Reconcile inventory" }
```

Match all objects except ready.txt against the ledger and surviving
receipts. Preserve unmatched files privately. Recover outstanding known
pairs in creation order using the download and audit steps above, with
their original receipts and stderr. Never mistake a failed attempt for
unstarted work. Missing logs, unverifiable receipts, partial uploads,
unknown termination, altered bytes or any failure indication require
row diagnosis before resume. On transfer-only failure retake a fresh
snapshot on the same VM after inspection. Never restart to fix transport.

Only after confirmed Spot preemption with reconciled clean evidence,
or confirmed no capacity before creation, may the operator use
`x314-route-smoke-b`. Repeat the entire preview, clearance and launch
sequence with that label, same template and patch. For unavailable
capacity only, set $zone to a verified same-region alternative before
building $wave. No second replacement. After fresh VM setup restore
the latest verified cumulative tree only. Recheck the remote SHA, then
rerun the verifier with the original receipt and same archive in a fresh
scratch directory (copy just the two downloaded files) against the
confirmed checkpoint HEAD. Require zero additions. With $dir pointing
to that reverified directory and $vm now the replacement, require empty
OUT before copying.

```powershell
gcloud @flags compute ssh $vm --zone=$zone --tunnel-through-iap --command='source ~/route.env && test -d ~/x314/out && test -z "$(ls -A ~/x314/out)"'
if ($LASTEXITCODE) { throw "Unsafe destination" }
gcloud @flags compute scp --recurse --zone=$zone --tunnel-through-iap (Join-Path $dir verified/smoke) "${vm}:x314/out/"
if ($LASTEXITCODE) { throw "Restore transfer" }
gcloud @flags compute ssh $vm --zone=$zone --tunnel-through-iap --command='source ~/route.env && audit_tree "$OUT"'
if ($LASTEXITCODE) { throw "Restore audit" }
```

Require identical counts, clean prior receipts and matching settings.
Run the identical VM collect block for the interrupted incomplete role
only, then continue in order. The driver skips verified keys. Never
repeat a completed role. All keys without a terminal receipt require
review. If no work started, skip restore. Uncertain state, second
preemption or insufficient reservation goes back to the row.

After 57 pushed files (three manifests plus 54 unique records), follow
the terminal report block. Repeat the private SCP log block into a fresh
directory even on report failure. Check the terminal VM digest against
the private report, keeping stderr and exit code. With $reportSha from
the VM and $dir from this final log copy use the following check.

```powershell
if ($logExit -or (Get-FileHash (Join-Path $dir private/report/smoke.json) -Algorithm SHA256).Hash -ne $reportSha) { throw "Report transfer" }
```

As soon as all available evidence is securely backed up and verified,
delete only the assigned VM and confirm both it and its boot disk are
absent. Check disks even after budget stop or preemption. Escalate any
leftovers. Never leave an idle VM.

```powershell
gcloud @flags compute instances delete $vm --zone=$zone
if ($LASTEXITCODE) { throw "Check deletion privately" }
Show-X314Inventory
```

Report confirmed commit, counts, exit, elapsed times, relative snapshot
labels, interruptions and deletion status. Provide the separate report
and retained failure evidence privately for independent review. A complete
join gives no clearance. Stop here regardless of outcome.

Scratch: operator siblings `codex-x314-route-reader`,
`codex-x314-route-smoke-ckpt`, `codex-x314-route-transfer`, plus VM
scratch in the companion brief. After verified push and private review
handoff check both worktrees clean including ignored files, confirm no
unpublished work, remove the two owned worktrees with git worktree remove
and delete only verified owned transfer scratch. Keep required evidence
in private custody. Report any denied cleanup without retry.
