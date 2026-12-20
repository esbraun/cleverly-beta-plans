"""Linux guard for one excluded index (or the read-only six-record summary).

short.sh runs this foreground process under one(), with stdout opened there
on an unused per-index .jsonl. The guard publishes the entire JSON atomically.
"""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

KIB_GIB = 1024**2
THREADS = ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")


def available():
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemAvailable:"):
            return int(line.split()[1])
    raise RuntimeError("missing MemAvailable")


def tree():
    # Include all processes descending from this supervisor, including grandchildren.
    procs = {}
    for item in Path("/proc").iterdir():
        if not item.name.isdecimal():
            continue
        try:
            fields = (item / "stat").read_text().rsplit(") ", 1)[1].split()
            procs[int(item.name)] = int(fields[1]), int(fields[21])
        except (ProcessLookupError, FileNotFoundError):
            continue
    own = os.getpid()
    if own not in procs:
        raise RuntimeError("supervisor missing from /proc")
    family = {own}
    while True:
        leaves = {pid for pid, (parent, _) in procs.items() if parent in family} - family
        if not leaves:
            break
        family.update(leaves)
    return sum(procs[pid][1] for pid in family) * os.sysconf("SC_PAGE_SIZE") // 1024


def supervise(row, child_args, seconds):
    start = time.monotonic()
    initial = available()
    ceiling = min(24*KIB_GIB, initial - 2*KIB_GIB)
    row.update(initial_available_kib=initial, min_available_kib=initial, peak_kib=0,
               samples=0, rss_limit_kib=ceiling, seconds_limit=seconds, resource_ok=False,
               threads={name: os.environ.get(name) for name in THREADS})
    if initial < 26*KIB_GIB or any(v != "1" for v in row["threads"].values()):
        raise RuntimeError("insufficient starting memory or wrong thread limits")
    with tempfile.TemporaryFile(mode="w+") as output:
        process = subprocess.Popen([sys.executable, "-u", "-B",
                                    str(Path(__file__).with_name("band_pilot.py")), *child_args],
                                   stdout=output, env={**os.environ, "G_BAND_WATCH": child_args[2]})
        try:
            # Do not start a new session. one() owns and checks the whole group.
            while True:
                free, rss = available(), tree()
                row.update(peak_kib=max(row["peak_kib"], rss),
                           min_available_kib=min(row["min_available_kib"], free),
                           samples=row["samples"] + 1)
                if rss >= ceiling or free <= 3*KIB_GIB:
                    raise RuntimeError("memory guard")
                if time.monotonic() - start >= seconds:
                    raise RuntimeError("internal deadline")
                if process.poll() is not None:
                    break
                time.sleep(.5)
            row["resource_ok"] = True
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
            row.update(child_status=process.returncode, elapsed_s=time.monotonic()-start)
        output.seek(0)
        row["result"] = json.load(output)


def main():
    cell, index, revision, root, limit = sys.argv[1:]
    if (cell not in ("PJ1", "LJ1", "summary") or index not in ("0", "1", "2")
            or (cell == "summary" and index != "0") or not re.fullmatch("[0-9a-f]{40}", revision)
            or not 1 <= int(limit) <= 2650):
        raise SystemExit("invalid pilot packet")
    dest = Path("runs/G-band-pilot") / cell / (index + ".jsonl")
    if (not dest.is_file() or dest.is_symlink() or dest.stat().st_size
            or not os.path.samefile(dest, "/proc/self/fd/1")):
        raise SystemExit("expected empty output reserved by one()")
    row = dict(cell=cell, index=int(index), revision=revision)
    try:
        supervise(row, [cell, index, revision, root], int(limit))
    except Exception as exc:
        row["error"] = f"{type(exc).__name__}: {exc}"
    with tempfile.NamedTemporaryFile(mode="w", dir=dest.parent, delete=False) as record:
        json.dump(row, record, allow_nan=False, sort_keys=True)
        record.write("\n")
        record.flush()
        os.fsync(record.fileno())
    os.replace(record.name, dest)
    return 0 if (row.get("resource_ok") and row.get("child_status") == 0
                 and row.get("result", {}).get("complete")) else 1


if __name__ == "__main__":
    sys.exit(main())
