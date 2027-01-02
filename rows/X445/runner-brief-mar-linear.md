# X445 coverage confirmation

Place: Google. Hold for independent build and design review, a clean reviewed commit
and a timing check. No declared frame has been drawn here. Use the same reviewed
commit, Python 3.13 lock, machine type and versions for all workers and the merge.
Use the declared-run environment checks. Keep one numerical thread per process.
The initial reserve is 1.5 CPU-hours. One local smoke per role took 2.36 CPU seconds
combined, projecting 2.63 CPU-hours before startup and reads. Time the smoke workflow
on Google first and resolve the reserve before launching. Do not trim any cell.

Set ROOT to fresh private storage outside Git, OUT to a fresh report destination,
and I to the assigned shard number. Verify the full reviewed HEAD and clean tree.
Use the repository's locked dev environment with the library importable.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export CLEVERLY_MACHINE_TYPE=c3d-standard-8
python -m tests.studies.mar_linear design --root "$ROOT"
python -m tests.studies.mar_linear run --index "$I" --root "$ROOT" --jobs 1
```

First use --smoke on all commands, separate storage, indices 1 through 5.
For confirmation omit --smoke. Require the same digest, 20,000 tasks and
68,000 children. Assign indices 1 through 200 once, 100 frames per index.
Use one writer per shard. Each group of 40 indices owns one role in the
declaration. Resume a paused shard with the same command. For transfer, use
snapshot with the same root and index and a new --output, then restore with
the same index, snapshot as --output and a fresh --root. Preserve every log,
seal, run identity, failure and row. Stop on a killed fit, wrong identity,
missing key or repeated attempt. No replacement or interim reading.

Collect all sealed numbered directories in the merge root. Run

```sh
python -m tests.studies.mar_linear merge --root "$ROOT" --output "$OUT"
```

Return the manifest, rows, coverage, reasons, failures, widths, logs and merge
exit status. Require zero unexpected failures. Every production cell must reach
3,724 inclusive hits in 4,000 requests. The control must fall below 3,724.
Lost and withheld intervals are misses. Report the dominant contrast without
the free term descriptively. A red result blocks shipment. Check implementation
and truth before any separate confirmation on disjoint keys. Keep all gates fixed.
