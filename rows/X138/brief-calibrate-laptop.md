# X138 local brief: calibration run p02c, attempt 4 on the laptop (plan A1 rev 7.2)

For the thread that runs the laptop (eudaimonia), "Set up GCP for study runs". Queue item
`queue/87.md`. Eric chose on 12-12 to run the X138 cost calibration on the laptop after three
cloud attempts stopped. The design is `rows/X138/plan-a1-rev7.md` (rev 7.2; section 12 covers the
laptop). This is attempt 4, a fresh run; use no record of attempts 1-3.

**Do not launch, or change any Windows setting, before Eric's go-ahead for this run reaches you.**
The X138 thread sends it with his own message or card answer attached.

Run-only. Do not change code, the harness, `queue.json`, `heavy.json`, the designs or any setting
of the run; do not rerun anything to change a result. Never open, print, summarise, `type`, `cat`,
`Get-Content`, `Select-String` or diff `sealed.jsonl` (in `p02c-records\` or any
`p02c-attempt-<i>\`), or open it on the PR's "Files changed" page: the X138 thread opens it once, after its model is frozen. Report to the
X138 thread ("Calibrate the cost model [X138]") when the run has launched, and when it finishes or
stops.

You may commit and push only the files the run writes (`rows/X138/probes/p02c-records/` and
`rows/X138/probes/p02c-attempt-<i>/`) to `claude/x138-calibrate-g`, and open one results PR from it
into plans `main`. Do not merge that PR: the X138 thread does, after it has read the run.

## The laptop must be otherwise idle, about 15-20 h

The run times CPU work, so nothing else may run on the laptop while it runs: no other local-queue
job, no Docker containers, no builds, no interactive use. Start it only when the queue is empty,
and hold every other local job until it ends. Other processes' CPU on the run cores discards
windows, and too many discards stop the run. Short checks of the Google runs are fine, at most
once an hour; no large copies, installs, tests or paper reads.

The weekly local sweep runs on Mondays at 06:00 and would land inside the run. Write
`~/local-queue/HOLD` before launch (one line: `X138 calibration, until its results are pushed`)
and delete it at the end.

**If you do not launch, for any reason below, run every line of "Restore the laptop" at the end of
this brief and delete `$DRY`, then report.**

Before launch, first save the old values, which the restore step reads:

```powershell
$KEY = "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Schedule\Maintenance"
$OLD = "$env:USERPROFILE\local-queue\x138-old-settings.txt"
if (-not (Test-Path $OLD)) {
  powercfg /getactivescheme | Out-File $OLD
  powercfg /qh SCHEME_CURRENT SUB_SLEEP | Out-File $OLD -Append
  powercfg /qh SCHEME_CURRENT SUB_BUTTONS LIDACTION | Out-File $OLD -Append
  "MaintenanceDisabled = $((Get-ItemProperty $KEY -ErrorAction SilentlyContinue).MaintenanceDisabled) (blank: absent)" | Out-File $OLD -Append
  powercfg /powerthrottling list | Out-File $OLD -Append
}
```

Add by hand the power mode shown in Settings, whether updates were already paused and until when,
and whether Docker Desktop was running. The block keeps a file from an
earlier start. Do not change a setting whose old value is not in the file. Settle before launch how
the elevated lines of "Restore the laptop" will run: if the session has no admin rights, they are
Eric's step, and the request for his go-ahead names it.

- Mains power on, lid open; Windows power mode **Best performance** (Settings > System > Power).
- Sleep, hibernate and the lid-close action off while it runs :
  `powercfg /change standby-timeout-ac 0; powercfg /change hibernate-timeout-ac 0;`
  `powercfg /setacvalueindex SCHEME_CURRENT SUB_BUTTONS LIDACTION 0; powercfg /setactive SCHEME_CURRENT`
- Windows background work that starts when the machine looks idle: in an elevated shell, disable
  Automatic Maintenance for the run (`Set-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Schedule\Maintenance" MaintenanceDisabled 1 -Type DWord`), and run any Defender scan before launch rather than during it
  (`Start-MpScan -ScanType QuickScan`, wait for it to finish). If a step needs admin rights the
  session lacks, ask Eric through the coordinator before launch.
- Pause Windows Update for a week (Settings > Windows Update > Pause updates). A reboot is
  survivable (below) but costs 1.2-2.5 h.
- Stop Docker Desktop if it is running (`docker ps` shows nothing of ours; quit the app).

## Setup (PowerShell)

Use separate worktrees so the queue's own checkouts are untouched. `$TM` and `$PL` are the lean
local clones of cleverly-tmle and cleverly-beta-plans (a worktree of a lean clone is lean). If `Test-Path` says
False, the clones were renamed: use `cleverly-tmle` and `cleverly-beta-plans` in the same folder.

The setup writes the variables to a file. A new tool call does not keep them, so start **every**
later PowerShell call with
`Invoke-Expression (Get-Content -Raw "$env:TEMP\x138-vars.ps1")`. If `$PW` is empty after it, stop.

```powershell
$TM = "C:\Users\erics\Documents\Projects\cleverly-tmle-lean"
$PL = "C:\Users\erics\Documents\Projects\cleverly-beta-plans-lean"
$TW = "C:\Users\erics\Documents\Projects\x138-tmle"
$PW = "C:\Users\erics\Documents\Projects\x138-plans"
Test-Path $TM, $PL
git -C $TM fetch origin main
git -C $TM worktree add --detach $TW 45645f681277d86eeb02caeaabf3206d14cba452
Set-Location $TW; uv venv --python 3.13; uv sync --locked --extra dev
$PY = "$TW\.venv\Scripts\python.exe"
git -C $PL fetch origin main
git -C $PL worktree add -B claude/x138-calibrate-g $PW origin/main
Set-Location $PW
# A lean checkout leaves out the run's designs and records; bring back this run's only:
git sparse-checkout add 'rows/X138/probes/p02c-designs/**' 'rows/X138/probes/p02c-records/**' 'rows/X138/probes/p02c-attempt-4/**'
git log -1 --format=%H    # write into the report; must contain this brief
$OUT = "rows/X138/probes/p02c-records"
Get-ChildItem env: | Where-Object { $_.Name -match '^(OMP|OPENBLAS|MKL|VECLIB_MAXIMUM|NUMEXPR|BLIS)_NUM_THREADS$|^P02C_TEST_' }
Get-ChildItem $OUT    # only queue.json and heavy.json
& $PY -c "import psutil; print(psutil.__version__)"
& $PY rows/X138/probes/p02c_calibrate.py hull --out $OUT
# Power throttling off for the interpreter (the venv's python.exe is a launcher for this one):
$BASE = & $PY -c "import sys; print(sys._base_executable)"
@"
`$TM = "$TM"; `$PL = "$PL"; `$TW = "$TW"; `$PW = "$PW"; `$PY = "$PY"; `$BASE = "$BASE"
`$OUT = "$OUT"; `$DRY = "`$env:TEMP\x138-dry"; `$LOG = "`$env:TEMP\p02c-run.log"; `$ERR = "`$env:TEMP\p02c-run.err"
`$OLD = "`$env:USERPROFILE\local-queue\x138-old-settings.txt"
Set-Location `$PW
"@ | Set-Content "$env:TEMP\x138-vars.ps1"
powercfg /powerthrottling disable /path $BASE
powercfg /powerthrottling disable /path $PY
```

PIN: cleverly-tmle commit `45645f681277d86eeb02caeaabf3206d14cba452` (main on 2026-12-27) with its `uv.lock`
(scikit-learn 1.9.1). `& $PY -c "import cleverly, sklearn; print(cleverly.__file__, sklearn.__version__)"`
must print a path under `$TW` and `1.9.1`; otherwise do not launch.

Thread variables: leave every OMP/BLAS thread variable **unset** (the harness limits threads
itself and refuses to start if one is set). If the `env:` line lists any, remove them in the
launching shell (`Remove-Item env:OMP_NUM_THREADS`, and so on), and remove any `P02C_TEST_*` too.

`hull` must print `HULL OK` as its last line. If it prints `HULL MISMATCH`, do not launch:
report its output.

## Pre-flight: idle check (15 minutes)

With the laptop idle as above:

```powershell
Invoke-Expression (Get-Content -Raw "$env:TEMP\x138-vars.ps1")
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

## Pre-flight: dry smoke on Windows (about 5-10 minutes)

None of the harness's Windows path except `idle` has run before. Run a dry queue in a temporary
folder with an injected crash, then relaunch it:

```powershell
Invoke-Expression (Get-Content -Raw "$env:TEMP\x138-vars.ps1")
Remove-Item -Recurse -Force $DRY -ErrorAction SilentlyContinue
& $PY rows/X138/probes/p02c_calibrate.py queue --designs rows/X138/probes/p02c-designs --out $DRY --dry
& $PY rows/X138/probes/p02c_calibrate.py run --out $DRY --inject '{\"crash_after_fits\": 30}'   # ends with INJECTED CRASH
& $PY rows/X138/probes/p02c_calibrate.py run --out $DRY            # RESTART 1: ... same boot, then RUN COMPLETE
Get-Process python -ErrorAction SilentlyContinue                  # no worker left over
Remove-Item -Recurse -Force $DRY
```

The first run must end with `INJECTED CRASH`; the second must print `PINNED ...`, `RESTART 1:
... same boot`, `RESUME` and end with `RUN COMPLETE` and no traceback. A dry window may print
`discarded`; that is not a fault. Any traceback, `STOP:`, or `new boot` on the relaunch: do not
launch; report the output. (In PowerShell 7, write the JSON as `'{"crash_after_fits": 30}'`.)

## Launch

The run is one process, about 15-20 h. Start it through WMI so it is not a child of the
session's process tree and survives the session ending:

```powershell
Invoke-Expression (Get-Content -Raw "$env:TEMP\x138-vars.ps1")
$cmd = "cmd.exe /c $PY rows/X138/probes/p02c_calibrate.py run --out $OUT > $LOG 2> $ERR"
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine = $cmd; CurrentDirectory = $PW}
$r.ReturnValue          # must be 0
$r.ProcessId | Set-Content "$env:TEMP\p02c.pid"
```

The pid file holds the `cmd.exe` wrapper, which lives exactly as long as the run. In the **next**
tool call, check the process is still there and the log has `PINNED` and `BURN-IN` lines; if it
is gone, read the `.err` file and report. On a relaunch first change `$LOG` and `$ERR` in
`x138-vars.ps1` to new names (`p02c-run-2.log`, `p02c-run-2.err`) and keep the old ones. The log's first lines are `PINNED to logical processors
[...]` and `BURN-IN`; then one line per grid fit, `filler ...`, `sealed fit done (...)` (no
timing, by design), `WINDOW <i> pass|discarded|crash (..., set flag ...)`, `STATE estimable ...`,
`BLOCK <b> END`, `PROJECTION <h> h`, possibly `TRIM ...`, `V1 at block 2 end: ...`, `TOP-UP: ...`,
possibly `TOPUP CUT at clock ...`, `FINAL STATE: ...`, after a relaunch `RESTART <n>: ...`,
`SETTLING`, `RESUME`, and at the end `RUN COMPLETE` or `STOP: <reason>`. A `set flag FAIL` is
recorded only and is not a fault.

## Waiting, checking and checkpoints

Do not use `tools/wait_run.py` on Windows (its liveness check would kill the process). The process
is detached, so wait as you do for your other detached runs. Run the check below and push the
checkpoint at least once an hour: a crash must be relaunched within 2 h of the last ledger line.

```powershell
Invoke-Expression (Get-Content -Raw "$env:TEMP\x138-vars.ps1")
$id = [int](Get-Content "$env:TEMP\p02c.pid")
if (Get-Process -Id $id -ErrorAction SilentlyContinue) { "running" } else { "ended" }
& $PY rows/X138/probes/p02c_calibrate.py status --out $OUT
Get-Content $LOG -Tail 5
# hourly checkpoint:
git add -f rows/X138/probes/p02c-records
Get-ChildItem rows/X138/probes -Directory -Filter "p02c-attempt-*" | ForEach-Object { git add -f $_.FullName }
git commit -qm "X138 p02c checkpoint"; git push -q -u origin claude/x138-calibrate-g
git status -s; git ls-files $OUT; git status -sb | Select-Object -First 1
```

After a checkpoint `git status -s` lists nothing (or only files the run wrote since), `ls-files`
includes `grid.jsonl`, and the branch is not ahead of its remote. An error about the
"sparse-checkout definition" means the `sparse-checkout add` line of the setup was missed: run it.

If the checkpoint push fails, fix the git problem (never the data). The process is detached and
keeps running if the session drops, but a session that drops must resume the hourly checks
as soon as it is back.

## When the process ends

| log ends with | what it means | what you do |
| --- | --- | --- |
| `RUN COMPLETE` | finished | final push, PR, report |
| `STOP: <reason>` (exit 2) | a stop rule fired | `archive`, final push, PR, report; do not relaunch |
| a Python traceback (in the `.err` file) | a bug or a worker error | final push, PR, report the traceback; do not relaunch |
| a one-line message in the `.err` file, no traceback and no `STOP:` | the harness refused to start or resume | final push, report the line; do not relaunch |
| nothing of these, `.err` empty (killed, Windows restart, out of memory) | crash | relaunch at once, unchanged |

**Relaunch after a crash or a reboot.** The harness decides whether to resume, not you. As soon
as you notice the process is gone, load `x138-vars.ps1` with the new log names, check the thread variables are unset and the power and
maintenance settings above still hold, check `git status -s` shows only files under `$OUT`, and
check `Get-Process python` shows no worker left from the crashed run (if one is there, report
it and do not kill or relaunch). Then run the Launch block. A Windows restart ends this session:
the run can resume only if the queue session is reopened within 6 h of the restart, so if one
happens, the coordinator tells Eric at once. The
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
Invoke-Expression (Get-Content -Raw "$env:TEMP\x138-vars.ps1")
& $PY rows/X138/probes/p02c_calibrate.py status --out $OUT   # save this line for the report
& $PY rows/X138/probes/p02c_calibrate.py archive --out $OUT --attempt 4
```

