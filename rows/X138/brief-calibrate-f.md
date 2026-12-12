# X138 runner brief: calibration run p02c, attempt 4 (plan A1 rev 7.1)

Attempts 1-3 stopped (records on `claude/x138-calibrate-c`, `-d` and `-e`). Attempt 3 stopped
when two 40 s sentinel sets caught short spells; `plan-a1-rev7.md` section 1 gives the
diagnosis. Rev 7.0 no longer discards a window on its sets: it estimates each window's state
from the grid's repeated cells and adjusts for it. This brief runs attempt 4, a fresh run, on
branch `claude/x138-calibrate-f`. Do not check out, merge or push to `claude/x138-calibrate-c`,
`claude/x138-calibrate-d` or `claude/x138-calibrate-e`, and do not use their records.

Run-only, Sonnet 5.5 medium. Do not change code, the harness, `queue.json`, `heavy.json`, the
designs or any setting; do not rerun anything to change a result. Never open, print, summarise,
`cat`, `head`, `grep` or diff `sealed.jsonl` (in `p02c-records/` or any `p02c-attempt-<i>/`):
it is opened once, by the row thread, after its model is frozen. Report once, to the X138
thread ("Finish X138 part A"), when the run finishes or stops.

You may commit and push only the files the run writes (`rows/X138/probes/p02c-records/` and
`rows/X138/probes/p02c-attempt-<i>/`), and open one results PR into `claude/x138-plan`. Nothing
else.

## What runs

`rows/X138/probes/p02c_calibrate.py` (read its docstring), plan `rows/X138/plan-a1-rev7.md`
section 3 over `rows/X138/plan-a1-rev6.md` section 3. One command, `run`, is one parent process that does everything in order: environment
and hull checks, a burn-in of sentinel sets (at least 1 h, at most 3 h), then three blocks of fits
in about 30-minute windows closed by sentinel sets, a single projection after block 1, then
blocks 2 and 3, a state check at every window close, V1 at the end of block 2, a top-up
(block 4) for excluded windows, and the final state fit. Planned 13.1-18.5 h of run clock,
about 13.5-14.5 h at the pace of attempts 2 and 3, plus 1.2-2.5 h for each VM reboot. The run stops itself
at 20 h of run clock (inside the top-up it prints `TOPUP CUT` instead, skips the rest of the
top-up and finishes normally); downtime during a reboot is not counted, so session time can be longer.
Launch within 15 minutes of the session's start. The queue
(`queue.json`, `heavy.json`) and the engine designs (`p02c-designs/`) are already committed;
do not regenerate them.

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin claude/x138-cost \
  && git checkout d59c86c86ca579b6c26676357bb2cdab58c3b33a
uv venv --python 3.13 && uv sync --locked --extra dev
PY=/home/user/cleverly-tmle/.venv/bin/python
cd /home/user/cleverly-beta-plans && git fetch origin claude/x138-plan \
  && git checkout -B claude/x138-calibrate-f FETCH_HEAD
