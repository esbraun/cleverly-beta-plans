"""Driver for the X106 part L acceptance cells (plan section 5); appends to results.jsonl.

Usage: python run.py <venv python> <baseline worktree> <candidate worktree> <cell> [...]
Cells: sentinels, m1, m2, m3, m4, m5, m6 (M7 is read from every timed record by analyze.py).
"""

from __future__ import annotations

import json
import math
import os
import random
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np
import psutil
from scipy import stats

HERE = Path(__file__).resolve().parent
OUT = HERE / "results.jsonl"
PY, BASE, CAND = sys.argv[1], sys.argv[2], sys.argv[3]
ARMS = {"base": BASE, "cand": CAND}
ENV = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
GUARD = 12 * 2**30


def budget_s(n: int) -> int:
    return 600 if n >= 1_000_000 else 300


def stage(arm: str, n: int, budget: str, mode: str, rep: int, purpose: str,
          extra: dict | None = None) -> dict:
    env = dict(ENV, PYTHONPATH=str(Path(ARMS[arm]) / "src"))
    cmd = [PY, str(HERE / "stage.py"), "--arm", arm, "--worktree", ARMS[arm], "--n", str(n),
           "--budget", budget, "--mode", mode, "--rep", str(rep)]
    proc = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True)
    peak = [0]
    killed = [False]

    def poll() -> None:
        # Parent-side RSS of the process tree every 20 ms, with the 12 GiB guard.
        try:
            root = psutil.Process(proc.pid)
            while proc.poll() is None:
                rss = sum(p.memory_info().rss for p in [root, *root.children(recursive=True)])
                peak[0] = max(peak[0], rss)
                if rss > GUARD:
                    killed[0] = True
                    proc.kill()
                time.sleep(0.02)
        except psutil.Error:
            pass

    watcher = threading.Thread(target=poll, daemon=True)
    watcher.start()
    try:
        out, err = proc.communicate(timeout=budget_s(n))
        lines = [line for line in out.splitlines() if line.startswith("{") and '"arm"' in line]
        record = json.loads(lines[-1]) if lines else None
        if record is None:
            record = dict(arm=arm, n=n, budget=budget, mode=mode, rep=rep, failed=True,
                          stderr=err[-2000:])
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.communicate()
        record = dict(arm=arm, n=n, budget=budget, mode=mode, rep=rep, censored=True)
    watcher.join()
    record["tree_peak_rss_mib"] = peak[0] / 2**20
    record["guard_killed"] = killed[0]
    record["purpose"] = purpose
    record.update(extra or {})
    with OUT.open("a") as handle:
        handle.write(json.dumps(record) + "\n")
    shown = ("purpose", "arm", "n", "budget", "mode", "rep", "wall_s", "retained_bytes",
             "rss_inc_mib", "failed", "censored")
    print(json.dumps({k: record.get(k) for k in shown}), flush=True)
    return record


def note(**fields: object) -> None:
    with OUT.open("a") as handle:
        handle.write(json.dumps(fields) + "\n")
    print(json.dumps(fields), flush=True)


def pairs(n: int, budget: str, count: int, purpose: str, offset: int) -> list[tuple[dict, dict]]:
    """Alternating pairs; each pair's order is drawn from a recorded seed."""
    out = []
    for i in range(count):
        seed = 20261118 + offset + i
        first = random.Random(seed).random() < 0.5
        order = ("base", "cand") if first else ("cand", "base")
        got = {}
        for arm in order:
            got[arm] = stage(arm, n, budget if arm == "cand" else "none", "timed", offset + i,
                             purpose, {"order_seed": seed, "order": list(order)})
        out.append((got["base"], got["cand"]))
    return out


