"""Drive X106 part J2 pairs. Usage: drive.py CASE N PAIRS LABEL [--trace] [--budget S] [--seed K] [--out FILE] [--arms base,cand]

Resumes: pairs (and arms) already in --out for this label, case and n are skipped.

Runs PAIRS baseline/candidate pairs, each arm a fresh child with PYTHONPATH set to its worktree,
arm order per pair drawn from a seeded generator. Polls the child's process tree RSS every 20 ms,
kills it on the wall budget or above 12 GiB, and appends one JSON line per run to results.jsonl.
"""
import json, os, subprocess, sys, threading, time
import numpy as np, psutil

HERE = os.path.dirname(os.path.abspath(__file__))
ARMS = {"base": os.environ.get("J2_BASE", "/tmp/claude-0/wt_post"), "cand": os.environ.get("J2_CAND", "/tmp/claude-0/wt_a2a4")}
PY = "/home/user/cleverly-tmle/.venv/bin/python"
args = sys.argv[1:]
case, n, pairs, label = args[0], int(args[1]), int(args[2]), args[3]
trace = "--trace" in args
laps = int(args[args.index("--laps") + 1]) if "--laps" in args else 0
budget = float(args[args.index("--budget") + 1]) if "--budget" in args else (2400 if n >= 1_000_000 else 900 if n >= 300_000 else 300 if n >= 100_000 else 120 if n >= 10_000 else 300)
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 20261114
GUARD = 14 * 2**30


def run(arm):
    env = dict(os.environ, PYTHONPATH=os.path.join(ARMS[arm], "src"), OMP_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1",
               NUMEXPR_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    cmd = [PY, os.path.join(HERE, "child.py"), ARMS[arm], case, str(n)] + (["--trace"] if trace else []) + (["--laps", str(laps)] if laps else [])
    start = time.perf_counter()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env, cwd="/tmp")
    samples, lines, status = [], [], {"reason": None}

    def poll():
        p = psutil.Process(proc.pid)
        while proc.poll() is None:
            try:
                total = sum(c.memory_info().rss for c in [p] + p.children(recursive=True))
            except psutil.Error:
                # rev 4: a child that vanishes between listing and reading skips one sample.
                time.sleep(0.02); continue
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
                            "samples": len(inside), "tracemalloc_peak": rec.get("tracemalloc_peak"), "tracemalloc_retained": rec.get("tracemalloc_retained")}
            open_stage = None
    ident = next((r for r in lines if r.get("event") == "identity"), {})
    result = next((r for r in lines if r.get("event") == "result"), {})
    last = next((r["stage"] for r in reversed(lines) if r.get("event") == "stage_start"), None)
    return {"label": label, "case": case, "n": n, "arm": arm, "reason": reason, "returncode": proc.returncode,
            "wall": time.perf_counter() - start, "peak_rss": max((r for _, r in samples), default=None),
            "stages": stages, "identity": ident, "result": result, "last_stage_started": last,
            "stderr_tail": err[-2000:] if reason != "completed" else ""}


rng = np.random.default_rng(seed)
out_path = args[args.index("--out") + 1] if "--out" in args else os.path.join(HERE, "results.jsonl")
done = set()
if os.path.exists(out_path):
    for line in open(out_path):
        r = json.loads(line)
        if r["label"] == label and r["case"] == case and r["n"] == n:
            done.add((r["pair"], r["arm"]))
out = open(out_path, "a")
component = os.environ.get("J2_COMPONENT", "J2a")
expected = json.load(open(os.environ.get("J2_SENTINELS") or os.path.join(HERE, f"sentinels-{component}.json")))
arms_arg = args[args.index("--arms") + 1].split(",") if "--arms" in args else None
for k in range(pairs):
    order = ["base", "cand"] if rng.random() < 0.5 else ["cand", "base"]
    if "--balanced" in args:  # rev 6: alternate the arm order pair by pair
        order = ["base", "cand"] if k % 2 == 0 else ["cand", "base"]
    if arms_arg:
        order = [a for a in order if a in arms_arg]
    if all((k, a) in done for a in order):
        continue  # resumed: this pair is already recorded (the order draw still advances)
    recs = {}
    for arm in order:
        if (k, arm) in done:
            continue
        rec = run(arm); rec["pair"] = k; rec["order"] = order
        ident = rec["identity"]
        ok = (ident.get("imported", "").startswith(os.path.realpath(ARMS[arm]) + os.sep)
              and ident.get("sentinels", {}).get(component) == expected[arm][component]
              and expected["base"][component] != expected["cand"][component]
              and ident.get("head") == expected[arm]["head"])
        rec["isolation_ok"] = ok
        out.write(json.dumps(rec) + "\n"); out.flush(); recs[arm] = rec
    same = (recs["base"]["result"].get("digest") == recs["cand"]["result"].get("digest")) if len(recs) == 2 else None
    print(json.dumps({"pair": k, "order": order, "reasons": {a: r["reason"] for a, r in recs.items()},
                      "isolation": {a: r["isolation_ok"] for a, r in recs.items()}, "bitwise": same,
                      "peak_rss_mib": {a: (r["peak_rss"] or 0) / 2**20 for a, r in recs.items()},
                      "fit_s": {a: r["stages"].get("fit", {}).get("seconds") for a, r in recs.items()}}), flush=True)
