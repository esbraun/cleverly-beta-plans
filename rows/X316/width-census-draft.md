# X316 historical width census continuation · PRIORITY: fix study

**Stopped. Pending the actual V commit and file hash, final interface
comparison, clean implementation, independent study-design and operations
reviews, plans PR and explicit coordinator reassignment.** No transfer,
reservation or run from this revision. Read [design rev 2](width-design.md)
(blob `5513187cf4c75471c03e9cf750befacc7f2672c8`), [width plan §4](width-plan.md),
[response](rejection-response.md), [first attempt](census-attempt.md),
[smoke](width-smoke.md), [measurements](smoke-readout.md) and
[acceptance](smoke-evidence-review.md) at plans
`d9d4c22ca3e3ecafc6eef6d47c2ae5d50bda7827`. Supply the reviewed
post-merge assignment SHA separately. No direct push to plans main.

Attempt a stopped on base index 3 after publishing ID 44. Archive
coverage/rejection 1/1 versus current 1/0 failed the original comparison.
No capture loss. The other five workers exited −15. Preserve that failure,
its original declaration, private logs and receipts, all 85 inherited
census files and six accepted smoke files. This is the sole reviewed
continuation of those stopped prefixes, never an exception for ID 44.
No head work ran. No old entry point, override, deletion, smoke repeat,
repeat of the 94 passed checks or refit of a published side/ID.

Require V to reconstruct archive identity Wald intervals and p at alpha
.05 on archived and each side's own values, inclusive truth coverage and
strict p < .05. Require current flags exactly match inclusive saved-limit
coverage and strict exclusion of zero, exact current pairing and unchanged
numerical checks. Stop on ambiguity or unexplained movement. Actual current
scale and p are unavailable. The full confidence ledger and width gates
are separate. No new statistical verdict or label change.

One assigned Sol 6.2 medium run-only operator owns the private console,
single GCP Spot worker, both waves, checkpoints, recovery, merge, reduction,
verification, Git and deletion. “Runner” means that same operator in the
VM shell. The row owns interpretation, evidence review and any PR. No
local or hosted fits, tests, G51, pilot, seed changes, registration, support
edits or rerun to change an outcome. Preserve every failure and stop
dependent work. Never end a turn mid-run. Keep foreground calls active,
poll at most two minutes apart through verified backup and cleanup, and
watch the upload stream separately. Idle sessions can restart.

## Reservation and time to a pushed result

GCP-only by assignment. One Spot c3d-standard-8. Six independent single-thread
indices at once, base then head. The launcher does no partitioning.

* Two-ID smoke wall times 2.951/2.511 s imply 2,439.9/2,867.6 fits/hour
  including startup. Remaining longest base is 259 draws and longest head
  267, approximately 717.4 s serial across waves at those rates. Budget
  25 min with contention. The interrupted 6.003 s supplies no throughput
  estimate. Six times peak is 2.04 GiB before overhead. Monitor RSS against
  32 GiB. Allow at least 8 GiB free beyond checkouts and caches on both
  machines for cumulative copies and review. Recheck actual space throughout.
* Allow 90 min for V preflight, content verification, receipt scans, merge,
  ledger and both report passes. Add 35 min for extra cumulative receipts,
  plus one hour for provisioning, transfers and deletion. Attempt a took
  about 212 s through setup/restore and 92 s cleanup. Its 79-block archive
  took 19.65 s backup, 64.59 s download/checks, 18.62 s push and 33.63 s
  blob check. About 1 MB compressed already required 19.7 MB for private
  inspection. Extrapolate storage for 3,200 blocks and multiple receipts,
  not success or constant timing. Reforecast at receipt zero and first
  live batch, including larger audits, ledger and Git.
* Estimate 210 min after slot and operator availability. Reserve one
  **4-hour** worker, USD 0.52 at USD 0.13/hour. Recovery after interruption
  requires new review of remaining time and assignment. Allow 20 min extra
  reconciliation and restoration, at most four more hours, never automatic.
  Including prior 0.38 hours at USD 0.0494 this totals USD 1.0894 before
  storage and transfers in the two-reservation case. Check actual billing,
  Pacific month ledger, USD 40 stop, exact USD 50 shared cap, capacity and
  three-VM fleet including starts before any booking. No overrides.

## Operator · preflight and pinned inputs

Use smoke's PowerShell 7.4+ terminating native errors, private settings,
durable receipt function, bounded boot wait, IAP, independent listing and
cleanup. **Replace its checkout and branch preflight** below. Use the
existing detached x316-census-op worktree. No switch to another operator
branch. On reconnect require the already assigned SHA and inspect existing
processes, private receipts and disks before any command that creates a
resource. Never replay a launch. All Git transfers get ≥600000 ms.
Keep private paths and raw diagnostics out of shared output at source.

