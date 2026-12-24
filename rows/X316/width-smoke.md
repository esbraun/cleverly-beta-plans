# X316 historical width smoke · PRIORITY: fix study

**Draft only. No launch, reservation or study approval.** The row must freeze the
final library pin and repeat the guards below after clean implementation and
independent study-design reviews covering this exact smoke, driver and budget.
The coordinator supplies the reviewed plans SHA, assigns a private operator
and a separate Sol 6.2 medium run-only runner, and confirms the notebook is
still pending. No one else starts these jobs. Eric's X316 GCP-only placement
supersedes ordinary queue order. No local, hosted-session or CI fits, even tests.

One Spot c3d-standard-8, two hours including one for setup, transfers and
deletion. Allow up to two hours to a pushed result after operator availability.
USD 0.26 estimated maximum reservation at USD 0.13/hour, before storage and
transfer. No measured rate yet. The planning assumption of 5 CPU seconds per
fit gives 20 seconds for four fits alone. Measure here.
The [design](width-design.md) allows three later hours for a census
including serial verification, and two for recovery. That gives seven hours
or USD 0.91 overall. Neither later booking is authorized.
No statistical verdict from this run.

* Only G14.three_arm, point-treatment-survival, interval_calibration,
  three_arm_t3__correctly_specified, both_correct, n=2000. Full three-plan
  iterative fit with simultaneous off, difference arm2 vs arm0 at visit 3.
  Original indices 0 and 1 of 1600, separately in base then head. No pilot,
  shard phase, merge, reduction, registration, adaptive work or G17 study.
  The early-fit incident's root 3160503 remains excluded. No evidence edits.
* The runner owns VM commands, logs, snapshots and checks. The operator alone
  handles launch, transport, checkpoint pushes and deletion. The row interprets
  the report and handles plans PRs. Only a later assigned merge runner may merge
  a census. No code, seed, threshold, test or artifact changes, PR or rerun to
  change a result. Stop on a failed guard, test, unexpected loss or mismatch,
  preserve partials and report. Never let a failure trigger the next fit.
* Keep both sessions active through completion and verified cleanup. Never end
  a turn mid-run. Idle sessions can restart and kill jobs. Poll in the foreground
  every few minutes including during transfers. Keep all private settings, raw
  CLI output, logs, account details and cloud identifiers out of Git and reports.

## Operator · private PowerShell 7

From the clean reviewed plans worktree of the machine's one lean clone, use
Python 3.11+ with Pacific timezone data and the configured CLI. Stop on every
nonzero status. Confirm the assigned SHA is pushed, ownership, green main,
no overlapping attempt, monthly ledger, actual billing and stop signals.
Count all project VMs including starting ones, defer at three. Respect USD 50
shared Pacific-month cap, USD 40 stop, billing lag and month boundary. Never
override a refusal or launch directly. Inspect partial launches, disks and
reservations privately before returning unstarted work. No blind retries.
Use a **minimum 600000 ms** command timeout for Git transfers.

~~~powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$plans = (git rev-parse --show-toplevel)
$pin = (git rev-parse HEAD)
git fetch origin codex/x316-recount
git merge-base --is-ancestor $pin FETCH_HEAD
if ((git status --porcelain) -or $pin -ne $env:X316_ASSIGNED_PLANS_SHA) { throw 'Plans pin' }
if ((git rev-parse HEAD:tools/study_vm.py) -ne 'd5ef3a5d2e4d118f3723d4fc46775d70fb7b161e') { throw 'Launcher changed' }
$branch = 'codex/x316-width-smoke-ckpt'
$scratch = Join-Path ([IO.Path]::GetTempPath()) 'x316-width-smoke'
New-Item -ItemType Directory -Path $scratch
$ck = Join-Path $scratch 'checkpoint'
git worktree add -b $branch $ck $pin
git -C $ck sparse-checkout add 'rows/X316/**'
$rel = 'rows/X316/width-smoke'
$path = if ($env:TMLE_VM_SETTINGS) { $env:TMLE_VM_SETTINGS } else { "$HOME/.config/tmle-studies/settings.json" }
$c = Get-Content -Raw -LiteralPath $path | ConvertFrom-Json
$flags = @("--configuration=$($c.configuration)", "--project=$($c.project)")
$label = 'x316-width-smoke-a'
$vm = "study-$label-s1-of-1"
$ssh = @("--zone=$($c.zone)", '--tunnel-through-iap')
python tools/study_vm.py $label --hours 2
~~~

