# x138-p02d-1

place: Google

pin: f0ab4206ab. The run does not wait for cleverly-tmle #1429 to merge, because the timed code is the same:
`src/cleverly/learners` without `_cost.py`, and `uv.lock`, do not differ between this pin and main 2027-01-02

One on-demand c3d-standard-8, four physical cores, one shard. No concurrent work.
The operator records the reviewed plans revision and library revision and uses clean locked
Python 3.13 checkouts. Before provisioning compare the draft and merge in the library with
`git diff --exit-code f0ab4206ab HEAD -- src/cleverly/learners ':!src/cleverly/learners/_cost.py' uv.lock`
and inspect any changes to imported fit, default or thread helpers outside that directory.
Stop on any timed change. Update PIN in p02d_calibrate.py only and review the pin before launch.
The fitter imports that pin. Verify HEAD resolves to PIN and the imported package comes from that checkout.

Budget: 9.54 h of measuring is expected, about 11 VM-hours and USD 4 to 5 with setup, the idle check
and a top-up. The harness projects after block one (stop above 18 h) and checks the 20 h run
clock between operations. In top-up it cuts the remaining work and closes the window.
The operator deletes the VM automatically at 24 VM-hours from creation, 96 core-hours, about USD 10.
These are the limits plan A2 section 5 retains. A tighter deletion time would throw a complete run away
for a few per cent of overshoot, which attempt 4 had. Do not extend past them for a partial result.

## Operator

Use plans root, PY the locked interpreter, LIB the library root. Include the external review
harness and both routes under `external-review/library-audit-2026-12-06/` — `harness/`,
`evidence/X137/x157-evidence/ipsi_route.py` and `evidence/X168/probes/survival_route.py`.
Include probes/*.py, probes/p02d_vm_checkpoint.sh, evidence/plan-a2, probes/attempt4-development-designs.jsonl and
only grid.jsonl from p02c-records. Exclude all former blind data and former final results.
Use a private empty snapshot destination with create-only access as in brief-calibrate-google.md.
Keep test overrides and all thread limit variables unset in every shell.

    set -euo pipefail
    export PYTHONPATH="$LIB/src:$LIB"
    D=rows/X138/probes
    P=$D/p02d_calibrate.py
    OUT=$D/p02d-records
    X=$D/p02d-designs
    unset OMP_NUM_THREADS OPENBLAS_NUM_THREADS MKL_NUM_THREADS VECLIB_MAXIMUM_THREADS NUMEXPR_NUM_THREADS BLIS_NUM_THREADS P02C_TEST_BOOT_ID P02C_TEST_CPU_MODEL
    test ! -e "$OUT" && test ! -e "$X" && test ! -e "$D/p02d-attempt-1" || exit 1
    pin=$("$PY" -c 'import sys; sys.path.insert(0,sys.argv[1]); import p02d_calibrate as p; print(p.PIN)' "$D")
    test "$(git -C "$LIB" rev-parse HEAD)" = "$(git -C "$LIB" rev-parse --verify "$pin^{commit}")"
    test "$("$PY" -c 'import cleverly; print(cleverly.__file__)')" -ef "$LIB/src/cleverly/__init__.py"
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

Use a clean READER checkout of the reviewed four-class forest. It also differs from
f0ab4206ab in the cost check, planning, tests and docs. Keep PYTHONPATH on LIB.
The round trip imports the reader package in a fresh process.

    set -euo pipefail
    test "$(git -C "$READER" rev-parse HEAD)" = f4205a46d1ee2539e4cb8023e4284b6c0a06382c
    git -C "$READER" diff --exit-code HEAD -- src
    test ! -e p03d-1

    F=$D/p03d_fit.py
    "$PY" "$F" --records "$OUT" --out p03d-1 --tmle "$READER/src"
    sha256sum p03d-1/p03d-frozen.json

Record that digest independently with the table, candidate literals, witness predictions and
input hashes before authorizing the single disclosure. Verify the recorded digest again.
Only the run owner runs the following once.

    "$PY" "$F" --records "$OUT" --out p03d-1 --final

Publish every miss and both ratios. Require within a factor of 1.5 on the tested designs on
both readings. Only k=4 with passing CPU and wall on a passing pair qualifies. No k=2 prices.
No edits, retuning or re-opening. Independent review precedes any registry change.
