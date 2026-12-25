"""Run the acceptance cells: alternating pairs, one process a run, one file a run (resumable).

usage: python run.py --baseline DIR --candidate DIR --results DIR [--cells A,B] [--scale F] [--pairs K]

A run whose file exists is not repeated. ``python run.py --report --results DIR`` prints the table
and writes ``summary.json``; it exits 1 when a limit or an equality fails.
"""

import argparse
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
#: cell: (primary measure or None, limit, other measure, limit, allowed absolute excess of the wall)
CELLS = {
    "A-small-ordered": (None, None, "wall", 1.10, 0.2),
    "A-small-lasso": (None, None, "wall", 1.10, 0.2),
    "B-small": (None, None, "wall", 1.10, 0.5),
    "A-greedy": ("rss_above_mb", 1.05, "wall", 1.05, 0.0),
    "A-lasso": ("rss_above_mb", 0.30, "wall", 1.10, 0.0),
    "A-ordered": ("rss_above_mb", 0.60, "wall", 1.05, 0.0),
    "A-ordered-300k": ("rss_above_mb", 0.65, "wall", 1.05, 0.0),
    "A-oat": ("rss_above_mb", 0.90, "wall", 1.05, 0.0),
    "B-uncensored": ("wall", 0.50, "rss_peak_mb", 1.10, 0.0),
    "B-overlap": ("wall", 0.55, "rss_peak_mb", 1.10, 0.0),
    "B-redundant": ("wall", 0.55, "rss_peak_mb", 1.10, 0.0),
    "B-large": ("wall", 0.60, "rss_peak_mb", 1.10, 0.0),
    "B-main": ("wall", 0.50, "rss_peak_mb", 1.10, 0.0),
    "B-wide-fit": ("wall", 0.90, None, None, 0.0),
}
SLOPES = ["A-slope-n1p1", "A-slope-n2p1", "A-slope-n1p2", "A-slope-n2p2"]
WIDE_LIMIT = 0.25
BUDGET = 3600


def launch(cell, which, code, target, scale, trace=False):
    if target.exists():
        return
    env = {**os.environ, "PYTHONPATH": str(code / "src")}
    for name in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "VECLIB_MAXIMUM"):
        env[f"{name}_NUM_THREADS" if name != "VECLIB_MAXIMUM" else "VECLIB_MAXIMUM_THREADS"] = "1"
    part = target.with_suffix(".part")
    command = [sys.executable, str(HERE / "cell.py"), cell, str(part), "--scale", str(scale)]
    command += ["--trace"] if trace else []
    begin = time.time()
    # B-wide-trials holds three horizons of three pairs, so the budget of a run is not its own.
    limit = 6 * BUDGET if cell == "B-wide-trials" else BUDGET
    try:
        done = subprocess.run(command, env=env, timeout=limit, capture_output=True, text=True)
        error = None if done.returncode == 0 else done.stderr[-2000:] or f"exit {done.returncode}"
    except subprocess.TimeoutExpired:
        error = f"past the budget of {limit} s"
    if error is None:
        record = json.loads(part.read_text())
        assert Path(record["code"]) == (code / "src" / "cleverly").resolve(), record["code"]
        part.rename(target)
    else:
        target.with_suffix(".failed").write_text(error)
    print(time.strftime("%H:%M:%S"), cell, which, target.stem, f"{time.time() - begin:.0f}s",
          (error or "ok").strip().splitlines()[-1], flush=True)


