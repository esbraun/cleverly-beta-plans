# X316 historical width census continuation · PRIORITY: fix study

**Stopped. Pending final acceptance of the candidate V pin, clean implementation, independent study-design and operations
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
census files and six accepted smoke files. This is a proposed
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
  ledger and both report passes. Add 24 min for twelve serial admission
  scans (2 min each provisionally). Each worker holds the exclusive snapshot
  lock through its full verified scan. Fit publication proceeds with up to
  six workers, never divide admission cost by six. Reforecast after base
  admission and before head from observed scan cost and larger inventory.
  Add 35 min for extra cumulative receipts,
  plus one hour for provisioning, transfers and deletion. Attempt a took
  about 212 s through setup/restore and 92 s cleanup. Its 79-block archive
  took 19.65 s backup, 64.59 s download/checks, 18.62 s push and 33.63 s
  blob check. About 1 MB compressed already required 19.7 MB for private
  inspection. Extrapolate storage for 3,200 blocks and multiple receipts,
  not success or constant timing. Reforecast at receipt zero and first
  live batch, including larger audits, ledger and Git.
* Estimate 234 min after slot and operator availability. Reserve one
  **4-hour** worker, USD 0.52 at USD 0.13/hour. Recovery after interruption
  requires new review of remaining time and assignment. Allow 20 min extra
  reconciliation and restoration. Recompute from missing work only,
  including remaining serial scans and any full report verification.
  Round up the reviewed remaining hours, at most four. On replacement
  use the same reduced assigned integer for preview and launch. Never
  shorten a worker timeout as a substitute for feasibility. If the
  forecast exceeds four hours return for review.
  Including prior 0.38 hours at USD 0.0494 this totals USD 1.0894 before
  storage and transfers in the two-reservation case. Check actual billing,
  Pacific month ledger, USD 40 stop, exact USD 50 shared cap, capacity and
  three-VM fleet including starts before any booking. No overrides.

## Operator · preflight and pinned inputs

Use smoke's PowerShell 7.4+ terminating native errors, private settings,
durable receipt function, bounded boot wait, IAP and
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
$assigned=$env:X316_CENSUS_ATTEMPT
if ($assigned -cnotmatch '^x316-width-census-[b-z]$') { throw 'Need fresh assignment' }
$hours=if ($assigned -ceq 'x316-width-census-b') { 4 } else { [int]$env:X316_REMAINING_HOURS }
if ($hours -notin (1..4)) { throw 'Check reviewed remaining budget' }
$label=$assigned
$vm="study-$assigned-s1-of-1"
$ssh=@("--zone=$($c.zone)",'--tunnel-through-iap')
~~~

Assignment b uses X316_CENSUS_ATTEMPT=x316-width-census-b. Only after
a new assignment may the coordinator supply the next unused letter, for
example x316-width-census-c. Keep the same checkpoint branch, chain and
durable private file. Never copy a previous attempt's name onto a new
worker. Load only the Write-X316Receipt function from smoke here. Use
the following assignment entry instead of smoke's example. Set $fresh
to Boolean true only on the first preflight of a newly assigned label.
Use false on reconnect. Verify the prior attempt history privately.

~~~powershell
function Read-X316Journal {
  Get-Content -LiteralPath $env:X316_PRIVATE_RECEIPTS | ForEach-Object {
    if ($_.Trim()) { $_ | ConvertFrom-Json }
  }
}
if ($fresh -isnot [bool]) { throw 'Specify fresh or reconnect' }
if ($fresh) {
  if (Read-X316Journal | Where-Object attempt -CEQ $assigned) { throw 'Attempt already used' }
  Write-X316Receipt 'assignment' 'bound' "$vm $hours"
}
function Confirm-X316Identity {
  $binding=@(Read-X316Journal | Where-Object {
    $_.step -ceq 'assignment' -and $_.state -ceq 'bound' -and $_.attempt -ceq $assigned
  })
  if ($assigned -cne $env:X316_CENSUS_ATTEMPT -or $label -cne $assigned -or
      $vm -cne "study-$assigned-s1-of-1" -or $binding.Count -ne 1 -or
       $binding[0].detail -cne "$vm $hours" -or $binding[0].pin -cne $pin -or
      $binding[0].branch -cne $branch) { throw 'Active assignment mismatch' }
}
Confirm-X316Identity
~~~

Run Confirm-X316Identity before every active preview, launch, SSH, copy,
permit, acknowledgement, live download and deletion. Reconnects never
launch. Use history-only variables below for all predecessor operations.
Never use smoke's assignment, predecessor iteration or cleanup variables.

Run the independent history listing below before preview. Exclude only the
fresh, never-launched assignment. Keep the assignment binding and actual
launch record distinct. The old checkpoint worktree was removed. Initial tip **must equal** $first.
On later recovery require every descendant and its private receipts accounted
for. This branch descends from the old assignment. Never require the new
plans assignment as ancestor of checkpoint evidence, merge it there, reset
or recreate the branch. Retain the existing private receipt log. Reconcile
attempt a by the private receipt log and its archive SHA256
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
  Confirm-X316Identity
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
python tools/study_vm.py $label --hours $hours
~~~

Verify fleet (including starting workers), billing, ledger, green main and
active ownership privately. Require the durable assignment binding above. Only on assignment with an available slot and clean preview:

~~~powershell
Confirm-X316Census
# Reconfirm slot and budget before the following single launch
Confirm-X316Identity
if (Read-X316Journal | Where-Object { $_.attempt -ceq $assigned -and $_.step -eq 'launch' }) { throw 'Inspect prior launch' }
Write-X316Receipt 'launch' 'started' $vm
python tools/study_vm.py $label --hours $hours --launch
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
`1e23413a320e43f17133c04f6d0da55f58b670ac`. Do not use any smoke dispatch or verification helper.
No P or C entry point may run directly. The original P hash remains
`68d522b835a566acee35e4e4f0f0d823130490624ae91f01fe3755f03fb358d2`.

