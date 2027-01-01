# X372 paired gate check
Place: Google. Diagnostic only. No registered draws or regeneration.
Use library main at 30b943026fc284e62460c41dbef16d36a088a5e0, detached, clean,
lean checkout and locked dev environment. Supply the reviewed probes unchanged beside
the checkout. Record their hashes before starting. No additional sparse paths needed.
Three bundles took 27.8 CPU seconds. Allow 0.62 CPU-hours total plus startup, about
15 minutes per concurrent shard plus setup. One process per VM, three shards.
Use the private launcher after review and allocation. Preview with
`python plans/tools/study_vm.py x372-pair --shards 3 --hours 2`, repeat with
`--launch` only within the shared cap. Spot only. Wait for each ready file.
Use the same layout on each VM. From the parent of tmle and plans set I to the
assigned index 1, 2 or 3 and save these exports including I in env.

    export ROOT=$PWD O=$PWD/out PYTHONPATH=$PWD/tmle/src:$PWD/tmle
    export P=$PWD/plans/rows/X372/probes PY=$PWD/tmle/.venv/bin/python
    export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1

Start with an empty out directory. Check nproc --all but keep one worker per shard.
Provide snapshot as a private operator command that archives only completed numeric CSVs
in out with SHA256 to a fresh immutable snapshot under the VM name using the attached
identity. Follow guide/study-vm.md operator steps for transfer and checksum.

    source env
    (cd "$O" && "$PY" -u "$P/project.py" "$I" && touch "$ROOT/done") >run.log 2>&1 &
    pid=$!
    "$PY" plans/tools/wait_run.py --pid "$pid" --log run.log --done-file done --progress-cmd 'tail -1 run.log' --checkpoint-cmd 'snapshot' --checkpoint-every 20 --max-minutes 50

Keep the session active. Repeat the wait with timeout 3300000 ms until finished
(9 minutes and 600000 ms if necessary). Snapshot at finish too. Download and verify
80 files per shard, indices I-1 modulo 3. On interruption restore only verified CSVs
on a replacement with a fresh label and same index, then restart. Delete verified VMs
and disks immediately. No pushes. Operator merges disjoint sets in a fresh parent
beside tmle and plans and runs `source env && "$PY" "$P/project.py" merge` there.
Return the 12 lines. Missing files, nonfinite shifts or errors block the decision.
Any False requires a rerun declaration for the affected cell after diagnosis.
All True means the study stands. Never turn these projections into validation results.