Require one available slot and a fresh label. Only on final assignment,
repeat the checks and run the following, one command at a time. Wait for
this VM's own ready marker before copying the public helper from the pinned
operator checkout. Never copy Git credentials or settings. Use the same
private connection for the following runner steps.

~~~powershell
python tools/study_vm.py $label --hours 2 --launch
gcloud @flags storage cat "$($c.artifacts)/$vm/ready.txt"
git -c core.autocrlf=false checkout-index --prefix="$($scratch.Replace('\','/'))/" tools/wait_run.py
gcloud @flags compute scp "$scratch/tools/wait_run.py" "${vm}:wait_run.py" @ssh
gcloud @flags compute ssh $vm @ssh
~~~

## Runner · VM only

Use Bash. Source this file at the start of every subsequent shell. Keep setup,
per-step, checkpoint and transfer wall times privately. Check time remaining
against the launch limit throughout. Start with an absent scratch directory.

~~~bash
set -euo pipefail
test -f /run/study-ready
test "$(git hash-object --no-filters "$HOME/wait_run.py")" = 6b10e60581009612e691f8bd7947d4425b544c7b
mkdir "$HOME/x316-width"
cat >"$HOME/x316-width/env" <<'ENV'
set -euo pipefail
test -f /run/study-ready
export W="$HOME/x316-width"
export O="$W/out" D="$W/head/tests/studies/curve_levels_replay.py"
export H=90b8de50d692fdd263cf3057e50ac70a12ca68d0
export B=db5a9683934db995ba3cf55a94ab8915f22b5108
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 MPLBACKEND=Agg
unset PYTHONPATH PYTHONHOME VIRTUAL_ENV UV_PROJECT_ENVIRONMENT PYTEST_ADDOPTS
cd "$W"
ENV
source "$HOME/x316-width/env"
nproc --all
test "$(nproc --all)" = 8
git clone --filter=blob:none --no-checkout --single-branch -b codex/x316-risks https://github.com/esbraun/cleverly-tmle.git head
git -C head merge-base --is-ancestor "$H" origin/codex/x316-risks
git -C head merge-base --is-ancestor "$B" "$H"
git -C head show "$H":.lean-checkout | git -C head sparse-checkout set --no-cone --stdin
git -C head checkout --detach "$H"
git -C head worktree add --detach --no-checkout "$W/base" "$B"
for side in base head; do (
  cd "$W/$side"
  pin=$B
  if [[ $side == head ]]; then pin=$H; fi
  git show "$pin":.lean-checkout | git sparse-checkout set --no-cone --stdin
  git checkout --detach "$pin"
  git sparse-checkout add 'tests/canonical/point_survival/**'
  test "$(git rev-parse HEAD)" = "$pin"
  test "$(git hash-object uv.lock)" = c0880495278283ff6457f1d18f749c157bb9e9e4
  git ls-files --eol tests/canonical/point_survival/properties.csv | grep 'w/lf'
  test -s tests/canonical/point_survival/property-replicates.parquet
  uv sync --locked --python 3.13 --extra dev
  .venv/bin/python -I -c 'import cleverly,pathlib,sys; assert sys.version_info[:2]==(3,13) and pathlib.Path(cleverly.__file__).resolve().is_relative_to(pathlib.Path.cwd()/"src")'
  test -z "$(git status --porcelain)"
); done
test "$(git hash-object "$D")" = f4a84c4c749fa744c0e99c73dbddbbeedeb3f157
mkdir "$O"
~~~

Only point_survival needs excluded data. Other inventory reads use the lean
performance and property summaries. Each side uses its own cwd and interpreter
with the **same absolute head script**. Keep outputs on this same filesystem
for atomic hard links. Never put logs, timing records or archives in out.

## Runner · checkpoint and polling commands

Create these scratch helpers once. The snapshot includes only complete,
atomically published files. Take a stable prefix in order, never the runner's
temporary staging area. The wait helper uploads only, since its subprocess
timeout is too short for Git. The operator pushes each snapshot separately.

~~~bash
source "$HOME/x316-width/env"
cat >snapshot <<'SH'
#!/bin/bash
source "$HOME/x316-width/env"
stage=$(mktemp -d "$W/snap-XXXXXXXX")
snapshot=$(basename "$stage")
for side in base head; do
  part=smoke-$side-0001
  test -f "$O/$part/part.json" || continue
  mkdir "$stage/$part"
  for f in part.json 0000.json.gz 0001.json.gz; do
    test -f "$O/$part/$f" || break
    test ! -L "$O/$part/$f"
    cp "$O/$part/$f" "$stage/$part/"
  done