## Third checkout and independent input restoration

**Candidate V includes exclusive worker admission and strict byte checks, pending review.** Stop if either
reviewed file or the assigned commit differs. Bind the plans
assignment in the private operator receipt and pass that same SHA as
ASSIGNED_PLANS to the VM. Keep one clone per repository. The plans
clone supplies public Git objects only. Do not copy user credentials.
Run all V driver actions from the head owner except the per-side work command.
Use the owner interpreter with -I. No imports from a verifier installation.

~~~bash
source "$HOME/x316-width/env"
test "${#ASSIGNED_PLANS}" -eq 40
cat >>"$W/env" <<'ENV'
export V="$W/verifier" PLANS="$W/plans"
export VPIN=8f693ae556ce7615a5dd532ae39359d04d5b6bb8 VSHA=c16604d4812dfd8c0cb8733af9f81c57b54b56acbddb6cf93abe16367e784085
export FIRST=ffb443b058e9b34aa53018e64df35f911d4092a5
export SMOKE=6719a962452d970e8d21dc0560bb7333ca057476
ENV
source "$HOME/x316-width/env"
test "${#VPIN}" -eq 40 && test "${#VSHA}" -eq 64 || exit 1
git -C head merge-base --is-ancestor "$VPIN" origin/codex/x316-risks
git -C head worktree add --detach --no-checkout "$V" "$VPIN"
git -C "$V" show "$VPIN":.lean-checkout | git -C "$V" sparse-checkout set --no-cone --stdin
git -C "$V" checkout --detach "$VPIN"
test -z "$(git -C "$V" status --porcelain)"
test "$(git hash-object head/tests/studies/curve_levels_recount.py)" = 1e23413a320e43f17133c04f6d0da55f58b670ac
echo "68d522b835a566acee35e4e4f0f0d823130490624ae91f01fe3755f03fb358d2  $D" | sha256sum -c -
echo "$VSHA  $V/tests/studies/curve_levels_resume.py" | sha256sum -c -
echo "d1b14d6ad4ae5799423d99410980416b881a86330b1a4d50ab666c586a61af35  $V/tests/studies/curve_levels_confidence.py" | sha256sum -c -
git clone --filter=blob:none --single-branch --no-checkout -b main https://github.com/esbraun/cleverly-beta-plans.git "$PLANS"
git -C "$PLANS" merge-base --is-ancestor "$ASSIGNED_PLANS" origin/main
git -C "$PLANS" fetch origin refs/heads/codex/x316-width-smoke-ckpt
git -C "$PLANS" merge-base --is-ancestor "$SMOKE" FETCH_HEAD
git -C "$PLANS" fetch origin refs/heads/codex/x316-width-census-ckpt
git -C "$PLANS" merge-base --is-ancestor "$FIRST" FETCH_HEAD
test "$(git -C "$PLANS" rev-parse "$FIRST:rows/X316/width-census")" = d1acd45c81dfbcd1108001dfd4358ea28665a247
test "$(git -C "$PLANS" rev-parse "$SMOKE:rows/X316/width-smoke")" = 1703fea4efb0044fdaa5a8880ed71c06b7cd30ce
git -C "$PLANS" archive "$FIRST" rows/X316/width-census >/dev/null
git -C "$PLANS" archive "$SMOKE" rows/X316/width-smoke >/dev/null
cat >invoke <<'SH'
#!/bin/bash
source "$HOME/x316-width/env"
side=$1
shift
[[ $side == head || $side == base ]]
cd "$W/$side"
exec .venv/bin/python -I "$V/tests/studies/curve_levels_resume.py" "$@" \
  --root "$O" --plans "$PLANS" --base "$W/base" --head "$W/head" \
  --verifier "$VPIN" --sha256 "$VSHA"
SH
~~~

## VM-only runtime gate

Before init or any continuation require the following new synthetic tests
at the exact V pin on the launcher VM. The V test environment is separate
from the two owner environments. Record the two file counts, case names,
warnings, exit, elapsed time and clean V tree privately. Poll the live shell
every two minutes. No routine replay of passed checks on recovery. Verify
the durable passed receipt for this exact pin before skipping. Missing or
ambiguous prior status requires review, never a speculative rerun.

~~~bash
source "$HOME/x316-width/env"
cd "$V"
test -f /run/study-ready
test "$(git rev-parse HEAD)" = "$VPIN"
test "$(git hash-object uv.lock)" = c0880495278283ff6457f1d18f749c157bb9e9e4
test -z "$(git status --porcelain)"
uv sync --locked --python 3.13.18 --extra dev
.venv/bin/python -I -c 'import cleverly,pathlib,sys; assert sys.version_info[:3]==(3,13,18) and pathlib.Path(cleverly.__file__).resolve().is_relative_to(pathlib.Path.cwd()/"src")'
log=$(mktemp "$W/verification-tests-XXXXXXXX")
if time .venv/bin/python -m pytest -x -v tests/unit/test_curve_levels_confidence.py tests/unit/test_curve_levels_resume.py >"$log" 2>&1; then rc=0; else rc=$?; fi
echo "$rc" >"$log.exit"
test "$rc" = 0
test -z "$(git status --porcelain)"
test "$(git rev-parse HEAD)" = "$VPIN"
~~~

Require all 39 confidence and 6 resume cases (45 total) passed with no skips,
unexpected passes or expected failures. Check the actual IDs privately,
including ID 44, archive/current corruption, ledger counting and restart
through adverse verification. Return any failure or collection mismatch to
the row before starting V. Do not repeat smoke, G51 or any study.

Install the save and receipt helpers and start the private permit watch
before dispatch. All manual saves also wait for a permit. **Initial
continuation only**, with an empty external root and tip exactly FIRST,
run the following. V reads both pinned trees by exact Git blob, restores
six smoke files and 85 base files under out/parts and creates separate
out/meta/context.json and meta/000000.json. Verify, push and record the
context and receipt zero before any work. No transfer of the old CLI.