def close(left, right, tolerance):
    """Equal structure and bits, or floats within ``tolerance`` relative."""
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(close(left[k], right[k], tolerance) for k in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(map(lambda a, b: close(a, b, tolerance), left, right))
    if left == right or tolerance == 0.0 or not isinstance(left, str):
        return left == right
    a, b = float.fromhex(left), float.fromhex(right)
    return abs(a - b) <= tolerance * abs(a)


def report(results):
    ok, rows = True, {}
    for cell, (primary, limit, other, other_limit, excess) in CELLS.items():
        pairs = []
        for k in range(1, 100):
            files = [results / f"{cell}.{k}.{which}.json" for which in ("baseline", "candidate")]
            if not all(f.exists() for f in files):
                break
            pairs.append([json.loads(f.read_text()) for f in files])
        if not pairs:
            rows[cell] = "not run"
            ok = False
            continue
        row = {"pairs": len(pairs)}
        tolerance = 1e-12 if cell.startswith("A-") else 0.0
        row["equal"] = all(
            b.get("selection") == c.get("selection") and b["estimates"] == c["estimates"]
            and close(b.get("cv_risk"), c.get("cv_risk"), tolerance) for b, c in pairs)
        passed = row["equal"]
        for name, measure, bound, slack in (("primary", primary, limit, 0.0), ("other", other, other_limit, excess)):
            if measure is None:
                continue
            ratios = [c[measure] / b[measure] for b, c in pairs]
            median = statistics.median(ratios)
            good = median <= bound and max(ratios) <= 1.10 * bound
            if slack:
                good = good or statistics.median([c[measure] - b[measure] for b, c in pairs]) <= slack
            row[name] = {"measure": measure, "median": round(median, 4),
                         "range": [round(min(ratios), 4), round(max(ratios), 4)], "limit": bound, "pass": good,
                         "baseline": [round(b[measure], 2) for b, _ in pairs],
                         "candidate": [round(c[measure], 2) for _, c in pairs]}
            passed = passed and good
        row["pass"] = passed
        ok = ok and passed
        rows[cell] = row
    wide = results / "B-wide-trials.1.candidate.json"
    if wide.exists():
        found = json.loads(wide.read_text())["horizons"]
        rows["B-wide-trials"] = {
            t: {"median": round(statistics.median(r["ratio"] for r in runs), 4), "limit": WIDE_LIMIT,
                "range": [round(min(r["ratio"] for r in runs), 4), round(max(r["ratio"] for r in runs), 4)],
                "equal": all(r["equal"] for r in runs)} for t, runs in found.items()}
        ok = ok and all(r["equal"] and r["median"] <= WIDE_LIMIT and r["range"][1] <= 1.10 * WIDE_LIMIT
                        for r in rows["B-wide-trials"].values())
    else:
        ok = False
    for which in ("baseline", "candidate"):
        files = [results / f"{cell}.1.{which}.json" for cell in SLOPES]
        if all(f.exists() for f in files):
            rows[f"traced MB, {which}, (20k,25) (40k,25) (20k,50) (40k,50)"] = [
                round(json.loads(f.read_text())["traced_mb"], 1) for f in files]
    rows["failed runs"] = sorted(f.name for f in results.glob("*.failed"))
    for cell, row in rows.items():
        print(cell, json.dumps(row))
    print("ALL PASS" if ok else "NOT ALL PASS")
    (results / "summary.json").write_text(json.dumps(rows, indent=1) + "\n")
    return ok


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--cells")
    parser.add_argument("--scale", type=float, default=1.0)
    parser.add_argument("--pairs", type=int, default=3)
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()
    results = args.results.resolve()
    if args.report:
        sys.exit(0 if report(results) else 1)
    results.mkdir(parents=True, exist_ok=True)
    code = {"baseline": args.baseline.resolve(), "candidate": args.candidate.resolve()}
    cells = args.cells.split(",") if args.cells else [*CELLS, *SLOPES, "B-wide-trials"]
    for cell in cells:
        slope = cell in SLOPES
        for k in range(1, (1 if slope else args.pairs) + 1):
            if cell == "B-wide-trials":
                if k == 1:
                    launch(cell, "candidate", code["candidate"], results / f"{cell}.1.candidate.json", args.scale)
                continue
            order = ["baseline", "candidate"] if k % 2 else ["candidate", "baseline"]
            for which in order:
                launch(cell, which, code[which], results / f"{cell}.{k}.{which}.json", args.scale, trace=slope)
    (results / "DONE").write_text("done\n")


if __name__ == "__main__":
    main()
