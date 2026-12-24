# X316 paired width census · PRIORITY: fix study · draft mechanics only

**No transfer, reservation, run or approval.** This is a supplement to
[smoke](width-smoke.md), [design](width-design.md) and [width plan](width-plan.md)
at plans `d088daa93bf8`. The following fields must be filled and reviewed
before the coordinator can assign a separate census.

| Outstanding | Required before assignment |
| --- | --- |
| Smoke | Accepted checkpoint SHA **pending**, two complete paired parts, exact Python patch and environment, test outcomes and review |
| Measurements | **Pending** fresh side rates, setup, peak RSS, disk, push and restore times, checkpoint traffic, merge and two reduction passes, contention and interruption allowance |
| Reservation | **Pending** final whole hours, cost including recovery, current billing, queue and cap check. Size for two successive waves each paced by its slowest index, plus serial work and setup/upload. No default hours. |
| Full decision | **Pending** independent review, explicit go decision, assigned plans main SHA, operator, run-only runner and merge owner. No launch from this draft. |

One GCP Spot VM only. One assigned Sol 6.2 medium runner owns its six
serial processes per wave, recovery, and the single merge and reduction.
The private operator owns launch, transfer, verification, Git and deletion.
The row owns interpretation, evidence review and any PR. No local or hosted
fits, tests, pilot, repeat smoke, seed changes, registration, support edits,
or reruns to change a result. Preserve every failure. Stop dependent work on
any error. Never end a turn mid-run. Keep both sessions active with foreground
polling every two minutes through verified backup and cleanup. Checkpoint at
least every 15 minutes and after each part. Idle sessions can restart.

## Placement and inputs

Apply smoke's Operator preflight, limits, 7.4+ native error handling, helper
checks, bounded boot wait, IAP and private cleanup unchanged except for the
following substitutions. Use `codex/x316-width-census-ckpt` for the **plans**
checkpoint branch, `rows/X316/width-census` for $rel, temporary folder
`x316-width-census`, fresh label `x316-width-census-a` (next assigned attempt
`x316-width-census-b`). Replace both hour arguments with the eventual approved
integer. Only one launcher instance, without launcher shard flags. Recheck
three-VM project limit, Spot capacity, Pacific month, USD 40 stop and USD 50
cap before any wave. Never bypass a refusal. Require at least 600000 ms per
Git transfer. The operator uses only a separate, clean checkpoint worktree
of the one lean plans clone. No credentials, raw logs, private identifiers
or CLI output in either repository or any report.

After assignment, **before booking**, pin the accepted smoke and validate
its tree on the operator. Use the reviewed 40-character SHA in the assignment,
never a floating branch tip. Keep the original smoke on its own branch.

~~~powershell
$smoke = $env:X316_ACCEPTED_SMOKE_SHA
if ($smoke -cnotmatch '^[0-9a-f]{40}$') { throw 'Missing accepted smoke' }
git fetch origin refs/heads/codex/x316-width-smoke-ckpt
git merge-base --is-ancestor $smoke FETCH_HEAD
$source = 'rows/X316/width-smoke'
$expected = foreach ($side in 'base','head') {
  foreach ($file in 'part.json','0000.json.gz','0001.json.gz') { "smoke-$side-0001/$file" }
}
$actual = git ls-tree -r --name-only "${smoke}:$source"
if (Compare-Object -CaseSensitive $expected $actual) { throw 'Smoke inventory' }
git ls-tree -r "${smoke}:$source"
~~~

On the disposable VM use smoke's Runner VM setup in full, including the
two locked lean trees and canonical point_survival inputs, absolute head
driver, all five caps, readiness, clean and pushed checks. Specify the
accepted exact 3.13 patch instead of floating 3.13 for both syncs.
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
order with the census verifier and smoke's committed-subset guard before
replacement. No repeat of a completed step. Missing exit or uncertain
state goes to the row. Check the resulting remote tip before restoring. Run `bash inspect base` if only base has begun, `bash inspect head`
once head exists, `bash inspect complete` before first merge or
`bash inspect merged` for a restored merge. A completed side is never started
again. If interrupted between mkdir and part.json, preserve the empty
directory privately for inspection and restore only published headers and
blocks to the new VM. Never resume a recorded error. Do not delete, edit
or fill a bad file. After two preemptions stop for replanning.

## Snapshots and serial dispatch within each process