done
test -d "$stage/smoke-base-0001" || exit 0
bucket=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
dest="$bucket/$(hostname -s)/$snapshot"
tar -C "$stage" -czf "$snapshot.tgz" .
sha256sum "$snapshot.tgz" > "$snapshot.sha256"
gcloud storage cp "$snapshot.tgz" "$snapshot.sha256" "$dest/" --if-generation-match=0
echo "$snapshot" >> "$W/uploaded"
SH
cat >measure.py <<'PY'
import resource, subprocess, sys, time
start = time.monotonic()
result = subprocess.run(sys.argv[1:])
usage = resource.getrusage(resource.RUSAGE_CHILDREN)
print("seconds cpu_seconds peak_KiB status", time.monotonic()-start,
      usage.ru_utime+usage.ru_stime, usage.ru_maxrss, result.returncode)
sys.exit(result.returncode)
PY
cat >step <<'SH'
#!/bin/bash
source "$HOME/x316-width/env"
case "$1" in
  checks) cd head
    set -- .venv/bin/python -m pytest -q tests/unit/test_curve_levels_{masks,columns,replay,recount}.py ;;
  base|head) side=$1
    shift
    cd "$side"
    set -- .venv/bin/python -I "$D" smoke --root "$O" --head "$H" --shards 6 --index 1 --side "$side" "$@" ;;
  notebook) cd head
    test -f reviews/notebook-review/probes/discharge-to-readmission/probe.log
    git ls-files --eol docs/examples/discharge-to-readmission.ipynb | grep 'w/lf'
    set -- .venv/bin/python -m pytest -q tests/unit/test_documentation_runtime.py -k discharge -m slow ;;
  *) exit 2 ;;
esac
.venv/bin/python "$W/measure.py" "$@"
test -z "$(git status --porcelain)"
touch "$donefile"
SH
cat >start <<'SH'
#!/bin/bash
source "$HOME/x316-width/env"
job=$(mktemp -d "$W/$1-XXXXXXXX")
export donefile="$job/done"
nohup bash "$W/step" "$@" >"$job/log" 2>&1 </dev/null &
echo "$!" >"$job/pid"
echo "$job" >"$W/current"
SH
cat >poll <<'SH'
#!/bin/bash
source "$HOME/x316-width/env"
job=$(cat current)
ck=()
case "$(basename "$job")" in
  base-*|head-*) ck=(--checkpoint-cmd "bash $W/snapshot" --checkpoint-every 15) ;;
esac
exec head/.venv/bin/python "$HOME/wait_run.py" --pid "$(cat "$job/pid")" \
  --log "$job/log" --done-file "$job/done" --progress-cmd "du -sb $O" \
  "${ck[@]}" --poll-seconds 60 --max-minutes "${MINUTES:-50}"
SH
~~~

Start **one** line at a time, polling through completion and applying all
checks and transfers below before the next line. Use foreground
`source "$HOME/x316-width/env" && bash poll` with timeout 3300000 ms,
checking the live call and uploaded list every two minutes. If refused or
paused, use `MINUTES=9 bash poll` after sourcing, timeout 600000 ms, and
report the fallback. Status 0 means poll again, 10 requires the done file
and clean log exit, 11 means stopped and 12 means checkpoint failure.
Inspect the log privately and check the reported checkpoint status even
on 10. No stdout pipes. If upload failed, check existing objects and use
`time bash snapshot` manually for a new label. No fit retry.

~~~bash
source "$HOME/x316-width/env" && bash start checks
source "$HOME/x316-width/env" && bash start base
source "$HOME/x316-width/env" && bash start head
~~~

Require every named test file to run and pass with no skips. Require two
ordered prints per fresh side. After each side, including base before head,
verify the prefix below, download and push. Preserve failures before stopping.
For each new entry in uploaded, start transfer immediately, at least hourly
and after each part. Compare elapsed and projected finish at first checkpoint.
If more than 50% late or expiry threatens, secure partials and return for
re-estimation before new work. Time validation and measure bytes.

~~~bash
source "$HOME/x316-width/env"
cd head
time .venv/bin/python -I - <<'PY'
from pathlib import Path
import os, sys
sys.path.insert(0, str(Path.cwd()))
from tests.studies import curve_levels_replay as r
root = Path(os.environ["O"])
names = sorted(d.name for d in root.iterdir())
assert names in [["smoke-base-0001"], ["smoke-base-0001","smoke-head-0001"]]
rows = r._evidence(Path.cwd())
env = None
pairs = []
for name in names:
    p = root/name
    r._inventory(p, range(2), complete=True)
    h = r._load(p/"part.json")
    env = env or h["environment"]
    assert h == dict(name=name, declaration=r._declaration(os.environ["H"],6),
                     ids=[0,1], environment=env)
    pairs.append([r._block(p,i,r._digest(r._json(h)),rows[i]) for i in range(2)])
