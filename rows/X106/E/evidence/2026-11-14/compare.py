"""Run alternating baseline/candidate pairs of probe_e.py and summarize them (X106 part E).

Usage:
  python compare.py run --cell A --n 100000 --pairs 5 --label pilot --out results.jsonl \
      --baseline WORKTREE --candidate WORKTREE --python VENV_PYTHON
  python compare.py summary --out results.jsonl

Each run is a fresh subprocess with PYTHONPATH=<arm worktree>/src and every thread variable at
1. Pair i runs baseline first when i is odd and candidate first when i is even (1-based). A
poller reads the RSS of the child's process tree every 0.5 s and kills it above the budget
(memory-guarded); the wall budget kills it on time (timed out). Completed pairs are appended
to --out, so a restarted run resumes at the next pair.
"""

import argparse
import json
import math
import os
import pathlib
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
THREADS = {k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")}
#: (wall seconds, RSS MiB) per process, declared in the comparison plan, section 4.
BUDGETS = {10_000: (300, 4096), 100_000: (600, 6144), 300_000: (1800, 12288), 1_000_000: (3600, 12288)}
WIDE = (1200, 6144)


def tree_rss_mib(pid: int) -> float:
    total, stack = 0, [pid]
    while stack:
        p = stack.pop()
        try:
            for line in open(f"/proc/{p}/status"):
                if line.startswith("VmRSS:"):
                    total += int(line.split()[1])
            children = open(f"/proc/{p}/task/{p}/children").read().split()
            stack.extend(int(c) for c in children)
        except (FileNotFoundError, ProcessLookupError):
            pass
    return total / 1024.0


def one(arm: str, args: argparse.Namespace) -> dict:
    worktree = args.baseline if arm == "baseline" else args.candidate
    wall, rss_budget = WIDE if args.cell == "W" else BUDGETS[args.n]
    env = dict(os.environ, PYTHONPATH=os.path.join(worktree, "src"), **THREADS)
    command = [args.python, str(HERE / "probe_e.py"), "--cell", args.cell, "--n", str(args.n), "--arm", arm, "--worktree", worktree]
    start = time.perf_counter()
    child = subprocess.Popen(command, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    status, polled = None, 0.0
    while child.poll() is None:
        polled = max(polled, tree_rss_mib(child.pid))
        if polled > rss_budget:
            child.kill(); status = "memory-guarded"
        elif time.perf_counter() - start > wall:
            child.kill(); status = "timed out"
        time.sleep(0.5)
    out, err = child.communicate()
    lines = [json.loads(line) for line in out.splitlines() if line.startswith("{")]
    record = next((line for line in lines if line.get("event") == "record"), None)
    if status is None:
        status = "completed" if record is not None and child.returncode == 0 else f"failed rc={child.returncode}"
        if record is not None and record.get("refusal"):
            status = "refused"
    return {"arm": arm, "status": status, "wall_process_s": time.perf_counter() - start, "polled_peak_mib": polled,
            "rss_budget_mib": rss_budget, "wall_budget_s": wall, "record": record, "markers": [l for l in lines if l.get("event") != "record"],
            "stderr_tail": err[-2000:]}


def run(args: argparse.Namespace) -> None:
    out = pathlib.Path(args.out)
    done = 0
    if out.exists():
        done = sum(1 for line in out.read_text().splitlines() if json.loads(line)["label"] == args.label and json.loads(line)["cell"] == args.cell and json.loads(line)["n"] == args.n)
    for pair in range(done + 1, args.pairs + 1):
        order = ["baseline", "candidate"] if pair % 2 == 1 else ["candidate", "baseline"]
        runs = {arm: one(arm, args) for arm in order}
        row = {"label": args.label, "cell": args.cell, "n": args.n, "pair": pair, "order": order, **runs}
        b, c = runs["baseline"]["record"], runs["candidate"]["record"]
        row["outputs_equal"] = bool(b and c and b["output_sha256"] == c["output_sha256"])
        with out.open("a") as handle:
            handle.write(json.dumps(row) + "\n")
        print(json.dumps({"pair": pair, "cell": args.cell, "n": args.n, "status": [runs[a]["status"] for a in order],
                          "fit_s": [runs[a]["record"] and runs[a]["record"]["fit_s"] for a in order], "outputs_equal": row["outputs_equal"]}), flush=True)


def t975(df: int) -> float:
    from scipy.stats import t
    return float(t.ppf(0.975, df))


def summary(args: argparse.Namespace) -> None:
    import numpy as np
    from scipy.stats import chi2
    rows = [json.loads(line) for line in pathlib.Path(args.out).read_text().splitlines()]
    groups: dict = {}
    for row in rows:
        groups.setdefault((row["label"], row["cell"], row["n"]), []).append(row)
    for (label, cell, n), group in sorted(groups.items()):
        # An identical refusal in both arms matches only in cell D; elsewhere the baseline
        # completes today, so a refusal fails the cell (re-check N1).
        matched = ("completed", "refused") if cell == "D" else ("completed",)
        ok = [r for r in group if r["baseline"]["status"] == r["candidate"]["status"] and r["baseline"]["status"] in matched]
        report = {"label": label, "cell": cell, "n": n, "pairs": len(group), "completed_pairs": len(ok),
                  "statuses": sorted({(r["baseline"]["status"], r["candidate"]["status"]) for r in group}),
                  "all_outputs_equal": all(r["outputs_equal"] for r in group)}
        if len(ok) >= 2:
            for metric in ("fit_s", "incremental_fit_rss_mib", "fit_stage_peak_mib", "peak_rss_mib"):
                b = np.array([r["baseline"]["record"][metric] for r in ok]); c = np.array([r["candidate"]["record"][metric] for r in ok])
                if np.any(b <= 0) or np.any(c <= 0):
                    # No log ratio exists; the 20 MiB floor alone judges memory (N3).
                    diff = c - b; k = diff.size; dhalf = t975(k - 1) * float(diff.std(ddof=1)) / math.sqrt(k)
                    report[metric] = {"ratio_ci95": None, "diff_cand_minus_base_ci95": [float(diff.mean() - dhalf), float(diff.mean() + dhalf)]}
                    continue
                logs = np.log(b / c); k = logs.size; sd = float(logs.std(ddof=1)); half = t975(k - 1) * sd / math.sqrt(k)
                diff = c - b; dhalf = t975(k - 1) * float(diff.std(ddof=1)) / math.sqrt(k)
                report[metric] = {"baseline_mean": float(b.mean()), "candidate_mean": float(c.mean()),
                                  "ratio_base_over_cand": float(math.exp(logs.mean())),
                                  "ratio_ci95": [float(math.exp(logs.mean() - half)), float(math.exp(logs.mean() + half))],
                                  "sd_log": sd, "sd_log_upper80": sd * math.sqrt((k - 1) / chi2.ppf(0.20, k - 1)),
                                  "diff_cand_minus_base_ci95": [float(diff.mean() - dhalf), float(diff.mean() + dhalf)]}
            gain = report["fit_s"]["ratio_ci95"][0]
            report["verdict_gain"] = None if args.gain is None else gain >= args.gain
            # Small-data and cell D wall limit: candidate over baseline at most 1.10, or the
            # mean difference within 0.05 s.
            wall = report["fit_s"]
            report["verdict_wall_limit"] = 1.0 / wall["ratio_ci95"][0] <= 1.10 or wall["diff_cand_minus_base_ci95"][1] <= 0.05
            memory = report["incremental_fit_rss_mib"]
            report["verdict_memory"] = (memory["ratio_ci95"] is not None and 1.0 / memory["ratio_ci95"][0] <= 1.05) or memory["diff_cand_minus_base_ci95"][1] <= 20.0
        # The cell verdict (N2): every pair matched with equal outputs, and the cell's own limits.
        report["every_pair_matched"] = len(ok) == len(group) and report["all_outputs_equal"]
        if len(ok) >= 2:
            limits = [report["verdict_memory"], report["verdict_wall_limit"] if cell == "D" or n == 10_000 else report["verdict_gain"]]
            report["cell_verdict"] = "pass" if report["every_pair_matched"] and all(limits) else "fail"
        else:
            report["cell_verdict"] = "fail"
        print(json.dumps(report))


def needed(args: argparse.Namespace) -> None:
    """The acceptance count from a pilot ratio, its upper-80% SD and a threshold (plan 2.2)."""
    gap = (abs(math.log(args.ratio) - math.log(args.threshold))) / 2
    if (args.ratio <= args.threshold) == (args.direction == "gain"):
        print("REVISE: pilot ratio on the wrong side of the threshold"); return
    for k in range(7, 31):
        if t975(k - 1) * args.sd80 / math.sqrt(k) <= gap:
            print(k); return
    print("REVISE: more than 30 pairs")


parser = argparse.ArgumentParser()
sub = parser.add_subparsers(dest="command", required=True)
r = sub.add_parser("run")
for name in ("--cell", "--label", "--out", "--baseline", "--candidate", "--python"):
    r.add_argument(name, required=True)
r.add_argument("--n", type=int, required=True)
r.add_argument("--pairs", type=int, required=True)
s = sub.add_parser("summary"); s.add_argument("--out", required=True)
s.add_argument("--gain", type=float, default=None, help="the gain threshold, baseline over candidate")
q = sub.add_parser("needed"); q.add_argument("--ratio", type=float, required=True); q.add_argument("--sd80", type=float, required=True)
q.add_argument("--threshold", type=float, required=True); q.add_argument("--direction", choices=["gain", "limit"], default="gain")
args = parser.parse_args()
{"run": run, "summary": summary, "needed": needed}[args.command](args)
