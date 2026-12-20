"""Linux governor for a single fresh B2 customer journey stage. See briefs/B2-wide.md."""
import argparse
import json
import os
import platform
import shutil
import signal
import subprocess
import sys
import time
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import psutil

GIB = 2**30
PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
THREADS = dict.fromkeys(("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS",
                         "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS", "POLARS_MAX_THREADS"), "1")
STAGES = ("ate", "ep", "rule", "gain", "rank", "refute")
SIZES = (10_000, 30_000, 100_000, 300_000, 1_000_000)


def emit(event, **fields):
    print(json.dumps(dict(event=event, **fields)), flush=True)


def govern(n, stage):
    cap_s = 1140 if n == 10_000 else 3450
    os.environ.update(THREADS, MPLBACKEND="Agg", PYTHONHASHSEED="119")
    mem = psutil.virtual_memory()
    cpus = len(os.sched_getaffinity(0))
    with TemporaryDirectory(prefix="b2-") as scratch:
        disk = shutil.disk_usage(scratch).free
        emit("environment", pin=PIN, n=n, p=300, stage=stage, cap_s=cap_s,
             poll_s=.02, reserve=5*GIB, tree_cap=24*GIB, disk=disk, cpus=cpus,
             available=mem.available, total=mem.total, threads=THREADS,
             platform=platform.platform(), python=platform.python_version(),
             versions={k: version(k) for k in ("cleverly", "numpy", "pandas", "scipy",
                       "scikit-learn", "matplotlib", "catboost", "psutil")})
        if cpus != 8 or mem.available < 27*GIB or disk < 12*GIB:
            emit("exit", status="host_preflight", code=77)
            return 77
        start = time.monotonic()
        peak = kids = samples = 0
        least = mem.available
        code = None
        reason = "exit"
        command = [sys.executable, "-B", "-u", str(Path(__file__).with_name("wide_cell.py")),
                   str(n), stage, scratch]
        child = subprocess.Popen(command)
        try:
            root = psutil.Process(child.pid)
            while child.poll() is None:
                try:
                    processes = [root, *root.children(recursive=True)]
                    rss = sum(proc.memory_info().rss for proc in processes)
                except psutil.NoSuchProcess:
                    continue
                samples += 1
                peak = max(peak, rss)
                kids = max(kids, len(processes)-1)
                least = min(least, psutil.virtual_memory().available)
                if least < 5*GIB or peak >= 24*GIB:
                    code, reason = 77, "external_memory_stop"
                    break
                if time.monotonic() - start >= cap_s:
                    code, reason = 124, "external_timeout"
                    break
                time.sleep(.02)
        finally:
            if child.poll() is None:
                try:
                    for proc in psutil.Process(child.pid).children(recursive=True):
                        try:
                            proc.kill()
                        except psutil.NoSuchProcess:
                            pass
                except psutil.NoSuchProcess:
                    pass
                child.kill()
            ret = child.wait()
        if code is None:
            code = ret if ret >= 0 else 128 - ret
            reason = "signal" if ret < 0 else "child_exit"
        emit("exit", status=reason, code=code, child_returncode=ret, samples=samples,
             elapsed_s=time.monotonic()-start, max_descendants=kids,
             min_available=least, tree_peak_bytes=peak, peak_input_equivalents=peak/(n*300*8))
        return code


def terminate(signum, frame):
    raise SystemExit(128+signum)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("rows", type=int, choices=SIZES)
    parser.add_argument("stage", choices=STAGES)
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, terminate)
    sys.exit(govern(args.rows, args.stage))
