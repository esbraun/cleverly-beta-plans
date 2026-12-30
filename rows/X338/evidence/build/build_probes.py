"""Invoke from the changed worktree. One thread per process, contiguous draw ranges."""

import os

for key in ("OMP", "MKL", "OPENBLAS", "NUMEXPR", "BLIS", "VECLIB_MAXIMUM"):
    os.environ[key + "_NUM_THREADS"] = "1"
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
import numpy as np
import cleverly
from tests.studies import msm_cumulative_bound as study

ROOT = Path.cwd()
assert Path(cleverly.__file__).resolve().is_relative_to(ROOT / "src")
KEYS = ("C4", "C2", "C3", "C9", "E2")


def peak():
    if sys.platform == "win32":
        import ctypes

        buf = (ctypes.c_size_t * 12)()
        size = ctypes.sizeof(buf)
        if not ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1), buf, size):
            raise OSError("no peak working set")
        return int(buf[1])
    import resource

    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
        1 if sys.platform == "darwin" else 1024
    )


def digest():
    hashed = hashlib.sha256()
    for p in sorted((ROOT / "src/cleverly").rglob("*.py")) + [
        Path(study.__file__),
        Path(study.law.__file__),
        Path(__file__),
    ]:
        hashed.update(p.name.encode())
        hashed.update(p.read_bytes())
    return hashed.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--stop", type=int, default=2000)
    parser.add_argument("--key", choices=KEYS)
    args = parser.parse_args()
    assert 0 <= args.start < args.stop <= 2000
    fingerprint = digest()
    for key in [args.key] if args.key else KEYS:
        folder = args.output / fingerprint / "phase0" / key
        folder.mkdir(exist_ok=True, parents=True)
        rows = []
        for index in range(args.start, args.stop):
            path = folder / f"{index}.json"
            if not path.exists():
                cpu, wall = time.process_time(), time.monotonic()
                try:
                    draw = study.pair(key, index)
                except Exception as error:
                    (folder / f"{index}.failure").write_text(repr(error), encoding="utf8")
                    raise
                draw.update(
                    cpu=time.process_time() - cpu, elapsed=time.monotonic() - wall, rss=peak()
                )
                temp = path.with_suffix(".partial")
                temp.write_text(json.dumps(draw, default=lambda v: v.item()), encoding="utf8")
                temp.replace(path)
            row = json.loads(path.read_text(encoding="utf8"))
            assert (row["id"], row["key"], row["phase"]) == (index, key, 0)
            rows.append(row)
        if args.start:
            continue
        report = study.report(key, rows)
        report.update(
            cpu_hours_2000=2000 * np.mean([row["cpu"] for row in rows]) / 3600,
            peak_bytes=max(row["rss"] for row in rows),
        )
        if key == "C4":
            print("C4 reference on caught", report["groups"]["caught"], flush=True)
        print(key, json.dumps(report), flush=True)
        (folder / "summary.json").write_text(
            json.dumps(report, indent=2), encoding="utf8", newline="\n"
        )


if __name__ == "__main__":
    main()
