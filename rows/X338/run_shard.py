"""Run one shard of the declared run of X338 and stop it at the limits of the plan.

``python <plans>/rows/X338/run_shard.py <i>/8 <out>`` from a clean checkout of cleverly-tmle, with
the Python of its environment, on Linux.  After an interruption the same command goes on with the
missing draws.  After a limit or a failed draw it only repeats its answer.

One program holds the lock of a shard.  A run whose program is killed dies with it, and a new call
first ends any process that is left of it.

It returns 0 when every draw of the shard is there, 3 when a limit stopped it, 4 when a draw
failed, 5 when another call holds the shard, and the code of the run otherwise (an exception, such
as a failed comparison).
A draw of the stream ``Rare`` whose followers separate the outcome has no maximum likelihood fit.
``SEPARATED`` lists these draws, found from the data alone (``rare-failures.md``).  The run records
their failures and goes on.  It stops at any other failure.

``<out>/shard-<i>.limits.json`` keeps the hours and CPU hours over all calls.
A call that was interrupted is charged for the time that its last reading can have missed.  For a
lost machine, ``--lost-hours`` adds the hours since the archive that was unpacked.
"""

import argparse
import contextlib
import ctypes
import fcntl
import gzip
import json
import os
import pickle
import signal
import subprocess
import sys
import time
from pathlib import Path

#: Hours and CPU hours of the shard over all calls, and GB of all its processes.  The stops lie
#: below the limits of the plan, 7, 20 and 12, by more than two readings can miss.
HOURS, CPU_HOURS, MEMORY = 6.95, 19.9, 11.5
#: Seconds between two readings.
STEP = 10.0
THREADS = ("OMP", "OPENBLAS", "MKL")
TICK, PAGE = os.sysconf("SC_CLK_TCK"), os.sysconf("SC_PAGE_SIZE")


#: The draws of ``Rare`` in the declared run that ``rare_separated.py 2 4000`` prints.
SEPARATED = frozenset(
    [
        "150",
        "352",
        "501",
        "858",
        "1195",
        "1323",
        "1667",
        "1690",
        "1764",
        "1864",
        "1901",
        "2516",
        "2517",
        "2639",
        "2805",
        "3024",
        "3112",
        "3382",
        "3387",
        "3485",
        "3498",
    ]
)
#: The two messages with which the library refuses a separated fit at the last visit.
WHERE = "DataError: the outcome regression of regimen 'always' at node 2: GLM: the "
REFUSALS = (
    WHERE + "information matrix is singular, so the Newton step is undefined. The usual cause is "
    "separation or a design cell with no row",
    WHERE + "binomial fit did not converge in 100 Newton steps. The usual cause is separation: a "
    "design cell whose rows all hold one label, where no maximum-likelihood estimate exists. Pool "
    "sparse covariate levels or lower interactions=",
)
MARK = "X338_SHARD"


def left(folder: Path) -> list[int]:
    """The processes of an earlier call on ``folder``, which carry its mark."""
    mark, found = f"{MARK}={folder}".encode(), []
    for path in Path("/proc").glob("[0-9]*/environ"):
        with contextlib.suppress(OSError):
            if mark in path.read_bytes().split(b"\0"):
                found.append(int(path.parent.name))
    return found


def die_with_parent() -> None:
    """Have the kernel kill this process when the program that started it ends."""
    ctypes.CDLL(None).prctl(1, signal.SIGKILL)


def save(book: Path, value: dict[str, float]) -> None:
    fresh = book.with_suffix(".tmp")
    fresh.write_text(json.dumps(value))
    fresh.replace(book)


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


def separated(record: dict[str, str]) -> bool:
    """Whether a failure is one that the data of the stream without a gate predict."""
    return (
        "/Rare__" in record["group_id"]
        and record["replicates"] in SEPARATED
        and record["message"] in REFUSALS
    )