git fetch origin main && git show origin/main:tools/wait_run.py > /tmp/p02c-wait_run.py
OUT=rows/X138/probes/p02c-records
nproc --all
env | grep -E '^(OMP|OPENBLAS|MKL|VECLIB_MAXIMUM|NUMEXPR|BLIS)_NUM_THREADS=|^P02C_TEST_' || echo "no thread vars"
grep -m1 'model name' /proc/cpuinfo
ls $OUT   # only queue.json and heavy.json: no progress.jsonl from an earlier attempt
$PY rows/X138/probes/p02c_calibrate.py hull --out $OUT
```

PIN: cleverly-tmle commit `d59c86c86ca579b6c26676357bb2cdab58c3b33a`. `nproc --all` should be 4
or more (the thread triples use 1, 2 and 4 threads); write its value into the report. If it is
less than 4, report that and do not launch.

Thread variables: this run is the exception to the usual rule. Leave every OMP/BLAS thread
variable **unset** (the harness limits threads itself with `thread_limit` and refuses to start
if one is set). If the `env` line prints any, `unset` them in the shell that launches the run. It also lists
`P02C_TEST_*` variables, which are dry-test hooks: `unset` them too (the harness refuses a real
run with one set). Write the `model name` line into the report.

`hull` must print `HULL OK` as its last line (it reproduces the plan's out-of-hull list). If it
prints `HULL MISMATCH`, do not launch: report its output.

Run nothing else on the machine during the run: other processes' CPU discards windows, and too
many discards stop the run.

Scratch: `/tmp/p02c-run.log`, `/tmp/p02c-run.log.ckpt.log`, `/tmp/p02c-wait_run.py`,
`/tmp/p02c.pid`; delete them after the final push.

## Launch

```bash
cd /home/user/cleverly-beta-plans
CKPT='git add -f rows/X138/probes/p02c-records; for d in rows/X138/probes/p02c-attempt-*; do [ -d "$d" ] && git add -f "$d"; done; git commit -qm "X138 p02c checkpoint"; git push -q origin claude/x138-calibrate-f'
nohup $PY rows/X138/probes/p02c_calibrate.py run --out $OUT >> /tmp/p02c-run.log 2>&1 &
echo $! > /tmp/p02c.pid
```

Use `>>` (append) so a relaunch keeps the earlier log. The log prints `BURN-IN`, `BURN-IN END`,
one line per grid fit, `filler <cell> ...` for filler fits, `sealed fit done (...)` for sealed
fits (no timing, by design), `WINDOW <i> pass|discarded|crash (..., set flag ...)`,
`STATE estimable ...` after each window, `BLOCK <b> END`, `PROJECTION <h> h`, possibly
`TRIM ...`, `V1 at block 2 end: ...`, `TOP-UP: ...`, possibly `TOPUP CUT at clock ...`,
`FINAL STATE: ...`, after a relaunch
`RESTART <n>: ... same boot|new boot <k>`, `SETTLING`, `RESUME`, and at the end `RUN COMPLETE`
or `STOP: <reason>`. A `set flag FAIL` on a window is recorded only and is not a fault.

## Keep the session alive

Cloud machines restart when a session sits idle, which kills background jobs, and they can
reboot even when it is active (attempt 2 met one). Keep the session active for the whole run:
never end the turn while the run is going, and never run the check in the background. Each check is one
foreground call, with the Bash tool's timeout at 3300000; it polls the process every 3 minutes,
pushes a checkpoint every hour, and returns after at most 50 minutes:

```bash
$PY /tmp/p02c-wait_run.py --pid $(cat /tmp/p02c.pid) --log /tmp/p02c-run.log \
  --progress-cmd "$PY rows/X138/probes/p02c_calibrate.py status --out $OUT" \
  --checkpoint-cmd "$CKPT" --checkpoint-every 60 --poll-seconds 180 --max-minutes 50
