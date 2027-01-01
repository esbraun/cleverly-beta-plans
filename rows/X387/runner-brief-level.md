# X387 level means
PRIORITY: fix study
Place: Google. Blocked until X385 merges, independent challenge, implementation,
design and finished reviews, and registration of the driver. No run at BASE.
Before release fill HEAD_PIN and BRANCH from the reviewed pushed declaration,
and RUN from the assigned private snapshot prefix. No placeholders at launch.

One Spot c3d-standard-8, two hours including setup, one VM, eight local shards.
Check hold, fleet and ledger. Preview then append --launch to
python tools/study_vm.py x387-level --hours 2
Use guide/study-vm.md operator steps for readiness, access and deletion.
In a clean upstream worktree at HEAD_PIN on BRANCH run
git sparse-checkout add 'tests/canonical/level_means/**'
and the locked 3.13 dev sync. Install the three reviewed probe modules
(repro, check, study) as siblings in that study at declaration time.
Set ENV_FILE to env.sh outside the tree to export HEAD_PIN, RUN, O (fresh scratch directory),
D=tests/canonical/level_means, PYTHONPATH=src:. and OMP_NUM_THREADS,
OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, VECLIB_MAXIMUM_THREADS and
NUMEXPR_NUM_THREADS all 1. Use the synced interpreter. From the root run

    source "$ENV_FILE"
    test "$(git rev-parse HEAD)" = "$HEAD_PIN" && test -z "$(git status -s)" || exit 1
    set -o pipefail
    nproc --all
    mkdir -p "$O"
    (seq 1 8 | xargs -P8 -n1 python "$D/study.py" run "$O" && touch "$O.done") >"$O.log" 2>&1 &
    echo $! >"$O.pid"

Keep session active. Repeat with 3300000 ms timeout (9 minutes and 600000 ms
if refused). Set TOOLS to the plans tools directory in env.sh.

    source "$ENV_FILE"
    python "$TOOLS/wait_run.py" --pid "$(cat "$O.pid")" --log "$O.log" --done-file "$O.done" --progress-cmd 'ls "$O" | wc -l' --checkpoint-cmd 'gcloud storage rsync "$O" "$RUN" --exclude=".*tmp$"' --checkpoint-every 30 --max-minutes 50

Snapshot again at completion. Verify file counts and hashes. Mirror completed
JSON at least hourly and at completion from a second worktree on BRANCH-ckpt
with git add -f --sparse. Allow ten minutes. On loss confirm old VM gone,
restore verified JSON only to fresh O under same pin and restart all eight
indices under a fresh VM label. Report twice preempted. Never replace a draw.
The study owner merges once after 24400 JSON files with

    source "$ENV_FILE"
    python "$D/study.py" merge "$O" >"$O.read"

Preserve red readings. Stop on any failure. Only return declared artifacts
and logs for registration, no edits. Delete VM and disk after verified snapshot.
Scratch: O, sibling log, pid, done and read files, env.sh and RUN snapshots.
Remove after verified handoff.