~~~bash
source "$HOME/x316-width/env"
test -z "$(ls -A "$O")"
bash invoke head init
timeout -k 10s 600s bash save wave-init stopped
~~~

Require exactly 11,11,8,18,18,13 base captures in index order and
no head shards. ID 44 is in base 3. Missing suffixes start at IDs
66,67,50,111,112,83 respectively, 256,256,259,249,248,253 calls,
1,521 in total. After complete base runs, head requires its own 1,600
calls. An ID captured on base is still required on head. Neither smoke
nor any published census capture on the same side may be repeated.

## Recovery after continuation begins

For a replacement only, after reconciling all private objects and
confirming the latest verified Git tip on the operator, set TIP to that
exact 40-hex checkpoint SHA on the new VM. Restore once into empty out.
Review the tree listing against the prior accepted inventory first.
Require only regular permitted files. The checkpoint tree mirrors
parts directly, excluding the already pinned smoke, plus sibling meta.
No V pin or evidence change. No backup or log inside out.

~~~bash
source "$HOME/x316-width/env"
test -z "$(ls -A "$O")"
test "$(git -C "$PLANS" rev-parse FETCH_HEAD)" = "$TIP"
git -C "$PLANS" merge-base --is-ancestor "$FIRST" "$TIP"
git -C "$PLANS" ls-tree -r "$TIP:rows/X316/width-census"
git -C "$PLANS" archive "$TIP:rows/X316/width-census" >restore.tar
git -C "$PLANS" archive "$SMOKE:rows/X316/width-smoke" >smoke.tar
mkdir "$O/parts"
tar -xf restore.tar -C "$O/parts" --keep-old-files
test -d "$O/parts/meta"
mv "$O/parts/meta" "$O/meta"
tar -xf smoke.tar -C "$O/parts" --keep-old-files
~~~

If init was interrupted before receipt zero, reconcile original bytes
and return for review if an initial anchor is missing. The restoration
block above is only for a committed meta tree. An uncommitted initial
state cannot be restored from FIRST alone. Never fabricate the anchor. For interrupted prepare with
incomplete head headers and no head captures use prepare again. With any
merge or later file use only the final recovery path. Otherwise, on
reconnect after quiescence or restoration run the following before any
more work. V must verify the whole chain, exact inherited bytes, smoke
and all recorded prefixes and issue a receipt for any new surviving suffix.
Save and push this receipt even when confirming an existing one.

~~~bash
source "$HOME/x316-width/env"
bash invoke head receipt
timeout -k 10s 600s bash save wave-resume stopped
~~~

## Independent reconciliation and incident custody

Replace smoke's historical listing loop with this one. On disconnect first
reconcile the live worker, supervisor, groups and any in-flight transfers.
For every prior assignment and the active one after writers stop, list
the private objects independently of local journals. Use the complete
attempt history from the private log, including a. An empty directory,
missing log, malformed pair or CLI failure requires private reconciliation,
never an assumption of success. List all attempts before processing any
pair. Keep the complete inventory private and repeat until stable.

~~~powershell
Confirm-X316Identity
$history=@('x316-width-census-a') + @(Read-X316Journal | Where-Object {
  $_.branch -ceq $branch -and $_.attempt -cmatch '^x316-width-census-[a-z]$'
} | ForEach-Object { $_.attempt })
$inventory=@()
$unresolved=@()
foreach ($historyLabel in ($history | Sort-Object -Unique)) {
  if ($historyLabel -ceq $assigned -and $fresh -and -not (Read-X316Journal | Where-Object { $_.attempt -ceq $assigned -and $_.step -ceq 'launch' })) { continue }
  $historyVM="study-$historyLabel-s1-of-1"
  $prefix="$($c.artifacts)/$historyVM/"
  $pairs=[Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
  try { $objects=@(gcloud @flags storage ls "$prefix**") }
  catch { $unresolved+=$historyLabel; continue }
  foreach ($uri in $objects) {
    if (-not $uri.StartsWith($prefix,[StringComparison]::Ordinal)) { $unresolved+=$uri; continue }
    $name=$uri.Substring($prefix.Length)
    if ($name -ceq 'ready.txt') { continue }
    if ($name -cnotmatch '^((?:snap|incident)-[A-Za-z0-9]{8})/\1\.(tgz|sha256)$') {
      $unresolved+=$name
      continue
    }
    $id=$Matches[1]
    if (-not $pairs.ContainsKey($id)) { $pairs[$id]=@() }
    $pairs[$id]+=$Matches[2]
  }
  foreach ($id in $pairs.Keys) {
    if ((($pairs[$id] | Sort-Object) -join ',') -cne 'sha256,tgz') {
      $unresolved+="$historyLabel/$id"
      continue
    }
    $inventory += [pscustomobject]@{attempt=$historyLabel; id=$id}
  }
}
Confirm-X316Identity
~~~

Cross-check the inventory in both directions against the complete journal,
including any known failed upload. Never skip other objects because an
incident exists. Review unresolved entries privately while preserving every
complete pair. For ordinary historical pairs set $originAttempt and
$snapshot from the inventory and use the ordinary verification below in
recovery mode. Use attempt a's original verifier from the old assignment
for that legacy pair only. Keep all failures. Compare all overlaps and
advance only a verified strict superset in receipt order. An earlier
identical subset is a stale historical record. Reconcile late landing
before booking or restoration.

**Incident-only download.** Run this separate function for each listed
incident and immediately after an incident upload on the live worker.
The storage target is derived from the named origin and never changes
the active identity. Use approved durable private storage outside the
scratch tree. Keep incidents sealed, never extract to the verified tree,
stage, push, acknowledge or use as resume inputs. Confirm the durable
receipt and retained archive before worker deletion.

~~~powershell
function Save-X316Incident([string]$originAttempt,[string]$incident) {
  Confirm-X316Identity
  if ($originAttempt -cnotin $history -or $originAttempt -cnotmatch '^x316-width-census-[a-z]$' -or
      $incident -cnotmatch '^incident-[A-Za-z0-9]{8}$') { throw 'Incident identity' }
  $originVM="study-$originAttempt-s1-of-1"
  $vault=Join-Path $env:X316_PRIVATE_INCIDENTS ([guid]::NewGuid().ToString('N'))
  New-Item -ItemType Directory -Path $vault | Out-Null
  $base="$($c.artifacts)/$originVM/$incident/$incident"
  gcloud @flags storage cp "$base.tgz" "$vault/$incident.tgz"
  gcloud @flags storage cp "$base.sha256" "$vault/$incident.sha256"
  $line=(Get-Content -Raw -LiteralPath "$vault/$incident.sha256").Trim()
  $hash=(Get-FileHash -Algorithm SHA256 -LiteralPath "$vault/$incident.tgz").Hash.ToLowerInvariant()
  if ($line -cne "$hash  $incident.tgz") { throw 'Incident checksum' }
  $detail="$originAttempt $incident $hash $vault"
  Write-X316Receipt 'incident' 'sealed' $detail
  if (-not (Read-X316Journal | Where-Object { $_.step -eq 'incident' -and $_.detail -ceq $detail })) {
    throw 'Missing custody receipt'
  }
}
foreach ($item in $inventory) {
  if ($item.id -clike 'incident-*') {
    try { Save-X316Incident $item.attempt $item.id }
    catch { $unresolved+=$item.id }
  }
}
~~~

Incidents or unresolved entries block automatic continuation. Escalate
after accounting for the entire inventory. Missing status, missing
committed bytes, incomparable prefixes, failure of V or unexplained
conflicts always stop. Only the original attempt a postcheck has a
reviewed replacement. No second concurrent receipt writer. Return for
replanning after two preemptions.

## Batch checkpoints and six-process dispatch

One live save runs V receipt from head before packaging. Copy **only**
the latest receipted prefixes by immutable pathname, checking each raw
digest. A writer may publish a later suffix during upload. Include the
entire chain and context. Smoke files are checked locally and again by
the operator from the original pin, without a second Git copy. Keep all
temporary paths outside out. Watch uploaded continuously from a second
private connection. Reconcile the bucket independently after any lost
connection. Never use an interrupted transfer as a durable checkpoint.

~~~bash
source "$HOME/x316-width/env"
cat >save <<'SH'
#!/bin/bash
source "$HOME/x316-width/env"
key=$1
stage=$(mktemp -d "$W/snap-XXXXXXXX")
snapshot=$(basename "$stage")
case "$key" in
  wave-base|wave-head) bash invoke head receipt ;;
  wave-init|wave-prepare|wave-resume|wave-final) test "${2:-}" = stopped ;;
  *) exit 2 ;;
