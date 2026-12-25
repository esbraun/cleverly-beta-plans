# X314 smoke only on the assigned VM

Rev 2, 2026-12-25

PRIORITY: fix study

Use with the [operator brief](route-smoke-brief.md) only after its clearance
and assignment. Single run-only runner, one VM (1 of 1), one collector at
a time. No fitting elsewhere. Run [the nine calls](route-availability.md)
at indices 0 and 1 only, in R, D, C order. Each has 18 keys. In filename
order 00 through 08 the kinds are `mar`, `multimar`,
`comp:binary_observational_mar`, `comp:binary_mar_outcome_and_treatment`,
`canon:both_correct`, `canon:outcome_correct`, `canon:treatment_correct`,
`ord_g_only` and `ord_Q_only`. Canonical n = 3,000, others n = 2,000.
No edits, extra fits, full phase, rerun to change a result, interpretation,
registration or Git writes from the VM. Every block runs in Bash, privately.
Stop on any unexpected failure and preserve evidence.

## Set up once per fresh VM

After readiness create the environment file once. The reader is frozen
independently of the merged brief. Keep the latest plans main only as
a remote ref for the launch gate. R is from `codex/x314-harness`,
D from historical `main`, C from `codex/x314-availability-fix`.
All worktrees use the exact public commits below.

```bash
set -euo pipefail
umask 077
set -C
cat > "$HOME/route.env" <<'ENV'
set -euo pipefail
umask 077
unset NOGATE PYTHONPATH PYTHONHOME VIRTUAL_ENV UV_PROJECT_ENVIRONMENT
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 CLEVERLY_THREAD_LIMIT=1
export BASE="$HOME/x314" OPS="$HOME/ops"
export OUT="$BASE/out" LOG="$BASE/private"
export READER=b5444a071bd6ba960feccdd7393b495a6b7c38d2
export DRIVER="$OPS/rows/X314/route_driver.py"
export PY="$BASE/C/.venv/bin/python"
declare -A pins=(
  [R]=e8935ffeb594e797dd2a3c1a1ab9a61d0c29073e
  [D]=eccc61e254dce3543b2926218b3b6694e913a477
  [C]=26a892ca2a3b0dbeae753083b1e5956a1c09a555
)
live_row() {
  git -C "$OPS" fetch -q --depth=1 --filter=blob:none origin \
    refs/heads/main:refs/remotes/origin/main
  git -C "$OPS" show refs/remotes/origin/main:rows/X314/row.md
}
tree_digest() {
  "$PY" -I -B - "$1" <<'HASH'
import hashlib, sys
from pathlib import Path
root = Path(sys.argv[1])
def inventory(folder):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("invalid directory")
    for item in folder.iterdir():
        if item.is_symlink():
            raise ValueError("unexpected link")
        if item.is_dir():
            yield from inventory(item)
        elif item.is_file():
            yield item.relative_to(root).as_posix(), hashlib.sha256(item.read_bytes()).hexdigest()
        else:
            raise ValueError("unexpected entry")
print(hashlib.sha256(b"".join(k.encode()+b"\0"+h.encode()+b"\n"
                              for k,h in sorted(inventory(root)))).hexdigest())
HASH
}
audit_tree() {
  "$PY" -I -B - "$1" <<'CHECK'
import os, platform, sys
from pathlib import Path
sys.path.insert(0, str(Path(os.environ["DRIVER"]).parent))
import route_driver as d
root = Path(sys.argv[1])
d.checkout(d.PLANS, os.environ["READER"])
d.require(platform.python_version() == "3.13.18", "wrong patch")
d.require(root.is_dir() and not (root / "full").exists(), "wrong root")
rows = d.load_records(root, os.environ["READER"], "smoke", 8)
print("python=" + platform.python_version(), *(f"{r}={len(rows[r])}" for r in "RDC"))
CHECK
}
snapshot() (
  role=$1
  state=$2
  [[ $role =~ ^[RDC]$ && $state =~ ^(running|finished|stopped|unknown)$ ]]
  snap=${role,,}-$state-$(date -u +%Y%m%dT%H%M%S%N)
  printf 'begin %s\n' "$snap" | tee -a "$LOG/receipts"
  mkdir "$BASE/snapshots/$snap"
  cd "$BASE/snapshots/$snap"
  trap 'rc=$?; printf "snapshot %s exit %s\n" "$snap" "$rc" | tee -a "$LOG/receipts"; exit "$rc"' EXIT
  mkdir tree
  cp -a "$OUT/." tree/
  tar -C tree -czf "$snap.tgz" .
  sha256sum "$snap.tgz" > "$snap.sha256"
  printf '%s %s\n' "$snap" "$(cut -d' ' -f1 "$snap.sha256")" | tee -a "$LOG/receipts"
  printf 'inventory %s ' "$snap"
  tree_digest "$PWD"
  bucket=$(curl -fsS -H 'Metadata-Flavor: Google' \
    http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
  dest="${bucket:?}/$(hostname -s)/$snap"
  upload=0
  for ext in tgz sha256; do
    code=0
    gcloud storage cp "$snap.$ext" "$dest/" --if-generation-match=0 \
      >> "$LOG/$snap.upload" 2>&1 || code=$?
    printf '%s %s exit %s\n' "$snap" "$ext" "$code" | tee -a "$LOG/receipts"
    if (( code )); then upload=1; fi
  done
  audit=0
  audit_tree "$PWD/tree" 2>"$LOG/$snap.audit" || audit=$?
  printf '%s audit exit %s\n' "$snap" "$audit" | tee -a "$LOG/receipts"
  (( upload == 0 && audit == 0 ))
)
ENV
set +C
source "$HOME/route.env"
[[ $(nproc --all) == 8 && $(uname -sm) == 'Linux x86_64' ]]
mkdir "$BASE"
mkdir "$OUT" "$LOG" "$BASE/snapshots"
git clone -q --filter=blob:none --no-checkout --depth=1 \
  https://github.com/esbraun/cleverly-beta-plans.git "$OPS"
git -C "$OPS" fetch -q --depth=1 --filter=blob:none origin "$READER"
git -C "$OPS" sparse-checkout set --no-cone '/rows/X314/route_*.py' '/tools/wait_run.py'
git -C "$OPS" checkout -q --detach "$READER"
live_row
```