~~~powershell
$ErrorActionPreference='Stop'
if ($PSVersionTable.PSVersion -lt [version]'7.4') { throw 'Need 7.4+' }
$PSNativeCommandUseErrorActionPreference=$true
$plans=git rev-parse --show-toplevel
$pin=$env:X316_ASSIGNED_PLANS_SHA
$old='2d8aef39508ec001b3f9f8181c0d63352d5f6d65'
$first='ffb443b058e9b34aa53018e64df35f911d4092a5'
if ($pin -cnotmatch '^[0-9a-f]{40}$' -or (git status --porcelain)) { throw 'Assignment' }
git fetch origin main
git merge-base --is-ancestor $pin FETCH_HEAD
if ((git rev-parse HEAD) -eq $old) {
  git merge-base --is-ancestor $old $pin
  git merge --ff-only $pin
}
if ((git rev-parse HEAD) -ne $pin -or (git status --porcelain)) { throw 'Operator tree' }
if ((git rev-parse HEAD:tools/study_vm.py) -ne '7baf4e4aa671c6d42967e4a0e637c6c6109a713d') { throw 'Launcher' }
if ((git rev-parse HEAD:rows/X316/width-design.md) -ne '5513187cf4c75471c03e9cf750befacc7f2672c8') { throw 'Design' }
$branch='codex/x316-width-census-ckpt'
$rel='rows/X316/width-census'
git fetch origin "refs/heads/$branch"
$tip=git rev-parse FETCH_HEAD
git merge-base --is-ancestor $first $tip
if ((git rev-parse "${first}:$rel") -ne 'd1acd45c81dfbcd1108001dfd4358ea28665a247') { throw 'Inherited tree' }
if (@(git ls-tree -r --name-only "${first}:$rel").Count -ne 85) { throw 'Inherited count' }
$scratch=Join-Path ([IO.Path]::GetTempPath()) 'x316-width-census-b'
$ck=Join-Path $scratch 'checkpoint'
if (-not (Test-Path $scratch)) { New-Item -ItemType Directory -Path $scratch }
if (-not (Test-Path $ck)) { git worktree add --detach $ck $tip }
if ((git -C $ck rev-parse HEAD) -ne $tip -or (git -C $ck status --porcelain)) { throw 'Inspect divergence' }
git -C $ck sparse-checkout add 'rows/X316/**'
$path=$env:TMLE_VM_SETTINGS
$c=Get-Content -Raw -LiteralPath $path | ConvertFrom-Json
$flags=@("--configuration=$($c.configuration)", "--project=$($c.project)")
$label='x316-width-census-b'
$vm="study-$label-s1-of-1"
$ssh=@("--zone=$($c.zone)",'--tunnel-through-iap')
~~~

The old checkpoint worktree was removed. Initial tip **must equal** $first.
On later recovery require every descendant and its private receipts accounted
for. This branch descends from the old assignment. Never require the new
plans assignment as ancestor of checkpoint evidence, merge it there, reset
or recreate the branch. Retain the existing private receipt log. Reconcile
attempt a including snap-dCOWvAG2 and its archive SHA256
`2a0f5c00f3049b4ba413486a5daa7b53a87a349f654da55fd7f65a3be4a01d4f`
against the prior receipt, original verifier and pinned Git blobs. Its
worker and disk were deleted. No competing snapshot was reported. Resolve
any newly discovered evidence before proceeding.

Before booking pin the accepted smoke, never a floating tip. Keep its
branch read-only. Before preflight point TMLE_VM_SETTINGS at the assigned private settings file with
explicit numeric cap_usd exactly 50. If different, return to the coordinator,
never change a shared setting or override a refusal. Use launcher blob
`7baf4e4aa671c6d42967e4a0e637c6c6109a713d` including live hold check.

~~~powershell
$smoke = '6719a962452d970e8d21dc0560bb7333ca057476'
if ($smoke -cnotmatch '^[0-9a-f]{40}$') { throw 'Missing accepted smoke' }
git fetch origin refs/heads/codex/x316-width-smoke-ckpt
git merge-base --is-ancestor $smoke FETCH_HEAD
if ((git rev-parse "${smoke}:rows/X316/width-smoke") -ne '1703fea4efb0044fdaa5a8880ed71c06b7cd30ce') { throw 'Smoke tree' }
$source = 'rows/X316/width-smoke'
$expected = foreach ($side in 'base','head') {
  foreach ($file in 'part.json','0000.json.gz','0001.json.gz') { "smoke-$side-0001/$file" }
}
$actual = git ls-tree -r --name-only "${smoke}:$source"
if (Compare-Object -CaseSensitive $expected $actual) { throw 'Smoke inventory' }
git ls-tree -r "${smoke}:$source"
function Confirm-X316Census {
  $settings = Get-Content -Raw -LiteralPath $path | ConvertFrom-Json
  if ($settings.cap_usd -isnot [long] -and $settings.cap_usd -isnot [int] -and $settings.cap_usd -isnot [double]) { throw 'Numeric cap required' }
  if ($settings.cap_usd -ne 50) { throw 'Check assigned private cap' }
  if ($path -ne $env:TMLE_VM_SETTINGS -or (Compare-Object ($c | ConvertTo-Json -Compress) ($settings | ConvertTo-Json -Compress))) { throw 'Settings changed' }
  git fetch origin main
  $row = git show FETCH_HEAD:rows/X316/row.md
  if (-not ($row -cmatch '^owner: Codex X316\s*$') -or ($row -match '^hold:\s*\S')) { throw 'Ownership or hold' }
  gcloud @flags compute instances list
}
Confirm-X316Census
python tools/study_vm.py $label --hours 4
~~~

Verify fleet (including starting workers), billing, ledger, green main and
active ownership privately. Initialize smoke's durable receipts before
launch. Only on assignment with an available slot and clean preview:

~~~powershell
Confirm-X316Census
# Reconfirm slot and budget before the following single launch
python tools/study_vm.py $label --hours 4 --launch
~~~

Continue at smoke's boot deadline line, never execute its launch line.
Stop if hold lookup fails, ownership is missing or ledger refuses.

On the disposable VM use smoke's Runner VM setup in full, including the
two locked lean trees and canonical point_survival inputs, absolute head
driver, all five caps, readiness, clean and pushed checks. Specify the
accepted `uv sync --locked --python 3.13.18 --extra dev` for both trees.
Head `4332c5dfc7721a44a5da9f863219f77b1f2d248a`, base
`db5a9683934db995ba3cf55a94ab8915f22b5108`, replay blob
`b2f4682e2f092fb12d26601734a12f632f1bce7f`, recount blob
`1e23413a320e43f17133c04f6d0da55f58b670ac`. Create only smoke's
`verify` helper. Never invoke its start or step commands.

After empty out exists, use the operator's pinned Git tree to transfer.
Use a new attempt subdirectory. For recovery use the same procedure with
the verified checkpoint tip in addition to the smoke. Review the restoration
tree first. Permit only regular shard part headers and blocks, merge.json
and report.json, as verified below. Never use unreviewed archive members.