if len(pairs)==2:
    for a,b in zip(*pairs, strict=True):
        r._pair(a,b)
        r._project(a)
        r._project(b)
print(len(pairs), "complete sides")
PY
du -sb "$O"/smoke-*
~~~

Require one side after base, two after head. Once both are verified and
pushed, only if assigned, still outstanding and at least 60 minutes remain,
run `source "$HOME/x316-width/env" && bash start notebook` with the same
polling. Require one selected slow discharge pass, clean tree, both callbacks
and all refits. Otherwise report pending. No second VM or duplicate check.

## Operator · one fresh directory per snapshot

Use the private operator session above. Set `$snapshot` to the next exact
relative label from uploaded. Check the checksum and inspect names before
reading anything. This independent verifier uses only the standard library.
It extracts only named regular files, checks each envelope over canonical
bytes, binds blocks to their header and checks both prefixes. Never accept
a failed or partial checkpoint as a completed smoke.

~~~powershell
if ($snapshot -cnotmatch '^snap-[A-Za-z0-9]{8}$') { throw 'Bad label' }
$dir = Join-Path $scratch "$label-$snapshot"
New-Item -ItemType Directory -Path $dir
Push-Location $dir
gcloud @flags storage cp "$($c.artifacts)/$vm/$snapshot/*" .
$sum = ((Get-Content "$snapshot.sha256" -Raw) -split '\s+')[0]
if ((Get-FileHash "$snapshot.tgz" -Algorithm SHA256).Hash -ne $sum) { throw 'Bad archive' }
tar -tzf "$snapshot.tgz"
@"
import gzip, hashlib, json, pathlib, tarfile
def encode(v):
    return json.dumps(v, sort_keys=True, separators=(',',':'), allow_nan=False).encode()
def digest(v):
    return hashlib.sha256(encode(v)).hexdigest()
sides = ['smoke-base-0001','smoke-head-0001']
files = ['part.json','0000.json.gz','0001.json.gz']
allowed = [s+'/'+f for s in sides for f in files]
data = {}
with tarfile.open('$snapshot.tgz') as tar:
    for m in tar:
        n = m.name.removeprefix('./')
        if m.isdir() and n in ['.', '', *sides]:
            continue
        assert m.isfile() and n in allowed and n not in data
        data[n] = tar.extractfile(m).read()
assert data and sorted(data)==sorted(allowed[:len(data)])
values = {}
for n,b in data.items():
    raw = gzip.decompress(b) if n.endswith('.gz') else b
    v = json.loads(raw)['value']
    assert raw == encode(dict(value=v,sha256=digest(v)))
    values[n] = v
first = values[allowed[0]]
d = first['declaration']
assert d['head']=='90b8de50d692fdd263cf3057e50ac70a12ca68d0'
assert d['base']=='db5a9683934db995ba3cf55a94ab8915f22b5108'
assert d['shards']==6 and d['smoke']==[0,1]
for n,v in values.items():
    side,file = n.split('/')
    h = values[side+'/part.json']
    assert h==dict(first,name=side) and h['ids']==[0,1]
    if file!='part.json':
        i = int(file[:4])
        assert v['index']==i and v['seed']==d['seeds'][i] and v['part']==digest(h)
        print(n, 'loss', v['capture']['loss'] is not None)
for n,b in data.items():
    path = pathlib.Path('verified',n)
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:
        f.write(b)
pathlib.Path('private-inspection.txt').write_text(json.dumps(values,indent=2),encoding='utf8')
print(len(data), 'verified files')
"@ | python -I -
Pop-Location
~~~

Keep inspection private. Review every free-text field, especially warnings,
errors and paths, before **any** publication. If sensitive or uncertain,
hold privately and stop for the row. Never redact or rewrite hashed material.
Require three verified files for completed base and six for completed head,
zero losses and corresponding VM checks before accepting. Retain a safe
failure block on the checkpoint branch as a failure. Stage only new files,
never overwrite a prefix. Check Git's stored bytes, including LF, before push.