esac
head/.venv/bin/python -I - "$O" "$stage/$key" "$key" >"$stage.proof" <<'PY'
import hashlib,json,sys
from pathlib import Path
root,dst=map(Path,sys.argv[1:3])
meta=root/'meta'
chain=sorted(meta.glob('[0-9]'*6+'.json'))
assert chain
latest=json.loads(chain[-1].read_bytes())
def copy(rel,out,expected=None):
    src=root/rel
    assert src.is_file() and not src.is_symlink()
    b=src.read_bytes()
    assert expected is None or hashlib.sha256(b).hexdigest()==expected
    if out is not None:
        path=dst/out
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as f: f.write(b)
for p in [meta/'context.json',*chain]:
    rel=p.relative_to(root)
    copy(rel,rel)
for name,h in latest['files'].items():
    assert not Path(name).is_absolute() and '..' not in Path(name).parts
    copy('parts/'+name,None if name.startswith('smoke-') else name,h)
if sys.argv[3]=='wave-final':
    copy('parts/merge.json','merge.json')
    for f in ('ledger','report','final'):
        copy('meta/'+f+'.json','meta/'+f+'.json')
anchor=hashlib.sha256((meta/'context.json').read_bytes()).hexdigest()
assert latest['context_sha256']==anchor and latest['number']==len(chain)-1
print(anchor,chain[-1].stem,hashlib.sha256(chain[-1].read_bytes()).hexdigest())
PY
bucket=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
dest="$bucket/$(hostname -s)/$snapshot"
tar -C "$stage" -czf "$snapshot.tgz" .
sha256sum "$snapshot.tgz" > "$snapshot.sha256"
read -r context number receipt <"$stage.proof"
read -r sum file <"$snapshot.sha256"
proof="$snapshot $key $context $number $receipt $sum"
echo "$proof" | tee -a "$W/proposed"
until test -f "$W/$snapshot.permit"; do sleep 1; done
grep -Fxq "$proof" "$W/$snapshot.permit"
gcloud storage cp "$snapshot.tgz" "$snapshot.sha256" "$dest/" --if-generation-match=0
echo "$proof" >> "$W/uploaded"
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
        path = out/"parts"/key
        if (path/f"{range(j-1,1600,6)[-1]:04d}.json.gz").exists():
            continue
        assert (path/"part.json").is_file()
        args = ["bash",str(w/"invoke"),side,"work","--index",str(j),"--side",side]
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
test -f "$O/meta/000000.json"
run=$(mktemp -d "$W/wave-$side-XXXXXXXX")
echo "$run" > "$W/current-wave"
exec head/.venv/bin/python -I "$W/wave.py" "$run" "$side"
SH
~~~