`--attempt 4` is required. Archive only after a `STOP:`; a completed run stays in `$OUT`. Do not
start a new attempt or relaunch a stopped one.

## Final push, PR, report, cleanup

Run the checkpoint commands once more, then open one PR from `claude/x138-calibrate-g` into
plans `main`, titled "X138 calibration records (p02c attempt 4, laptop)". Report once to the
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

Do not report any sealed timing (the log has none). The X138 thread closes `queue/87.md`.

## Restore the laptop

Once the final push has landed (or at once, if you did not launch), with `$OLD` open. If setup never
ran there is no variables file: skip the first three lines. The `powerthrottling` lines may need the
elevated shell too.

```powershell
Invoke-Expression (Get-Content -Raw "$env:TEMP\x138-vars.ps1")
powercfg /powerthrottling reset /path $BASE
powercfg /powerthrottling reset /path $PY
powercfg /change standby-timeout-ac <old minutes>; powercfg /change hibernate-timeout-ac <old minutes>
powercfg /setacvalueindex SCHEME_CURRENT SUB_BUTTONS LIDACTION <old AC index>; powercfg /setactive SCHEME_CURRENT
# Elevated. If the old value was absent: Remove-ItemProperty $KEY MaintenanceDisabled
$KEY = "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Schedule\Maintenance"
Set-ItemProperty $KEY MaintenanceDisabled <old value> -Type DWord
Remove-Item "$env:USERPROFILE\local-queue\HOLD"
```

`powercfg` prints the old timeouts (in seconds) and the lid index in hex; `/change` takes minutes. Skip a `reset` line
for a path that `$OLD` lists as already disabled. Set the power mode back, resume Windows Update
unless it was paused before, and start Docker Desktop if it was running. Then read every value
again, compare with `$OLD`, and say in the report that they match or which one does not.

Release the laptop to the rest of the queue. When the X138 thread confirms that it has your report,
delete the scratch: `Set-Location $HOME`, check that `git -C $PW status --ignored` and
`git -C $TW status --ignored` show only tool caches, then `git -C $PL worktree remove $PW`,
`git -C $TM worktree remove $TW`, and the logs, pid file, `x138-vars.ps1` and `$OLD`.

Scratch: `~/Documents/Projects/x138-tmle`, `~/Documents/Projects/x138-plans`, `$env:TEMP/x138-dry`, `$env:TEMP/x138-vars.ps1`, `$env:TEMP/p02c-run*`, `$env:TEMP/p02c.pid`, `~/local-queue/x138-old-settings.txt`