Only snapshot immutable files. Upload each changed shard's entire ordered
prefix separately. Keep the archive, transport checksums and logs outside out.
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
  shard-*)
    src="$O/$key"
    test -f "$src/part.json" || exit 0
    mkdir "$stage/$key"
    cp "$src/part.json" "$stage/$key/"
    count=0
    for ((i=10#${key: -4}-1; i<1600; i+=6)); do
      printf -v f '%04d.json.gz' "$i"
      test -f "$src/$f" || break
      test ! -L "$src/$f"
      cp "$src/$f" "$stage/$key/"
      count=$((count+1))
    done
    if [[ -f "$W/$key.sent" && $(cat "$W/$key.sent") == "$count" ]]; then
      rm -- "$stage/$key/"*
      rmdir "$stage/$key" "$stage"
      exit 0
    fi ;;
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
if [[ $key == shard-* && ${2:-live} == live ]]; then
  until test -f "$W/$snapshot.ack"; do sleep 1; done
  grep -Fxq "$key $(sha256sum "$snapshot.tgz" | cut -d' ' -f1)" "$W/$snapshot.ack"
fi
if [[ $key == shard-* && ${2:-live} == live ]]; then echo "$count" > "$W/$key.sent"; fi
SH
cat >wave.py <<'PY'
import os, signal, subprocess, sys, time
from pathlib import Path
w = Path(os.environ["W"])
out = Path(os.environ["O"])
run = Path(sys.argv[1])
side = sys.argv[2]
clock = time.monotonic
period = 390
headroom = int(os.environ["X316_ACK_SECONDS"])
assert side in ("base","head") and 1 <= headroom <= 389
groups = {}
jobs = {}
copies = {}
deadlines = {}
finished = set()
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
        deadlines[key] = start + period
    while jobs or copies or finished:
        if requested or (run/"STOP").exists():
            raise RuntimeError("external stop")
        for key,p in list(jobs.items()):
            if check(key,p):
                del jobs[key]
                finished.add(key)
        for key,(p,end,final) in list(copies.items()):
            if clock() >= end:
                raise TimeoutError(key)
            if check("save-"+key,p):
                del copies[key]
                if final:
                    finished.remove(key)
        for key in list(jobs)+list(finished):
            due = deadlines[key]
            if key in copies:
                continue
            final = key in finished
            if final or clock() >= due:
                if not (out/key/"part.json").is_file():
                    raise RuntimeError("missing header")
                end = min(clock(),due)+headroom
                if clock() >= end:
                    raise TimeoutError(key)
                p = launch("save-"+key,["bash","save",key],w)
                copies[key] = (p,end,final)
                deadlines[key] = due + period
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

The pins and commands are unchanged. Start the driver directly in a new
session per index, without the smoke measurement wrapper. Record each
PID as its session and process group ID. Record transfer groups likewise.
Set `X316_ACK_SECONDS` in the VM env **only after** review of measured
worst-case staging, upload, detection, all six queued operator checks, pushes
and acknowledgements including margin. Require this bound to fit within
390 seconds (use 389 or less including polling slack). No default. The
first independent per-part deadline is 390 seconds from launch plus that
allowance. Advance by 390 seconds from the original schedule regardless of
upload duration. An immediate final save follows completion, even if it
must first finish the prior in-flight save. With acknowledged unchanged
prefixes skipped, the maximum planned gap from new data to confirmation
is under 900 seconds. Include concurrent transfer CPU, disk and network
in sizing. If infeasible, stop for replanning before launch. Use bounded
operator transfers, with Git timeout at least 600000 ms. If a transfer
might miss its earlier acknowledgement deadline, signal STOP immediately
while reconciling the transfer. Never assume an aborted request did not land.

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
cat "$run/groups" "$run/exits"
ps -eo pid,ppid,pgid,sid,stat,args
# Only after private inspection confirms no surviving writers
for part in "$O"/shard-*; do
  test -f "$part/part.json" || continue
  timeout -k 10s 120s bash save "$(basename "$part")" stopped || echo 'Inspect backup failure privately'
done
~~~

Launch one line only after all predecessor checks and pushes. Use the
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
directory download through the checksum and tar listing. Replace its
smoke-only extraction code with this **operator-side standard-library**
check. Never import study code or execute a fit on the operator. The
trusted smoke header comes from the pinned Git object. Require this same
check on transfer after preemption. Use the recorded branch SHA for
successor handoff. Keep a private log of completed pushes and relative
snapshot names in durable private receipts along with actual step statuses
and hashes as required by smoke.

~~~powershell
if ($key -cnotmatch '^(shard-(base|head)-000[1-6]|merge\.json|report\.json)$') { throw 'Unexpected key' }
@"
import gzip, hashlib, json, pathlib, subprocess, tarfile
def encode(v):
    return json.dumps(v, sort_keys=True, separators=(',',':'), allow_nan=False).encode()
def digest(v):
    return hashlib.sha256(encode(v)).hexdigest()
def load(b):
    v = json.loads(b)['value']
    assert b==encode(dict(value=v,sha256=digest(v)))
    return v
s = load(subprocess.check_output(['git','-C',r'$plans','show',
    '${smoke}:${source}/smoke-base-0001/part.json']))
key = '$key'
shard = key.startswith('shard-')
if shard:
    ids = list(range(int(key[-4:])-1,1600,6))
    allowed = [key+'/part.json']+[f'{key}/{i:04d}.json.gz' for i in ids]
else:
    allowed = [key]
data = {}
with tarfile.open('$snapshot.tgz') as tar:
    for m in tar:
        n = m.name.removeprefix('./')
        if m.isdir() and (n in ('.','') or (shard and n==key)):
            continue
        assert m.isfile() and n in allowed and n not in data
        data[n] = tar.extractfile(m).read()
assert data and set(data)==set(allowed[:len(data)])
values = {}
for n in allowed[:len(data)]:
    b = data[n]
    if n=='report.json':
        v = json.loads(b)
        assert b==encode(v)+b'\n' and v['version']==2
        assert v['draws']==1600 and v['required']==1592
        assert [x['index'] for x in v['ledger']]==list(range(1600))
        assert [x['seed'] for x in v['ledger']]==s['declaration']['seeds']
        assert v['proposal']['authorized'] is False
        print('blockers',v['blockers'])
    elif n=='merge.json':
        v = load(b)
        assert v['declaration']==s['declaration'] and v['environment']==s['environment']
        assert len(v['capture_sha256'])==3200
        assert set(v['parts'])=={f'{p}-{side}-{i:04d}' for side in ('base','head')
            for p,k in [('smoke',1),('shard',6)] for i in range(1,k+1)}
    elif n.endswith('part.json'):
        v = load(b)
        assert v==dict(s,name=key,ids=ids)
        stamp = digest(v)
    else:
        v = load(gzip.decompress(b))
        i = int(n.split('/')[1][:4])
        assert v['part']==stamp and v['index']==i and v['seed']==s['declaration']['seeds'][i]
        if v['capture']['loss'] is not None:
            print('STOP recorded failure',i)
    values[n]=v
for n,b in data.items():
    path = pathlib.Path('verified',n)
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:
        f.write(b)
pathlib.Path('private-inspection.txt').write_text(json.dumps(values,indent=2),encoding='utf8')
print(key,len(data),'of',len(allowed))
"@ | python -I -
Pop-Location
~~~

Apply smoke's free-text privacy review to every new value before publishing.
Hold uncertain files privately, never rewrite bytes. Before staging require smoke's explicit committed-subset
guard on $rel/$key including all previous paths and Git hashes. A shorter
live receipt triggers reconciliation, never a successful empty push. Record
historical stale receipts separately. Use smoke's Git staging, immutable-prefix,
remote verification and REST fallback steps with
the census branch, $rel and commit title `X316 preserve verified width census
checkpoint`. Never commit inspection copies, logs, checksums, archives or
duplicated smoke inputs. Prior identical files can be skipped only after
matching hashes. Reject regression or divergence. Preserve any sanitized
failure, stop and report. Require complete 268 or 267 files including
header per part at completion. Require 3,212 files under the 12 shard
directories, then merge and report as two additional files. Check actual
Git blob lists against VM contents before releasing the worker.

After a current shard prefix has passed verification and the remote tip
matches, issue one acknowledgement from the private operator shell. Never
acknowledge a stale, failed or uncertain receipt. Poll uploaded every second
on a dedicated private connection during dispatch. Do not wait for the
two-minute human check to begin receipt processing.

~~~powershell
$tip = git -C $ck rev-parse HEAD
Write-X316Receipt $key 'verified' "$snapshot $sum $tip"
if ($key -clike 'shard-*') {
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
bash save merge.json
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
bash save report.json
~~~

After the report checkpoint push, or following restoration of a verified
complete report and merge, run the check only.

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