Start the driver directly in a new
session per index, without the smoke measurement wrapper. Record each
PID as its session and process group ID. Record transfer groups likewise.
The first completed process immediately triggers one cumulative census
snapshot through V. Include V's locked receipt scan in the 900 s budget. Completions during upload or verification queue one more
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
review index and Git copies. Start with at least 8 GiB free on each beyond
trees and caches. On the first actual batch time extraction, ordered checks,
privacy review, Git, remote verification and acknowledgement end to end.
Reforecast the largest receipt (3,212 shard files plus metadata and merge), remaining batches and peak disk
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
On timeout, never treat an unacknowledged upload as lost. Stop dispatch,
verify quiescence and reconcile the previous proposal, remote tip and
all landed objects before another save. If the same archive is complete
verify it first. If unresolved, preserve a private incident and return.
Use a new label for a replacement save only after resolving the original.
Never repeat a fit or restart a completed reduction after a transport
timeout. If a final product exists use the final recovery procedure,
never receipt. After confirmed stop only, back up every final prefix, including any failed
key in a private incident archive if V rejects it, with a bounded attempt independent of acknowledgement. Reconcile all
objects and exits as in smoke before considering any interruption recovery.
An actual failed wave always returns for review.

~~~bash
source "$HOME/x316-width/env"
run=$(cat current-wave)
cat "$run/groups"
if test -f "$run/exits"; then cat "$run/exits"; fi
ps -eo pid,ppid,pgid,sid,stat,args
# Only after private inspection confirms no surviving writers
# Save only if no merge products exist and V accepts all published blocks.
test ! -e "$O/parts/merge.json"
if bash invoke head receipt; then
  timeout -k 10s 600s bash save wave-resume stopped
else
  echo 'Stop, secure failed evidence privately'
fi
~~~

If V rejects a published block, never stage or acknowledge it as verified.
After quiescence preserve failed and unreceipted bytes, including any partial
final products, in a separate private incident archive before teardown.
Use the following once for the quiescent tree. Keep this archive outside
the verified upload path. Run the incident-only download above with the
assigned attempt and exact emitted label. Never extract it
into a verified checkout or apply the public staging steps. Require a
confirmed private backup before cleanup.

~~~bash
source "$HOME/x316-width/env"
incident=$(basename "$(mktemp -d "$W/incident-XXXXXXXX")")
bucket=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
tar -C "$O" -czf "$incident.tgz" .
sha256sum "$incident.tgz" >"$incident.sha256"
timeout -k 10s 600s gcloud storage cp "$incident.tgz" "$incident.sha256" "$bucket/$(hostname -s)/$incident/" --if-generation-match=0
echo "$incident"
~~~

Record the incident separately. Its presence stops automatic recovery. Preserve failure and diagnostic receipts privately.
Stop for review on any unresolved or unexpected object. Never re-dispatch
from an invalid prefix or infer a successful step from file counts.

Launch one line only after all predecessor checks and pushes. Start all unfinished indices of the same side together through its one supervisor.
Never start a late peer while another exited peer has an unreceipted suffix.
Do not run both sides together. From operator plans rerun `Confirm-X316Census`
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
~~~

After all six base workers exit cleanly and their full receipt is remote,
require all 1,600 base IDs. Run prepare once, push its receipt with six
empty head headers and complete base, then confirm that remote tip before
starting head. On recovery with complete head headers and any head
captures skip prepare. No start for an already complete wave.

~~~bash
source "$HOME/x316-width/env"
bash invoke head prepare
timeout -k 10s 600s bash save wave-prepare stopped
~~~

~~~bash
source "$HOME/x316-width/env"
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

## Private pre-upload binding and independent verification

Install this watch in a second private IAP connection **before the first
save**, including manual and stopped saves. Monitor from the private
operator shell concurrently. Never wait for the save command to finish
before permitting upload. All saves use the same handshake. Use foreground
progress checks every two minutes or sooner even when waiting on a long
command. Watch continuously for proposals and completed uploads.

~~~bash
source "$HOME/x316-width/env"
touch proposed uploaded
tail -n +1 -s 1 -F proposed uploaded
~~~

For each new proposed line set $proof to the exact six fields in order:
snapshot, key, context SHA256, six-digit V receipt number, V receipt
SHA256, archive SHA256. Compare to V's latest receipt output for that
step and SHA256 of meta/context.json on the worker. Use the private
job log and immutable snapshot-specific proof file, never the last line
of a shared side log. Ignore previously handled lines after reconnect.
Before any ordinary snapshot upload persist the exact proposal and read it back. Receipt
zero must be wave-init, with the initial context verified independently
before any fits. Every later proposal must match its already recorded
context and extend or confirm its chain. Require one exact active VM.

~~~powershell
Confirm-X316Identity
if ($proof -cnotmatch '^snap-[A-Za-z0-9]{8} wave-(init|base|prepare|head|resume|final) [0-9a-f]{64} [0-9]{6} [0-9a-f]{64} [0-9a-f]{64}$') {
  throw 'Bad proposal'
}
$snapshot,$key,$anchorHash,$number,$receiptHash,$archiveHash=$proof -split ' '
if ($key -ceq 'wave-init' -and $number -cne '000000') { throw 'Initial receipt' }
$activeLog=@(Read-X316Journal | Where-Object branch -CEQ $branch)
if ($activeLog | Where-Object { $_.step -ceq 'proposal' -and $_.attempt -ceq $assigned -and $_.detail -clike "$snapshot *" }) { throw 'Reconcile existing proposal' }
if ($key -cne 'wave-init') {
  $priorAnchors=@($activeLog | Where-Object step -CEQ 'initial-anchor')
  if ($priorAnchors.Count -ne 1 -or $priorAnchors[0].detail -cnotlike "$anchorHash *") { throw 'Check anchor' }
}
Write-X316Receipt 'proposal' 'before-upload' $proof
if (-not (Read-X316Journal | Where-Object {
  $_.attempt -ceq $assigned -and $_.step -ceq 'proposal' -and $_.detail -ceq $proof
})) { throw 'No durable proposal' }
Confirm-X316Identity
gcloud @flags compute ssh $vm @ssh --command="cd x316-width && echo '$proof' > $snapshot.tmp && mv $snapshot.tmp $snapshot.permit"
~~~

