# PRIORITY: fix study

Place: Google. HOLD until independent build and design approval and a clean upstream commit.
The candidate is `codex/x441` at 9bad9410cdb6c10e1da2c17bec78db31c730a57d, which holds main 283c6af0 with X426, X435, X428 and X433.
The coordinator must supply REVIEWED_HEAD (full pushed build SHA) and BRANCH for that
approved tree before launch. The source hashes below were read again at that candidate. Reject any change.

Eight Spot c3d-standard-8 VMs for 2 hours each, one shard each. 11.27 CPU-hours projected
from 16 smoke fits per cell, reserve 15 including overhead. Each shard gets 2000 fits from
each of cells 0–4, 500 from each of 5–6, 11000 tasks, 92000 rows. No other fit keys.
Review the hold and current budget per guide/study-vm.md. From plans preview then launch once.

```sh
python tools/study_vm.py x441-a --shards 8 --indices 1 2 3 4 5 6 7 8 --hours 2
python tools/study_vm.py x441-a --shards 8 --indices 1 2 3 4 5 6 7 8 --hours 2 --launch
```

Wait for each ready file. Use the assigned upstream worktree in a lean clone and
the locked Python 3.13 dev environment. Prepare a private ENV file outside Git with
BRANCH, REVIEWED_HEAD, I (VM number 1 through 8), ROOT (fresh scratch directory),
BUCKET (private artifact prefix), WAIT (plans tools/wait_run.py) and these lines.
Run every block in the worktree. The merge operator uses identical code and versions.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export CLEVERLY_MACHINE_TYPE=c3d-standard-8 PYTHONPATH=src:.
export PATH="$PWD/.venv/bin:$PATH"
set -eu
```

```sh
. "$ENV"
test "$(git branch --show-current)" = "$BRANCH"
test "$(git rev-parse HEAD)" = "$REVIEWED_HEAD"
test "$(git rev-parse '@{u}')" = "$REVIEWED_HEAD"
git sparse-checkout add '/tests/canonical/x441/**'
uv sync --python 3.13 --locked --extra dev --no-install-project
test -z "$(git status --porcelain)"
mkdir -p "$ROOT"
sha256sum -c - <<'HASH'
10928bc92dec4f6b421eefba9a9dc35af8dd1659f4acc5a979ca44502d0972c6  tests/studies/x441.py
5cf691e6f8ddcc992f6e4c4cc617db4d64356273fadd4b3ad47ff3a55e6b4ed8  tests/studies/x441.md
19a65b906f33a411248cc35a5b35644d7c94d391a0a07f9631788a00f02c1005  tests/studies/mar_hidden.py
dad78ca9a007962b0f35f7075c63a3483d97138fc54956a49e73c66f1e50b6db  tests/studies/evidence/shards.py
70c9433e25cc397b2e7e93604b18eca1fc57cb997104fa580d0fcce73229035f  tests/studies/evidence/reading.py
d1e8c07b556509f01ba9f68f5bd2f7635a4511ebb07999bc2a378af29de3d14e  src/cleverly/inference/_hidden.py
c1227e79523fea90cb7774f9137988d476041c6c4f3bb8fd41f8b600d98fdc7e  uv.lock
HASH
python -m tests.studies.x441 design --root "$ROOT"
```

All VMs must print identical commit, plan digest and 88000 736000. Use only the assigned
index. A block admits tasks for 1500 seconds. Keep the session active through completion.
Capture stdout beside the shard folder. Use a fresh stamp for each block. A nonzero exit
needs investigation. Never run two writers. Wait with timeout 3300000 ms, repeating the
wait command until done (9 minutes with timeout 600000 ms if refused). Snapshot after each
block with workers stopped, within the hourly deadline.

```sh
. "$ENV"
stamp=$(date -u +%Y%m%dT%H%M%SZ)
log="$ROOT/$stamp.log"
( python -m tests.studies.x441 run --root "$ROOT" --index "$I" --jobs "$(nproc --all)" >"$log" 2>&1 && touch "$log.done" ) &
pid=$!
python "$WAIT" --pid "$pid" --log "$log" --done-file "$log.done" --progress-cmd "tail -1 '$log'" --checkpoint-cmd "test -d '$ROOT'" --max-minutes 50
wait "$pid"
test -f "$log.done"
python -m tests.studies.x441 snapshot --root "$ROOT" --index "$I" --output "$ROOT/$stamp"
dest="$BUCKET/$(hostname -s)/$stamp"
tar -C "$ROOT/$stamp" -czf "$ROOT/$stamp.tgz" .
(cd "$ROOT" && sha256sum "$stamp.tgz" >"$stamp.sha256")
gcloud storage cp "$ROOT/$stamp.tgz" "$ROOT/$stamp.sha256" "$log" "$dest/" --if-generation-match=0
tail -1 "$log"
```

On paused repeat the block in place. On complete stop. Operator verifies every archive
with sha256sum -c and extracts separately, preserving manifest and receipt. Back up each
verified export to the private checkpoint worktree on x441-confirm-ckpt with
`git add -f --sparse`. Allow at least five minutes. No credentials on workers. On preemption
verify the old VM is gone and use a fresh label on the same machine type. Restore the last
verified snapshot into an absent index folder, then resume. A missing snapshot or a failed
guard goes back to the coordinator. Never retry to improve coverage.

```sh
. "$ENV"
python -m tests.studies.x441 restore --root "$ROOT" --index "$I" --output "$EXTRACTED"
```

Merge owner is the operator. Restore each of the eight sealed exports with the same command
into one fresh root, then run once with a nonexistent destination.

```sh
. "$ENV"
python -m tests.studies.x441 merge --root "$ROOT" --output "$ROOT/results"
```

Return manifest, rows, failures, coverage, reasons, widths, logs, commit and digest,
snapshot checksums, attempts, timing and totals even on red. Confirm both named ratios,
focal and caution subsets, all missing counts by reason, two-sided misses, bias and
spread, and both width quantiles with exclusions. Require 14809 delivered treated hits
per 16000 in every cell 0–4 and fewer than 14809 hits plus withheld plus failures
for old_ey1 in 0. Only these six decisions count. Stop on any red or integrity error.
No interim reading, margin change, replacement or extra draw. Results branch
x441-confirm-results holds only reviewed artifacts under tests/canonical/x441.

Scratch: ROOT including logs, snapshots, archive copies and merge results, private
ENV and all BUCKET exports. Delete each VM after its final verified snapshot. Verify
registration and recovery before removing scratch, checkpoint branch and bucket copies.
