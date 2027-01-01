PRIORITY: fix study

Place: Google. Pending implementation, independent review and declaration.
No launch from BASE. The registration owner ports probes/study.py and its imports into
tests/studies/x399 at the reviewed commit. Use the pushed declaration SHA as D on
x399-study, pinned in the run ticket before launch. Require clean HEAD = upstream = D,
LF, declared provenance and no stream collision. Run guard and registration wrapper
must be reviewed before this brief becomes executable. No historical rows needed.

One Spot VM, eight one-based shards, 0.615 CPU-hours total, about 19 compute minutes
at two workers, allow 30 minutes through upload and one hour overhead, reserve two hours.
Check private billing and capacity, preview from plans with
`python tools/study_vm.py x399-a --hours 2`, then repeat with --launch when assigned.
Wait for ready.txt and use IAP per guide/study-vm.md Operator steps. No credentials in VM.
Keep private settings and snapshot locations out of reports.

In the lean checkout verify D, run
`git sparse-checkout add 'tests/canonical/x399/**'` and
`uv sync --python 3.13 --locked --extra dev --no-install-project`.
Use the locked environment with the checkout root and src on PYTHONPATH.
Set O to fresh external scratch. Use this driver contract after registration.

    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
    export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
    nproc --all
    for s in {1..8}; do
        if (( s % 2 )); then wait; fi
        mkdir "$O/$s"
        python -m tests.studies.x399.study run "$O/$s" "$s" >"$O.$s.log" 2>&1 &
    done
    wait

Keep session active. Run the block under a supervisor with PID and external LOG.
Use `python tools/wait_run.py --pid "$PID" --log "$LOG" --max-minutes 50 --checkpoint-every 30 --checkpoint-cmd "$SNAP"`
from plans with timeout 3300000 ms until finished. SNAP follows guide/study-vm.md
Operator steps, archiving only atomic CSVs under O to a unique create-only snapshot
with SHA256 via attached identity every 30 minutes, after completion and before expiry.
Operator downloads, verifies archive and contents, pushes checkpoints to x399-checkpoints.
After preemption use fresh launch label, same platform and D, restore verified directories,
skip mkdir and run only incomplete indices. Never repeat completed keys. Stop on exceptions.
Expect 40 files per shard, 100 rows each. Registration owner runs in fresh scratch
`python -m tests.studies.x399.study merge "$O"/{1..8}` and verifies 32000 unique rows,
all checks and declared manifest. Preserve red results. Push declared artifacts to
x399-results, report commit, delete VM and disposable disk on verification, clear snapshots
after receipt. Apply plan section 5 before release. No old study keys.