After the matching uploaded line, set $originAttempt=$assigned and
$liveReceipt true only for a current wave-base or wave-head waiting for
acknowledgement. For historical snapshots use the listed origin with
$liveReceipt false. Do not reuse the prior active VM for historical reads.
Use the following instead of smoke's ordinary download block.

~~~powershell
Confirm-X316Identity
if ($snapshot -cnotmatch '^snap-[A-Za-z0-9]{8}$' -or
    $originAttempt -cnotmatch '^x316-width-census-[a-z]$' -or
    ($originAttempt -cne $assigned -and $originAttempt -cnotin $history) -or
    ($liveReceipt -and $originAttempt -cne $assigned)) { throw 'Snapshot identity' }
$originVM="study-$originAttempt-s1-of-1"
$dir=Join-Path $scratch "$originAttempt-$snapshot-$([guid]::NewGuid().ToString('N'))"
New-Item -ItemType Directory -Path $dir | Out-Null
Push-Location $dir
$object="$($c.artifacts)/$originVM/$snapshot/$snapshot"
gcloud @flags storage cp "$object.tgz" "$snapshot.tgz"
gcloud @flags storage cp "$object.sha256" "$snapshot.sha256"
$sum=(Get-FileHash "$snapshot.tgz" -Algorithm SHA256).Hash.ToLowerInvariant()
if ((Get-Content "$snapshot.sha256" -Raw).Trim() -cne "$sum  $snapshot.tgz") { throw 'Snapshot checksum' }
~~~

Omit tar -t on normal receipt. The following **operator-side standard-library** check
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
if ($key -cnotmatch '^(discover|wave-(base|head|init|resume|prepare|final))$') { throw 'Unexpected key' }
if ($liveReceipt -isnot [bool] -or ($liveReceipt -and $key -cnotin 'wave-base','wave-head')) { throw 'Check receipt mode' }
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
            assert key in ('wave-base','wave-head','wave-init','wave-resume','wave-prepare','wave-final')
            for side in ('base','head'):
                for j in range(1,7):
                    part = f'shard-{side}-{j:04d}'
                    ids = list(range(j-1,1600,6))
                    groups[part] = ids
                    allowed[key+'/'+part+'/part.json'] = part+'/part.json'
                    for i in ids:
                        allowed[f'{key}/{part}/{i:04d}.json.gz'] = f'{part}/{i:04d}.json.gz'
            extra=['meta/context.json']+[f'meta/{i:06d}.json' for i in range(3219)]
            if key=='wave-final':
                extra+=['merge.json','meta/report.json','meta/ledger.json','meta/final.json']
            for item in extra:
                allowed[key+'/'+item]=item
        if m.isdir():
            assert n in {key,key+'/meta',*(key+'/'+p for p in groups)} and n not in dirs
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
for part,ids in groups.items():
    stem = key+'/'+part+'/'
    names = {n for n in entries if n.startswith(stem)}
    if not names: continue
    count = len(names)-1
    assert names=={stem+'part.json',*(stem+f'{i:04d}.json.gz' for i in ids[:count])}
    prefixes[part]=ids[:count]
base_parts={p for p in groups if p.startswith('shard-base-')}
assert prefixes.keys() in (base_parts,groups.keys())
if key in ('wave-base','wave-init'):
    assert prefixes.keys()==base_parts
if key in ('wave-prepare','wave-head','wave-final') or prefixes.keys()==groups.keys():
    assert prefixes.keys()==groups.keys()
    assert all(prefixes[p]==groups[p] for p in base_parts)
if key=='wave-prepare':
    assert not any(prefixes[p] for p in groups.keys()-base_parts)
if key=='wave-final':
    assert prefixes==groups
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
    if kind in ('header','merge','block'):
        # load already checked the complete canonical envelope.
        counts['envelope.sha256']+=1
    if kind=='receipt':
        mark('context','context_sha256')
        if v['number']: mark('prior','previous_sha256')
        for path in v['files']: mark('file','files',path)
    if kind=='context':
        for path in v['inherited']: mark('inherited','inherited',path)
        for name in ('smoke','census'):
            for path in v['sources'][name]['files']:
                mark('source','sources',name,'files',path)
    if kind=='final':
        for field in ('context','receipt','merge','ledger','report'):
            mark('final',field+'_sha256')
    if kind=='ledger':
        for i in range(1602):
            for side in ('base','head'):
                mark('ledger','records',i,side+'_sha256')
    if kind in ('header','merge','context'):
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
def rawhash(b):
    return hashlib.sha256(b).hexdigest()
def meta(item,kind):
    n=key+'/meta/'+item+'.json'
    b=read(n)
    v=json.loads(b)
    assert b==encode(v)+b'\n'
    return v,rawhash(b)
def pinned(pin,prefix):
    cmd=['git','-C',r'$plans']
    paths=subprocess.check_output(cmd+['ls-tree','-r','--name-only',pin,'--',prefix+'/']).decode().splitlines()
    return {p:rawhash(subprocess.check_output(cmd+['cat-file','blob',pin+':'+p])) for p in paths}
