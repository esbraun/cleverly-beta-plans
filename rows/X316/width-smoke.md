# X316 historical width smoke · PRIORITY: fix study

Use only with the coordinator's explicit assignment, after clean reviews,
fresh preview, fleet check and verification of ownership and no hold on
plans main. The launcher at 2a2711b903de now checks the live row as well.
Use the assigned Sol 6.2 medium run-only operator. Attempts a and b
never started. For the next assignment use label x316-width-smoke-c.
Retain the private receipts and the original empty checkpoint worktree.
Verify it is clean at 57f490bfa0a8 with no remote checkpoint and fast-forward
it to the assigned plans main commit before the preflight. Stop on divergence.
The G51 notebook is **not assigned** pending independent-plan-review.md
finding 2. Skip its optional command. No one else starts these jobs. Eric's X316 GCP-only placement
supersedes ordinary queue order. No local, hosted-session or CI fits, even tests.

One Spot c3d-standard-8, two hours including one for setup, transfers and
deletion. Allow up to two hours to a pushed result after operator availability.
USD 0.26 estimated maximum reservation at USD 0.13/hour, before storage and
transfer. No measured rate yet. The planning assumption of 5 CPU seconds per
fit gives 20 seconds for four fits alone. Measure here.
The [design](width-design.md) at plans `33ea354437cd` allows three later hours for a census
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

## Operator · private PowerShell 7.4+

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
if ($PSVersionTable.PSVersion -lt [version]'7.4') { throw 'Need PowerShell 7.4+' }
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$plans = (git rev-parse --show-toplevel)
$pin = (git rev-parse HEAD)
git fetch origin refs/heads/main:refs/remotes/origin/main
git merge-base --is-ancestor $pin origin/main
if ((git rev-parse HEAD:rows/X316/width-design.md) -ne '4570240eb56af5ef3ed31c6c91d11fa508293b59') { throw 'Design changed' }
if ((git status --porcelain) -or $pin -ne $env:X316_ASSIGNED_PLANS_SHA) { throw 'Plans pin' }
if ((git rev-parse HEAD:tools/study_vm.py) -ne '7baf4e4aa671c6d42967e4a0e637c6c6109a713d') { throw 'Launcher changed' }
$branch = 'codex/x316-width-smoke-ckpt'
$scratch = Join-Path ([IO.Path]::GetTempPath()) 'x316-width-smoke'
$ck = Join-Path $scratch 'checkpoint'
$remote = git ls-remote origin "refs/heads/$branch"
if ($remote) {
  git fetch origin "refs/heads/$branch"
  $tip = git rev-parse FETCH_HEAD
  git merge-base --is-ancestor $pin $tip
  if (-not (Test-Path -LiteralPath $ck)) {
    if (-not (Test-Path -LiteralPath $scratch)) { New-Item -ItemType Directory -Path $scratch }
    git worktree add --detach $ck $tip
  }
  if ((git -C $ck rev-parse HEAD) -ne $tip) { throw 'Checkpoint divergence' }
} else {
  if (-not (Test-Path -LiteralPath $scratch)) { New-Item -ItemType Directory -Path $scratch }
  if (-not (Test-Path -LiteralPath $ck)) { git worktree add -b $branch $ck $pin }
  if ((git -C $ck rev-parse HEAD) -ne $pin) { throw 'Inspect unpublished work' }
}
if ((git -C $ck status --porcelain) -or
    (Resolve-Path (git -C $ck rev-parse --show-toplevel)).Path -ne (Resolve-Path $ck).Path) { throw 'Inspect checkpoint tree' }
git -C $ck sparse-checkout add 'rows/X316/**'
$rel = 'rows/X316/width-smoke'
$path = if ($env:TMLE_VM_SETTINGS) { $env:TMLE_VM_SETTINGS } else { "$HOME/.config/tmle-studies/settings.json" }
$c = Get-Content -Raw -LiteralPath $path | ConvertFrom-Json
$flags = @("--configuration=$($c.configuration)", "--project=$($c.project)")
$label = 'x316-width-smoke-c'
$vm = "study-$label-s1-of-1"
$ssh = @("--zone=$($c.zone)", '--tunnel-through-iap')
python tools/study_vm.py $label --hours 2
~~~

Use the assigned **post-squash main SHA**. On restart repeat the preflight
with the original assigned label through the SSH flags only. Inspect any
unpublished work or remote divergence privately before proceeding. Reconnect
to an existing instance without previewing or launching. A replacement needs
a new assignment and label. From launch onward any failure, including a
terminating native error, goes directly to private instance, reservation,
disk and backup inspection and the cleanup section. Never abandon a live VM.

## Private operator receipts · both briefs

