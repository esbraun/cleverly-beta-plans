# X315 single-VM operator procedure

This procedure is part of the X315 runner briefs. It grants no launch authority on its own.
Use the job brief for the pinned source, label, limit, assigned cells, commands, allowed output
and restore rules. Follow [the VM guide](../../guide/study-vm.md). The coordinator verifies
both mains, ownership, overlaps and reviews before each study. Every study, smoke and expensive
check runs on GCP, including after an interruption. No other queue or compute fallback.

## Slot and launch

In operator PowerShell from plans use the VM guide's private settings. Never share cloud or
account identifiers, bucket names, credentials, raw logs or console links. Set $label and
$hours from the approved brief.

```powershell
$path = if ($env:TMLE_VM_SETTINGS) { $env:TMLE_VM_SETTINGS } else { "$HOME/.config/tmle-studies/settings.json" }
$c = Get-Content -LiteralPath $path -Raw | ConvertFrom-Json
$flags = @("--configuration=$($c.configuration)", "--project=$($c.project)")
$vm = "study-$label-s1-of-1"
$zone = $c.zone
function Test-X315Slot {
    $names = @(gcloud @flags compute instances list --format='value(name)')
    if ($LASTEXITCODE -ne 0 -or $names.Count -ge 3 -or $names -contains $vm) { throw "No confirmed slot" }
}
Test-X315Slot
python tools/study_vm.py $label --hours $hours --zone $zone
if ($LASTEXITCODE -ne 0) { throw "Preview failed" }
```

Check the preview against the approved hours and shared USD 50 cap. If occupied, wait and
recheck. Never clear a lock or raise the cap. If a launch partially fails, inspect existing
operations, reservations, instances and disks privately before any recovery. Never reuse an
attempt label or touch another run.

```powershell
Test-X315Slot
python tools/study_vm.py $label --hours $hours --zone $zone --launch
if ($LASTEXITCODE -ne 0) { throw "Inspect launch state" }
gcloud @flags storage cat "$($c.artifacts)/$vm/ready.txt"
```

Report launch to the coordinator for the row log. Wait for the matching ready marker.
Use `gcloud @flags compute ssh $vm --zone=$zone --tunnel-through-iap` and its command
option for unattended operation. Use only the attached identity on the VM.

## Worker

Set BRANCH and PIN from the approved brief. Use a new VM and a public read-only checkout.

```bash
set -euo pipefail
git clone --filter=blob:none --no-checkout --single-branch --branch "$BRANCH" https://github.com/esbraun/cleverly-tmle.git "$HOME/library"
cd "$HOME/library"
test "$(git rev-parse HEAD)" = "$PIN"
git show HEAD:./.lean-checkout | git sparse-checkout set --no-cone --stdin
git checkout
# Apply any sparse additions required by the job brief here.
cat >"$HOME/x315.env" <<'ENV'
set -euo pipefail
cd "$HOME/library"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1
export JOBS=$(nproc --all)
export PATH="$HOME/library/.venv/bin:$PATH"
ENV
source "$HOME/x315.env"
test "$JOBS" = 8
test -z "$(git status --porcelain)"
test -z "$(git ls-files --eol -- '*.py' | grep -E 'w/(crlf|mixed)' || true)"
uv sync --locked --python 3.13 --extra dev
python -c 'import cleverly, sklearn, pathlib; assert pathlib.Path(cleverly.__file__).is_relative_to(pathlib.Path.cwd()); assert sklearn.__version__ == "1.9.1"'
test -z "$(git status --porcelain)"
```

Source `"$HOME/x315.env"` in every subsequent shell. Keep logs outside the output and
preserve each driver's actual exit code in its own completion file. Stay active in the
foreground with sleep-and-check polling every two minutes. Never end the turn mid-run.
Check PID, exit marker and output together. A disconnected monitor calls for a check
of that same handle. Do not duplicate a running job.

## Checkpoints and cleanup

Every 30 minutes, after each finished part and before expiry, snapshot completed files only.
Stage the brief's allow-list in a fresh O outside live output with a unique snapshot name.
Use the VM guide's **Operator steps** upload commands verbatim, including SHA256 and the
generation-match precondition. Download only the declared snapshot into its own fresh operator
scratch directory with the guide's PowerShell commands. Check the hash and inspect the archive
members privately. Reject unexpected or repeated paths, links and non-file entries other than
directories. Extract with the Python tarfile data filter into a fresh directory. Verify keys
and contents per brief.

Push each verified set of checkpoints and partial results to the specified checkpoint branch
from a separate worktree with `git add -f --sparse`. Keep GitHub write credentials on the
operator. If push fails follow the git data fallback in [environment](../../guide/environment.md).
Commit and push only the brief's declared files and partials. Do not change code, seeds, tests,
thresholds or artifacts, rerun to change a result or open a library PR.

After restart check the original handle and cloud state first. If preempted, use a fresh
previewed attempt with the same environment and keys and restore the last verified checkpoint
as the job brief directs. Never restart over completed draws. If the driver fails, preserve
its output and report to the coordinator.

Delete only the assigned VM as soon as the final snapshot is verified, using the guide's
cleanup commands. Check that both its instance and disk are absent, including after preemption.
Report the commit, counts, exit codes, elapsed times, snapshot labels and the launcher estimate
from actual start to deletion at USD 0.13 per hour. Distinguish it from the invoice. Remove
only the job's verified scratch and clean pushed worktrees after handoff.
