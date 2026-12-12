# X138 local brief: calibration run p02c, attempt 4 on the laptop (plan A1 rev 7.2)

For the local queue thread on eudaimonia ("Run the local Study queue"). Eric chose on 12-12 to run
the X138 cost calibration on the laptop after three cloud attempts stopped. The design is
`rows/X138/plan-a1-rev7.md` (rev 7.2; section 12 covers the laptop). This brief runs attempt 4, a
fresh run, on branch `claude/x138-calibrate-g`. Do not check out, merge or push to
`claude/x138-calibrate-c`, `-d`, `-e` or `-f`, and do not use their records.

Run-only. Do not change code, the harness, `queue.json`, `heavy.json`, the designs or any setting;
do not rerun anything to change a result. Never open, print, summarise, `type`, `cat`,
`Get-Content`, `Select-String` or diff `sealed.jsonl` (in `p02c-records\` or any
`p02c-attempt-<i>\`): the X138 thread opens it once, after its model is frozen. Report once, to
the X138 thread ("Finish X138 part A"), when the run finishes or stops (through the coordinator,
as usual for this queue).

You may commit and push only the files the run writes (`rows/X138/probes/p02c-records/` and
`rows/X138/probes/p02c-attempt-<i>/`) to `claude/x138-calibrate-g`, and open one results PR into
`claude/x138-plan`. Nothing else.

## The laptop must be otherwise idle, about 15-20 h

The run times CPU work, so nothing else may run on the laptop while it runs: no other local-queue
job, no Docker containers, no builds, no interactive use. Start it only when the queue is empty,
and hold every other local job until it ends. Other processes' CPU on the run cores discards
windows, and too many discards stop the run.

Before launch:

- Mains power on; Windows power mode **Best performance** (Settings > System > Power).
- Sleep and hibernate off while it runs:
  `powercfg /change standby-timeout-ac 0; powercfg /change hibernate-timeout-ac 0`
  (note the old values from `powercfg /query` first and restore them after the run).
- Pause Windows Update for a week (Settings > Windows Update > Pause updates). A reboot is
  survivable (below) but costs 1.2-2.5 h.
- Stop Docker Desktop if it is running (`docker ps` shows nothing of ours; quit the app).

## Setup (PowerShell)

Use separate worktrees so the queue's own checkouts are untouched. `$TM` and `$PL` are the
existing local checkouts of cleverly-tmle and cleverly-beta-plans; adjust `$PL` if the plans
checkout lives elsewhere.

```powershell
$TM = "C:\Users\erics\Documents\Projects\cleverly-tmle"
$PL = "C:\Users\erics\Documents\Projects\cleverly-beta-plans"
$TW = "C:\Users\erics\Documents\Projects\x138-tmle"
$PW = "C:\Users\erics\Documents\Projects\x138-plans"
git -C $TM fetch origin claude/x138-cost
git -C $TM worktree add --detach $TW d59c86c86ca579b6c26676357bb2cdab58c3b33a
Set-Location $TW; uv venv --python 3.13; uv sync --locked --extra dev
$PY = "$TW\.venv\Scripts\python.exe"
git -C $PL fetch origin claude/x138-plan
git -C $PL worktree add -B claude/x138-calibrate-g $PW origin/claude/x138-plan
Set-Location $PW
git log -1 --format=%H    # write into the report; must contain plan rev 7.2 (PLANS_COMMIT below or later)
$OUT = "rows/X138/probes/p02c-records"
Get-ChildItem env: | Where-Object { $_.Name -match '^(OMP|OPENBLAS|MKL|VECLIB_MAXIMUM|NUMEXPR|BLIS)_NUM_THREADS$|^P02C_TEST_' }
Get-ChildItem $OUT    # only queue.json and heavy.json
& $PY -c "import psutil; print(psutil.__version__)"
& $PY rows/X138/probes/p02c_calibrate.py hull --out $OUT
```

PIN: cleverly-tmle commit `d59c86c86ca579b6c26676357bb2cdab58c3b33a`. PLANS_COMMIT: the head of
`claude/x138-plan` when this brief was sent (named in the coordinator's message), or later.

Thread variables: leave every OMP/BLAS thread variable **unset** (the harness limits threads
itself and refuses to start if one is set). If the `env:` line lists any, remove them in the
launching shell (`Remove-Item env:OMP_NUM_THREADS`, and so on), and remove any `P02C_TEST_*` too.

`hull` must print `HULL OK` as its last line. If it prints `HULL MISMATCH`, do not launch:
report its output.

## Pre-flight: idle check (15 minutes)

With the laptop idle as above:

```powershell
& $PY rows/X138/probes/p02c_calibrate.py idle --minutes 15
```

It prints the hardware record, including the core plan (`cpus`: `run`, four logical processors;
`watch`, their cores' logical processors; `perf_cores`; `all_cores`), the process CPU clock step
(about 15.6 ms on Windows is expected), and one line per minute. It must end `IDLE PASS`.

- `IDLE FAIL`: find what is using the run cores (Task Manager, Details, sort by CPU), stop it if
  it is ours or optional (OneDrive sync, indexing, Teams, browsers), and rerun `idle`. After two
  failures, do not launch: report the minute lines and what was running.
- A `SystemExit` about performance cores, or `perf_cores` not 6 or `all_cores` not 10 (the
  p02b record shows 10 physical cores): do not launch; report the output.

## Launch

The run is one parent process, about 15-20 h. Start it detached so it survives the session:

```powershell
Set-Location $PW
$LOG = "$env:TEMP\p02c-run.log"; $ERR = "$env:TEMP\p02c-run.err"
$p = Start-Process -FilePath $PY -ArgumentList "rows/X138/probes/p02c_calibrate.py","run","--out",$OUT `
  -WorkingDirectory $PW -RedirectStandardOutput $LOG -RedirectStandardError $ERR -WindowStyle Hidden -PassThru
$p.Id | Set-Content "$env:TEMP\p02c.pid"
```

`Start-Process` cannot append, so on a relaunch use new log names (`p02c-run-2.log`,
`p02c-run-2.err`) and keep the old ones. The log's first lines are `PINNED to logical processors
[...]` and `BURN-IN`; then one line per grid fit, `filler ...`, `sealed fit done (...)` (no
timing, by design), `WINDOW <i> pass|discarded|crash (..., set flag ...)`, `STATE estimable ...`,
`BLOCK <b> END`, `PROJECTION <h> h`, possibly `TRIM ...`, `V1 at block 2 end: ...`, `TOP-UP: ...`,
possibly `TOPUP CUT at clock ...`, `FINAL STATE: ...`, after a relaunch `RESTART <n>: ...`,
`SETTLING`, `RESUME`, and at the end `RUN COMPLETE` or `STOP: <reason>`. A `set flag FAIL` is
recorded only and is not a fault.

## Checking and checkpoints

Do not use `tools/wait_run.py` on Windows (its liveness check would kill the process). Check
about every 30-50 minutes with one foreground command, and push a checkpoint every hour:

```powershell
Set-Location $PW
$id = [int](Get-Content "$env:TEMP\p02c.pid")
if (Get-Process -Id $id -ErrorAction SilentlyContinue) { "running" } else { "ended" }
& $PY rows/X138/probes/p02c_calibrate.py status --out $OUT
Get-Content $LOG -Tail 5
# hourly checkpoint:
git add -f rows/X138/probes/p02c-records
Get-ChildItem rows/X138/probes -Directory -Filter "p02c-attempt-*" | ForEach-Object { git add -f $_.FullName }
git commit -qm "X138 p02c checkpoint"; git push -q origin claude/x138-calibrate-g
```

If the checkpoint push fails, fix the git problem (never the data). Keep the queue session going
for the whole run as the queue normally does; the process itself is detached and keeps running if
the session drops.

## When the process ends

| log ends with | what it means | what you do |
| --- | --- | --- |
| `RUN COMPLETE` | finished | final push, PR, report |
| `STOP: <reason>` (exit 2) | a stop rule fired | `archive`, final push, PR, report; do not relaunch |
| a Python traceback (in the `.err` file) | a bug or a worker error | final push, PR, report the traceback; do not relaunch |
| neither (killed, Windows restart, out of memory) | crash | relaunch at once, unchanged |

**Relaunch after a crash or a reboot.** The harness decides whether to resume, not you. As soon
as you notice the process is gone (including after a Windows restart), redo `$PY`, `$PW`, `$OUT`,
check the thread variables are unset and the power settings above still hold, check
`git status -s` shows only files under `$OUT`, and run the Launch block with new log names. The
harness then:

- on the same boot, resumes if the gap since the ledger's last line is at most 2 h, and settles
  40-60 minutes;
- after a Windows restart, resumes if the gap is at most 6 h and the CPU model, `nproc` and core
  plan match the launch, and settles 60-120 minutes;
- then compares the settled sentinels with the original reference and prints `RESUME`, or stops.

At most two restarts. If `$OUT` or its `progress.jsonl` is gone, do not restore it from a
checkpoint: report that and stop.

**Stop rules** are enforced by the harness (`STOP: <reason>`), never by you: the burn-in or a
restart's settling did not settle or failed its comparison; more than 25% of counted windows
discarded or excluded with certainty; V1 fails at the end of block 2; the final state fit is
not connected or a sealed-file cell is short; the projection after block 1 exceeds 18 h after
trimming; a restart too late, on different hardware or cores, or a third restart; the run clock
reached 20 h before the top-up began. After any `STOP:`:

```powershell
& $PY rows/X138/probes/p02c_calibrate.py status --out $OUT   # save this line for the report
& $PY rows/X138/probes/p02c_calibrate.py archive --out $OUT --attempt 4
```

`--attempt 4` is required. Archive only after a `STOP:`; a completed run stays in `$OUT`. Do not
start a new attempt or relaunch a stopped one.

## Final push, PR, report, cleanup

Run the checkpoint commands once more, then open one PR from `claude/x138-calibrate-g` into
`claude/x138-plan`, titled "X138 calibration records (p02c attempt 4, laptop)". Report once to the
X138 thread with:

- the PR link, the plans commit and the CPU model, and the `idle` output's core plan, clock step
  and worst minute;
- every `RESTART` line, and whether Windows restarted;
- `RUN COMPLETE`, the `STOP:` line, or the traceback;
- the `status` line (after a stop, the one saved before `archive`);
- the `PROJECTION`, any `TRIM`, `V1 at block 2 end`, `TOP-UP`, any `TOPUP CUT` and `FINAL STATE`
  lines, and the last `STATE` line;
- line counts of `grid.jsonl`, `sentinels.jsonl` and `progress.jsonl`
  (`(Get-Content <file>).Count`; never touch `sealed.jsonl` beyond `git add`), and the content of
  `sealed.sha256`.

Do not report any sealed timing (the log has none). Then restore the power settings, unpause
Windows Update, delete the logs and pid file in `$env:TEMP`, and remove both worktrees
(`git -C $PL worktree remove $PW`, `git -C $TM worktree remove $TW`) once the final push has
landed. Release the laptop to the rest of the queue.
