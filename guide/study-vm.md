# Google VMs for studies

Use [Where a study runs](studies.md#where-a-study-runs) before choosing compute. A study
comes here when that reaches its result soonest. Every brief gives the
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
`template_id` (string), `timing_template` and `timing_template_id` for a [timing run](#cost-policy), `controls` and `artifacts` (bucket URIs without trailing slashes).
Source the file from local private storage or a mounted secret. Authentication stays in the
signed-in Google Cloud CLI or a short-lived cloud identity. Never put credentials in settings,
copy user credentials onto a VM or create a service account key. If access is missing, pass
the brief to the coordinator for an equipped runner. Keep public CI offline.

- The shared monthly cap is USD 50 of real spend before credits. For January 2027 only, Eric raised it to USD 150
  (2027-01-01), and the stop below with it. **Ask Eric before spending
  over it.** Another agent's request, or a study's approval, is not a yes to a higher cap. Billing alerts at 50%, 80%, 90% and
  100% cover all services in the study project. At USD 40 reported spend (USD 150 in January 2027), a workflow requests
  stops for running VMs and blocks the launcher for that Pacific month. The launcher's own `cap_usd` does not expire:
  the operator removes it on the month's last day. Stops can leave disks
  billed. Billing data lags, storage and transfers cost extra, and direct launches bypass the
  reservation. [Google spend caps](https://docs.cloud.google.com/billing/docs/how-to/budgets-spend-caps)
  do not cover these resources. **There is no guaranteed dollar ceiling.**
- Before the first timing reservation, **all operators** must update [the launcher](../tools/study_vm.py)
  from plans main and retire every older copy, including those used for Spot waves. Older copies
  price even existing timing reservations as Spot. Use only the current launcher. It estimates the Pacific
  month's spend at USD 0.13 per Spot hour and USD 0.42 per timing hour. It refuses waves over the cap. Finished
  VMs count the hours they ran, from the cloud's own start and delete records. Running VMs and
  the new wave count every hour requested, and so does a finished VM whose records are missing or ambiguous.
  A confirmed failed insert with no conflicting history counts zero. The estimate is not the bill, so check billing
  privately when it nears the cap. One conditional write to a shared ledger records each wave
  before creation. After Eric's yes to a higher cap, the operator sets `cap_usd` in the private
  settings and removes it at the month's end. Preview each wave and allow for later ones. Avoid crossing the month boundary.
  If blocked or a launch partly fails, inspect existing VMs, disks and reservations privately.
  Never clear the lock, retry blindly or bypass the limit. Return unstarted work to the row.
- A [timing run](#cost-policy) is the one exception to the next line: one on-demand VM, up to 24 hours,
  estimated at USD 0.42 per VM-hour.
- Each VM is a Spot `c3d-standard-8`: 8 vCPUs, 32 GiB RAM and a disposable 40 GB boot disk.
  The requested limit (1–12 hours) deletes the VM and disk. A Spot preemption or a budget stop
  can end it earlier. Use a unique, non-sensitive run label for each attempt and keep artifacts
  small. Never rely on local disk for recovery.

## Cost policy

The aim is the most study work per dollar while staying under the [monthly cap](#access-and-cost). Google is used
only when [Where a study runs](studies.md#where-a-study-runs) sends a study here.

- **Spot only, except a timing run.** Spot capacity costs about a quarter of on-demand. A run whose result is the
  CPU time itself, and which cannot be split or resumed on another machine, takes one on-demand VM:
  `--timing` on the launcher. Preemption would lose it. The flag also gives the VM one thread per core, so the run
  sees 4 CPUs on 4 whole cores. It uses a second template, equal to the first but neither Spot nor preemptible,
  because Google refuses an on-demand VM from a Spot template. The row's plan says why it needs this. Nothing else uses `--timing`.
  Spot prices can change, so the operator re-prices the machine type from the billing catalog
  whenever the template changes and raises `RATE` in the launcher if one VM-hour costs more
  than USD 0.12 all in (machine, boot disk and external address).
- **Machine: `c3d-standard-8`.** Measured 2026-12-18 in `us-central1` with eight
  single-threaded scikit-learn workers: it did 27% more fits than `e2-standard-8` at 57% of
  the E2 Spot price, so about 2.2 times the work per dollar. At the listed Spot rates C3D also
  has the lowest price per vCPU of the x86 families (E2, N2, N2D, N4, T2D, C2D, C4D).
  Arm families stay out: their floating-point results and wheels differ from the x86
  machines that wrote the committed artifacts. Re-measure before switching family.
- **Size: eight vCPUs.** Spot prices are linear in vCPUs and RAM, so a wider VM buys wall
  time, not savings. Get wall time from more shards (up to eight VMs at once). Keep 4 GiB per
  vCPU: an out-of-memory crash wastes more than the 17% a high-CPU shape saves.
- **Reserve what the run needs.** Request the estimate plus one hour for setup and upload,
  rounded up, not the 12-hour maximum. Setup, checkpoints and upload count inside the 12 hours, so
  one VM carries at most about 11 hours of work. Longer work needs reviewed sharding first. Delete each VM as soon as its final snapshot is
  verified.
- **Preemption.** A preempted VM is deleted with its disk, and only
  the hours it ran are charged. Snapshot at least every hour (every 30 minutes on runs longer than six hours).
  Resume the shard from its latest verified snapshot on a fresh attempt label with the same
  template. When the zone has no Spot capacity, retry another zone of the same region with
  `--zone` and a fresh label after checking the fleet and ledger. A started shard
  [keeps its index and split](studies.md#where-a-study-runs). After two preemptions tell the row thread.
- **Nothing standing.** No static addresses, NAT, persistent disks or idle VMs. The artifact
  bucket deletes snapshots after 30 days, so download and push results promptly. Download only
  the declared results, to keep egress small.
- **Typical cost.** About USD 0.10 per VM-hour, so a 40 VM-hour wave costs about USD 4.

## Plan the split

Check the declared driver at the pushed commit for supported shard counts, resume rules
and the merge command. For drivers supporting `--shard i/k`, use one-based indices and the
same k, declaration, seeds, environment and commit for the entire run. A launcher flag
allocates machines only. It never partitions work inside the driver. For a longer run, choose
k from measured throughput so the slowest shard fits with time for setup, checkpoints and
upload. For example, 32 VM-hours of evenly divisible work at the measured eight-core rate
split into four shards needs four 10-hour reservations, launched in two commands. That
reserves 40 VM-hours, leaving two hours per VM for overhead. Check the slowest cells before committing to the split.

Use at most eight concurrent VMs across the project: the quota is 64 C3D vCPUs in the region and 64
CPUs in all regions (raised 2027-01-01). One launch command takes at most three, so a larger wave
needs several commands. The launcher does not count the fleet: one operator launches at a time, and lists running and starting VMs before
each command.
For six shards request `--shards 6 --indices 1 2 3` then `--shards 6 --indices 4 5 6` under
the same label. Never change k between commands. For a single unsharded job omit shard flags.
If a long driver cannot split safely, have the row implement and review deterministic sharding before running. No ad hoc
replicate cuts, seed edits, reduced replication counts or manual concatenation.

## Operator steps

Use Python 3.11+ with Pacific timezone data (install `tzdata` if absent), gcloud and the
plans checkout. In PowerShell, preview first. Add `--launch` only for an assigned, reviewed
run. Start the label with the row ID, also on a retry, so that the launcher checks the row's hold on plans
main. If it prints that no hold was checked, do not launch before you have read the row's `row.md` on main. Replace the example label, shard count, time and index with the brief's values.

```powershell
python tools/study_vm.py x42-a --shards 4 --indices 1 2 3 --hours 10
python tools/study_vm.py x42-a --shards 4 --indices 1 2 3 --hours 10 --launch
python tools/study_vm.py x42-a --shards 4 --indices 4 --hours 10
python tools/study_vm.py x42-a --shards 4 --indices 4 --hours 10 --launch
$path = if ($env:TMLE_VM_SETTINGS) { $env:TMLE_VM_SETTINGS } else { "$HOME/.config/tmle-studies/settings.json" }
$c = Get-Content -Raw -LiteralPath $path | ConvertFrom-Json
$flags = @("--configuration=$($c.configuration)", "--project=$($c.project)")
$vm = "study-x42-a-s1-of-4"
gcloud @flags storage cat "$($c.artifacts)/$vm/ready.txt"
gcloud @flags compute ssh $vm --zone=$($c.zone) --tunnel-through-iap
```

If you launched with `--zone`, use that zone in place of `$c.zone` in the `ssh` command above and in every command
below, and note each VM's zone at launch. After a failed launch or connection, list the VMs: each one that exists is billed until it is deleted.
Wait for each VM's own ready file. Boot installs Git and uv. In the VM shell clone the
public code repository at the assigned upstream branch, verify the exact commit, LF inputs
and clean tree, and use the brief's locked Python environment per
[environment](environment.md#cloud-sessions). Set all five thread limits to 1. Keep the
runner session active with the blocking check of the
[keepalive rule](studies.md#runner-briefs). The brief must give the
driver's exact command for **each** VM. For the example, VM 1 gets `--shard 1/4` and its own
empty output directory outside the checkout, VM 2 gets `--shard 2/4` and so on. Keep stdout
and logs outside output. Never start the same shard twice: the launcher refuses only a repeated VM name. Before a
shard resumes under a new label, confirm that its old VM is gone.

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
the row for review. Keep the final review copy private. Delete the run's snapshots, scratch and
temporary copies once [the run is finished](studies.md#scratch-and-caches). The operator deletes each VM of the wave, in the zone it
ran in, as soon as its work is backed up, and checks for leftover VMs and disks, even after a budget stop.

```powershell
gcloud @flags compute instances delete $vm --zone=$($c.zone)
gcloud @flags compute instances list
gcloud @flags compute disks list
```

## R phases

An R phase runs in the image that the study's committed `Dockerfile` builds. Checked on 2027-01-01 on one VM:
`tests/canonical/tmle_mar` and `tests/canonical/lmtp_crossfit` built unchanged in about 30 seconds each, their version
and hash checks passed, and both packages loaded. No whole driver has run there yet, so the first R phase
watches the driver's memory calibration and a resume. The brief adds, once the VM's ready file is there:

```bash
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq docker.io
sudo usermod -aG docker "$USER"
```

- Sign out and back in, or start the driver with `sg docker -c '<command>'`. The drivers call `docker` without `sudo`.
- Some drivers keep R checkpoints in a Docker volume, which the snapshot example above misses and which goes with the
  VM. The brief names the volume, copies its finished files into the snapshot, and shows before the full run that a
  fresh VM resumes from them. Check that every later snapshot holds them too, before the VM is deleted.
- Containers write files as root. Delete inside a folder that a container made with `sudo`.
- `tests/canonical/econml_dynamic_dml` uses a BuildKit mount, which this Docker leaves off: set `DOCKER_BUILDKIT=1`
  for its build.
- The two builds used 4.5 GB of the 40 GB disk. Row data and a Python environment come on top.