Before launch initialize an append-only log in approved durable private
operator storage outside both repositories and disposable scratch. Set
X316_PRIVATE_RECEIPTS to its protected file path. Use the existing file
after restart. Keep one assigned operator as writer.

~~~powershell
function Write-X316Receipt([string]$step,[string]$state,[string]$detail) {
  if (-not $env:X316_PRIVATE_RECEIPTS) { throw 'No durable receipt path' }
  $record = [ordered]@{ time=[DateTime]::UtcNow.ToString('o'); attempt=$label
    branch=$branch; pin=$pin; step=$step; state=$state; detail=$detail }
  ($record | ConvertTo-Json -Compress) | Add-Content -Encoding utf8 -LiteralPath $env:X316_PRIVATE_RECEIPTS
}
Write-X316Receipt 'assignment' 'opened' $pin
~~~

Install and call this **before** the launch block. Before every step record
its identity and started state. At exit immediately record actual exit status,
completion or interruption, failures, verification and step-specific digests
before advancing. Record snapshot label, key, archive hash, block inventory,
verified remote commit and receipt time after each push. For census include
every process disposition, merge digest and exit, original report SHA256,
exact exit and blocker list, and separately the check digest and disposition.
Use the runner's observed status, never a guess from files. Missing status,
lost durable storage or inconsistent records block dependent work. Retain
records through handoff privately. No object names or logs in either repo.

Require one available slot and a fresh label. Only on final assignment,
repeat the checks and run the following, one command at a time. Wait for
this VM's own ready marker before copying the public helper from the pinned
operator checkout. Never copy Git credentials or settings. Use the same
private connection for the following runner steps.

~~~powershell
python tools/study_vm.py $label --hours 2 --launch
$deadline = [DateTime]::UtcNow.AddMinutes(15)
do {
  $uri = "$($c.artifacts)/$vm/ready.txt"
  try {
    $PSNativeCommandUseErrorActionPreference = $false
    $marker = gcloud @flags storage cat $uri 2>&1
    $status = $LASTEXITCODE
  } finally { $PSNativeCommandUseErrorActionPreference = $true }
  if ($status -eq 0) { break }
  $detail = $marker -join ' '
  if (-not $detail.Contains($uri) -or $detail -notmatch 'No URLs matched|No such object|matched no objects|did not match any URLs|matched no URLs') {
    throw 'Inspect private marker error'
  }
  if ([DateTime]::UtcNow -ge $deadline) { throw 'Boot marker timeout' }
  Start-Sleep -Seconds 30
} while ($true)
if (@($marker)[0] -cne $vm) { throw 'Wrong VM marker' }
if (-not (Test-Path -LiteralPath "$scratch/tools/wait_run.py")) {
  git -c core.autocrlf=false checkout-index --prefix="$($scratch.Replace('\','/'))/" tools/wait_run.py
}
if ((git hash-object --no-filters "$scratch/tools/wait_run.py") -ne '6b10e60581009612e691f8bd7947d4425b544c7b') { throw 'Wrong helper' }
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
export H=4332c5dfc7721a44a5da9f863219f77b1f2d248a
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
test "$(git hash-object "$D")" = b2f4682e2f092fb12d26601734a12f632f1bce7f
mkdir "$O"
~~~

Only point_survival needs excluded data. Other inventory reads use the lean
performance and property summaries. Each side uses its own cwd and interpreter
with the **same absolute head script**. Keep outputs on this same filesystem
for atomic hard links. Never put logs, timing records or archives in out.

## Runner · checkpoint and polling commands

Create these scratch helpers once. Run the verifier from start before each step.
On recovery restore the checkpoint before starting anything. The snapshot includes only complete,
atomically published files. Take a stable prefix in order, never the runner's
temporary staging area. The wait helper uploads only, since its subprocess
timeout is too short for Git. The operator pushes each snapshot separately.

~~~bash
source "$HOME/x316-width/env"
cat >verify <<'SH'
#!/bin/bash
source "$HOME/x316-width/env"
for side in base head; do (
  cd "$side"
  .venv/bin/python -I - <<'PY' > "$W/$side.env.json"
import hashlib,json,os,platform
from pathlib import Path
from importlib.metadata import version
keys = ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS","NUMEXPR_NUM_THREADS")
assert all(os.environ[k]=="1" for k in keys)
print(json.dumps(dict(python=platform.python_version(),
    lock=hashlib.sha256(Path("uv.lock").read_bytes()).hexdigest(),
    threads={k:os.environ[k] for k in keys},
    **{p:version(p) for p in ("numpy","pandas","scipy","scikit-learn","pyarrow")})))
PY
); done
cmp "$W/base.env.json" "$W/head.env.json"
cd head
.venv/bin/python -I - "$1" <<'PY'
from pathlib import Path
import json, os, sys
sys.path.insert(0, str(Path.cwd()))
from tests.studies import curve_levels_replay as r
mode = sys.argv[1]
root = Path(os.environ["O"])
env = json.loads((root.parent/"head.env.json").read_bytes())
names = sorted(d.name for d in root.iterdir())
expected = ["smoke-base-0001","smoke-head-0001"]
assert mode in ("empty","prefix","base","head")
if mode == "prefix":
    assert names in (expected[:1],expected)