~~~powershell
$send = Join-Path $scratch "$label-send"
New-Item -ItemType Directory -Path $send
Push-Location $send
git -C $plans archive --format=tar --output="$send/smoke.tar" "${smoke}:$source"
$archives = @('smoke.tar')
if (Test-Path -LiteralPath "$ck/$rel") {
  $tip = git -C $ck rev-parse HEAD
  $remote = @(git -C $ck ls-remote origin "refs/heads/$branch")
  if ($remote.Count -ne 1 -or $remote[0] -cne "$tip`trefs/heads/$branch") { throw 'Checkpoint tip' }
  git -C $ck ls-tree -r "${tip}:$rel"
  git -C $ck archive --format=tar --output="$send/resume.tar" "${tip}:$rel"
  $archives += 'resume.tar'
}
foreach ($a in $archives) {
  tar -tf $a
  "$((Get-FileHash $a -Algorithm SHA256).Hash)  $a" | Set-Content -Encoding ascii "$a.sha256"
  gcloud @flags compute scp $a "$a.sha256" "${vm}:x316-width/" @ssh
}
Pop-Location
~~~

The VM strips a terminal CR from Windows checksum files. Check
the downloaded names and hashes against the operator's listings, including
the six Git blobs. On the VM start every shell by sourcing the same env.

~~~bash
source "$HOME/x316-width/env"
test "$(git hash-object head/tests/studies/curve_levels_recount.py)" = 1e23413a320e43f17133c04f6d0da55f58b670ac
test -z "$(ls -A "$O")"
tr -d '\r' < smoke.tar.sha256 | sha256sum -c -
tar -xf smoke.tar -C "$O" --keep-old-files
find "$O" -type f -print -exec git hash-object --no-filters {} \;
bash verify head
if test -f resume.tar; then
  tr -d '\r' < resume.tar.sha256 | sha256sum -c -
  mkdir restored
  tar -xf resume.tar -C restored --keep-old-files
  find restored -type f -print -exec git hash-object --no-filters {} \;
  if test -f restored/report.json; then mv restored/report.json "$W/report.json"; fi
  cp -a restored/. "$O/"
fi
~~~

Compare all restored blobs to the verified listing before proceeding.
Report belongs **outside** out. The two smoke directories remain inside
out on every shard and are never regenerated. Only a fresh VM starts with
this transfer. Reconnect to a live VM first on any disconnect.

## Wave preflight and recovery

Use this read-only check from the pinned head. It requires the current
environment measured by smoke's verify helper. No missing predecessor
wave, foreign key, hole, loss, failed pair or extra file permits dispatch.
IDs are original 0…1599 assigned by 1 + i mod 6. Each side has four
267-draw and two 266-draw parts. All 3,200 full owner calls use the same
G14 cell and inputs as smoke. No seed or fit selection.

~~~bash
source "$HOME/x316-width/env"
cat >inventory <<'PY'
import json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from tests.studies import curve_levels_replay as r
mode = sys.argv[1]
root = Path(os.environ["O"])
env = json.loads((root.parent/"head.env.json").read_bytes())
d = r._declaration(os.environ["H"],6)
rows = r._evidence(Path.cwd())
names = {p.name for p in root.iterdir()}
allowed = set()
if mode == "merged":
    allowed.add("merge.json")
    assert (root/"merge.json").is_file()
else:
    assert not (root.parent/"report.json").exists()
for phase in ("smoke","shard"):
    for j in range(1,2 if phase=="smoke" else 7):
        ids = r._ids(phase,j,6)
        parts = {}
        for side in ("base","head"):
            name = r._part(phase,side,j)
            must = phase=="smoke" or mode in ("complete","merged") or (mode=="head" and side=="base")
            if phase=="shard" and mode=="base" and side=="head":
                continue
            if name not in names:
                assert not must
                print(side,j,"fresh")
                continue
            allowed.add(name)
            p = root/name
            present = r._inventory(p,ids,complete=must)
            h = r._load(p/"part.json")
            assert h == dict(name=name,declaration=d,ids=list(ids),environment=env)
            stamp = r._digest(r._json(h))
            parts[side] = (p,stamp,present)
            for i in present:
                v = r._block(p,i,stamp,rows[i])
                if side=="head":
                    b,s,_ = parts["base"]
                    r._pair(r._block(b,i,s,rows[i]),v)
            print(name,len(present),"complete" if len(present)==len(ids) else "resume")
assert names==allowed
PY
cat >inspect <<'SH'
#!/bin/bash
source "$HOME/x316-width/env"
cd head
.venv/bin/python -I "$W/inventory" "$1"
SH
~~~

Apply smoke's Private operator receipts before launch and its Independent
private reconciliation on every disconnect. Reconcile the live worker and
all process groups first, then list every assigned attempt independently
of uploaded, including unseen labels and incomplete pairs. Preserve all
failures and merge/report objects. Resolve each key in increasing prefix
order with the census verifier and the bulk committed-subset guard below before
replacement. No repeat of a completed step. Missing exit or uncertain
state goes to the row. Check the resulting remote tip before restoring. Run `bash inspect base` if only base has begun, `bash inspect head`
once head exists, `bash inspect complete` before first merge or
`bash inspect merged` for a restored merge. A completed side is never started
again. If interrupted between mkdir and part.json, preserve the empty
directory privately for inspection and restore only published headers and
blocks to the new VM. Never resume a recorded error. Do not delete, edit
or fill a bad file. After two preemptions stop for replanning.

## Batch checkpoints and six-process dispatch

Snapshot only published files. Package all six prefixes of one side under
one wave directory and send them as one unit. Keep the archive, transport checksums and logs outside out.
The operator watches uploaded every second over a second IAP connection, checks
after every part and processes the list in order. Push partials as they arrive.
The uploaded list is advisory only. Follow the independent bucket
reconciliation in smoke on disconnect. Do not blindly retry. A fresh label is required for every upload.

