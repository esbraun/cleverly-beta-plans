# X299 matched warm replay

PRIORITY: fix study. Reporting only. One run-only runner, no changes to code, data, gates, tests or seeds. X299 owns interpretation. No local execution. The coordinator releases the reviewed plans SHA REV at dispatch. Use library codex/x299-wald at 06d43aef940e3849b3884a244cffce6063e628d6 against 8eb4dc1501c890fbe451b5a0058a5f97610a2f55. See plan section 5. No registered study, shards, R run or merge of estimates.

## Launch and custody

GCP is required for the timings and wider checks. Read guide/study-vm.md privately. Single unsharded Spot worker, label x299-wald-a. The four historical ceilings total 24 minutes. Allow up to one hour for compute including checks, plus one for setup and upload. Reserve two hours at most USD 0.26, delete immediately after verification. In the plans checkout load the private settings and flags per Operator steps. List instances first, wait for fewer than three. Preview with `python tools/study_vm.py x299-wald-a --hours 2`. Only after coordinator release and available budget and capacity, repeat with `--launch`. Check existing resources before any retry. Never bypass controls. Report launch to coordinator for logging. Use the printed name and configured zone. Check the private ready.txt via storage and SSH via IAP per guide. Keep raw logs, worker names and cloud identifiers private.

## Machine setup

In a fresh VM home, write the following file to ~/env and source it before every block. Replace REV_PIN with the full released plans SHA. Use Linux LF.

```bash
set -euo pipefail
export REV=REV_PIN
export BASE=8eb4dc1501c890fbe451b5a0058a5f97610a2f55
export CANDIDATE=06d43aef940e3849b3884a244cffce6063e628d6
export OUT="$HOME/out" PY="$HOME/lib/.venv/bin/python"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1
```

```bash
source ~/env
cd ~
nproc --all
test -x /usr/bin/time || sudo apt-get install -y time
mkdir "$OUT"
git clone --filter=blob:none --no-checkout --depth=1 https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git sparse-checkout set --cone rows/X299 tools external-review/external-follow-up-audit/probes/R
for commit in "$REV" 1ca15c3b195c08bf4dbd2c10f4dee542cc291330 42bd97e279ee541610e2651f2a07c89757e949d7; do
  git fetch --filter=blob:none --depth=1 origin "$commit"
done
git checkout --detach "$REV"
test -z "$(git status --porcelain)"
cd ~
git clone --filter=blob:none --no-checkout --single-branch -b codex/x299-wald https://github.com/esbraun/cleverly-tmle.git lib
cd lib
git show "$CANDIDATE":.lean-checkout | git sparse-checkout set --no-cone --stdin
git checkout --detach "$CANDIDATE"
git worktree add --detach "$HOME/base" "$BASE"
git diff --exit-code "$BASE" "$CANDIDATE" -- uv.lock pyproject.toml
uv sync --locked --extra dev --extra study --python 3.13
for d in ~/base ~/lib ~/plans; do
  test -z "$(git -C "$d" status --porcelain)"
  python3 - "$d" <<'PY'
import os, pathlib, subprocess, sys
os.chdir(sys.argv[1])
for raw in subprocess.check_output(["git", "ls-files", "-z"]).split(b"\0")[:-1]:
    path = pathlib.Path(os.fsdecode(raw))
    if path.suffix not in (".py", ".sh", ".toml", ".lock") or not path.is_file() or path.is_symlink():
        continue
    data = path.read_bytes()
    if b"\x00" not in data[:8000] and b"\r\n" in data:
        raise SystemExit(f"CRLF in {path}")
PY
done
```

## Execution and snapshots

Before each cell use the appropriate checkout. Never overlap jobs. Run in order, one fresh process each. Commands below are the workload for a detached shell. Use a separate log and done marker per command. Keep the session active through the run, never end mid-run. Poll foreground every two minutes with `python3 ~/plans/tools/wait_run.py --pid "$pid" --log "$log" --done-file "$done" --max-minutes 2 --poll-seconds 15 --progress-cmd 'date -u' --checkpoint-cmd 'test -d "$OUT"'`. Each cell is shorter than the hourly interval. Snapshot and push immediately after every complete cell, including partial sets. Write each command in its own script starting with source ~/env and the specified cd. Launch with a fresh prefix and absolute script path using the following wrapper. Capture the exit code independently of marker existence.

```bash
log="$prefix.log"
done="$prefix.done"
test ! -e "$done" && test ! -e "$log" || exit 1
nohup bash -c 'bash "$1"; rc=$?; printf "%s\n" "$rc" > "$2.tmp"; mv "$2.tmp" "$2"; exit "$rc"' _ "$script" "$done" >"$log" 2>&1 </dev/null &
pid=$!
```

Capture the wait status with errexit guarded. Exit 0 means keep polling. On exit 10 require that the done file contains exactly 0 and verify the expected receipts before advancing. Any failure, missing output or other terminal status requires a private snapshot and investigation before further work. On observation loss reconnect to the same process and check its marker and logs first.

```bash
source ~/env
cd ~/plans
bash rows/X299/replay.sh "$REV" "$BASE" "$CANDIDATE" "$HOME/base" "$PY" "$OUT" baseline inter30n10warm
bash rows/X299/replay.sh "$REV" "$BASE" "$CANDIDATE" "$HOME/base" "$PY" "$OUT" baseline linear70n10warm
bash rows/X299/replay.sh "$REV" "$BASE" "$CANDIDATE" "$HOME/lib" "$PY" "$OUT" candidate inter30n10warm
bash rows/X299/replay.sh "$REV" "$BASE" "$CANDIDATE" "$HOME/lib" "$PY" "$OUT" candidate linear70n10warm
"$PY" -I rows/X299/replay.py check "$REV" "$BASE" "$CANDIDATE" "$OUT"
```

Separately run the candidate checks after all timing stops. Keep raw outputs outside OUT. Record exit statuses and counts only. Report failures without changing anything.

```bash
source ~/env
cd ~/lib
"$PY" -m pytest -q tests/unit/test_projection_wald.py tests/unit/test_projection_compositions.py tests/unit/test_conditional_contrast.py
"$PY" -m mypy
"$PY" -m nox -s docs
```

Use a private snapshot of all of OUT after each cell and validation. Only copy completed <arm>-<task>/cell.json files and the final summary.json (same relative paths) into rows/X299/receipts/ in the separate operator plans worktree on codex/x299-results-ckpt. Check each for identifying content before committing. Commit each with X299 in the title and push to that branch immediately. Never edit receipts, open a PR or push to the running checkout. The coordinator integrates results. After wider checks snapshot their sanitized counts and exits and send the outcomes to the coordinator.

On a restart resume only unstarted work using verified completed cells on the same worker. For preemption retain partial results and request a new release for an equivalent worker with a fresh label. Never combine different hosts as a matched pair or rerun to change a reading. Report lost or incomplete cells to X299 for a decision. Use guide/study-vm.md snapshot commands with O set to the entire private OUT (`O="$OUT"`) even on failure, unique snapshot labels, no overwrite. Download to fresh operator scratch, verify SHA256 and inspect archive members before extraction. Never send GitHub credentials to GCP. Delete only this VM after final backup verification and check for its instance and disk. Report elapsed cost at USD 0.13 per hour, receipts commit and cleanup. Delete verified local transport scratch.

Scratch: disposable worker home and operator ~/x299-transfer and ~/x299-results (checkpoint worktree).
