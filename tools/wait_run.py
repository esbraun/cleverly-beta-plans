"""Block on a background study run for up to an hour, pushing checkpoints, then print one line.

    python tools/wait_run.py --pid PID --log LOG [--done-file PATH] [--progress-cmd CMD]
                             [--checkpoint-cmd CMD] [--checkpoint-every 60] [--max-minutes 50]
                             [--poll-seconds 60]

A runner calls this once per check instead of a ``sleep``-and-look loop, with the Bash tool's
timeout set above ``--max-minutes`` (for 50 minutes: ``timeout: 3300000``). It returns when the
run's process ends, when ``--max-minutes`` pass, or when a checkpoint push fails, so a 20-hour run
costs about 20 model turns instead of 200. While it waits it runs ``--checkpoint-cmd`` (the
brief's checkpoint push, from the second worktree) every ``--checkpoint-every`` minutes, counted
across calls from the last push (kept in ``<log>.ckpt.stamp``), writing
that command's output to ``<log>.ckpt.log``.

It prints exactly one line:

    <state> elapsed=<m>m progress=<progress-cmd output> ckpt=<ok|failed|none> last=<last log line>

``state`` is ``running`` (still alive at ``--max-minutes``; call again), ``finished`` (the process
ended and ``--done-file`` exists, or no done file was given), ``stopped`` (the process ended and the
done file is missing: read the log tail, then relaunch from checkpoints as the brief says), or
``ckpt-failed`` (a checkpoint push failed: run it by hand to see why).

Exit codes: 0 running, 10 finished, 11 stopped, 12 ckpt-failed, 2 bad arguments.
guide/studies.md ("Runner briefs") says when to use it.
"""

from __future__ import annotations

import argparse
import contextlib
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

EXIT = {"running": 0, "finished": 10, "stopped": 11, "ckpt-failed": 12}


def alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    # A zombie child of this shell still answers kill(0); treat it as ended.
    stat = Path(f"/proc/{pid}/stat")
    if stat.exists():
        try:
            return stat.read_text().split(") ", 1)[1][0] != "Z"
        except (OSError, IndexError):
            return True
    return True


def last_line(log: Path, width: int = 160) -> str:
    try:
        with log.open("rb") as fh:
            fh.seek(0, os.SEEK_END)
            fh.seek(max(0, fh.tell() - 8192))
            lines = [ln.strip() for ln in fh.read().decode("utf-8", "replace").splitlines()]
    except OSError:
        return "<no log>"
    lines = [ln for ln in lines if ln]
    return (lines[-1] if lines else "<empty>")[:width]


def run_shell(cmd: str, out: Path | None = None, timeout: float = 600) -> tuple[bool, str]:
    # Its own process group, so a timeout kills the command's children (a stalled git push
    # would otherwise outlive the shell and hold the index lock).
    proc = subprocess.Popen(
        cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        start_new_session=True,
    )
    try:
        stdout, stderr = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        with contextlib.suppress(ProcessLookupError):
            os.killpg(proc.pid, signal.SIGKILL)
        proc.communicate()
        return False, "timeout"
    text = (stdout or "") + (stderr or "")
    if out is not None:
        with out.open("a") as fh:
            fh.write(f"--- {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} rc={proc.returncode}\n{text}")
    return proc.returncode == 0, text.strip().splitlines()[-1][:60] if text.strip() else ""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pid", type=int, required=True)
    ap.add_argument("--log", type=Path, required=True)
    ap.add_argument("--done-file", type=Path)
    ap.add_argument("--progress-cmd")
    ap.add_argument("--checkpoint-cmd")
    ap.add_argument("--checkpoint-every", type=float, default=60.0, help="minutes")
    ap.add_argument("--max-minutes", type=float, default=50.0)
    ap.add_argument("--poll-seconds", type=float, default=60.0)
    args = ap.parse_args(argv)
    if args.max_minutes <= 0 or args.poll_seconds <= 0 or args.checkpoint_every <= 0:
        ap.error("--max-minutes, --poll-seconds and --checkpoint-every must be positive")

    start = time.monotonic()
    deadline = start + args.max_minutes * 60
    ckpt = "none"
    state = "running"
    ckpt_log = args.log.with_name(args.log.name + ".ckpt.log")
    # The last push's wall time is kept between calls, so --checkpoint-every counts across
    # calls: with --max-minutes 50 and --checkpoint-every 60 the second call pushes, and with
    # --max-minutes 9 a call pushes only once an hour has passed since the last push.
    stamp = args.log.with_name(args.log.name + ".ckpt.stamp")
    stamp.parent.mkdir(parents=True, exist_ok=True)
    # A push must end inside the call: it gets the reserve less a minute, at most 10 minutes.
    reserve = min(300.0, 0.2 * args.max_minutes * 60)
    push_timeout = max(30.0, min(600.0, reserve - 60.0))

    def due() -> bool:
        try:
            last = float(stamp.read_text().strip())
        except (OSError, ValueError):
            stamp.write_text(f"{time.time()}\n")  # the first call starts the clock
            return False
        return time.time() - last >= args.checkpoint_every * 60

    while True:
        if not alive(args.pid):
            done = args.done_file is None or args.done_file.exists()
            state = "finished" if done else "stopped"
            break
        now = time.monotonic()
        # A push needs time to finish inside the call, so none starts in the last fifth of
        # the call (at most 5 minutes); it falls to the next call instead.
        if args.checkpoint_cmd and deadline - now > reserve and due():
            ok, _ = run_shell(args.checkpoint_cmd, ckpt_log, timeout=push_timeout)
            ckpt = "ok" if ok else "failed"
            stamp.write_text(f"{time.time()}\n")
            if not ok:
                state = "ckpt-failed"
                break
        if now >= deadline:
            break
        time.sleep(min(args.poll_seconds, max(0.0, deadline - now)))

    if state in ("finished", "stopped") and args.checkpoint_cmd:
        ok, _ = run_shell(args.checkpoint_cmd, ckpt_log, timeout=push_timeout)
        ckpt = "ok" if ok else "failed"

    progress = "-"
    if args.progress_cmd:
        _, progress = run_shell(args.progress_cmd, timeout=60)
        progress = progress or "-"
    elapsed = (time.monotonic() - start) / 60
    print(f"{state} elapsed={elapsed:.0f}m progress={progress} ckpt={ckpt} last={last_line(args.log)}")
    return EXIT[state]


if __name__ == "__main__":
    sys.exit(main())