~~~bash
source "$HOME/x316-width/env"
cat >save <<'SH'
#!/bin/bash
source "$HOME/x316-width/env"
key=$1
stage=$(mktemp -d "$W/snap-XXXXXXXX")
snapshot=$(basename "$stage")
case "$key" in
  wave-base|wave-head)
    side=${key#wave-}
    mkdir "$stage/$key"
    for j in {1..6}; do
    printf -v part 'shard-%s-%04d' "$side" "$j"
    src="$O/$part"
    if ! test -f "$src/part.json"; then
      [[ ${2:-live} == stopped ]] && continue
      exit 1
    fi
    test ! -L "$src/part.json"
    mkdir "$stage/$key/$part"
    cp "$src/part.json" "$stage/$key/$part/"
    for ((i=j-1; i<1600; i+=6)); do
      printf -v f '%04d.json.gz' "$i"
      test -f "$src/$f" || break
      test ! -L "$src/$f"
      cp "$src/$f" "$stage/$key/$part/"
    done
    done
    test -n "$(ls -A "$stage/$key")" || exit 0 ;;
  merge.json) cp "$O/$key" "$stage/" ;;
  report.json) cp "$W/$key" "$stage/" ;;
  *) exit 2 ;;
esac
bucket=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
dest="$bucket/$(hostname -s)/$snapshot"
tar -C "$stage" -czf "$snapshot.tgz" .
sha256sum "$snapshot.tgz" > "$snapshot.sha256"
gcloud storage cp "$snapshot.tgz" "$snapshot.sha256" "$dest/" --if-generation-match=0
echo "$snapshot $key" >> "$W/uploaded"
if [[ $key == wave-* && ${2:-live} == live ]]; then
  until test -f "$W/$snapshot.ack"; do sleep 1; done
  grep -Fxq "$key $(sha256sum "$snapshot.tgz" | cut -d' ' -f1)" "$W/$snapshot.ack"
fi
SH
cat >wave.py <<'PY'
import os, signal, subprocess, sys, time
from pathlib import Path
w = Path(os.environ["W"])
out = Path(os.environ["O"])
run = Path(sys.argv[1])
side = sys.argv[2]
clock = time.monotonic
period = 1200
headroom = 900
assert side in ("base","head")
groups = {}
jobs = {}
copy = None
pending = False
def launch(name, args, cwd):
    with (run/(name+".log")).open("ab") as log:
        p = subprocess.Popen(args, cwd=cwd, stdout=log, stderr=subprocess.STDOUT,
                             start_new_session=True)
    groups[p.pid] = p
    with (run/"groups").open("a") as f:
        print(name,p.pid,clock(),file=f,flush=True)
    return p
def alive(p):
    p.poll()
    try:
        os.killpg(p.pid,0)
    except ProcessLookupError:
        return False
    return True
def check(name,p):
    rc = p.poll()
    if rc is None:
        return False
    with (run/"exits").open("a") as f:
        print(name,p.pid,rc,clock(),file=f,flush=True)
    if rc or alive(p):
        raise RuntimeError(name)
    del groups[p.pid]
    return True
requested = False
def stop(*unused):
    global requested
    requested = True
for sig in (signal.SIGTERM,signal.SIGINT):
    signal.signal(sig,stop)
try:
    start = clock()
    for j in range(1,7):
        key = f"shard-{side}-{j:04d}"
        path = out/key
        if (path/f"{range(j-1,1600,6)[-1]:04d}.json.gz").exists():
            continue
        args = [".venv/bin/python","-I",os.environ["D"],"shard","--root",str(out),
                "--head",os.environ["H"],"--shards","6","--index",str(j),"--side",side]
        if (path/"part.json").exists():
            args.append("--resume")
        jobs[key] = launch(key,args,w/side)
    due = start + period
    while jobs or copy or pending:
        if requested or (run/"STOP").exists():
            raise RuntimeError("external stop")
        for key,p in list(jobs.items()):
            if check(key,p):
                del jobs[key]
                pending = True
        if copy:
            if clock() >= end:
                raise TimeoutError("wave acknowledgement")
            if check("save-"+side,copy):
                copy = None
        if not copy and (pending or (jobs and clock() >= due)):
            end = min(clock(),due)+headroom
            if clock() >= end:
                raise TimeoutError("missed snapshot")
            copy = launch("save-"+side,["bash","save","wave-"+side],w)
            pending = False
            if clock() >= due:
                due += period
        time.sleep(1)
except BaseException:
    for sig in (signal.SIGTERM,signal.SIGINT):
        signal.signal(sig,signal.SIG_IGN)
    (run/"failed").touch()
    for sig,grace in ((signal.SIGTERM,15),(signal.SIGKILL,10)):
        for p in groups.values():
            if alive(p):
                try:
                    os.killpg(p.pid,sig)
                except ProcessLookupError:
                    pass
        until = clock()+grace
        while clock()<until and any(alive(p) for p in groups.values()):
            time.sleep(.25)
    for p in groups.values():
        p.wait(timeout=2)
        if alive(p):
            raise RuntimeError("group still present, no final backup")
        with (run/"exits").open("a") as f:
            print("stopped",p.pid,p.returncode,file=f)
    (run/"quiescent").touch()
    raise
assert not groups
(run/"quiescent").touch()
(run/"done").touch()
PY
cat >wave <<'SH'
#!/bin/bash
source "$HOME/x316-width/env"
side=$1
[[ $side == base || $side == head ]]
bash inspect "$side"
run=$(mktemp -d "$W/wave-$side-XXXXXXXX")
echo "$run" > "$W/current-wave"
exec head/.venv/bin/python -I "$W/wave.py" "$run" "$side"
SH
~~~

Start the driver directly in a new
session per index, without the smoke measurement wrapper. Record each
PID as its session and process group ID. Record transfer groups likewise.
The first completed process immediately triggers one cumulative side
snapshot. Completions during upload or verification queue one more
cumulative save at acknowledgement. All six headers are required for a
live batch. Checkpoints also fire on a fixed 20-minute schedule while
writers remain, independent of prior durations. Only one transfer at a
time. Each has a 900 s absolute budget from trigger through remote Git
verification and acknowledgement. Even a block just missing the previous
capture has about 35 minutes to confirmed publication at these bounds,
within the hourly rule. If a save crosses the scheduled trigger, catch up
immediately within the same absolute deadline. No deadline extensions.