with open('private-inspection.txt','x',encoding='utf8') as audit:
    ctx,anchor=meta('context','context')
    assert ctx['schema']==2 and ctx['declaration']==s['declaration'] and ctx['environment']==s['environment']
    inherited={}
    for src,pin,prefix,size in [('smoke','$smoke','$source',6),('census','$first','$rel',85)]:
        files=pinned(pin,prefix)
        assert len(files)==size and ctx['sources'][src]==dict(commit=pin,files=files)
        inherited.update({p[len(prefix)+1:]:h for p,h in files.items()})
    assert inherited==ctx['inherited'] and len(inherited)==91
    for side in ('base','head'):
        assert ctx['sources'][side]['commit']==s['declaration'][side]
    assert ctx['sources']['verifier']['commit']=='8f693ae556ce7615a5dd532ae39359d04d5b6bb8'
    assert ctx['sources']['verifier']['files']['tests/studies/curve_levels_resume.py']=='c16604d4812dfd8c0cb8733af9f81c57b54b56acbddb6cf93abe16367e784085'
    assert ctx['sources']['verifier']['files']['tests/studies/curve_levels_confidence.py']=='d1b14d6ad4ae5799423d99410980416b881a86330b1a4d50ab666c586a61af35'
    assert ctx['sources']['head']['files']['tests/studies/curve_levels_replay.py']=='68d522b835a566acee35e4e4f0f0d823130490624ae91f01fe3755f03fb358d2'
    inspect('context',ctx,'context')
    current={p:h for p,h in inherited.items() if p.startswith('smoke-')}
    for n in entries:
        if allowed[n].startswith('shard-'):
            current[allowed[n]]=rawhash(read(n))
    assert inherited.items()<=current.items()
    receipts=sorted(allowed[n] for n in entries if re.fullmatch('meta/[0-9]{6}\\.json',allowed[n]))
    assert receipts
    prior=None
    saved={}
    for i,path in enumerate(receipts):
        assert path==f'meta/{i:06d}.json'
        r,sha=meta(f'{i:06d}','receipt')
        now=r['files']
        assert r==dict(context_sha256=anchor,previous_sha256=prior,number=i,files=now)
        assert saved.items()<now.items()<=current.items()
        if i==0: assert now==inherited
        for part,ids in groups.items():
            bits=[f'{part}/{j:04d}.json.gz' in now for j in ids]
            assert bits==sorted(bits,reverse=True) and (not any(bits) or part+'/part.json' in now)
        inspect(path,r,'receipt')
        prior,saved=sha,now
    assert saved==current
    if key=='wave-init': assert current==inherited
    print('context',anchor,'receipt',len(receipts)-1,prior)
    if prefixes:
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
    if key=='wave-final':
        ledger,lh=meta('ledger','ledger')
        expected=[('smoke',i) for i in range(2)]+[('shard',i) for i in range(1600)]
        assert ledger['schema']==1 and [(x['phase'],x['index']) for x in ledger['records']]==expected
        for x in ledger['records']:
            i=x['index']
            j=1 if x['phase']=='smoke' else 1+i%6
            for side in ('base','head'):
                name=f"{x['phase']}-{side}-{j:04d}/{i:04d}.json.gz"
                assert x[side+'_sha256']==current[name]
        assert 44 in ledger['census']['review_ids']
        witness=ledger['records'][46]
        for side in ('base','head'):
            old=witness[side]['archive']
            new=witness[side]['current']
            assert (old['covered'],old['rejected'],new['covered'],new['rejected'])==(1,1,1,0)
        for name in ('covered','rejected'):
            matrix=ledger['census']['transitions_old_new'][name]
            assert set(matrix)=={'00','01','10','11'} and sum(matrix.values())==1600
        assert sum(sum(row.values()) for row in ledger['census']['joint_covered_rejected'].values())==1600
        inspect('ledger',ledger,'ledger')
        b=read(key+'/meta/report.json')
        v=json.loads(b)
        assert b==encode(v)+b'\n' and v['version']==2
        assert v['draws']==1600 and v['required']==1592
        assert [x['index'] for x in v['ledger']]==list(range(1600))
        assert [x['seed'] for x in v['ledger']]==s['declaration']['seeds']
        assert v['proposal']['authorized'] is False
        print('blockers',v['blockers'])
        inspect('report',v,'report')
        mb=read(key+'/merge.json')
        final,_=meta('final','final')
        assert final==dict(context_sha256=anchor,receipt_sha256=prior,merge_sha256=rawhash(mb),
                           ledger_sha256=lh,report_sha256=rawhash(b),blockers=v['blockers'])
        inspect('final',final,'final')
        v=load(mb)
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
pathlib.Path('independent.txt').write_text(
    f'$snapshot {key} {anchor} {len(receipts)-1:06d} {prior} $sum',encoding='ascii')
print('verified',key,len(entries))
"@ | python -I -
Pop-Location
~~~

Set $initialObserved to Boolean true only for the first uninterrupted
wave-init transfer with its original V output observed in this session.
Use false for all other receipts and every recovery, including unseen uploads.
Compare the independently recomputed tuple with the durable pre-upload
proposal before staging. On a VM loss, discover previously unseen labels
from the private bucket inventory. The local uploaded journal is unnecessary.
Recompute from the downloaded archive and all canonical receipt bytes.
Use the recorded pre-upload tuple, the original verified context and
receipt zero and every committed predecessor. A missing proposal or
initial anchor, changed tuple or divergent chain requires review, even
if the files look complete. A recovered upload never receives live ack.

~~~powershell
$observed=Get-Content -Raw -LiteralPath "$dir/independent.txt"
$journal=@(Read-X316Journal)
$matchesForOrigin=@($journal | Where-Object {
  $_.branch -ceq $branch -and $_.attempt -ceq $originAttempt -and
  $_.step -ceq 'proposal' -and $_.state -ceq 'before-upload' -and $_.detail -clike "$snapshot *"
})
if ($matchesForOrigin.Count -ne 1 -or $matchesForOrigin[0].detail -cne $observed) { throw 'Unbound archive' }
$snapshot,$key,$anchorHash,$number,$receiptHash,$archiveHash=$observed -split ' '
$zero=(Get-FileHash "$dir/verified/meta/000000.json" -Algorithm SHA256).Hash.ToLowerInvariant()
$anchorDetail="$anchorHash $zero"
$anchors=@($journal | Where-Object { $_.branch -ceq $branch -and $_.step -ceq 'initial-anchor' })
if ($key -ceq 'wave-init' -and $anchors.Count -eq 0 -and $originAttempt -ceq $assigned -and $number -ceq '000000' -and $initialObserved -eq $true) {
  if ($zero -cne $receiptHash) { throw 'Receipt zero mismatch' }
  Write-X316Receipt 'initial-anchor' 'checked' $anchorDetail
  $anchors=@(Read-X316Journal | Where-Object { $_.branch -ceq $branch -and $_.step -ceq 'initial-anchor' })
}
if ($anchors.Count -ne 1 -or $anchors[0].detail -cne $anchorDetail) { throw 'Anchor missing or changed' }
Write-X316Receipt 'independent' 'checked' "$originAttempt $observed"
~~~