```

If the long timeout is refused or the session pauses during a check, use `--max-minutes 9` with
timeout 600000 instead, and say so in the report.

- `running`: call again at once.
- `finished` or `stopped`: the process has ended. Read the last 30 lines of the log, then act by
  the table below.
- `ckpt-failed`: run `$CKPT` by hand and fix the git problem (never the data). If `git push`
  fails server-side ("commit_refs"), push the files through the REST git data API
  (`guide/environment.md`, cloud sessions).

## When the process ends

| log ends with | what it means | what you do |
| --- | --- | --- |
| `RUN COMPLETE` | finished | final push, PR, report |
| `STOP: <reason>` (exit 2) | a stop rule fired (below) | `archive`, final push, PR, report; do not relaunch |
| a Python traceback | a bug or a worker error | final push, PR, report the traceback; do not relaunch |
| neither (killed, machine restart or reboot, out of memory) | crash | relaunch at once, unchanged |

**Relaunch after a crash or a reboot.** You do not decide whether to resume; the harness does.
As soon as you notice the process is gone (including after the session itself comes back from
a VM restart), redo the setup's `cd`s and the `PY`/`OUT` lines (not the checkouts if the trees
are intact), check the thread variables and `P02C_TEST_*` are unset, check `git status -s`
shows only files under `$OUT`, then run the Launch block unchanged and go back to the polling
loop. A reboot may empty `/tmp`: if `/tmp/p02c.pid` or `/tmp/p02c-run.log` is missing, treat
the process as gone; if `/tmp/p02c-wait_run.py` is missing, rerun the setup's
`git fetch origin main && git show ...` line before polling. A lost log loses only printed lines
(the ledger keeps every restart); say in the report that the log before the reboot is lost.
The harness then:

- on the same machine boot, resumes if the gap since the ledger's last line is at most 2 h,
  and settles for 40-60 minutes;
- on a new boot (after a VM reboot), resumes if the gap is at most 6 h and `nproc` and the CPU
  model match the launch, and settles for 60-120 minutes (`SETTLING (new boot)`);
- in both cases compares the settled sentinels with the original reference, then prints
  `RESUME`, or stops with `STOP:`.

Settling is planned, not a fault. At most two restarts of either kind are allowed. If `$OUT` or
its `progress.jsonl` is gone after a reboot, do not restore it from a checkpoint commit: report
that and stop.

**Stop rules.** The harness enforces each one itself and prints `STOP: <reason>`; you never decide
one. Each ends the attempt, and nothing in it is fitted:

- the burn-in did not settle by 3 h, or a restart did not settle by its cap (1 h same boot,
  2 h new boot) or failed its comparison with the original reference;
- more than 25% of the estimable and discarded windows are discarded or excluded with
  certainty by the state model (checked at every window close once 8 windows count);
- V1 fails at the end of block 2;
- at the final state fit, the retained windows are not connected through shared cells, or a
  sealed-file cell has fewer than 2 retained measurements;
- the projection after block 1 exceeds 18 h even after trimming (it trims up to three heavy
  cells first, which is planned and not a stop);
- a restart more than 2 h (same boot) or 6 h (new boot) after the ledger's last line, a
  restart with a different `nproc` or CPU model, or a third restart;
- the run clock reached 20 h before the top-up (block 4) began.

After any `STOP:`, save the `status` line for the report, then archive the attempt, which moves
its records to `rows/X138/probes/p02c-attempt-<i>/` and hashes `sealed.jsonl` without opening it:

```bash
$PY rows/X138/probes/p02c_calibrate.py status --out $OUT
$PY rows/X138/probes/p02c_calibrate.py archive --out $OUT --attempt 4
```

`--attempt 4` is required: attempts 1-3 are on other branches, so the default would reuse
the name `p02c-attempt-1`. Archive only after a `STOP:`; a completed run stays in `$OUT`.

Do not start a new attempt; the row thread decides that. Do not relaunch a stopped attempt
either: the harness refuses, by design.

## Final push, PR and report

```bash
cd /home/user/cleverly-beta-plans && eval "$CKPT"
```

Open one PR from `claude/x138-calibrate-f` into `claude/x138-plan`, titled "X138 calibration
records (p02c attempt 4)". Report to the X138 thread ("Finish X138 part A") once, with:

- the PR link, `nproc --all` and the CPU `model name`;
- every `RESTART` line from the log (same or new boot, gap), and whether the session itself
  was interrupted;
- `RUN COMPLETE`, or the `STOP:` line, or the traceback;
- the `status` line (fits, windows passed, discarded, crash, restarts, projection; after a stop,
  the one saved before `archive`);
- the `PROJECTION` and any `TRIM` lines, the `V1 at block 2 end`, `TOP-UP`, any `TOPUP CUT` and the `FINAL STATE`
  lines, and the last `STATE` line from the log;
- the line count of `grid.jsonl`, `sentinels.jsonl` and `progress.jsonl` (`wc -l`, in `$OUT` or
  the attempt folder; never touch `sealed.jsonl` beyond `git add`), and the content of
  `sealed.sha256`.

Do not report any sealed timing (the log has none). Then delete the scratch listed above.