Smoke's slower download/verification and Git receipt took 48 + 29.60 =
77.60 s. Six serial receipts would take 465.6 s before upload or scale
effects. Here one side uses one archive, one checksum, one streaming
extraction, local ordered checks, one Git index update and push, and one acknowledgement.
Allow roughly four minutes per typical receipt plus margin in the total
transfer allowance. Before each receipt check actual VM and private operator
free space, including cumulative archives, extracted files, expanded audit,
review index and Git copies. Start with at least 4 GiB free on each beyond
trees and caches. On the first actual batch time extraction, ordered checks,
privacy review, Git, remote verification and acknowledgement end to end.
Reforecast the largest 1,606-file receipt, remaining batches and peak disk
on both machines from elapsed times, file counts and actual bytes including
private copies. Recheck during review and before each wave. If either space
or time is insufficient signal STOP and preserve evidence. The 15-minute timeout is a stop boundary, not an
estimate. Use bounded private transfers, at least 600000 ms per Git
transfer. If the operator cannot safely complete inspection, push and
acknowledgement in time, signal STOP and reconcile any late landing.

For any operator failure or threatened overrun the second private connection
runs the following on the VM. Use this file signal instead of killing a
wrapper. On failure require failed and quiescent markers, the supervisor's
nonzero exit and independent inspection of the recorded groups before any
final upload. No step takes success from a count alone.

~~~bash
source "$HOME/x316-width/env"
run=$(cat current-wave)
touch "$run/STOP"
~~~

On disconnect inspect the same supervisor, session IDs, command lines and
process tree first. If the supervisor itself died, confirm ownership of
every group from the journal and current VM process tree before signalling
only those groups with TERM then KILL after 15 seconds if needed. Check
again within 10 seconds for reaping and absence. Unknown ownership, missing
process records or surviving writers block backup and dispatch pending
review. Never signal reused IDs. Verify quiescence against the process table
even if the supervisor wrote its marker. Preserve logs and failures privately.
After confirmed stop only, back up every final prefix including the failed
key, with a bounded attempt independent of acknowledgement. Reconcile all
objects and exits as in smoke before considering any interruption recovery.
An actual failed wave always returns for review.

~~~bash
source "$HOME/x316-width/env"
run=$(cat current-wave)
cat "$run/groups"
if test -f "$run/exits"; then cat "$run/exits"; fi
ps -eo pid,ppid,pgid,sid,stat,args
# Only after private inspection confirms no surviving writers
for side in base head; do
  timeout -k 10s 600s bash save "wave-$side" stopped || echo 'Inspect backup failure privately'
done
~~~

Launch one line only after all predecessor checks and pushes. Do not run
both commands together. From operator plans rerun `Confirm-X316Census`
before each side. On a hold secure completed evidence and stop. Use the
foreground blocking check below through completion before the next line.
Do not reissue a launch on reconnect. Require each original PID accounted
for, clean logs, valid count per index and a verified remote prefix equal
to every completed part. Compare measured rate at first checkpoint and
stop for re-estimation if projected time exceeds plan by over 50% or
expiry threatens. Preserve partials before stopping.

~~~bash
source "$HOME/x316-width/env"
nohup bash wave base >"$W/base.wave.log" 2>&1 </dev/null & echo $! > "$W/wave.pid"
# After base done, pushed and bash inspect head succeeds
nohup bash wave head >"$W/head.wave.log" 2>&1 </dev/null & echo $! > "$W/wave.pid"
~~~

~~~bash
source "$HOME/x316-width/env"
if kill -0 "$(cat wave.pid)" 2>/dev/null; then sleep 120; fi
run=$(cat current-wave)
ls "$run"
if test -f "$run/exits"; then cat "$run/exits"; fi
if test -f uploaded; then tail uploaded; fi
~~~

Repeat the foreground block every two minutes because parts finish independently.
Require the done marker, zero exit, quiescence and clean source trees
before advancing. Use `wait "$(cat wave.pid)"` in the launching shell and
`git -C head status --porcelain` and `git -C base status --porcelain`. A missing done
marker on process exit requires inspection of actual worker PIDs, status,
latest private prefixes and remote commits before any recovery.

## Operator · verify and push each partial immediately

Read each uploaded line as $snapshot then $key. Follow smoke's one-fresh-
directory download through the SHA256 comparison only. Omit tar -t on
normal receipt. The following **operator-side standard-library** check
streams and records the member listing itself. During recovery with an
unknown key derive it from the first non-root member in this same pass.
Set $key to 'discover' only on recovery and use the reported validated key
for the subsequent checks. Never acknowledge a recovery receipt as live.
Set $liveReceipt to the Boolean $true for an active wave awaiting this
snapshot, $false otherwise, before verification. Never import study code
or execute a fit on the operator. The
trusted smoke header comes from the pinned Git object. Require this same
check on transfer after preemption. Use the recorded branch SHA for
successor handoff. Keep a private log of completed pushes and relative
snapshot names in durable private receipts along with actual step statuses
and hashes as required by smoke.

~~~powershell
if ($key -cnotmatch '^(discover|wave-(base|head)|merge\.json|report\.json)$') { throw 'Unexpected key' }
if ($liveReceipt -isnot [bool] -or ($liveReceipt -and $key -cnotlike 'wave-*')) { throw 'Check receipt mode' }
@"
import gzip, hashlib, json, pathlib, re, shutil, subprocess, tarfile
from collections import Counter
def encode(v):
    return json.dumps(v, sort_keys=True, separators=(',',':'), allow_nan=False).encode()
def digest(v):
    return hashlib.sha256(encode(v)).hexdigest()
def load(b):
    v = json.loads(b)['value']
    assert b==encode(dict(value=v,sha256=digest(v)))
    return v
def smoke(file):
    return load(subprocess.check_output(['git','-C',r'$plans','show',
        '${smoke}:${source}/smoke-base-0001/'+file]))