Read the fresh row. Stop if held, unreadable or inconsistent with the assignment.
Use one lean library clone and two linked worktrees. The calls read study code
only, with no prior canonical results as inputs.

```bash
source "$HOME/route.env"
git clone -q --filter=blob:none --no-checkout --depth=1 \
  https://github.com/esbraun/cleverly-tmle.git "$BASE/R"
for r in R D C; do
  sha=${pins[$r]}
  git -C "$BASE/R" fetch -q --depth=1 --filter=blob:none origin "$sha"
  if [[ $r != R ]]; then
    git -C "$BASE/R" worktree add -q --no-checkout --detach "$BASE/$r" "$sha"
  fi
  cd "$BASE/$r"
  lean=$(git show "$sha":.lean-checkout)
  printf '%s\n' "$lean" | git sparse-checkout set --no-cone --stdin
  git checkout -q --detach "$sha"
  uv sync --locked --python 3.13.18 --extra dev >"$LOG/$r.setup" 2>&1
  .venv/bin/python -I -B - "$r" <<'CHECK'
import os, platform, sys
from pathlib import Path
sys.path.insert(0, str(Path(os.environ["DRIVER"]).parent))
import route_driver as d
d.require(platform.python_version() == "3.13.18", "wrong patch")
d.checkout(d.PLANS, os.environ["READER"])
d.check_collect(Path.cwd(), sys.argv[1])
print(sys.argv[1], platform.python_version())
CHECK
done
audit_tree "$OUT"
```

Require three matching patch prints, successful checks and an empty initial
audit. On an authorized replacement, now use the operator's restore into
empty OUT and repeat `source "$HOME/route.env"` then `audit_tree "$OUT"`.
Compare exact contents with the verified cumulative checkpoint. Prior
finished roles require their own successful terminal receipts. Never
start an already complete role. An incomplete role may resume only after
confirmed interruption, reconciliation of all attempts, clean logs and
markers, and operator clearance under the same assignment on a fresh VM.
Use the identical command. The driver validates all present manifests,
envelopes and keys and skips completed keys automatically. No manual
splicing, deleting, replacing or renumbering.

## One role

Use R in the blocks below, changing only `r=R` to `r=D` then `r=C` as
each preceding role reaches verified terminal backup and confirmed remote
push. For each start including resume, first read the entire fresh row.

```bash
source "$HOME/route.env"
live_row
audit_tree "$OUT"
```

Require an open gate and unchanged assignment. Audit counts before
launch must be 18 for each preceding role, 0 for later roles and 0
for this role (0 through 17 on authorized resume). Verify that no
collector or worker survives from any other launch. Launch once.
The second fetch updates the exact ref read by the driver, which also
refuses a hold, wrong environment, dirty source or failed checkpoint.
Workers verify study and library imports in fresh spawned processes.