Require the final verified line and all applicable parts. Compare the printed
context and receipt hashes with V and record both, including receipt number,
in the operator log before staging. Require exact equality for all overlaps.
Use private-members.txt as the listing. On failure keep partially extracted
files private for reconciliation. Never stage a partial verification.
Absent parts are possible only for stopped recovery before header creation.
A loss stops dispatch. Keep its verified failure block for the row.
Discard no evidence. For historical receipts compare all twelve applicable prefix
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
$scope = @($rel)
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
directories plus context and every consecutive receipt. Final adds exactly
merge.json and meta/{ledger,report,final}.json. Check actual
Git blob lists against VM contents before releasing the worker. Compare
the final remote index to V's exact receipt, including inherited base
bytes and excluding only the separately pinned smoke files.

After a current side batch has passed verification and the remote tip
matches, issue one acknowledgement from the private operator shell. Set `$liveReceipt` true only for an active transfer awaiting this exact
snapshot. Set it false for stopped, recovered or non-wave receipts. Never
acknowledge a stale, failed or uncertain receipt. Poll uploaded every second
on a dedicated private connection during dispatch using smoke's watch with
`sleep 1`. Do not wait for the two-minute human check to begin receipt processing.

~~~powershell
$tip = git -C $ck rev-parse HEAD
Confirm-X316Identity
Write-X316Receipt $key 'verified' "$originAttempt $observed $tip"
if ($key -cin 'wave-base','wave-head' -and $liveReceipt -eq $true) {
  if ($sum -cnotmatch '^[0-9a-f]{64}$') { throw 'Archive digest' }
  gcloud @flags compute ssh $vm @ssh --command="cd x316-width && echo '$key $sum' > $snapshot.pending && mv $snapshot.pending $snapshot.ack"
}
~~~

## Final ledger, width report and byte verification

After complete base and head receipts are verified and pushed, use V
from head. No old merge or reduction CLI. Keep foreground polling every
two minutes through status, transfer and cleanup. On restoration use
finish only to complete a verified strict prefix of the four final files
in the order below. No finished artifact may be rewritten. If all four
are present require the original disposition before proceeding. If verify
already completed require its durable receipt and do not repeat it.
Ambiguous status or failed integrity goes to the row.

~~~bash
source "$HOME/x316-width/env"
cat >final-pass <<'SH'
#!/bin/bash
source "$HOME/x316-width/env"
[[ $1 == finish || $1 == verify ]]
log=$(mktemp "$W/$1-XXXXXXXX")
if bash invoke head "$1" >"$log" 2>&1; then rc=0; else rc=$?; fi
echo "$rc" >"$log.exit"
[[ $rc == 0 || $rc == 2 ]]
sha256sum "$O/parts/merge.json" "$O/meta/"{ledger,report,final}.json
head/.venv/bin/python -I - "$O" "$rc" "$log" <<'PY'
import json,sys
from pathlib import Path
root=Path(sys.argv[1])
status=int(sys.argv[2])
report=json.loads((root/'meta/report.json').read_bytes())
final=json.loads((root/'meta/final.json').read_bytes())
assert final['blockers']==report['blockers']
assert status==(2 if report['blockers'] else 0)
if status:
    assert Path(sys.argv[3]).read_text().splitlines()[-1]=="Stop registration and adaptive work: "+str(report['blockers'])
print(status,report['blockers'])
PY
for tree in base head verifier; do test -z "$(git -C "$tree" status --porcelain)"; done
SH
bash final-pass finish
~~~

Immediately record actual V status, exact message and blocker list, latest
receipt number and digest, context and four output hashes privately.
Preserve a valid adverse outcome (exit 2) just like exit 0. Require V's
original merge over 14 parts, exact smoke/census equality, 3,200 capture
digests and all paired checks. Save once if not already remote.

~~~bash
source "$HOME/x316-width/env"
timeout -k 10s 600s bash save wave-final stopped
~~~

After verified push (or restored identical complete products), run the
pending independent byte check. Both passes must verify source bytes
twice, reproduce the ordered projections, all 56 view comparisons per
ID, and preserve the same hashes, blocker list and exit status.

~~~bash
source "$HOME/x316-width/env"
bash final-pass verify
~~~

Any execution error, mismatch, partial or unexplained outcome blocks
acceptance. Retain the original adverse report. No registration or
adaptive work on a blocker. The row reviews **every** confidence transition
against [diagnosis](rejection-diagnosis.md), including signed changes and
the endpoint crossing truth or zero in each direction. Require both smoke
witnesses separately and one count per original census ID. Tabulate both
binary transition matrices and joint covered/rejected transitions. Confirm
ID 44 directly, with no exception. Report actual scale and current plugin
p unavailable. Never promote a diagnostic proposal to a live answer.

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

Before teardown require confirmed backup, including durable custody of any
incident and verified retention of all failures. Use only the bound active
identity below on every exit path. If already absent skip deletion and
still check for its disk. Never use $originVM or $historyVM for deletion.

~~~powershell
Confirm-X316Identity
gcloud @flags compute instances list
# Only if this exact worker is present and owns the verified backup
Confirm-X316Identity
gcloud @flags compute instances delete $vm --zone=$($c.zone)
Confirm-X316Identity
gcloud @flags compute instances list
gcloud @flags compute disks list
~~~

Require both absent. Record that privately. Clean only
after verified pushes and receipt. Scratch: disposable VM ~/x316-width
including restored files, archives, logs, out, report and helpers, ~/wait_run.py
and tool caches. Operator temporary x316-width-census including the checkpoint
worktree, private inspections, sends and downloads. Keep unresolved evidence
private through handoff.