def failed(checkpoints: Path, seen: set[Path], rare: list[str]) -> str:
    """The first failure that stops the run among the draws that were not read yet."""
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
            if not separated(record):
                return json.dumps(record)
            rare.append(record["replicates"])
    return ""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("shard")
    parser.add_argument("output", type=Path)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--lost-hours", type=float, default=0.0)
    parser.add_argument("--smoke", type=int, help="a trial of this many draws, never for the run")
    parser.add_argument("--limits", type=float, nargs=3, default=(HOURS, CPU_HOURS, MEMORY))
    given = parser.parse_args()
    hours, cpu_hours, most = given.limits
    name = f"shard-{given.shard.split('/')[0]}"
    given.output.mkdir(parents=True, exist_ok=True)
    output = given.output.resolve()
    folder, book = output / name, output / f"{name}.limits.json"
    lock = (output / f"{name}.lock").open("w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("stopped: another call holds this shard")
        return 5
    start = {"hours": 0.0, "cpu_hours": 0.0, "peak_gb": 0.0, "open": 0.0}
    missed = given.lost_hours
    if book.exists():
        start = json.loads(book.read_text())
        orphans = left(folder)
        if start["open"]:
            since = time.time() - book.stat().st_mtime
            missed += (since if orphans else min(since, 3 * STEP)) / 3600
        while orphans:
            for process in orphans:
                with contextlib.suppress(ProcessLookupError):
                    os.kill(process, signal.SIGKILL)
            time.sleep(1.0)
            orphans = left(folder)
    start["hours"] += missed
    start["cpu_hours"] += given.jobs * missed
    save(book, {**start, "open": 0.0})
    if start["cpu_hours"] >= cpu_hours or start["hours"] >= hours:
        print(f"stopped: a limit was reached before, {start}")
        return 3
    seen: set[Path] = set()
    rare: list[str] = []
    if text := failed(folder / "checkpoints", seen, rare):
        print(f"stopped: a failed draw {text}")
        return 4
    command = [sys.executable, "-W", "ignore"]
    command += ["tests/canonical/msm_cumulative_bound/regenerate.py", "--output", str(folder)]
    command += ["--jobs", str(given.jobs), "--shard", given.shard]
    command += [] if given.smoke is None else ["--replicates", str(given.smoke)]
    threads = {f"{library}_NUM_THREADS": "1" for library in (*THREADS, "NUMEXPR")}
    threads |= {"VECLIB_MAXIMUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    kept = {name: value for name, value in os.environ.items() if name != "PYTHONOPTIMIZE"}
    save(book, {**start, "open": 1.0})
    begun, used, now, stop, code = time.monotonic(), 0.0, dict(start), "", 0
    with (given.output / f"{name}.log").open("a") as log:
        run = subprocess.Popen(
            command,
            env={**kept, **threads, "PYTHONPATH": os.getcwd(), MARK: str(folder)},
            stdout=log,
            stderr=subprocess.STDOUT,
            start_new_session=True,
            preexec_fn=die_with_parent,
        )
        while run.poll() is None:
            time.sleep(STEP if given.smoke is None else 1.0)
            cpu, memory = usage(run.pid)
            used = max(used, cpu)
            now = {
                "hours": start["hours"] + (time.monotonic() - begun) / 3600,
                "cpu_hours": start["cpu_hours"] + used / 3600,
                "peak_gb": max(now["peak_gb"], memory),
                "open": 1.0,
            }
            save(book, now)
            if text := failed(folder / "checkpoints", seen, rare):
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
    now["open"] = 0.0
    save(book, now)
    if not stop and (text := failed(folder / "checkpoints", seen, rare)):
        stop, code = f"a failed draw {text}", 4
    print(f"stopped: {stop}" if stop else f"the run returned {run.returncode}")
    print(f"{now}, {len(seen)} files read, separated draws of Rare: {sorted(rare, key=int)}")
    return code if stop else run.returncode


if __name__ == "__main__":
    sys.exit(main())
