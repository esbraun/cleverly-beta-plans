# X314 registered shard runner

PRIORITY: fix study

**Provisional. No dispatch.** Require documented outside clearance of
the findings in `independent-plan-review.md` before any registered draws,
the extension analysis, frozen declaration,
clean independent design and implementation reviews including this procedure,
clean pushed library upstream with `REVIEWED = True` and separate successful
smoke at that pin. Await a written assignment giving full immutable Git pins
LIB and PLANS (including this brief), library BRANCH, cells, replicates, expected
keys per index, common K, wave order, owners (including separate merge runner),
rates, time through push, whole reservation hours H including setup and upload
and total cost through merge and recovery. No defaults. Recheck both repos,
Red main, ownership, reviews and overlapping work before each launch.

One run-only runner and checkpoint writer per assigned I/K. GCP Spot only.
No local compute, code or artifact edits, selection, gate reading, reruns to
change results, PR or registration. Run all declared keys assigned by
`RUN.checkpoint_files` including the primary on I=K. Never split cells by hand.

## Private operator

Use [study-vm](../../guide/study-vm.md) and the **Operator** section of
[forecast-brief](forecast-brief.md#operator) at PLANS. Use Windows Python
3.13 with Pacific timezone data. In a dedicated private operator session per
index use that first PowerShell block's settings, flags, Invoke-Checked,
Show-Inventory and Show-Preflight definitions. **Replace** its label through
wave lines with these, after setting assigned integer I, K, H, new nonsensitive
label, actual approved zone, LIB, PLANS, BRANCH, expected key count N and
absolute new durable private directory root outside Git. No forecast pins,
hours or commands. Preserve the definitions and inputs in the private file
named by X314_ENV. Keep mutable state separately.

```powershell
if ($K -lt 2 -or $K -gt 999 -or $I -lt 1 -or $I -gt $K -or $H -lt 1 -or $H -gt 12) { throw 'Invalid assignment' }
$part = "$I-of-$K"
$vm = "study-$label-s$part"
$wave = @('tools/study_vm.py',$label,'--shards',"$K",'--indices',"$I",'--hours',"$H",'--zone',$zone)
$ckpt = "codex/x314-s$part-ckpt"
$prefix = "rows/X314/shard-data/$part"
$wt = Join-Path $root 'publisher'
$chain = Join-Path $root 'chain'
$ref = Join-Path $root 'reference.json'
$sshFlags = @("--zone=$zone",'--tunnel-through-iap')
```

From the clean plans checkout check the trusted plans origin and library
upstream. First assignment only, require unused local and remote checkpoint
branch and empty prefix. Keep the publisher separate through replacements.

```powershell
. $env:X314_ENV
foreach ($pin in @($LIB,$PLANS)) {
    if ($pin -cnotmatch '^[0-9a-f]{40}$') { throw 'Bad pin' }
}
if ((Invoke-Checked git rev-parse HEAD) -cne $PLANS -or (Invoke-Checked git status --porcelain)) { throw 'Wrong plans tree' }
$fetchUrls = @(Invoke-Checked git remote get-url --all origin)
$pushUrls = @(Invoke-Checked git remote get-url --push --all origin)
$allowed = @('https://github.com/esbraun/cleverly-beta-plans.git','git@github.com:esbraun/cleverly-beta-plans.git')
if ($fetchUrls.Count -ne 1 -or $pushUrls.Count -ne 1 -or $fetchUrls[0] -cnotin $allowed -or $pushUrls[0] -cne $fetchUrls[0]) { throw 'Unsupported origin' }
if ((Invoke-Checked gh api --hostname github.com repos/esbraun/cleverly-beta-plans --jq '.permissions.push') -cne 'true') { throw 'Missing REST access' }
$remote = Invoke-Checked git ls-remote --exit-code https://github.com/esbraun/cleverly-tmle.git "refs/heads/$BRANCH"
if ($remote -cne "$LIB`trefs/heads/$BRANCH") { throw 'Wrong upstream' }
```

```powershell
. $env:X314_ENV
if (Invoke-Checked git ls-remote --refs origin "refs/heads/$ckpt") { throw 'Existing checkpoint' }
New-Item -ItemType Directory -Path $root | Out-Null
New-Item -ItemType Directory -Path $chain | Out-Null
Invoke-Checked git worktree add --detach --no-checkout $wt $PLANS
Invoke-Checked git -C $wt sparse-checkout set --cone $prefix
Invoke-Checked git -C $wt checkout --detach $PLANS
Invoke-Checked git -C $wt switch -c $ckpt $PLANS
if (Test-Path -LiteralPath (Join-Path $wt $prefix)) { throw 'Existing data' }
$parent = $PLANS
$tip = 'root'
```

Before every reservation repeat the origin checks in the dedicated publisher
using `git -C $wt` and check both identities privately for approved public
attribution. Require the assigned writer and working Git and GitHub CLI
authentication for the same repository. Hold on ambiguity.

```powershell
. $env:X314_ENV
$publisherFetch = @(Invoke-Checked git -C $wt remote get-url --all origin)
$publisherPush = @(Invoke-Checked git -C $wt remote get-url --push --all origin)
if ($publisherFetch.Count -ne 1 -or $publisherFetch[0] -cne $fetchUrls[0]) { throw 'Publisher fetch mismatch' }
if ($publisherPush.Count -ne 1 -or $publisherPush[0] -cne $fetchUrls[0]) { throw 'Publisher push mismatch' }
Invoke-Checked git -C $wt var GIT_AUTHOR_IDENT
Invoke-Checked git -C $wt var GIT_COMMITTER_IDENT
```

Maintain an append-only trusted private ledger outside scratch and Git.
Record pins, index, initial parent and tip, attempt, owned ID and zone,
paths, deadlines, reference hash, each pending digest and kind directly from
trusted SSH **before upload**, every upload attempt, verified counts,
returned commit and tip, durable location and acknowledgment separately with
UTC times. Persist before advancing and restore variables from it after
reconnect. Never trust bucket listings, public branches or downloaded files
to select digests. No credentials, identifiers, raw output, logs or private
paths in public reports.

For **every** launch including replacements, serialize creation with the
orchestrator. Execute forecast Operator's standalone `Show-Preflight` block
as preview and again immediately before launch. Apply all its fleet, billing,
lock and ownership checks with **0.13 × H USD** new compute for this index
plus extras. Include all pending starts in the shared three-VM maximum and
all commitments, billing lag, storage and transfers in the shared USD 50
Pacific monthly cap before credits. Hold on uncertainty, block, overrun or
month crossing. Require unused name and prefix. Only then use its single
`try` launch block, record ID, poll its ready block and use its IAP SSH block.
On failure inspect inventory, operations, reservations and locks and stop.
Never retry blindly, bypass controls or alter other resources.

## VM setup and dispatch

Use only attached identity. Put the assigned public shell variables PLANS,
BRANCH, LIB, I and K in ~/pins. Each VM block runs from a fresh SSH shell.

```bash
set -euo pipefail
source ~/pins
cd ~
mkdir ops
git init -q plans
git -C plans remote add origin https://github.com/esbraun/cleverly-beta-plans.git
git -C plans fetch -q --depth 1 --filter=blob:none origin "$PLANS"
test "$(git -C plans rev-parse FETCH_HEAD)" = "$PLANS"
for f in rows/X314/shard.sh rows/X314/shard_backup.py tools/wait_run.py
do
    git -C plans show "$PLANS:$f" > "ops/${f##*/}"
    test -s "ops/${f##*/}"
    test "$(git hash-object "ops/${f##*/}")" = "$(git -C plans rev-parse "$PLANS:$f")"
done
bash ~/ops/shard.sh setup "$BRANCH" "$LIB" "$I/$K"
```

Save printed SHA256 as refSha over SSH. On replacement require the same
digest and retain the original reference. First setup only, copy it privately.

```powershell
. $env:X314_ENV
Invoke-Checked gcloud @flags compute scp @sshFlags "${vm}:~/x314/reference.json" $ref
if ($refSha -cnotmatch '^[0-9a-f]{64}$' -or (Get-FileHash -LiteralPath $ref).Hash -ne $refSha) { throw 'Reference mismatch' }
$id = (Get-Content -Raw -LiteralPath $ref | ConvertFrom-Json).identity
if ($id.shard -cne "$I/$K" -or $id.head -cne $LIB -or $id.keys -ne $N -or !$id.declared) { throw 'Wrong assignment' }
```

Check replicates and run key against the assignment. On recovery transfer
the chain below **before** start. Add REF_SHA and TIP from the ledger to
~/pins (root only for authorized fresh work). Start once.

```bash
set -euo pipefail
source ~/pins
bash ~/ops/shard.sh start "$REF_SHA" "$TIP"
```

[shard.sh](shard.sh) enforces eight CPUs, five single-thread limits,
clean upstream, LF, review flag, sparse study checkout and locked Python
3.13. It alone invokes `.venv/bin/python -u -m tests.canonical.drtmle-sparse-support.regenerate --jobs 8 --shard "$I/$K" --output "$HOME/x314/out"`
from ~/x314/lib with stdout outside output. No direct invocation.

## Foreground checks and receipts

Stay active through verified push. Never end the turn mid-run. Repeat the
following foreground call continuously, including after acknowledgment.
The wrapper calls wait_run for up to two minutes polling every 15 seconds.
Poll the operator bridge every two minutes during long calls. Budget 30
minutes of command timeout for capture retries. Use a separate operator
clock. Require the next durable verified backup and confirmed push within
30 minutes of the previous verified backup or start for the first. Also
bound capture spacing to 30 minutes and push spacing to one hour. Use
the earliest of these deadlines and VM expiry. Log UTC for each stage.

Budget capture including retries, upload, download, verification, publication
(at least five minutes for Git plus fallback), retention and ack using the
assignment's measured allowances updated to the higher observed times.
Hold dispatch if no feasible cycle. Force `bash ~/ops/shard.sh snapshot`
in place of check by five minutes after the previous capture or start,
earlier at part completion or when the remaining budget plus five minutes
of margin requires it. Start immediately after ack if already due. Never
wait for the automatic 20-minute trigger. While pending, a second check
can observe exit but cannot produce a new receipt.

Two ten-minute captures and one ten-minute upload alone can miss the
deadline. Reassess every two minutes. Alert row and orchestrator immediately
on a retry, first stage overrun or remaining margin under five minutes.
Hold subsequent dispatches and request recovery guidance. Continue active
monitoring and securing the existing receipt. If the deadline is threatened
or missed record the gap as an incident and keep the hold until cleared.
Never clear pending, ack early, abandon evidence or start a second driver.
Record throughput and
projected finish at first checkpoint against assignment including overhead.
Alert row on projected delay over 50%, zero progress or expiry risk.

```bash
source ~/pins
bash ~/ops/shard.sh check
```

0 running, 10 finished, 11 stopped. Independently process **every pending**
receipt including an older running capture after exit. 12 means failed
capture, 2 ambiguous identity or contention. Inspect privately, resolve
contention or transient errors and repeat check only. Hold on unresolved
errors. No exit code alone proves success.

Record pending SHA as next and its trailing capture type as kind on
the operator, then use that SHA's exact value at the prompt.
Save the attempt immediately and require uploaded confirmation.

```bash
set -euo pipefail
source ~/pins
read -r -p 'Pending SHA256: ' next
bash ~/ops/shard.sh upload "$next"
```

On operator set attempt from SSH. Download into a new folder. Only fetch
the receipt and exact declared files. No unpacking or loading pickles.

```powershell
. $env:X314_ENV
if ($next -cnotmatch '^[0-9a-f]{64}$' -or $attempt -cnotmatch '^upload-[0-9]{8}T[0-9]+$') { throw 'Bad receipt coordinates' }
$download = Join-Path $chain $next
New-Item -ItemType Directory -Path $download | Out-Null
$src = "$($c.artifacts)/$vm/$attempt/$next"
$receipt = Join-Path $download 'receipt.json'
Invoke-Checked gcloud @flags storage cp "$src/receipt.json" $receipt
if ((Get-FileHash -LiteralPath $receipt).Hash -ne $next) { throw 'Wrong receipt' }
$meta = Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
Invoke-Checked gcloud @flags storage cp "$src/private.bin" (Join-Path $download 'private.bin')
for ($j=0; $j -lt $meta.parts.Count; $j++) {
    $name = '{0:D6}.bin' -f $j
    Invoke-Checked gcloud @flags storage cp "$src/$name" (Join-Path $download $name)
}
```

Only for cleared receipts use the pinned publisher. It verifies the private
download, stages only receipt and numbered parts, checks exact Git bytes
and confirms the remote. Keep every private folder durably including
private.bin. Never stage private metadata or logs.

```powershell
. $env:X314_ENV
if ($meta.cleared -ne $true) { throw 'Private hold' }
$result = Invoke-Checked python -B rows/X314/shard_push.py --worktree $wt --ref $ref --ref-sha $refSha --download $download --parent $parent --tip $tip --next $next | ConvertFrom-Json
if ($result.tip -cne $next -or $result.total -ne $N -or $result.commit -cnotmatch '^[0-9a-f]{40}$') { throw 'Wrong checkpoint' }
if ($result.final -ne ($kind -ceq 'finished') -or ($result.final -and $result.completed -ne $N)) { throw 'Wrong terminal state' }
```

Save result and original arguments privately before ack. After durable
retention and confirmed push only, acknowledge that same digest.

```bash
set -euo pipefail
source ~/pins
read -r -p 'Verified SHA256: ' next
bash ~/ops/shard.sh ack "$next"
```

Record acknowledgment, advance parent to result.commit and tip to
result.tip, then check again. Success requires exit 10 and acknowledged
finished at the verified final tip with all keys. Acknowledged stopped
means preserve and return failure to the row.

## Confirmed commit_refs rejection only

For a lost response first read the remote and replay the publisher as below.
Use this fallback only after a persistent, explicitly diagnosed server-side
`commit_refs` rejection of the publisher's checked child, with the original
exclusive writer, unchanged clean worktree, cleared download and ledger
arguments. If the helper suppressed stderr, diagnose with one private
identical push of that checked HEAD using
`Invoke-Checked git -C $wt push --no-follow-tags --recurse-submodules=no origin "HEAD:refs/heads/$ckpt"`
after confirming the remote is still absent for root or at parent otherwise.
On success replay the publisher directly. Hold on other errors.

Record the local checked child SHA privately. This operator block reads
only committed public blobs. It checks the receipt digest and exact delta,
recreates the same tree and single-parent commit message, then creates
the first ref or advances the existing ref without force. Save the printed
candidate SHA privately **before** the separate ref step.

```powershell
. $env:X314_ENV
$child = Invoke-Checked git -C $wt rev-parse HEAD
if (Invoke-Checked git -C $wt status --porcelain) { throw 'Dirty publisher' }
@'
import base64, hashlib, json, re, subprocess, sys
wt, child, parent, part, pending = sys.argv[1:]
def require(ok):
    if not ok:
        raise SystemExit("REST verification failed")
def git(*args):
    return subprocess.check_output(["git","--no-replace-objects","-C",wt,*args])
def post(path, **fields):
    result = subprocess.run(["gh","api","--hostname","github.com","-X","POST",
        "repos/esbraun/cleverly-beta-plans/git/"+path,"--input","-"],
        input=json.dumps(fields).encode(),stdout=subprocess.PIPE,check=True)
    return json.loads(result.stdout)
require(re.fullmatch(r"[1-9][0-9]*-of-[1-9][0-9]*",part))
require(re.fullmatch(r"[0-9a-f]{64}",pending))
message = "X314 checkpoint "+part.replace("-of-","/")+" "+pending
require(git("show","-s","--format=%P%n%B",child).decode().rstrip("\n")==parent+"\n"+message)
prefix = "rows/X314/shard-data/"+part+"/"+pending+"/"
def read(name):
    return git("cat-file","blob",child+":"+prefix+name)
receipt = read("receipt.json")
require(hashlib.sha256(receipt).hexdigest()==pending)
meta = json.loads(receipt)
require(meta["cleared"] is True)
expected = {"receipt.json":pending}
expected.update({f"{j:06}.bin":p[0] for j,p in enumerate(meta["parts"])})
changes = git("diff-tree","--no-renames","--no-commit-id","-r","--name-status",parent,child)
require(changes.decode().splitlines()==sorted("A\t"+prefix+n for n in expected))
entries = []
for name, digest in expected.items():
    raw = read(name)
    require(hashlib.sha256(raw).hexdigest()==digest)
    sha = post("blobs",encoding="base64",content=base64.b64encode(raw).decode())["sha"]
    require(sha==git("rev-parse",child+":"+prefix+name).decode().strip())
    entries.append(dict(path=prefix+name,mode="100644",type="blob",sha=sha))
tree = post("trees",base_tree=git("rev-parse",parent+"^{tree}").decode().strip(),tree=entries)["sha"]
require(tree==git("rev-parse",child+"^{tree}").decode().strip())
made = post("commits",message=message,parents=[parent],tree=tree)
require(made["tree"]["sha"]==tree and made["message"]==message)
require([p["sha"] for p in made["parents"]]==[parent])
print(made["sha"])
'@ | python -B - $wt $child $parent $part $next
if ($LASTEXITCODE -ne 0) { throw 'REST creation failed' }
```

Set candidate from the ledger. On lost ref response read the remote
before any further action. Skip the write if already at candidate.

```powershell
. $env:X314_ENV
if ($candidate -cnotmatch '^[0-9a-f]{40}$') { throw 'Invalid candidate' }
$api = 'repos/esbraun/cleverly-beta-plans/git/refs'
$branchRef = "refs/heads/$ckpt"
$prior = @(Invoke-Checked git ls-remote --refs origin $branchRef)
if ($prior.Count -eq 1 -and $prior[0] -ceq "$candidate`t$branchRef") {
    Write-Output 'Already published'
} elseif ($tip -ceq 'root' -and $prior.Count -eq 0) {
    Invoke-Checked gh api --hostname github.com -X POST $api -f "ref=$branchRef" -f "sha=$candidate" --jq '.object.sha'
} elseif ($tip -cne 'root' -and $prior.Count -eq 1 -and $prior[0] -ceq "$parent`t$branchRef") {
    Invoke-Checked gh api --hostname github.com -X PATCH "$api/heads/$ckpt" -f "sha=$candidate" -F force=false --jq '.object.sha'
} else { throw 'Unexpected remote' }
Invoke-Checked git -C $wt fetch --no-tags origin $branchRef
if ((Invoke-Checked git -C $wt rev-parse FETCH_HEAD) -cne $candidate) { throw 'Wrong fetch' }
if ((Invoke-Checked git -C $wt rev-parse "$candidate^{tree}") -cne (Invoke-Checked git -C $wt rev-parse "$child^{tree}")) { throw 'Changed tree' }
if ((Invoke-Checked git -C $wt show -s '--format=%P' $candidate) -cne $parent) { throw 'Changed parent' }
if ((Invoke-Checked git -C $wt status --porcelain) -or (Invoke-Checked git -C $wt symbolic-ref HEAD) -cne $branchRef -or (Invoke-Checked git -C $wt rev-parse HEAD) -cne $child) { throw 'Publisher moved' }
Invoke-Checked git -C $wt switch --detach $candidate
Invoke-Checked git -C $wt update-ref $branchRef $candidate $child
Invoke-Checked git -C $wt switch $ckpt
```

Replay the full pinned publisher block with the **original** parent,
tip, reference, download and next. Require its checked commit to equal
candidate. Record that returned pair before normal ack. Hold on any
discrepancy or interruption during local reconciliation. Preserve both
commit IDs. Never move another branch or force a remote update.

## Interruptions and private hold

- Reconnect to the owned ID. Inspect started, pid, current, pending,
  uploaded markers, status, logs, session and output privately. Resume
  checks. Never repeat start on lost response. Reconcile all attempts
  including newer pending uploads before recovery. Preserve partial copies
  separately. Retry transfer only for diagnosed transport loss with the
  same trusted SHA using upload's fresh attempt. Resolve lost ack by
  checking current and pending before acting.
- For lost push response replay identical publisher arguments at the
  original parent and tip per [shard_push.py](shard_push.py). Hold dirty
  or unexplained state for private recovery. Never force or bypass checks.
- On uncleared receipt retain the entire download and run **only** this
  private diagnostic against the preceding public chain. Expect nonzero
  private-only refusal. Any other error also holds. Never push, acknowledge,
  extend, restore, strip, skip or retry affected work. Preserve evidence
  privately and report sanitized failure immediately.

```powershell
. $env:X314_ENV
python -B rows/X314/shard_backup.py verify --ref $ref --ref-sha $refSha --chain (Join-Path $wt $prefix) --tip $tip --download $download --next $next
```

- After preemption verify VM and disk gone. Finish verification and push
  of any complete independently authenticated pending upload. Record lost
  VM acknowledgment separately. Return final data for private reconciliation
  without rerun. Hold any ambiguous, missing or sensitive evidence. Only
  after row clearance and fresh assignment resume from latest verified
  nonfinal pair on identical template, environment, pins and I/K with new
  label and full preview. No root restart without explicit clearance.
  For each verified ancestor through tip in order set digest from ledger
  and copy its complete private folder after setup, before start.

```powershell
. $env:X314_ENV
if ($digest -cnotmatch '^[0-9a-f]{64}$') { throw 'Bad ancestor' }
Invoke-Checked gcloud @flags compute scp @sshFlags --recurse (Join-Path $chain $digest) "${vm}:~/x314/chain/"
```

Start validates and restores into new output. Confirm reuse in private
progress and checkpoint counts. No alternate platform or changed K.

## Handoff and cleanup

Scratch: VM ~/pins, ~/plans, ~/ops, ~/x314 including lib, out/checkpoints,
chain and logs, ~/.cache/uv and ~/.local/share/uv. Operator root contains
reference, private chain and publisher. Record any recovery copies privately.

After acknowledged verified final push set verified true and execute only
the **first** [forecast Cleanup](forecast-brief.md#cleanup) block immediately
with recorded instanceId. Confirm VM and disk gone. On error always run
Show-Inventory, preserve evidence, coordinate prompt owned resource cleanup
privately and report leftovers. Leave bucket retention intact.

Report completion or failure once with index, counts, rates, elapsed time,
pins, checkpoint commit, tip, interruptions and cleanup status. Hand the
separate assigned merge runner the trusted private reference, its SHA,
ordered receipt ledger and **all** verified private SHA folders through
final via private storage. Keep until receipt and downstream release.
Public checkpoint bytes alone cannot restore a shard.

After release set releasedDigests to the ledger's exact released digest
list. Verify absolute paths and ownership, clean publisher at
confirmed commit and absence of unrelated files or links. Remove only
that worktree, reviewed private files and empty directories. Retire private
attempt settings when recovery is no longer needed. Record cleanup.

```powershell
. $env:X314_ENV
if ((Invoke-Checked git -C $wt status --porcelain) -or (Invoke-Checked git -C $wt rev-parse HEAD) -cne $parent) { throw 'Publisher changed' }
Invoke-Checked git worktree remove $wt
Remove-Item -LiteralPath $ref
foreach ($digest in $releasedDigests) {
    if ($digest -cnotmatch '^[0-9a-f]{64}$') { throw 'Bad released digest' }
    $folder = Join-Path $chain $digest
    foreach ($file in (Get-ChildItem -LiteralPath $folder -File)) {
        if ($file.Name -cnotmatch '^(receipt\.json|private\.bin|[0-9]{6}\.bin)$') { throw 'Unexpected file' }
        Remove-Item -LiteralPath $file.FullName
    }
    [IO.Directory]::Delete($folder)
}
[IO.Directory]::Delete($chain)
[IO.Directory]::Delete($root)
```
