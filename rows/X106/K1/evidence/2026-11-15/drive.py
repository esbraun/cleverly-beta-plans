"""Drive X106 part K1 pairs. Usage: drive.py COMPONENT CASE N PAIRS LABEL [--trace] [--budget S] [--seed K]

COMPONENT is K1a (arms: baseline b2cc2573 vs candidate) or K1c (arms: K1a-only vs candidate).

Runs PAIRS baseline/candidate pairs, each arm a fresh child with PYTHONPATH set to its worktree,
arm order per pair drawn from a seeded generator. Polls the child's process tree RSS every 20 ms,
kills it on the wall budget or above 12 GiB, and appends one JSON line per run to results.jsonl.
"""
import json, os, subprocess, sys, threading, time
import numpy as np, psutil

HERE = os.path.dirname(os.path.abspath(__file__))
WORKTREES = {"main": "/tmp/claude-0/wt/base", "k1a": "/tmp/claude-0/wt/k1a", "cand": "/tmp/claude-0/wt/cand",
             "main2": "/tmp/claude-0/wt/main", "k1c": "/tmp/claude-0/wt/k1c",
             "post": "/tmp/claude-0/wt/post"}
# Rev 3: K1c compares main after #692 (main2) with claude/x106-k1c-main (k1c).
PY = "/home/user/cleverly-tmle/.venv/bin/python"
args = sys.argv[1:]
component, case, n, pairs, label = args[0], args[1], int(args[2]), int(args[3]), args[4]
BASE, CAND = ("main", "cand") if component == "K1a" else ("main2", "k1c")
if label.startswith("post-"):  # post-merge check: main before K1a against main after #698
    BASE, CAND = ("main", "post")
ARMS = {"base": WORKTREES[BASE], "cand": WORKTREES[CAND]}
trace = "--trace" in args
budget = float(args[args.index("--budget") + 1]) if "--budget" in args else (600 if n >= 1_000_000 or component == "K1c" else 300 if n >= 300_000 else 120)
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 20261114
GUARD = 12 * 2**30
sentinels = json.load(open(os.path.join(HERE, "sentinels.json")))
expected = {"base": sentinels[BASE], "cand": sentinels[CAND]}


def run(arm):
    env = dict(os.environ, PYTHONPATH=os.path.join(ARMS[arm], "src"), OMP_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1",
               NUMEXPR_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    cmd = [PY, os.path.join(HERE, "child.py"), ARMS[arm], case, str(n)] + (["--trace"] if trace else [])
    start = time.perf_counter()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env, cwd="/tmp")
    samples, lines, status = [], [], {"reason": None}

    def poll():
        p = psutil.Process(proc.pid)
        while proc.poll() is None:
            try:
                total = sum(c.memory_info().rss for c in [p] + p.children(recursive=True))
            except psutil.Error:
                break
            samples.append((time.perf_counter(), total))
            if total > GUARD:
                status["reason"] = "memory-guarded"; proc.kill(); break
            if time.perf_counter() - start > budget:
                status["reason"] = "timed out"; proc.kill(); break
            time.sleep(0.02)

    t = threading.Thread(target=poll); t.start()
    for line in proc.stdout:
        try:
            rec = json.loads(line); rec["parent_t"] = time.perf_counter(); lines.append(rec)
        except json.JSONDecodeError:
            pass
    proc.wait(); t.join(); err = proc.stderr.read()
    reason = status["reason"] or ("completed" if proc.returncode == 0 else "refused" if proc.returncode == 3 else "failed")
    stages, open_stage = {}, None
    for rec in lines:
        if rec.get("event") == "stage_start":
            open_stage = (rec["stage"], rec["parent_t"], rec["rss"])
        elif rec.get("event") == "stage_end" and open_stage:
            name, t0, rss0 = open_stage
            inside = [r for (ts, r) in samples if t0 <= ts <= rec["parent_t"]]
            stages[name] = {"seconds": rec.get("seconds"), "child_rss_start": rss0, "child_rss_end": rec["rss"],
                            "incremental_rss": (max(inside) - rss0) if len(inside) >= 3 else None,
                            "samples": len(inside), "tracemalloc_peak": rec.get("tracemalloc_peak")}
            open_stage = None
    ident = next((r for r in lines if r.get("event") == "identity"), {})
    result = next((r for r in lines if r.get("event") == "result"), {})
    last = next((r["stage"] for r in reversed(lines) if r.get("event") == "stage_start"), None)
    return {"component": component, "label": label, "case": case, "n": n, "arm": arm, "reason": reason, "returncode": proc.returncode,
            "wall": time.perf_counter() - start, "peak_rss": max((r for _, r in samples), default=None),
            "stages": stages, "identity": ident, "result": result, "last_stage_started": last,
            "stderr_tail": err[-2000:] if reason != "completed" else ""}


rng = np.random.default_rng(seed)
out = open(os.path.join(HERE, "results.jsonl"), "a")
for k in range(pairs):
    order = ["base", "cand"] if rng.random() < 0.5 else ["cand", "base"]
    recs = {}
    for arm in order:
        rec = run(arm); rec["pair"] = k; rec["order"] = order
        ident = rec["identity"]
        ok = (ident.get("imported", "").startswith(os.path.realpath(ARMS[arm]) + os.sep)
              and ident.get("sentinels", {}).get(component) == expected[arm][component]
              and expected["base"][component] != expected["cand"][component])
        rec["isolation_ok"] = ok
        out.write(json.dumps(rec) + "\n"); out.flush(); recs[arm] = rec
    same = recs["base"]["result"].get("digest") == recs["cand"]["result"].get("digest")
    print(json.dumps({"pair": k, "order": order, "reasons": [recs[a]["reason"] for a in ("base", "cand")],
                      "isolation": [recs[a]["isolation_ok"] for a in ("base", "cand")], "bitwise": same,
                      "stages": {a: {s: v["seconds"] for s, v in recs[a]["stages"].items()} for a in ("base", "cand")}}), flush=True)
