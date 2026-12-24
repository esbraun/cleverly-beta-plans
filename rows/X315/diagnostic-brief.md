# X315 paired diagnostic runner brief

**Historical only.** Superseded by [plan rev 4](plan.md). No run authority.

Rev 2, 2026-12-24

PRIORITY: fix study

Run only after both reviews clear and the coordinator issues the specific job. Read
[operator.md](operator.md) and [the VM guide](../../guide/study-vm.md) first.
This is one unsharded development diagnostic with a disjoint smoke phase. Use GCP only.
The project shares three VMs and USD 50 per month. No local or other cloud fallback.
The diagnostic plan allows 4 core-hours plus smoke. At eight jobs that estimates half
an hour for the draws. Reserve two VM-hours with setup and backup, up to USD 0.26 at
the launcher rate. Check actual throughput after smoke before proceeding.

## Authority and setup

The coordinator must fetch both repos before smoke and again before development, verify
ownership in plans main, check intersecting work, approve the pinned head and confirm
GCP capacity. Do not run ahead on a saved instruction. No other study, all-suite tests,
registration or evidence changes. Only the coordinator interprets the readings.

Use label `x315-block-a`, hours 2, with the operator procedure's slot check, preview,
launch and ready marker. A replacement needs a fresh preview, currently available slot,
same limits and next unused letter. Report each launch, stop and relaunch immediately
to the coordinator for the plans log. Use the public library checkout with these values.

```bash
export BRANCH=codex/x315-variance
export PIN=fb2d39d7d9ed0af3a6f9491255360e534cc3929c
```

No sparse additions. After the operator procedure's setup, detach at the exact pin.
Do not pull during the run. The VM has no GitHub write access.

```bash
source "$HOME/x315.env"
git switch --detach fb2d39d7d9ed0af3a6f9491255360e534cc3929c
cat >>"$HOME/x315.env" <<'ENV'
export PYTHONPATH="$HOME/library/src"
export O="$HOME/x315-out"
export MODULE=tests.diagnostics.x315_block_noise.run
ENV
source "$HOME/x315.env"
mkdir "$O"
```

## Commands

A fresh smoke uses the two phase-1 keys for each of the five laws. Logged paired routes
include one and three controls per case, the shared case-cohort with three sampling
variants, multi-arm TMLE and both unbalanced ATC endpoints. Test the independent
untouched-20 replay. The full development phase uses 160 phase-2 draws per law and
no smoke data. All cell, learner and seed choices are fixed by the driver. No reruns to
change an outcome. Each command writes outside the checkout. Run one phase at a time.

```bash
source "$HOME/x315.env"
cat >"$HOME/phase.sh" <<'SH'
source "$HOME/x315.env"
phase=$1
workers=$2
test ! -e "$HOME/$phase.exit"
trap 'echo $? > "$HOME/$phase.exit"' EXIT
python -m "$MODULE" --phase "$phase" --output "$O" --workers "$workers"
python -m "$MODULE" --phase "$phase" --output "$O" --verify-only
SH
nohup bash "$HOME/phase.sh" smoke 1 >"$HOME/smoke.log" 2>&1 </dev/null &
echo $! >"$HOME/smoke.pid"
```

Use the monitoring and backup procedure below. Require exit 0 and `smoke_only`,
ten numbered draws, one manifest and one summary. Push this snapshot immediately.
Send the outcome, elapsed time and `core_seconds_by_law` to the coordinator. Estimate
remaining CPU seconds by multiplying their sum by 80, retaining the additional
override's cost conservatively. Allow for serial startup, verification, snapshots and
egress. Reforecast and check remaining time with the coordinator. Never reduce draws.
If there is insufficient time, back up smoke, delete the VM and resume on a new
appropriately sized approved attempt.

Only after the coordinator confirms smoke, costs, ownership, overlap and clearance for
development, run the following on the same checkout or a verified restoration.

```bash
source "$HOME/x315.env"
test -f "$O/smoke/summary.json"
nohup bash "$HOME/phase.sh" development "$JOBS" >"$HOME/development.log" 2>&1 </dev/null &
echo $! >"$HOME/development.pid"
```

Require exit 0 and exactly 800 numbered development draws, one manifest and one summary.
Preserve the actual verdict, including `redesign` or `audit_required`. An error envelope,
failed parity, corrupt snapshot or nonzero exit stops work for diagnosis. Preserve the
state and report the failing key and sanitized traceback. Never drop a failure.

## Monitoring, backup and restart

Keep the runner session active with **foreground sleep-and-check polling every two
minutes**. Never end the turn mid-run. On each check set phase to smoke or development
and use the following on the VM. This two-minute check supersedes the long hosted-session
wait. On a transport error recheck the same process and disk first.

```bash
source "$HOME/x315.env"
pid=$(cat "$HOME/$phase.pid")
for i in $(seq 1 24); do
    if test -e "$HOME/$phase.exit" || ! kill -0 "$pid" 2>/dev/null; then break; fi
    sleep 5
done
find "$O/$phase" -name 'draw-*.json' -type f | wc -l
if test -f "$HOME/$phase.exit"; then cat "$HOME/$phase.exit"; else ps -p "$pid" -o etime=,stat=; fi
```

At least every 30 minutes, after smoke and development and before stopping, stage only
immutable published JSON files. Use unique snapshot names such as smoke01, part01 and
final01. In a separate shell, export snapshot, then run the following and the VM guide's
upload block in that same shell. Never include .pending files or logs.

```bash
source "$HOME/x315.env"
stage="$HOME/${snapshot:?}-stage"
mkdir "$stage"
(cd "$O" && find . -mindepth 2 -maxdepth 2 -type f \( -name 'manifest.json' -o -name 'summary.json' -o -name 'draw-*.json' \) -exec cp --parents -t "$stage" -- {} +)
O=$stage
```

Use operator.md to download and verify each archive. Verify envelope SHA256 against the
canonical JSON payload, key, phase, version, source and seed metadata. A later snapshot
must include the earlier bytes unchanged. Use the plans clone's dedicated worktree on
`codex/x315-variance-ckpt`, under `ckpt/x315/block-a/` with subfolders smoke and
development. Commit new verified files by their relative paths as they arrive, with X315
in each title. Push after every snapshot. Keep each JSON file byte-identical. The
checkpoint branch is for recovery only. No library changes or PR. The coordinator
records the final summaries, results and decision via plans PR. Report checkpoint
commit and relative snapshot label after each stage.

On restart confirm the old process ended or its handle is absent. Restore the last
verified snapshot into an empty output directory on the new VM, using the VM's attached
identity to read the private snapshot and checking the archive hash before extraction.
Recreate the script and environment without launching the smoke command. Verify any
completed phase using the matching `--verify-only` invocation above. Run the same
command for the unfinished phase only, with the original pin and worker count. The
driver validates every present key and dispatches only missing ones. A failed key is
terminal pending diagnosis. Never change the declaration to force resume.

Scratch: disposable VM home library, x315.env, phase.sh, x315-out, phase logs, PID and
exit markers, staging and snapshot files. Operator scratch x315-block-a and separate
checkpoint worktree codex-x315-ckpt. Use only these owned paths. Delete the assigned
VM after verified backup and confirm disk and instance absence per operator.md.
Remove operator scratch and clean pushed checkpoint worktree after handoff.