s = smoke('part.json')
reference = load(gzip.decompress(
    subprocess.check_output(['git','-C',r'$plans','show',
        '${smoke}:${source}/smoke-base-0001/0000.json.gz'])))['capture']['views']
key = '$key'
root = pathlib.Path('verified')
root.mkdir()
entries = set()
dirs = set()
groups = {}
allowed = {}
with tarfile.open('$snapshot.tgz',mode='r|gz') as tar, open(
        'private-members.txt','x',encoding='utf8') as listing:
    for m in tar:
        n = m.name.removeprefix('./')
        print(json.dumps([m.name,m.size]),file=listing)
        if m.isdir() and n in ('.',''):
            assert '' not in dirs
            dirs.add('')
            continue
        if not allowed:
            if key=='discover':
                key=n.split('/',1)[0]
            assert key in ('wave-base','wave-head','merge.json','report.json')
            batch = key.startswith('wave-')
            if batch:
                side = key.split('-')[1]
                for j in range(1,7):
                    part = f'shard-{side}-{j:04d}'
                    ids = list(range(j-1,1600,6))
                    groups[part] = ids
                    allowed[key+'/'+part+'/part.json'] = part+'/part.json'
                    for i in ids:
                        allowed[f'{key}/{part}/{i:04d}.json.gz'] = f'{part}/{i:04d}.json.gz'
            else:
                allowed[key]=key
        if m.isdir():
            assert batch and n in {key,*(key+'/'+p for p in groups)} and n not in dirs
            dirs.add(n)
            continue
        assert m.type in (tarfile.REGTYPE,tarfile.AREGTYPE) and not m.issparse()
        assert n in allowed and n not in entries
        path = root/allowed[n]
        path.parent.mkdir(parents=True,exist_ok=True)
        with tar.extractfile(m) as src, path.open('xb') as dst:
            shutil.copyfileobj(src,dst)
        assert path.stat().st_size==m.size
        entries.add(n)
assert entries
prefixes = {}
if batch:
    for part,ids in groups.items():
        stem = key+'/'+part+'/'
        names = {n for n in entries if n.startswith(stem)}
        if not names:
            print('ABSENT',part)
            continue
        count = len(names)-1
        assert names=={stem+'part.json',*(stem+f'{i:04d}.json.gz' for i in ids[:count])}
        prefixes[part]=ids[:count]
    assert sum(1+len(ids) for ids in prefixes.values())==len(entries)
    if '$liveReceipt'=='True':
        assert prefixes.keys()==groups.keys()
else:
    assert entries=={key}
def read(n):
    return (root/allowed[n]).read_bytes()

# Exact tuple paths. A literal key containing punctuation never matches
# a nested path. Wildcard grouping is for the human index only.
counts = Counter()
review = {}
def inspect(n,v,kind):
    marked = set()
    def mark(label,*path):
        x = v
        for p in path:
            x=x[p]
        assert isinstance(x,str) and re.fullmatch('[0-9a-f]{64}',x)
        assert path not in marked
        marked.add(path)
        counts[label]+=1
    if kind!='report':
        # load already checked the complete canonical envelope.
        counts['envelope.sha256']+=1
    if kind in ('header','merge'):
        mark('driver','declaration','driver')
        for f in ('properties.csv','property-replicates.parquet'):
            mark('evidence','declaration','evidence',f)
        mark('lock','environment','lock')
    if kind=='merge':
        mark('projection','projection_sha256')
        for name in v['parts']:
            mark('part stamp','parts',name)
        assert isinstance(v['capture_sha256'],list)
        for i in range(3200):
            mark('capture_sha256','capture_sha256',i)
    if kind=='report':
        mark('records','records_sha256')
        for f in ('longitudinal_width_cells.csv','longitudinal_width_designs.csv'):
            mark('table','tables_sha256',f)
    if kind=='block':
        mark('part','part')
        c = v['capture']
        for field in ('warnings','fit_warnings'):
            assert isinstance(c[field],list)
            for i in range(len(c[field])):
                mark(field+'.message_sha256','capture',field,i,'message_sha256')
        if c['loss'] is None:
            counts['success']+=1
            mark('input','capture','input')
            assert isinstance(c['nodes'],list) and len(c['nodes'])==18
            for i in range(18):
                for f in ('mask','risk','weights','target','initial','targeted'):
                    mark('nodes.'+f,'capture','nodes',i,f)
            for phase in ('report','repeat'):
                roster = reference[phase]
                assert len(roster)==15
                assert sum(len(r['components']) for r in roster.values())==12
                for name,ref in roster.items():
                    base = ('capture','views',phase,name)
                    mark(phase+'.ic',*base,'numbers','ic')
                    for j in range(len(ref['components'])):
                        mark(phase+'.component.ic',*base,'components',j,'numbers','ic')
        else:
            counts['failure']+=1
            print('STOP recorded failure',n)
    def record(path,category,text):
        shape = tuple(None if type(k)==int else k for k in path)
        item = (kind,shape,category,text)
        if item not in review:
            review[item]=[n,path,0]
        review[item][2]+=1
    def walk(x,path=()):
        if isinstance(x,dict):
            for k,y in x.items():
                record(path,'key',k)
                walk(y,path+(k,))
        elif isinstance(x,list):
            for j,y in enumerate(x):
                walk(y,path+(j,))
        elif isinstance(x,str) and path not in marked:
            record(path,'text',x)
    walk(v)
    print(json.dumps([n,v],sort_keys=True),file=audit)
