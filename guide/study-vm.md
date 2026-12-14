# Google VM fallback for Python studies

Use [Where a study runs](studies.md#where-a-study-runs) before choosing compute. Try Codex
Cloud or Claude Cloud first. The row thread records why those cannot take the work, the
measured rate, the expected time to a pushed result and the budget for **all** shards.
The coordinator assigns a run-only runner with private access. A VM supplies CPUs, never a
replacement for design review, a runner, checkpoint pushes or registration. Copy the relevant
steps and exact commands into each [runner brief](studies.md#runner-briefs).

## Access and cost

This repository is public. Keep cloud identifiers, account details, credentials, bucket URIs,
console links, raw CLI output and unsanitized logs out of Git, PRs, briefs and public CI.
Use only a trusted checkout on a configured operator machine or a privately provisioned runner.
The launcher reads `~/.config/tmle-studies/settings.json` or the file named by `TMLE_VM_SETTINGS`.
The private JSON fields are `configuration` (named gcloud profile), `project`, `zone`, `template`,
`template_id` (string), `controls` and `artifacts` (bucket URIs without trailing slashes).
Source the file from local private storage or a mounted secret. Authentication stays in the
signed-in Google Cloud CLI or a short-lived cloud identity. Never put credentials in settings,
copy user credentials onto a VM or create a service account key. If access is missing, pass
the brief to the coordinator for an equipped runner. Keep public CI offline.

- The shared monthly target is USD 50 before credits. Billing alerts at 50%, 80%, 90% and
  100% cover all services in the study project. At USD 40 reported spend, a workflow requests
  stops for running VMs and blocks the launcher for that Pacific month. Stops can leave disks
  billed. Billing data lags, storage and transfers cost extra, and direct launches bypass the
  reservation. [Google spend caps](https://docs.cloud.google.com/billing/docs/how-to/budgets-spend-caps)
  do not cover these resources. **There is no guaranteed dollar ceiling.**
- Use only [the launcher](../tools/study_vm.py). It reserves up to 100 VM-hours per Pacific
  month at a planning allowance of USD 0.40/hour. A conditional write to one shared ledger
  charges every requested hour before creation, including setup, idle time and parallel
  machines. No refund for early finishes or failed requests. Preview each wave, allow for
  later waves and check billing privately before launch. Avoid crossing the month boundary.
  If blocked or a launch partly fails, inspect existing VMs, disks and reservations privately.
  Never clear the lock, retry blindly or bypass the limit. Return unstarted work to the row.
- Each VM has 8 vCPUs, 32 GiB RAM and a disposable 40 GB boot disk. The requested limit
  (1–12 hours) deletes the VM and disk. Budget stops can occur earlier. Use a unique,
  non-sensitive run label for each attempt and keep artifacts small. Never rely on local
  disk for recovery.

## Plan the split

Check the declared driver at the pushed commit for supported shard counts, resume rules
and the merge command. For drivers supporting `--shard i/k`, use one-based indices and the
same k, declaration, seeds, environment and commit for the entire run. A launcher flag
allocates machines only. It never partitions work inside the driver. For a longer run, choose
k from measured throughput so the slowest shard fits with time for setup, checkpoints and
upload. For example, 32 VM-hours of evenly divisible work at the measured eight-core rate
could use four 10-hour reservations. That reserves 40 VM-hours, leaving two hours per VM
for overhead. Check the slowest cells before committing to the split.

Use at most four concurrent VMs across the project. Coordinate waves with other runners.
For six shards request `--shards 6 --indices 1 2 3 4` then `--shards 6 --indices 5 6` under
the same label. Never change k between waves. For a single unsharded job omit shard flags.
If a long driver cannot split safely, keep it on a feasible primary runner or the local queue,
or have the row implement and review deterministic sharding before running. No ad hoc
replicate cuts, seed edits, reduced replication counts or manual concatenation.

## Operator steps

Use Python 3.11+ with Pacific timezone data (install `tzdata` if absent), gcloud and the
plans checkout. In PowerShell, preview first. Add `--launch` only for an assigned, reviewed
run. Replace the example label, shard count, time and index with the brief's values.

```powershell
python tools/study_vm.py row42-a --shards 4 --hours 10
python tools/study_vm.py row42-a --shards 4 --hours 10 --launch
$path = if ($env:TMLE_VM_SETTINGS) { $env:TMLE_VM_SETTINGS } else { "$HOME/.config/tmle-studies/settings.json" }
$c = Get-Content -Raw -LiteralPath $path | ConvertFrom-Json
$flags = @("--configuration=$($c.configuration)", "--project=$($c.project)")
$vm = "study-row42-a-s1-of-4"
gcloud @flags storage cat "$($c.artifacts)/$vm/ready.txt"
gcloud @flags compute ssh $vm --zone=$($c.zone) --tunnel-through-iap
```

Wait for each VM's own ready file. Boot installs Git and uv. In the VM shell clone the
public code repository at the assigned upstream branch, verify the exact commit, LF inputs
and clean tree, and use the brief's locked Python environment per
[environment](environment.md#cloud-sessions). Set all five thread limits to 1. Keep the
runner session active with foreground polling every few minutes. The brief must give the
driver's exact command for **each** VM. For the example, VM 1 gets `--shard 1/4` and its own
empty output directory outside the checkout, VM 2 gets `--shard 2/4` and so on. Keep stdout
and logs outside output. Never start the same shard twice.

Use the attached VM identity to save completed files to a unique snapshot. Example for a
stable directory `$O` from the brief, with a unique `$snapshot` for each checkpoint or final
upload. For live checkpoints stage only complete files as specified in the brief.

```bash
bucket=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
dest="$bucket/$(hostname -s)/${snapshot:?}"
tar -C "${O:?}" -czf "$HOME/$snapshot.tgz" . &&
  (cd "$HOME" && sha256sum "$snapshot.tgz" > "$snapshot.sha256") &&
  gcloud storage cp "$HOME/$snapshot.tgz" "$HOME/$snapshot.sha256" "$dest/" --if-generation-match=0
```

VMs can read and create objects in the private artifact bucket. They cannot overwrite or
delete earlier snapshots. Save checkpoints and partial results at least hourly, after each
finished part and well before expiry. The operator downloads each snapshot to its own
scratch folder, verifies the checksum and expected contents, and pushes the required files
to the brief's checkpoint branch from a separate checkout. Keep GitHub write credentials
on the operator side. On interruption, report the exact shard and latest verified checkpoint.
Follow the driver's resume protocol on equivalent compute with a fresh attempt label.
Never mix platforms within a started shard or rerun to change a result.

```powershell
$snapshot = "final"
New-Item -ItemType Directory -Path "$vm-$snapshot" -ErrorAction Stop
Push-Location "$vm-$snapshot"
gcloud @flags storage cp "$($c.artifacts)/$vm/$snapshot/*" .
if ($LASTEXITCODE -ne 0) { throw "Download failed" }
$expected = ((Get-Content "$snapshot.sha256" -Raw -ErrorAction Stop) -split '\s+')[0]
if ((Get-FileHash "$snapshot.tgz" -Algorithm SHA256 -ErrorAction Stop).Hash -ne $expected) { throw "Checksum mismatch" }
tar -tzf "$snapshot.tgz"
Pop-Location
```

Inspect the archive before extracting into a fresh shard directory. Keep checksums and
transport files outside the driver's inputs. On the designated merge runner use the same
tree and environment and the driver's own `--merge D1 ... Dk` in index order, checking
every key exactly once, no gaps, matching run keys and complete shards. Push only declared
results to the named results branch. Report the commit and relative snapshot labels to
the row for review. Keep the final review copy private. Clean up scratch and temporary
copies after verification. The operator deletes each VM as soon as its work is backed up
and checks for leftover disks, even after a budget stop.

```powershell
gcloud @flags compute instances delete $vm --zone=$($c.zone)
gcloud @flags compute instances list
gcloud @flags compute disks list
```
