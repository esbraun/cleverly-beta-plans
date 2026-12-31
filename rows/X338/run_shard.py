"""Run one shard of the declared run of X338 and stop it at the limits of the plan.

``python <plans>/rows/X338/run_shard.py <i>/8 <out>`` from a clean checkout of cleverly-tmle, with
the Python of its environment, on Linux.  The same command resumes the shard.

It returns 0 when every draw of the shard is there, 3 when a limit stopped it, 4 when a draw was
recorded as failed, and the code of the run otherwise (an exception, such as a failed comparison).
``<out>/shard-<i>.limits.json`` keeps the hours and CPU hours over all calls.
"""

import argparse
import contextlib
import gzip
import json
import os
import pickle
import signal
import subprocess
import sys
import time
from pathlib import Path

#: Hours and CPU hours of the shard over all calls, and GB of all its processes.
HOURS, CPU_HOURS, MEMORY = 7.0, 20.0, 12.0
#: Seconds between two readings.
STEP = 20.0
THREADS = ("OMP", "OPENBLAS", "MKL")
TICK, PAGE = os.sysconf("SC_CLK_TCK"), os.sysconf("SC_PAGE_SIZE")


def usage(session: int) -> tuple[float, float]:
    """CPU seconds, with those of finished children, and resident GB of a session's processes."""
    cpu = memory = 0.0
    for path in Path("/proc").glob("[0-9]*/stat"):
        try:
            field = path.read_text().rsplit(")", 1)[1].split()
        except OSError:
            continue
        if int(field[3]) == session:
            cpu += sum(int(value) for value in field[11:15]) / TICK
            memory += int(field[21]) * PAGE / 1024**3
    return cpu, memory


def failed(checkpoints: Path, seen: set[Path]) -> str:
    """The first recorded failure among the draws that were not read yet."""
    for path in checkpoints.rglob("*.pkl.gz"):
        if path in seen:
            continue
        try:
            with gzip.open(path, "rb") as handle:
                record = pickle.load(handle)[1]  # written by this run
        except (EOFError, OSError, pickle.UnpicklingError):
            continue  # not finished yet
        seen.add(path)
        if record is not None:
            return json.dumps(record)
    return ""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("shard")
    parser.add_argument("output", type=Path)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--smoke", type=int, help="a trial of this many draws, never for the run")
    parser.add_argument("--limits", type=float, nargs=3, default=(HOURS, CPU_HOURS, MEMORY))
    given = parser.parse_args()
    hours, cpu_hours, most = given.limits
    name = f"shard-{given.shard.split('/')[0]}"
    given.output.mkdir(parents=True, exist_ok=True)
    folder, book = given.output / name, given.output / f"{name}.limits.json"
    start = {"hours": 0.0, "cpu_hours": 0.0, "peak_gb": 0.0}
    if book.exists():
        start = json.loads(book.read_text())
    if start["cpu_hours"] >= cpu_hours or start["hours"] >= hours:
        print(f"stopped: a limit was reached before, {start}")
        return 3
    seen: set[Path] = set()
    if text := failed(folder / "checkpoints", seen):
        print(f"stopped: a failed draw {text}")
        return 4
    command = [sys.executable, "-W", "ignore"]
    command += ["tests/canonical/msm_cumulative_bound/regenerate.py", "--output", str(folder)]
    command += ["--jobs", str(given.jobs), "--shard", given.shard]
    command += [] if given.smoke is None else ["--replicates", str(given.smoke)]
    threads = {f"{library}_NUM_THREADS": "1" for library in (*THREADS, "NUMEXPR")}
    threads |= {"VECLIB_MAXIMUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    begun, used, now, stop, code = time.monotonic(), 0.0, dict(start), "", 0
    with (given.output / f"{name}.log").open("a") as log:
        run = subprocess.Popen(
            command,
            env={**os.environ, **threads, "PYTHONPATH": os.getcwd()},
            stdout=log,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        while run.poll() is None:
            time.sleep(STEP if given.smoke is None else 1.0)
            cpu, memory = usage(run.pid)
            used = max(used, cpu)
            now = {
                "hours": start["hours"] + (time.monotonic() - begun) / 3600,
                "cpu_hours": start["cpu_hours"] + used / 3600,
                "peak_gb": max(now["peak_gb"], memory),
            }
            book.write_text(json.dumps(now))
            if text := failed(folder / "checkpoints", seen):
                stop, code = f"a failed draw {text}", 4
            elif now["cpu_hours"] >= cpu_hours:
                stop, code = f"{now['cpu_hours']:.2f} CPU hours", 3
            elif memory > most:
                stop, code = f"{memory:.1f} GB", 3
            elif now["hours"] >= hours:
                stop, code = f"{now['hours']:.2f} hours", 3
            if stop:
                os.killpg(run.pid, signal.SIGTERM)
                with contextlib.suppress(subprocess.TimeoutExpired):
                    run.wait(30)
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(run.pid, signal.SIGKILL)
                run.wait()
    if not stop and (text := failed(folder / "checkpoints", seen)):
        stop, code = f"a failed draw {text}", 4
    print(f"stopped: {stop}" if stop else f"the run returned {run.returncode}")
    print(f"{now}, {len(seen)} files read")
    return code if stop else run.returncode


if __name__ == "__main__":
    sys.exit(main())