with open('private-inspection.txt','x',encoding='utf8') as audit:
    if batch:
        for part,ids in prefixes.items():
            stem = key+'/'+part+'/'
            header = stem+'part.json'
            h = load(read(header))
            assert h==dict(s,name=part,ids=groups[part])
            inspect(header,h,'header')
            stamp = digest(h)
            for i in ids:
                n=stem+f'{i:04d}.json.gz'
                v=load(gzip.decompress(read(n)))
                assert v['part']==stamp and v['index']==i and v['seed']==s['declaration']['seeds'][i]
                inspect(n,v,'block')
            print(part,len(ids),'of',len(groups[part]))
        ok=counts['success']
        assert counts['part']==ok+counts['failure']==sum(map(len,prefixes.values()))
        assert counts['input']==ok
        assert sum(v for k,v in counts.items() if k.startswith('nodes.'))==108*ok
        assert sum(v for k,v in counts.items() if k.endswith('.ic'))==54*ok
    elif key=='report.json':
        b=read(key)
        v=json.loads(b)
        assert b==encode(v)+b'\n' and v['version']==2
        assert v['draws']==1600 and v['required']==1592
        assert [x['index'] for x in v['ledger']]==list(range(1600))
        assert [x['seed'] for x in v['ledger']]==s['declaration']['seeds']
        assert v['proposal']['authorized'] is False
        print('blockers',v['blockers'])
        inspect(key,v,'report')
    else:
        v=load(read(key))
        assert v['declaration']==s['declaration'] and v['environment']==s['environment']
        assert len(v['capture_sha256'])==3200
        assert set(v['parts'])=={f'{p}-{side}-{i:04d}' for side in ('base','head')
            for p,k in [('smoke',1),('shard',6)] for i in range(1,k+1)}
        inspect(key,v,'merge')
with open('private-strings.txt','x',encoding='utf8') as listing:
    for item,example in review.items():
        print(json.dumps([item,example]),file=listing)
with open('private-counts.json','x',encoding='utf8') as listing:
    json.dump(counts,listing,sort_keys=True)
print('verified',key,len(entries))
"@ | python -I -
Pop-Location
~~~

Require the final verified line and all six parts on a live wave upload.
Use private-members.txt as the listing. On failure keep partially extracted
files private for reconciliation. Never stage a partial verification.
Absent parts are possible only for stopped recovery before header creation.
A loss stops dispatch. Keep its verified failure block for the row.
Discard no evidence. For historical receipts compare all six prefix
lengths and hashes separately. Require consistent cumulative ordering
of the whole batch. Stop on incomparable receipts. Ignore only a verified
stale subset or exact duplicate in recovery. Live identical final
receipts may confirm the already pushed bytes without an empty commit.

Record private-counts.json in the durable private receipt. The canonical
envelope verifier recomputes its SHA256. The other 64-character lowercase
hex checks validate form at exact declared paths only. Expect 18 × 6 node
digests, one input and 2 × (15 + 12) IC digests per successful capture.
The accepted smoke supplies the exact view names and component positions.
Keep all other keys and text, even hex strings elsewhere. Review every entry
in private-strings.txt, especially warnings, failure messages, paths and
unexpected keys. Each entry gives kind, path with null for array positions,
key or text, content, first file, exact example path and count. Resolve
every uncertainty against private-inspection.txt and the original bytes.
Apply smoke's free-text privacy review to every new value before publishing.
Hold uncertain files privately, never rewrite bytes. Use this bulk equivalent of smoke's staging guard after inspection.
Only the revalidated fresh extraction directory may be used. Check the
entire committed side against incoming paths before adding anything.
One Git invocation hashes all files unfiltered. Compare all staged bytes
and the exact index scope. Stop on a stale live receipt, unexpected
file, failed native command or changed overlap. Use smoke's REST fallback
on server-side commit_refs only. No inspection files enter Git.

