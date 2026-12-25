# X314 frozen traces · provisional run-only brief

**Held. Do not dispatch.** Prefer existing traces as requested in [frozen access](frozen-access.md).
Require explicit outside reviewer clearance on plans main for these three reconstructions,
removal of the hold by that reviewer or a fresh repeat reviewer, clean independent design,
observer and operations reviews, then written row and coordinator assignment of a separate
run-only runner. [Static review](trace-review.md) alone grants no permission.

Only original pilot S, n = 8,000, keys 7, 35 and 44 in order, once each. Use the recorded
draw and fold seeds. No bypass, other fits, tests, solver changes, development readings,
acceptance comparison, evidence, registration, Git pushes, PR or merge. No local reconstruction.
Use the shared [VM launcher](../../guide/study-vm.md) only. One Spot VM, 1/1, one worker.
The [mixed pilot](pilot-results.md) measured 165.2 draws/minute on eight workers.
Allow ten minutes for three serial traces (unmeasured) plus one hour setup and private
transfer, rounded to two hours, USD 0.26 plus extras.

## Operator

Run each PowerShell block as one script block with `$ErrorActionPreference = 'Stop'`,
including after reconnect. Restore the private attempt state and repeat verification
before marking any step complete.

Use [forecast Operator](forecast-brief.md#operator) definitions, inventory, preflight,
launch, ownership, readiness and IAP SSH blocks only. Set `$label = 'x314-trace-a'`
before defining the VM and wave. Keep its two hours. Replace the forecast pins and
preview block with the following in the private session. Save the function with the
definitions. Check the assigned 40-digit PLANS pin of this merged reviewed brief,
the two constants below and the plans origin privately before fetching.

```powershell
. $env:X314_ENV
function Confirm-TraceAssignment {
    if ($PLANS -cnotmatch '^[0-9a-f]{40}$') { throw 'Invalid plans pin' }
    Invoke-Checked git fetch origin refs/heads/main:refs/remotes/origin/main
    $row = Invoke-Checked git show origin/main:rows/X314/row.md
    $row
    if ($row -match '^\s*hold:') { throw 'Held' }
    if ((Invoke-Checked git rev-parse HEAD) -cne (Invoke-Checked git rev-parse origin/main)) { throw 'Refresh checkout' }
    if (Invoke-Checked git status --porcelain) { throw 'Dirty checkout' }
    Invoke-Checked git merge-base --is-ancestor $PLANS origin/main
    Invoke-Checked git diff --quiet --exit-code $PLANS origin/main -- rows/X314/trace-brief.md rows/X314/trace_frozen.py rows/X314/forecast-brief.md tools/wait_run.py tools/study_vm.py guide/study-vm.md
}
Invoke-Checked git remote get-url origin
Confirm-TraceAssignment
Show-Preflight
```

Read fresh main for affirmative clearance. Check both repos, Red main, overlap, exclusive
slot, unused label and prefix, locks, fleet including pending starts (three maximum),
reservations and Pacific monthly spend including lag and extras (USD 50 before credits).
Repeat confirmation and successful preview immediately before launch. Repeat
`Confirm-TraceAssignment` and read clearance immediately before **each** key.
Stop on changed instructions, hold, uncertainty or error. No bypass or blind retry.

## VM

Fresh private home. Put only the assigned PLANS Bash variable in `~/pins`. No credentials.
Keep the observer inside the plans repository so its own Git lookup sees the pilot commit.

```bash
set -euo pipefail
umask 077
cd ~
source ~/pins
test "$(nproc --all)" = 8
LIB=e8935ffeb594e797dd2a3c1a1ab9a61d0c29073e
PILOT=11b74042d4ff8ff071ec7dd1577ca52632db090d
git init -q inputs
git -C inputs remote add origin https://github.com/esbraun/cleverly-beta-plans.git
git -C inputs fetch -q --filter=blob:none --depth 1 origin "$PLANS" "$PILOT"
mkdir -p inputs/rows/X314
for f in rows/X314/trace_frozen.py tools/wait_run.py; do
  mkdir -p "inputs/$(dirname "$f")"
  git -C inputs show "$PLANS:$f" > "inputs/$f"
  test -s "inputs/$f"
  test "$(git hash-object "inputs/$f")" = "$(git -C inputs rev-parse "$PLANS:$f")"
done
for key in 00007 00035 00044; do
  git -C inputs cat-file blob "$PILOT:rows/X314/pilot-data/pilot/S-$key.json" >/dev/null
done
git init -q lib
cd lib
git remote add origin https://github.com/esbraun/cleverly-tmle.git
git fetch -q --depth 1 --filter=blob:none origin "$LIB"
git show "$LIB:.lean-checkout" | git sparse-checkout set --no-cone --stdin
git checkout -q --detach "$LIB"
test "$(git rev-parse HEAD)" = "$LIB"
git ls-files --eol tests/studies/drtmle_sparse_support_laws.py src/cleverly/{estimators/targeting,fluctuation/mechanism}.py | awk '$1!="i/lf" || $2!="w/lf" {bad=1} END {exit bad || NR!=3}'
uv sync --locked --python 3.13 --extra dev
state=$(git status --porcelain)
test -z "$state"
```

After each operator clearance use the block once, setting `draw` to the assigned next
key only. Wait for verified private transfer before advancing.

```bash
set -euo pipefail
umask 077
draw=7
mkdir "$HOME/key-$draw"
cd "$HOME/key-$draw"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nohup bash -euo pipefail -c '
  ~/lib/.venv/bin/python -I -B ~/inputs/rows/X314/trace_frozen.py --baseline ~/lib --draw "$1" --reconstruct-from-seeds > trace.tmp
  test -s trace.tmp
  mv trace.tmp "S-$1.json"
  touch run.done
' bash "$draw" > run.log 2>&1 </dev/null &
echo $! > run.pid
pid=$(cat run.pid)
while true; do
  if ~/lib/.venv/bin/python ~/inputs/tools/wait_run.py --pid "$pid" --log run.log --done-file run.done --max-minutes 2 --poll-seconds 15; then continue
  else rc=$?; test "$rc" = 10; break; fi
done
test -f run.done
sha256sum "S-$draw.json"
```

Stay active with foreground checks every two minutes through cleanup. Never end mid-run.
On reconnect verify ownership, key, PID, log, file and marker. Resume polling live work
from `pid=$(cat run.pid)` in its directory with the same draw. Never restart a key.

## Private transfer and cleanup

Once on the operator create and record fresh private scratch outside Git with
`$root = (New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString('N')))).FullName`.
For each finished key use its draw and independent VM digest.

```powershell
. $env:X314_ENV
$draw = 7
$digest = Read-Host 'VM SHA256'
$file = Join-Path $root "S-$draw.json"
if ($digest -cnotmatch '^[0-9a-f]{64}$' -or (Test-Path -LiteralPath $file)) { throw 'Check transfer' }
Invoke-Checked gcloud @flags compute scp "${vm}:key-$draw/S-$draw.json" $file "--zone=$zone" --tunnel-through-iap
if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $digest) { throw 'Digest mismatch' }
$doc = Get-Content -Raw -LiteralPath $file | ConvertFrom-Json
if ($doc.draw -ne $draw -or $doc.baseline -cne 'e8935ffeb594e797dd2a3c1a1ab9a61d0c29073e' -or
    $doc.pilot -cne '11b74042d4ff8ff071ec7dd1577ca52632db090d' -or $doc.bypass -ne $false -or
    $doc.exit_reason -cne 'stall' -or !$doc.steps.Count) { throw 'Unexpected trace' }
```

After an interrupted copy, verify the existing file against the independent VM
digest and every content check above. Preserve partials. If necessary use a new
private destination to transfer the same completed file only. Record each path.
Keep verification false until every available completed file is secure. Never
repeat a fit to recover a transfer.

Return verified files privately to the row for first crossing and cumulative movement analysis.
Report keys, pins, digest, duration, summary check status and cleanup. No interpretation.
On interruption preserve verified partials and sanitized failure details, report missing
keys and return for review. No replacement under this brief. Use [forecast Cleanup](forecast-brief.md#cleanup)
VM deletion block promptly with `$verified` meaning all available completed traces secured
and outcome recorded privately. Escalate transfer failures immediately. Always check inventory
and confirm owned VM and disk absence even after preemption. VM scratch includes pins, inputs,
lib, uv caches and key directories. After receipt and recovery verify the recorded operator
path, remove only owned trace files and empty directory, then retire the private attempt file.