~~~powershell
Push-Location $ck
if (git status --porcelain) { throw 'Dirty checkpoint checkout' }
$src = Join-Path $dir 'verified'
foreach ($f in Get-ChildItem -File -Recurse -LiteralPath $src) {
  $dest = "$rel/" + [IO.Path]::GetRelativePath($src,$f.FullName).Replace('\','/')
  $hash = git hash-object --no-filters $f.FullName
  if (Test-Path -LiteralPath $dest) {
    if ((git hash-object --no-filters $dest) -ne $hash) { throw 'Prefix changed' }
  } else {
    [IO.Directory]::CreateDirectory((Split-Path (Join-Path $ck $dest))) | Out-Null
    Copy-Item -LiteralPath $f.FullName -Destination $dest
    git add -f --sparse -- $dest
  }
  if ((git rev-parse ":$dest") -ne $hash) { throw 'Staged bytes changed' }
}
git status --ignored --short
if (git diff --cached --name-only) {
  git commit -m 'X316 preserve verified historical smoke prefix'
  git push origin "HEAD:refs/heads/$branch"
}
if (((git ls-remote origin "refs/heads/$branch") -split '\s+')[0] -ne (git rev-parse HEAD)) { throw 'Remote mismatch' }
Pop-Location
~~~

On server-side commit_refs rejection only, use authenticated operator REST Git
data API under repos/esbraun/cleverly-beta-plans/git. Read the remote ref and
require the expected parent. POST blobs from the verified bytes in base64,
POST trees over the parent tree with only these paths, POST commits with
that parent, then PATCH refs/heads/$branch without force (POST refs if new).
Verify exact tree and remote SHA and continue from that pushed commit in a
clean worktree. No force, credentials on VM, PR or unrelated changes.

## Recovery, handoff and cleanup

On disconnect inspect the same worker, current PID, logs, done file, uploaded
list, output and remote before doing anything else. Reattach to a live process.
For preemption record lost time, last verified prefix and exact open step.
Only on a new assignment after checking ledger, old VM and disk, use a fresh
label x316-width-smoke-b, identical reviewed environment, operator checkpoint
branch and pins. No fallback, automatic relaunch or re-use of an old label.
After two preemptions return for replanning. Restore from the latest verified
private snapshot or the matching checkpoint commit. On a replacement with
empty out and setup complete, use the operator's verified checkout as follows.

~~~powershell
git -C $ck status --short
git -C $ck ls-tree -r HEAD -- $rel
gcloud @flags compute scp --recurse "$ck/$rel/smoke-base-0001" "${vm}:x316-width/out/" @ssh
# Only when present in the verified prefix
gcloud @flags compute scp --recurse "$ck/$rel/smoke-head-0001" "${vm}:x316-width/out/" @ssh
~~~

Check clean checkout, remote SHA, re-hash all restored files against the listed
Git blobs (`git hash-object --no-filters` on the VM), and recheck evidence and
pairing for complete parts. Never resume a failed block. Only for an interrupted
valid prefix, run `source "$HOME/x316-width/env" && bash start base --resume`
or the corresponding `bash start head --resume`, then poll as above. The driver
checks provenance and all published blocks before missing indices. Require
prints only for missing indices. For an absent part use its original command.
No empty header reconstruction, duplicate fit, repeated passed check or
automatic restart of an interrupted atomic test. Time from interruption
through verification and first new block if recovery occurred. Otherwise
report recovery unmeasured and time the ordinary verification separately.

Delete this worker promptly after its last assigned step and verified backup,
even on failure. Verify this instance and its disk are absent privately.

~~~powershell
gcloud @flags compute instances delete $vm --zone=$($c.zone)
gcloud @flags compute instances list
gcloud @flags compute disks list
~~~

Send one sanitized completion or failure report to the row. Give both pins,
test counts and notebook disposition, observed IDs, exit states, loss or
pairing failures, checkpoint branch and SHA, relative labels, cleanup and
any remaining job. Include setup, wall and CPU seconds by side, peak KiB,
bytes per part, snapshot, transfer, validation, Git push and recovery times.
Report per-side throughput as 7200 divided by fresh side wall seconds in
fits/hour including startup, no extrapolation from a resumed log. For the
row's later budget, six serial processes per side means six concurrent
one-thread shards in each of two successive waves, 267 draws at most per
process. Check six times peak memory plus overhead against 32 GiB, projected
disk against 40 GB and allow for contention, joins, merge, upload and setup.
The row must review sizing before any census. No evidence or label decision.

Scratch: VM ~/x316-width, ~/wait_run.py and disposable tool caches, operator
temporary directory x316-width-smoke including checkpoint worktree, downloads
and private inspection copies. After verified push and receipt check ignored
files and remote HEAD, remove the clean checkpoint worktree with
`git worktree remove $ck` from plans and delete only the verified scratch
directory. Keep unresolved private evidence secure until handed off.
