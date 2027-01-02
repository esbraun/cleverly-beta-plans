# X387 level means
PRIORITY: fix study
Place: Google. Design review is clear. Wait for independent build review,
a pushed declaration and release authorization. Do not run the study on the parent.
Before release fill RUN from the assigned private snapshot prefix. No placeholders at launch.

HEAD_PIN=5a5e1d2122bdcfb9a37b8c12446b9defa7f61392
BRANCH=claude/project-thread-98a72d
BASE_PIN=3433b5da7c470b6b4ce4ec959a94ca4052edcc85
PARENT is a clean detached worktree there, sharing the locked interpreter.
Use absolute paths for both worktrees and scratch variables.
Second run. The first stopped at cell 1, index 1331, on a withheld interval. The
study now counts such a sample in cell 1 as a miss. Draw everything again from the same seeds into
a fresh O. Do not copy old rows into it. Before the merge compare with the 14198 JSON
files of the first run, commit 2d7adb3e on BRANCH-ckpt, tests/canonical/level_means/ckpt.
Every one must be byte-identical. Stop if one differs or is absent. Push the new
checkpoints to BRANCH-ckpt2 and leave BRANCH-ckpt as it is.
Cells 1-6 gate conditional coverage, 3 also gates width. Controls 7-8
read paired omission and old coverage. Cell 0 must match parent bytes.
Expected .229 CPU-hours plus startup. Stop if any gate fails.

One Spot c3d-standard-8, two hours including setup, one VM, eight local shards.
Check hold, fleet and ledger. Preview then append --launch to
python tools/study_vm.py x387-level --hours 2
Use guide/study-vm.md operator steps for readiness, access and deletion.
In a clean upstream worktree at HEAD_PIN on BRANCH run
git sparse-checkout add 'tests/canonical/level_means/**'
and the locked 3.13 dev sync. The declaration contains study.py and README.md.
Check the declared files against the reviewed pin. No probe installation is needed.
Use the parent only for the cell 0 comparison. Leave the timing root unused.
Set ENV_FILE to env.sh outside the tree to export HEAD_PIN, BASE_PIN, PARENT, RUN, O (fresh scratch directory),
D=tests/canonical/level_means, PYTHONPATH=src:. and OMP_NUM_THREADS,
OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, VECLIB_MAXIMUM_THREADS and
NUMEXPR_NUM_THREADS all 1. Use the synced interpreter. From the root run

    source "$ENV_FILE"
    test "$(git rev-parse HEAD)" = "$HEAD_PIN" && test -z "$(git status -s)" || exit 1
    set -eo pipefail
    nproc --all
    mkdir -p "$O"
    test "$(git -C "$PARENT" rev-parse HEAD)" = "$BASE_PIN"
    test -z "$(git -C "$PARENT" status -s)"
    python "$D/study.py" size
    if ! test -f "$O/parent.json"; then
        PYTHONPATH="$PARENT/src:$PARENT" python "$D/study.py" parent >"$O/parent.tmp"
        mv "$O/parent.tmp" "$O/parent.json"
    fi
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
The study owner merges once after 16032 numbered JSON files and parent.json with

    source "$ENV_FILE"
    python "$D/study.py" merge "$O" >"$O.read"

Preserve red readings. Stop on any failure. Only return declared artifacts
and logs for registration, no edits. Delete VM and disk after verified snapshot.
Scratch: O, sibling log, pid, done and read files, env.sh and RUN snapshots.
Remove after verified handoff.