~~~powershell
$src = Join-Path $dir 'verified'
Push-Location $ck
if (git status --porcelain) { throw 'Dirty checkpoint checkout' }
$scope = @(if ($key -clike 'wave-*') {
  foreach ($j in 1..6) { "$rel/shard-$($key.Substring(5))-$('{0:d4}' -f $j)" }
} else { "$rel/$key" })
$files = @(Get-ChildItem -LiteralPath $src -File -Recurse)
$paths = @($files | ForEach-Object { "$rel/" + [IO.Path]::GetRelativePath($src,$_.FullName).Replace('\','/') })
if (-not $paths.Count) { throw 'Empty receipt' }
Push-Location $src
$hashes = @($paths | ForEach-Object { $_.Substring($rel.Length+1) } | git hash-object --no-filters --stdin-paths)
Pop-Location
if ($hashes.Count -ne $paths.Count) { throw 'Missing hashes' }
$expected = @{}
for ($i=0; $i -lt $paths.Count; $i++) { $expected[$paths[$i]] = $hashes[$i] }
$existing = @{}
foreach ($line in (git ls-tree -r HEAD -- @scope)) {
  $mode,$type,$hash,$name = $line -split '\s+',4
  if ($mode -ne '100644' -or $expected[$name] -cne $hash) { throw 'Stale or divergent receipt' }
  $existing[$name] = $hash
}
for ($i=0; $i -lt $paths.Count; $i++) {
  $dest = $paths[$i]
  if ($existing.ContainsKey($dest)) { continue }
  if (Test-Path -LiteralPath $dest) { throw 'Unexpected existing file' }
  [IO.Directory]::CreateDirectory((Split-Path (Join-Path $ck $dest))) | Out-Null
  Copy-Item -LiteralPath $files[$i].FullName -Destination $dest
}
$paths | git add -f --sparse --pathspec-from-file=-
$index = @(git ls-files --stage -- @scope)
if ($index.Count -ne $paths.Count) { throw 'Staged inventory' }
foreach ($line in $index) {
  $mode,$hash,$stage,$name = $line -split '\s+',4
  if ($mode -ne '100644' -or $stage -ne '0' -or $expected[$name] -cne $hash) { throw 'Index mismatch' }
}
git status --ignored --short
if (git diff --cached --name-only) {
  git commit -m 'X316 preserve verified width census checkpoint'
  git push origin "HEAD:refs/heads/$branch"
}
$tip = git rev-parse HEAD
$remote = @(git ls-remote origin "refs/heads/$branch")
if ($remote.Count -ne 1 -or $remote[0] -cne "$tip`trefs/heads/$branch") { throw 'Remote mismatch' }
Pop-Location
~~~

Require complete 268 or 267 files including
header per part at completion. Require 3,212 files under the 12 shard
directories, then merge and report as two additional files. Check actual
Git blob lists against VM contents before releasing the worker.

After a current side batch has passed verification and the remote tip
matches, issue one acknowledgement from the private operator shell. Set `$liveReceipt` true only for an active transfer awaiting this exact
snapshot. Set it false for stopped, recovered or non-wave receipts. Never
acknowledge a stale, failed or uncertain receipt. Poll uploaded every second
on a dedicated private connection during dispatch using smoke's watch with
`sleep 1`. Do not wait for the two-minute human check to begin receipt processing.

~~~powershell
$tip = git -C $ck rev-parse HEAD
Write-X316Receipt $key 'verified' "$snapshot $sum $tip"
if ($key -clike 'wave-*' -and $liveReceipt -eq $true) {
  if ($sum -cnotmatch '^[0-9a-f]{64}$') { throw 'Archive digest' }
  gcloud @flags compute ssh $vm @ssh --command="cd x316-width && echo '$key $sum' > $snapshot.pending && mv $snapshot.pending $snapshot.ack"
}
~~~

## One merge and two report passes · assigned merge runner only

Poll these commands through completion using foreground two-minute checks
on the live shell call, preserving exit status. Do not send another command
while the preceding one is running. After both waves are fully pushed, use
the following for a fresh merge only. Do not point the driver at logs or
the operator's checkpoint tree.

~~~bash
source "$HOME/x316-width/env"
bash inspect complete
cd head
test ! -e "$O/merge.json"
.venv/bin/python -I "$D" merge --root "$O" --head "$H" --shards 6 >"$W/merge.log" 2>&1
test -z "$(git status --porcelain)"
cd "$W"
timeout -k 10s 600s bash save merge.json
~~~

Require the verified merge push before reduction. The merge reads exactly
14 parts and compares independent smoke captures, all 1,600 original ID
pairs and both sides in original order. On recovery never repeat an existing
merge. Verify the restored file as follows before any reduction.

~~~bash
source "$HOME/x316-width/env"
bash inspect merged
cd head
.venv/bin/python -I - <<'PY'
from pathlib import Path
import os,sys
sys.path.insert(0,str(Path.cwd()))
from tests.studies.curve_levels_replay import verified_draws
rows = verified_draws(Path(os.environ["O"]))
assert [r["index"] for r in rows]==list(range(1600))
PY
~~~

Use the module from the locked head cwd. The report is exclusive-create,
external to the merge root. A nonzero status with a complete adverse report
requires the same independent verification as a clean report. The diagnostic
proposal never authorizes a change. Preserve raw logs privately.

~~~bash
source "$HOME/x316-width/env"
cat >reduce <<'SH'
#!/bin/bash
source "$HOME/x316-width/env"
cd head
report="$W/report.json"
args=()
case "$1" in
  write) test ! -e "$report" ;;
  check) test -s "$report"; args=(--verify) ;;
  *) exit 2 ;;
esac
log=$(mktemp "$W/recount-$1-XXXXXXXX")
if .venv/bin/python -m tests.studies.curve_levels_recount "$O" "$report" "${args[@]}" >"$log" 2>&1
then rc=0; else rc=$?; fi
echo "$rc" >"$log.exit"
test -s "$report"
test -z "$(git status --porcelain)"
.venv/bin/python -I - "$report" "$log" "$rc" <<'PY'
import json,sys
from pathlib import Path
path,log,code = sys.argv[1:]
r = json.loads(Path(path).read_bytes())
assert [x["index"] for x in r["ledger"]]==list(range(1600))
assert r["proposal"]["authorized"] is False
if r["blockers"]:
    expected = "Stop registration and adaptive work: "+str(r["blockers"])
    assert code=="1" and Path(log).read_text().splitlines()[-1]==expected
    print("ADVERSE, hold registration and adaptive work")
else:
    assert code=="0"
print("recount exit",code)
PY
sha256sum "$report"
SH
~~~

Install the helper above on either path. For a new report only, require
a verified merge and no previous report or unresolved attempt. Skip this
entire block on restoration of a report.

~~~bash
source "$HOME/x316-width/env"
bash reduce write
# Persist the digest, original exit and exact blocker disposition privately now
timeout -k 10s 600s bash save report.json
~~~

After the report push compare the saved digest with the private original
receipt. For restoration require verified merge, complete report and the
original digest, exact blocker list and exit disposition. If the check
already passed verification (including a verified adverse outcome), retain
that receipt and skip dispatch. If the check is known pending, run it only
once. Uncertain status returns for review.

~~~bash
source "$HOME/x316-width/env"
bash reduce check
~~~

Require identical report digest, original and verification exit statuses
and exact blocker disposition. Each invocation verifies the full merged
census twice and compares the ordered projections, all views and both
historical CSVs. A traceback, missing or torn file, unexpected exit or drift
is an execution failure. Preserve privately and return for review. Never
overwrite or drop an adverse report. No rerun for a different outcome.

## Handoff

Send the row a single sanitized completion or failure report including
checkpoint SHA, both pins and smoke SHA, part counts, timing, resource
measurements, interruptions, checked hashes and both reduction dispositions.
The row reviews the complete ledger, original CSV reproduction (0 inside,
1,592 kept), raw former, empirical and live counts against 1,592 of 1,600,
losses, both terminal masks, constants, tail and failed IDs, exact floor
and open reasons, changed memberships, candidate pairs and cap domination.
Review the actual view differences, reverse projections and diagnostic
scope separately. Preserve all adverse evidence and route any conflict to
the coordinator and Eric under width-plan §4. Hold registration and
adaptive work on any blocker. A clean result still needs evidence review.

Apply smoke's deletion and disk verification on every exit path. Clean only
after verified pushes and receipt. Scratch: disposable VM ~/x316-width
including restored files, archives, logs, out, report and helpers, ~/wait_run.py
and tool caches. Operator temporary x316-width-census including the checkpoint
worktree, private inspections, sends and downloads. Keep unresolved evidence
private through handoff.
