# x138-p02d-1

place: Google

pin: f0ab4206ab until the cost change is merged, then the merge commit

One on-demand c3d-standard-8, four physical cores, one shard. No concurrent work.
The operator records the reviewed plans revision and library revision and uses clean locked
Python 3.13 checkouts. Before provisioning compare the draft and merge in the library with
`git diff --exit-code f0ab4206ab HEAD -- src/cleverly/learners ':!src/cleverly/learners/_cost.py' uv.lock`
and inspect any changes to imported fit, default or thread helpers outside that directory.
Stop on any timed change. Update PIN in p02d_calibrate.py only and review the pin before launch.
The fitter imports that pin. Verify HEAD resolves to PIN and the imported package comes from that checkout.

The operator enforces automatic deletion by 10 VM-hours from creation including setup, restart,
snapshot and shutdown, 40 core-hours, about USD 4. Reserve transfer time and stop early enough.
Projection at block one remains 18 h including top-up reserve, no trimming. The tighter VM cap
overrides the inherited 20 h stop. Do not extend for a partial result. Estimated measuring time
9.54 h leaves only 28 minutes including the 15 minute idle check. Prepare the image beforehand.

## Operator

Use plans root, PY the locked interpreter, LIB the library root. Include the external review
harness and witness sources, probes, evidence/plan-a2, attempt4-development-designs.jsonl and
only grid.jsonl from p02c-records. Exclude all former blind data and former final results.
Use a private empty snapshot destination with create-only access as in brief-calibrate-google.md.
Keep test overrides and all thread limit variables unset in every shell.

    export PYTHONPATH="$LIB/src:$LIB"
    D=rows/X138/probes
    P=$D/p02d_calibrate.py
    OUT=$D/p02d-records
    X=$D/p02d-designs
    unset OMP_NUM_THREADS OPENBLAS_NUM_THREADS MKL_NUM_THREADS VECLIB_MAXIMUM_THREADS NUMEXPR_NUM_THREADS BLIS_NUM_THREADS P02C_TEST_BOOT_ID P02C_TEST_CPU_MODEL
    test ! -e "$OUT" && test ! -e "$X" || exit 1
    { git rev-parse HEAD; git -C "$LIB" rev-parse HEAD; LC_ALL=C lscpu; } > ~/p02d-machine.txt
    "$PY" "$P" designs --designs "$X"
    "$PY" "$P" queue --designs "$X" --out "$OUT"
    "$PY" "$P" hull --out "$OUT"
    sha256sum "$OUT/queue.json" "$OUT/heavy.json" "$X"/*.npz "$D"/p02d*py "$D"/p03d_fit.py "$D"/p02c_state.py
    "$PY" "$P" idle --minutes 15

Stop on any failed command. Confirm CPU, four whole cores, idle PASS, exact class counts and
capture lengths, 409 ordinary, 12 triples, 25/17/19 primary, six threaded and 1444 before
fillers. Record engine exceptions. Only rare mid 11003 and mix 27001 classification may be
synthetic exceptions. The run owner records hashes, stream and order digests before launch.
No regeneration, trims, new seeds or changing the order after freeze.

    nohup "$PY" -u "$P" run --out "$OUT" >> ~/p02d-run.log 2>&1 &
    pid=$!
    nohup bash "$D/p02d_vm_checkpoint.sh" loop "$pid" >> ~/p02d-ckpt.log 2>&1 &
    "$PY" "$P" status --out "$OUT"

Verify the first, hourly and final snapshot exit codes and remotely stored archive digests.
Monitor status and budget independently. A failed worker, stop event, invalid state, V1 failure,
lost required cell, isolation failure or changed pin ends qualification. Respect the inherited
discard, burn-in, settling, top-up and clock rules. On interruption verify no live parent or
worker, same disk, CPU, queue, code and hashes. Resume with the same run command and checkpoint
loop, at most twice, within two hours on the same boot or six after reboot, subject to the VM cap.
Let replay close the interrupted window and settle. Never resume a stopped attempt.
For terminal failure archive with `archive --out "$OUT" --attempt 1`, snapshot once with label
p02d-1-stop and report. No retry for a better reading.

Check final CPU against the start, take a final snapshot and verify private receipt before deletion.
Transfer blind-d.jsonl only as opaque bytes. Never display or inspect timings. Record separate
session provenance. Operator cannot disclose. Restore files in the same relative layout on a
trusted analysis host with the same environment and verified digests.

## Run owner

Check completion, state, exclusions, top-up, counts and opaque digest. From plans root use a fresh
results directory and the same variables. Stop on any failure.

    F=$D/p03d_fit.py
    "$PY" "$F" --records "$OUT" --out p03d-1 --tmle "$LIB/src"
    sha256sum p03d-1/p03d-frozen.json

Record that digest independently with the table, candidate literals, witness predictions and
input hashes before authorizing the single disclosure. Verify the recorded digest again.
Only the run owner runs the following once.

    "$PY" "$F" --records "$OUT" --out p03d-1 --final

Publish every miss and both ratios. Require within a factor of 1.5 on the tested designs on
both readings. Only k=4 with passing CPU and wall on a passing pair qualifies. No k=2 prices.
No edits, retuning or re-opening. Independent review precedes any registry change.
