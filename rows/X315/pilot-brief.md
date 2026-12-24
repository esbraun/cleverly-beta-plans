# X315 safety sizing runner brief

**Historical only.** Superseded by [plan rev 4](plan.md). No run authority.

PRIORITY: fix study

After independent reviews and explicit assignment read [operator.md](operator.md),
[the declaration](safety-pilot.md) and [VM guide](../../guide/study-vm.md).
One GCP slot only. Shared three slots and USD 50 monthly cap. Estimate 1.5 core-hours
initially, two VM hours including setup, focused checks, backup and forecast, USD 0.26
maximum reservation at preview rate. No acceptance, registered or impact draws.

## Authority and setup

The coordinator must fetch both repos before smoke and again before pilot and forecast, verify
ownership in plans main, check intersecting work, approve the pinned head and confirm
GCP capacity. Do not run ahead on a saved instruction. No other study, all-suite tests,
registration or evidence changes. Only the coordinator interprets the readings.

Use label `x315-pilot-a`, hours 2, with the operator procedure's slot check, preview,
launch and ready marker. A replacement needs a fresh preview, currently available slot,
same limits and next unused letter. Report each launch, stop and relaunch immediately
to the coordinator for the plans log. Use the public library checkout with these values.

```bash
export BRANCH=codex/x315-variance
export PIN=c7f6f61e36b4d2d9c449886d215934e609553409
```

No sparse additions. After the operator procedure's setup, detach at the exact pin.
Do not pull during the run. The VM has no GitHub write access.

```bash
source "$HOME/x315.env"
git switch --detach c7f6f61e36b4d2d9c449886d215934e609553409
cat >>"$HOME/x315.env" <<'ENV'
export PYTHONPATH="$HOME/library/src"
export O="$HOME/x315-out"
export MODULE=tests.diagnostics.x315_safety.run
ENV
source "$HOME/x315.env"
mkdir "$O"
```

## Commands

Run the focused tests once on the GCP checkout. Stop and report any failure.

```bash
source "$HOME/x315.env"
uv sync --locked --python 3.13 --extra dev --extra docs
python -m pytest -q --tb=short -p no:cacheprovider \
  tests/unit/test_{propensity_calibration,arm_leverage,case_control,two_phase}.py \
  tests/unit/test_{omitted_variable_plugin_limits,sweep_coverage,plotting_result_matrix}.py \
  tests/unit/test_x315*.py tests/unit/test_test_tiers.py
test -z "$(git status --porcelain)"
```

After clearance run 2 phase-1 draws on each of 9 laws. The pilot uses phase 3,
400 distinct draws per law. Mandatory fit versions, prefix and controls are set by
the driver. No reruns to change any result.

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

Use the monitoring and backup procedure below. Require exit 0 and the smoke verification message,
18 numbered draws, one manifest and one summary, no stops. Push this snapshot
immediately. Report focused checks, controls, elapsed and per-law core seconds and
bytes to the coordinator. Use 200 times the total smoke CPU and storage as a
conservative first forecast. Include aggregation, verification, snapshot and transfer.
Wait for coordinator confirmation. Never reduce draws.
If there is insufficient time, back up smoke, delete the VM and resume on a new
appropriately sized approved attempt.

Only after the coordinator confirms smoke, costs, ownership, overlap and clearance for
pilot, run the following on the same checkout or a verified restoration.

```bash
source "$HOME/x315.env"
test -f "$O/smoke/summary.json"
nohup bash "$HOME/phase.sh" pilot "$JOBS" >"$HOME/pilot.log" 2>&1 </dev/null &
echo $! >"$HOME/pilot.pid"
```

Require exit 0 and exactly 3,600 pilot draws, one manifest and one summary.
An error, failed check, corrupt snapshot, nonempty stops or nonzero exit stops work.
Preserve all files and report the failing key and sanitized traceback. Never drop a
failure. Push pilot before forecasting. After separate coordinator clearance run

```bash
source "$HOME/x315.env"
nohup bash "$HOME/phase.sh" forecast 1 >"$HOME/forecast.log" 2>&1 </dev/null &
echo $! >"$HOME/forecast.pid"
```

Require exit 0, verified forecast.json at the output root. Preserve all flags,
including an unresolved or infeasible forecast. No acceptance authority.

## Monitoring, backup and restart

Keep the runner session active with **foreground sleep-and-check polling every two
minutes**. Never end the turn mid-run. On each check set phase to smoke, pilot or forecast
and use the following on the VM. This two-minute check supersedes the long hosted-session
wait. On a transport error recheck the same process and disk first.

```bash
source "$HOME/x315.env"
pid=$(cat "$HOME/$phase.pid")
for i in $(seq 1 24); do
    if test -e "$HOME/$phase.exit" || ! kill -0 "$pid" 2>/dev/null; then break; fi
    sleep 5
done
if test "$phase" != forecast; then find "$O/$phase" -name 'draw-*.json' -type f | wc -l; fi
if test -f "$HOME/$phase.exit"; then cat "$HOME/$phase.exit"; else ps -p "$pid" -o etime=,stat=; fi
```

At least every 30 minutes, after every phase and before stopping, stage only
immutable published JSON files. Use unique snapshot names such as smoke01, part01 and
final01. In a separate shell, export snapshot, then run the following and the VM guide's
upload block in that same shell. Never include .pending files or logs.

```bash
source "$HOME/x315.env"
stage="$HOME/${snapshot:?}-stage"
mkdir "$stage"
(cd "$O" && find . -mindepth 2 -maxdepth 2 -type f \( -name 'manifest.json' -o -name 'summary.json' -o -name 'draw-*.json' \) -exec cp --parents -t "$stage" -- {} +)
if test -f "$O/forecast.json"; then cp "$O/forecast.json" "$stage/"; fi
O=$stage
```

Use operator.md to download and verify each archive. Verify envelope SHA256 against the
canonical JSON payload, key, phase, version, source and seed metadata. A later snapshot
must include the earlier bytes unchanged. Use the plans clone's dedicated worktree on
`codex/x315-pilot-ckpt`, under `ckpt/x315/pilot-a/` with subfolders smoke and
pilot and root forecast.json. Commit new verified files by their relative paths as they arrive, with X315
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
exit markers, staging and snapshot files. Operator scratch x315-pilot-a and separate
checkpoint worktree codex-x315-pilot-ckpt. Use only these owned paths. Delete the assigned
VM after verified backup and confirm disk and instance absence per operator.md.
Remove operator scratch and clean pushed checkpoint worktree after handoff.