else:
    assert names == expected[:{"empty":0,"base":1,"head":2}[mode]]
rows = r._evidence(Path.cwd())
pairs = []
for name in names:
    p = root/name
    ids = r._inventory(p, range(2), complete=False)
    if mode != "prefix" or name != names[-1]:
        r._inventory(p, range(2), complete=True)
    h = r._load(p/"part.json")
    assert h == dict(name=name, declaration=r._declaration(os.environ["H"],6),
                     ids=[0,1], environment=env)
    pairs.append([r._block(p,i,r._digest(r._json(h)),rows[i]) for i in ids])
    print(name, ids)
if len(pairs)==2:
    for i,b in enumerate(pairs[1]):
        a = pairs[0][i]
        r._pair(a,b)
        r._project(a)
        r._project(b)
PY
SH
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
    set -- .venv/bin/python -m pytest -x -v tests/unit/test_curve_levels_{masks,columns,replay,recount}.py ;;
  base|head) side=$1
    shift
    cd "$side"
    set -- .venv/bin/python -I "$D" smoke --root "$O" --head "$H" --shards 6 --index 1 --side "$side" "$@" ;;
  notebook) cd head
    test -f reviews/notebook-review/probes/discharge-to-readmission/probe.log
    git ls-files --eol docs/examples/discharge-to-readmission.ipynb | grep 'w/lf'
    set -- .venv/bin/python -m pytest -x -v tests/unit/test_documentation_runtime.py -k discharge -m slow ;;
  *) exit 2 ;;
esac
.venv/bin/python "$W/measure.py" "$@"
test -z "$(git status --porcelain)"
touch "$donefile"
SH
cat >start <<'SH'
#!/bin/bash
source "$HOME/x316-width/env"
case "$1:$#" in
  checks:1|base:1) bash verify empty ;;
  head:1) bash verify base ;;
  notebook:1) bash verify head ;;
  base:2|head:2)
    test "$2" = --resume
    bash verify prefix
    test -f "$O/smoke-$1-0001/part.json"
    test ! -e "$O/smoke-$1-0001/0001.json.gz" ;;
  *) exit 2 ;;
esac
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
checks and transfers below before the next line. Use this foreground
check with timeout 3300000 ms. If refused or paused use `MINUTES=9 bash poll`
in the conditional with timeout 600000 ms and report the fallback.

~~~bash
source "$HOME/x316-width/env"
job=$(cat current)
if bash poll >"$job/status"; then rc=0; else rc=$?; fi
cat "$job/status"
case "$rc" in
  0) echo 'Still running, poll again' ;;
  10)
    test -f "$job/done"
    case "$(basename "$job")" in
      base-*|head-*) grep -q '^finished .* ckpt=ok ' "$job/status" || { echo 'Check upload'; exit 1; } ;;
      *) grep -q '^finished .* ckpt=none ' "$job/status" || exit 1 ;;
    esac ;;
  11) echo 'Stopped, inspect log and checkpoint status'; exit 11 ;;
  12) echo 'Checkpoint failure, check live process'; exit 12 ;;
  *) exit "$rc" ;;
esac
~~~

Inspect logs privately, including the independent checkpoint field on 10
and 11. Only 10 with a clean log, done file and correct checkpoint may
advance. If upload failed inspect existing objects and use `time bash snapshot`
for a new label. Keep monitoring any live PID. No fit retry. During every
blocking call the operator uses a second private IAP SSH connection to run
this foreground watch. Read it every two minutes and transfer new labels
immediately in the operator shell. Stop the watch after the final upload.

~~~bash
while true; do
  if test -f "$HOME/x316-width/uploaded"; then cat "$HOME/x316-width/uploaded"; fi
  sleep 120
done
~~~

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
time bash verify base    # after fresh or resumed base only
du -sb "$O"/smoke-*
~~~