```bash
source "$HOME/route.env"
r=R
[[ $r =~ ^[RDC]$ ]]
a="$LOG/$r"
mkdir "$a"
cd "$BASE/$r"
live_row > "$a/row"
nohup flock -n "$BASE/collector.lock" bash -c '
  set -euo pipefail
  a=$1
  shift
  "$@"
  touch "$a/done"
' _ "$a" "$PWD/.venv/bin/python" -I -B "$DRIVER" collect \
  --plans "$READER" --root "$OUT" --phase smoke --workers 8 \
  --version "$r" --library "$PWD" </dev/null >"$a/stdout" 2>"$a/stderr" &
echo "$!" > "$a/pid"
```

Keep the runner session active throughout. Idle cloud sessions restart
and can kill jobs. Never end the turn mid-run. Use this foreground check
immediately and every few minutes through exit. Allow at least 180000 ms
for the wait itself plus transfer time. Keep private stderr out of the
helper's last-line output. Count only published envelopes. The operator
handles uploads and Git pushes outside the helper's short command timeout.

```bash
source "$HOME/route.env"
r=R
a="$LOG/$r"
export COUNT_DIR="$OUT/smoke/$r"
rc=0
"$PY" -I -B "$OPS/tools/wait_run.py" --pid "$(cat "$a/pid")" \
  --log "$a/stdout" --done-file "$a/done" --max-minutes 2 --poll-seconds 15 \
  --progress-cmd 'find "$COUNT_DIR" -maxdepth 1 -type f -name "??-??.json" | wc -l' \
  > "$a/status" || rc=$?
case "$rc" in
  0) state=running ;;
  10) state=finished ;;
  11) state=stopped ;;
  *) state=unknown ;;
esac
printf '%s %s %s\n' "$r" "$state" "$rc"
cat "$a/status"
snapshot "$r" "$state"
```

Every check takes a fresh cumulative copy, including manifests and
any `*.failure.json`, then uploads the immutable pair before validation
so even a rejected tree survives. Only normal directories and regular
files are acceptable. Use the operator brief after **each** check to
preserve private logs separately, verify and push the checkpoint.
Record upload receipt, audit counts and process state independently.
If running, check again even when a live copy has all keys. A terminal
copy after exit is required. Finished requires code 10, done marker,
clean stderr, successful audit and cumulative counts 18/0/0, 18/18/0,
then 18/18/18 (19, 38, 57 files including manifests).

On failure, stopped or unknown state, stderr evidence, marker (including
partial), missing receipt, failed audit or uncertainty, block advancement.
Continue monitoring any live process to drain and back up its final state.
Inspect privately with `ps -eo pid,ppid,args`, PID, arguments, logs,
done marker and all operator receipts after any lost acknowledgement.
Missing PID or missing failure marker alone authorizes nothing. A failed
publication can leave only stderr. Preserve all attempts for diagnosis.
If packaging, upload, audit or receipt logging fails, first recover the
exact snapshot via the operator's private fallback, even if incomplete.
Use the original immutable directory, never reconstruct its contents.
For a confirmed transfer-only interruption, take another fresh snapshot
by repeating the observation only after reconciliation. Never repeat fits
to recover an upload. Return unresolved issues to the row.

## Terminal report

After verified C backup run once in the foreground. Keep stdout and
stderr separate even on error. Preserve the report directory privately
via the operator brief before cleanup.

```bash
source "$HOME/route.env"
audit_tree "$OUT"
mkdir "$LOG/report"
rc=0
"$PY" -I -B "$DRIVER" report --plans "$READER" --root "$OUT" \
  --phase smoke --workers 8 >"$LOG/report/smoke.json" 2>"$LOG/report/stderr" || rc=$?
printf '%s\n' "$rc" | tee "$LOG/report/exit"
sha256sum "$LOG/report/smoke.json"
```

Nonzero exit or stderr requires diagnosis, including exit 1 with a
report. Exit zero means a complete key join only. Route all records and
the separate report for row review of shape, pairings, losses, warnings,
refusals, omitted outputs and baseline differences. Stop here regardless
of outcome. No full assignment follows automatically.

Scratch: `~/route.env`, `~/ops` and `~/x314` on the disposable VM.
Operator verifies all backups and removes the VM and disk promptly per
the companion brief.
