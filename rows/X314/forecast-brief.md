# X314 predictive calculation and targeted checks

PRIORITY: fix study

This is a deterministic calculation on verified aggregates. No new draws, extension refits, registration, changes to gates, selection or interpretation by the runner. Require clearance of the sizing code and tests, verified final extension and written assignment from the row. The assignment supplies immutable 40-digit Git pins LIB (codex/x314-predictive), PLANS (this merged brief), DATA (codex/x314-extend-ckpt) and raw SHA256 of DATA:rows/X314/extension-data/pilot/summary.json as SHA. Check both repos, ownership, overlapping work and Red main immediately before the wave.

## Operator

Read [the guide](../../guide/study-vm.md). One Spot VM, shard 1/1. Allow up to one hour including targeted checks plus one hour setup and transfer, USD 0.26 at the launcher rate plus storage and transfer. Save private variables in a private environment file outside Git and source at each new shell. No public identifiers, credentials or private logs. From the trusted operator plans worktree, privately check capacity and reservations. Use a fresh label on a reviewed replacement. Wait if three slots are occupied. After preview recheck inventory, locks and budget and only then launch once via the launcher. Inspect reservations and fleet after any error before proceeding. Use the actual zone on any approved same-region fallback.

```powershell
$path = if ($env:TMLE_VM_SETTINGS) { $env:TMLE_VM_SETTINGS } else { "$HOME/.config/tmle-studies/settings.json" }
$c = Get-Content -Raw -LiteralPath $path | ConvertFrom-Json
$flags = @("--configuration=$($c.configuration)", "--project=$($c.project)")
$vm = "study-x314-size-a-s1-of-1"
gcloud @flags compute instances list
gcloud @flags compute disks list
python tools/study_vm.py x314-size-a --shards 1 --hours 2
# Stop for preflight checks above.
python tools/study_vm.py x314-size-a --shards 1 --hours 2 --launch
if ($LASTEXITCODE) { throw "Check reservations and inventory" }
gcloud @flags storage cat "$($c.artifacts)/$vm/ready.txt"
if ($LASTEXITCODE) { throw "Wait for ready" }
gcloud @flags compute ssh $vm --zone=$($c.zone) --tunnel-through-iap
```

## VM

Use no GitHub credentials. Source ~/pins containing only the four public assignment variables before each command block. Use one worker and a clean locked environment. Run in stages.

```bash
set -euo pipefail
source ~/pins
test "$(nproc --all)" = 8
cd ~
git clone -q --filter=blob:none --depth 1 --no-checkout --branch codex/x314-predictive https://github.com/esbraun/cleverly-tmle.git lib
git init -q inputs
git -C inputs remote add origin https://github.com/esbraun/cleverly-beta-plans.git
git -C inputs fetch -q --filter=blob:none --depth 1 origin "$PLANS" "$DATA"
git -C inputs show "$PLANS:tools/wait_run.py" > wait_run.py
git -C inputs show "$DATA:rows/X314/extension-data/pilot/summary.json" > summary.json
echo "$SHA  summary.json" | sha256sum -c -
cd lib
test "$(git rev-parse origin/codex/x314-predictive)" = "$LIB"
git show "$LIB:.lean-checkout" | git sparse-checkout set --no-cone --stdin
git checkout -q codex/x314-predictive
test "$(git rev-parse HEAD)" = "$LIB"
test -z "$(git status --porcelain)"
git ls-files --eol 'tests/studies/drtmle_sparse_support*.py' | awk '$1!="i/lf" || $2!="w/lf" {bad=1} END {exit bad || !NR}'
uv sync --locked --python 3.13 --extra dev
mkdir ~/out
```

Run once. Never reuse an output directory. Require the equivalence and forecast tests to pass first. Test fixtures may use synthetic draws. No study driver or separate merge.

```bash
set -euo pipefail
source ~/pins
cd ~/lib
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 SHA LIB
test ! -e ~/run.pid
nohup bash -euo pipefail -c '
  .venv/bin/python -m pytest -q tests/unit/test_drtmle_sparse_*.py tests/unit/test_sweep_coverage.py tests/unit/test_plotting_result_matrix.py
  test "$(git rev-parse HEAD)" = "$LIB"
  test -z "$(git status --porcelain)"
  .venv/bin/python -m tests.studies.drtmle_sparse_support_predictive --summary ~/summary.json --sha256 "$SHA" --output ~/forecast.tmp
  mv ~/forecast.tmp ~/out/forecast.json
  touch ~/run.done
' > ~/run.log 2>&1 </dev/null &
echo $! > ~/run.pid
```

Stay active with foreground checks until finished. Never end the turn mid-run. Short polls for the operator bridge as in the extension. Timeout 600000 ms, or poll the operator session in the foreground if the bridge yields sooner. No intermediate calculation files or cells. Progress is private test output. Exit 0 means running, 10 finished, 11 stopped. Check done marker and output. On failure keep private logs and report sanitized findings. No blind retry. Alert row if forecast exceeds one hour. Back up immediately on completion.

```bash
source ~/pins
~/lib/.venv/bin/python ~/wait_run.py --pid "$(cat ~/run.pid)" --log ~/run.log --done-file ~/run.done --max-minutes 2 --poll-seconds 15
```

```bash
set -euo pipefail
source ~/pins
test -f ~/run.done
cd ~/out
test -s forecast.json
sha256sum forecast.json > forecast.sha256
bucket=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
dest="$bucket/$(hostname -s)/final"
gcloud storage cp forecast.json forecast.sha256 "$dest/" --if-generation-match=0
cat forecast.sha256
```

## Checkpoint and cleanup

Operator downloads only that pair in fresh private scratch and compares file SHA256 against both the VM and downloaded digest. Verify parseable JSON, summary_sha256 equals SHA, steps and details present without reporting the selection. Use a new separate sparse plans worktree at PLANS and push only rows/X314/sizing-data/forecast.json to codex/x314-size-ckpt. No results PR. Verify Git blob bytes against the digest, remote HEAD against the push. Report Git and digest pins to the row. On interruption inspect the owned prefix and running process before any action. Recover finished results from the VM or verified snapshot, never recompute completed output. If preempted before output, there is no partial aggregate to resume. Return to row for reviewed replacement at identical pins. Preserve any incomplete uploads for review.

```powershell
gcloud @flags storage cp "$($c.artifacts)/$vm/final/forecast.json" .
gcloud @flags storage cp "$($c.artifacts)/$vm/final/forecast.sha256" .
if ((Get-FileHash forecast.json).Hash -ne ((Get-Content forecast.sha256 -Raw) -split '\s+')[0]) { throw "Hash mismatch" }
# After verification and checkpoint push, delete only this VM promptly.
gcloud @flags compute instances delete $vm --zone=$($c.zone)
gcloud @flags compute instances list
gcloud @flags compute disks list
```

Verify no surviving instance or disk for this attempt, including after preemption. Return timing, tests, checkpoint, relative snapshot label and cleanup. Remove only owned transfer scratch and checkpoint worktree after push verification.
