"""Driver for the X106 part I section 7 measurements; appends stage records to results.jsonl.

Usage: python run.py <venv python> <baseline worktree> <candidate worktree>
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
OUT = HERE / "results.jsonl"
PY, BASE, CAND = sys.argv[1], sys.argv[2], sys.argv[3]
ARMS = {"base": BASE, "cand": CAND}
ENV = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
BUDGET_S = 120


def stage(arm: str, case: str, n: int, mode: str, rep: int, purpose: str) -> dict:
    env = dict(ENV, PYTHONPATH=str(Path(ARMS[arm]) / "src"))
    cmd = [PY, str(HERE / "stage.py"), "--arm", arm, "--worktree", ARMS[arm], "--case", case,
           "--n", str(n), "--mode", mode, "--rep", str(rep)]
    try:
        done = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=BUDGET_S)
        lines = [line for line in done.stdout.splitlines() if line.startswith("{")]
        record = json.loads(lines[-1]) if lines and "wall_s" in lines[-1] else None
        if record is None:
            record = dict(arm=arm, case=case, n=n, mode=mode, rep=rep, failed=True,
                          stderr=done.stderr[-2000:])
    except subprocess.TimeoutExpired:
        record = dict(arm=arm, case=case, n=n, mode=mode, rep=rep, censored=True)
    record["purpose"] = purpose
    with OUT.open("a") as handle:
        handle.write(json.dumps(record) + "\n")
    print(json.dumps({k: record.get(k) for k in ("purpose", "arm", "case", "n", "mode", "rep",
                                                 "wall_s", "rss_inc_mib", "failed", "censored")}),
          flush=True)
    return record


def preview_cost() -> None:
    cells = [("point_tmle", 10_000), ("point_tmle", 100_000), ("point_tmle", 1_000_000),
             ("point_default", 10_000), ("point_default", 100_000), ("point_default", 1_000_000),
             ("long_tmle", 100_000)]
    for case, n in cells:
        for rep in range(5):
            stage("cand", case, n, "preview", rep, "7.1")
            stage("cand", case, n, "reference", rep, "7.1")


def pairs(case: str, n: int, count: int, purpose: str, offset: int) -> list[tuple[dict, dict]]:
    out = []
    for i in range(count):
        base = stage("base", case, n, "estimate", offset + i, purpose)
        cand = stage("cand", case, n, "estimate", offset + i, purpose)
        out.append((base, cand))
    return out


def size(pilot: list[tuple[dict, dict]], limit: float = 1.10) -> int | None:
    """Pairs needed so the upper 95% bound of the wall ratio clears the limit (plan 2.2)."""
    logs = np.array([math.log(c["wall_s"] / b["wall_s"]) for b, c in pilot])
    sd = logs.std(ddof=1)
    k = len(logs)
    s80 = sd * math.sqrt((k - 1) / stats.chi2.ppf(0.20, k - 1))
    ratio = math.exp(logs.mean())
    if ratio >= limit:
        return None
    margin = (math.log(limit) - math.log(ratio)) / 2
    for n in range(7, 31):
        if stats.t.ppf(0.975, n - 1) * s80 / math.sqrt(n) <= margin:
            return n
    return 31


def size_floor(pilot: list[tuple[dict, dict]], floor: float = 0.05) -> int | None:
    """Pairs so the upper 95% bound of the paired wall difference clears the absolute floor.

    The same formula as :func:`size`, on candidate minus baseline seconds against the plan's
    0.05 s floor.  Used when the ratio form needs more than 30 pairs because the stage is short.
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


def floor_rerun(case: str) -> None:
    """Size the case from its recorded pilot by the absolute floor, then run its pairs."""
    rows = [json.loads(line) for line in OUT.open()]
    pilot = [r for r in rows if r.get("purpose") == "7.2 pilot" and r.get("case") == case]
    paired = [(b, c) for b in pilot if b["arm"] == "base"
              for c in pilot if c["arm"] == "cand" and c["rep"] == b["rep"]]
    n = size_floor(paired)
    with OUT.open("a") as handle:
        handle.write(json.dumps({"purpose": "7.2 sizing floor", "case": case, "n_pairs": n}) + "\n")
    print(json.dumps({"case": case, "n_pairs_floor": n}), flush=True)
    if n is not None and n <= 30:
        pairs(case, 10_000, n, "7.2 acceptance floor", 200)


def nonregression() -> None:
    for case in ("point_tmle", "long_tmle"):
        pilot = pairs(case, 10_000, 5, "7.2 pilot", 0)
        n = size(pilot)
        with OUT.open("a") as handle:
            handle.write(json.dumps({"purpose": "7.2 sizing", "case": case, "n_pairs": n}) + "\n")
        print(json.dumps({"case": case, "n_pairs": n}), flush=True)
        if n is not None and n <= 30:
            pairs(case, 10_000, n, "7.2 acceptance", 100)


if __name__ == "__main__":
    which = sys.argv[4] if len(sys.argv) > 4 else "all"
    if which in ("all", "7.1"):
        preview_cost()
    if which in ("all", "7.2"):
        nonregression()
    if which == "7.2-floor":
        floor_rerun(sys.argv[5])