After head, use `time bash verify head` instead, then measure bytes again.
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
$dir = Join-Path $scratch "$label-$snapshot-$([guid]::NewGuid().ToString('N'))"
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
assert d['head']=='4332c5dfc7721a44a5da9f863219f77b1f2d248a'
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
# Smoke snapshots are cumulative. Census snapshots cover exactly one key.
$scope = if ($branch -eq 'codex/x316-width-census-ckpt') { "$rel/$key" } else { $rel }
foreach ($committed in (git ls-tree -r --name-only HEAD -- $scope)) {
  $incoming = Join-Path $src $committed.Substring($rel.Length+1)
  if (-not (Test-Path -LiteralPath $incoming -PathType Leaf)) { throw 'Short prefix, reconcile separately' }
  if ((git hash-object --no-filters $incoming) -ne (git rev-parse "HEAD:$committed")) { throw 'Divergent prefix' }
}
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
### Independent private reconciliation before any replacement

For **each** attempt recorded in the durable assignment log, including
all predecessors, set $label and $vm from that assignment. List objects
even if the VM and uploaded journal disappeared. Do this after confirming
the prior writers have stopped. Never rely on the journal as the inventory.

~~~powershell
$prefix = "$($c.artifacts)/$vm/"
$objects = @(gcloud @flags storage ls "$prefix**")
$pairs = [Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
foreach ($uri in $objects) {
  if (-not $uri.StartsWith($prefix,[StringComparison]::Ordinal)) { throw 'Unexpected prefix' }
  $name = $uri.Substring($prefix.Length)
  if ($name -ceq 'ready.txt') { continue }
  if ($name -cnotmatch '^(snap-[A-Za-z0-9]{8})/\1\.(tgz|sha256)$') { throw 'Inspect unknown object privately' }
  $id = $Matches[1]
  if (-not $pairs.ContainsKey($id)) { $pairs[$id] = @() }
  $pairs[$id] += $Matches[2]
}
foreach ($id in $pairs.Keys) {
  if ((($pairs[$id] | Where-Object { $_ } | Sort-Object) -join ',') -cne 'sha256,tgz') { throw 'Incomplete upload' }
  $id
}
~~~

For every pair including unseen labels, set $snapshot to the ID, repeat
the fresh-directory download, checksum, restricted extraction, digest and
private inspection above (use the census verifier for census). Infer a lost
census key only from the single permitted top-level archive entry on the
listing, then require its entire inventory to validate. Inspect unknown,
incomplete, missing or expired objects and any listing failure privately.
Stop for review on any unresolved evidence. Repeat the listing until stable.

Group receipts by key (one cumulative key for smoke), sort each by increasing
verified prefix length and compare every overlap byte-for-byte, including
the pushed tree. Preserve **all** failures. If overlaps disagree, a failure
has a successor or ordering cannot be established, stop. Mark a shorter
identical historical receipt stale in the private log only, never stage or
acknowledge it as new. For equal content record a duplicate. Advance only
to a strict superset of the committed paths with identical prior hashes via
the staging guard above. Reconcile the longest consistent prefix per key
and confirm remote SHA before restoring. Require original completion and
exit receipts for completed steps, including fully populated parts and
reports. Never infer success from file counts, repeat a passed step or
resume a failed one. A proven interrupted partial prefix alone can resume.
Return ambiguous status to the row before dispatch.

On verification or transport failure retain private copies and inspect logs,
objects, running processes and disks. Secure any untransferred files before
cleanup, without publishing unverified output. For preemption record lost time, last verified prefix and exact open step.
Only on a new assignment after checking ledger, old VM and disk, use a fresh
label x316-width-smoke-d, identical reviewed environment, operator checkpoint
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
Git blobs (`git hash-object --no-filters` on the VM), then run the following before any fit.

~~~bash
source "$HOME/x316-width/env"
time bash verify prefix
~~~

Require complete base if head exists. Only the last part can be partial.
All present blocks must pass, including pairing for every common ID. If
both complete, use `bash verify head` and do not restart. For complete base
alone use `bash verify base` before fresh head. If the environment differs,
stop before any fit. On replacement set `uv sync --locked --python` to the
exact recorded 3.13 patch in both setup calls, retaining `--extra dev`.
Never resume a failed block. Only for an interrupted
valid prefix, run `source "$HOME/x316-width/env" && bash start base --resume`
or the corresponding `bash start head --resume`, then poll as above. The driver
checks provenance and all published blocks before missing indices. Require
prints only for missing indices. For an absent part use its original command.
No empty header reconstruction, duplicate fit, repeated passed check or
automatic restart of an interrupted atomic test. Time from interruption
through verification and first new block if recovery occurred. Otherwise
report recovery unmeasured and time the ordinary verification separately.

On all exit paths inspect instances and disks first. If the assigned worker
is already absent skip deletion and check its disk. Delete this worker promptly after its last assigned step and verified backup,
even on failure. Never delete another worker. Verify this instance and its disk are absent privately.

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