def size(pilot: list[tuple[dict, dict]], limit: float) -> int | None:
    """Pairs so the upper 95% bound of the wall ratio clears the limit (plan 2.2)."""
    logs = np.array([math.log(c["wall_s"] / b["wall_s"]) for b, c in pilot])
    k = len(logs)
    s80 = logs.std(ddof=1) * math.sqrt((k - 1) / stats.chi2.ppf(0.20, k - 1))
    ratio = math.exp(logs.mean())
    if ratio >= limit:
        return None
    margin = (math.log(limit) - math.log(ratio)) / 2
    for n in range(7, 31):
        if stats.t.ppf(0.975, n - 1) * s80 / math.sqrt(n) <= margin:
            return n
    return 31


def size_floor(pilot: list[tuple[dict, dict]], floor: float = 0.05) -> int | None:
    """Pairs so the upper 95% bound of the paired wall difference clears the 0.05 s floor.

    The same formula as :func:`size`, on candidate minus baseline seconds (part I's rule for a
    stage short enough that the ratio form needs more than 30 pairs).
    """
    diffs = np.array([c["wall_s"] - b["wall_s"] for b, c in pilot])
    k = len(diffs)
    s80 = diffs.std(ddof=1) * math.sqrt((k - 1) / stats.chi2.ppf(0.20, k - 1))
    if diffs.mean() >= floor:
        return None
    margin = (floor - diffs.mean()) / 2
    for n in range(7, 31):
        if stats.t.ppf(0.975, n - 1) * s80 / math.sqrt(n) <= margin:
            return n
    return 31


def floor_rerun(purpose: str, n: int, budget: str, offset: int) -> None:
    """Size a cell from its recorded pilot by the absolute floor, then run its pairs."""
    rows = [json.loads(line) for line in OUT.open()]
    pilot = [r for r in rows if r.get("purpose") == f"{purpose} pilot" and "wall_s" in r]
    paired = [(b, c) for b in pilot if b["arm"] == "base"
              for c in pilot if c["arm"] == "cand" and c["rep"] == b["rep"]]
    count = size_floor(paired)
    note(purpose=f"{purpose} sizing floor", n=n, budget=budget, n_pairs=count)
    if count is not None and count <= 30:
        pairs(n, budget, count, f"{purpose} acceptance floor", offset)


def overhead(n: int, budget: str, limit: float, purpose: str, offset: int) -> None:
    pilot = pairs(n, budget, 5, f"{purpose} pilot", offset)
    count = size(pilot, limit)
    note(purpose=f"{purpose} sizing", n=n, budget=budget, n_pairs=count)
    if count is not None and count <= 30:
        pairs(n, budget, count, f"{purpose} acceptance", offset + 100)


def main() -> None:
    for cell in sys.argv[4:]:
        if cell == "sentinels":
            for arm in ARMS:
                stage(arm, 2_000, "none", "timed", 0, "sentinel")
        elif cell == "m1":
            for rep in range(3):
                stage("base", 1_000_000, "none", "trace", rep, "M1")
                stage("cand", 1_000_000, "64MiB", "trace", rep, "M1")
        elif cell == "m2":
            stage("cand", 1_000_000, "none", "evict", 0, "M2")
        elif cell == "m3":
            overhead(100_000, "none", 1.05, "M3", 0)
        elif cell == "m4":
            overhead(100_000, "1GiB", 1.05, "M4", 1_000)
            pairs(1_000_000, "1GiB", 3, "M4 1m", 2_000)
        elif cell == "m5":
            overhead(10_000, "none", 1.10, "M5", 3_000)
        elif cell == "m5-floor":
            floor_rerun("M5", 10_000, "none", 3_200)
        elif cell == "m3-floor":
            floor_rerun("M3", 100_000, "none", 200)
        elif cell == "m4-floor":
            floor_rerun("M4", 100_000, "1GiB", 1_200)
        elif cell == "m6":
            for rep in range(3):
                stage("cand", 1_000_000, "64MiB", "timed", rep, "M6")
                stage("cand", 1_000_000, "none", "timed", rep, "M6")


if __name__ == "__main__":
    main()
