"""Drive X106 part J3 pairs. Usage: drive.py COMPONENT CASE N PAIRS LABEL [--extra ARG] [--trace] [--budget S] [--seed K] [--out FILE] [--arms base,cand]

COMPONENT is J3a, J3b or J3d; it picks the candidate worktree and the sentinel.

Resumes: pairs (and arms) already in --out for this label, case and n are skipped.

Runs PAIRS baseline/candidate pairs, each arm a fresh child with PYTHONPATH set to its worktree,
arm order per pair drawn from a seeded generator. Polls the child's process tree RSS every 20 ms,
kills it on the wall budget or above 12 GiB, and appends one JSON line per run to results.jsonl.
"""
import json, os, subprocess, sys, threading, time
import numpy as np, psutil

HERE = os.path.dirname(os.path.abspath(__file__))
WORKTREES = {"J3a": "/tmp/claude-0/wt3/j3a", "J3b": "/tmp/claude-0/wt3/j3b", "J3d": "/tmp/claude-0/wt3/j3d"}
PY = "/home/user/cleverly-tmle/.venv/bin/python"
args = sys.argv[1:]
component, case, n, pairs, label = args[0], args[1], int(args[2]), int(args[3]), args[4]
ARMS = {"base": "/tmp/claude-0/wt3/base", "cand": WORKTREES[component]}
extra = args[args.index("--extra") + 1] if "--extra" in args else ""
trace = "--trace" in args
budget = float(args[args.index("--budget") + 1]) if "--budget" in args else (1800 if n >= 1_000_000 else 900 if n >= 300_000 else 300)
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 20261114
GUARD = 12 * 2**30
_all = json.load(open(os.path.join(HERE, "sentinels-all.json")))
expected = {"base": _all["base"], "cand": _all[component]}


def run(arm):
    env = dict(os.environ, PYTHONPATH=os.path.join(ARMS[arm], "src"), OMP_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1",
               NUMEXPR_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    cpu = args[args.index("--cpu") + 1] if "--cpu" in args else "1"
    cmd = ["taskset", "-c", cpu, PY, os.path.join(HERE, "child.py"), ARMS[arm], case, str(n), extra] + (["--trace"] if trace else []) + (["--repeats", args[args.index("--repeats") + 1]] if "--repeats" in args else [])
    start = time.perf_counter()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env, cwd="/tmp")
    samples, lines, status = [], [], {"reason": None}

    def poll():
        p = psutil.Process(proc.pid)
        while proc.poll() is None:
            total = 0
            try:
                procs = [p] + p.children(recursive=True)
            except psutil.Error:
                procs = []
            for c in procs:  # a child that exits between the listing and the read is skipped
                try:
                    total += c.memory_info().rss
                except psutil.Error:
                    pass
            if not procs:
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
                            "samples": len(inside), "tracemalloc_peak": rec.get("tracemalloc_peak"),
                            "ru_maxrss": rec.get("ru_maxrss")}
            open_stage = None
    ident = next((r for r in lines if r.get("event") == "identity"), {})
    result = next((r for r in lines if r.get("event") == "result"), {})
    result["input_sha256"] = next((r["sha256"] for r in lines if r.get("event") == "input"), None)
    last = next((r["stage"] for r in reversed(lines) if r.get("event") == "stage_start"), None)
    return {"label": label, "case": case, "n": n, "arm": arm, "reason": reason, "returncode": proc.returncode,
            "wall": time.perf_counter() - start, "peak_rss": max((r for _, r in samples), default=None),
            "stages": stages, "poll_interval_s": 0.02, "samples": len(samples), "identity": ident, "result": result, "last_stage_started": last,
            "stderr_tail": err[-2000:] if reason != "completed" else ""}


rng = np.random.default_rng(seed)
out_path = args[args.index("--out") + 1] if "--out" in args else os.path.join(HERE, "results.jsonl")
done = set()
if os.path.exists(out_path):
    for line in open(out_path):
        r = json.loads(line)
        if r["label"] == label and r["case"] == case and r["n"] == n and r.get("extra", "") == extra:
            done.add((r["pair"], r["arm"]))
out = open(out_path, "a")
arms_arg = args[args.index("--arms") + 1].split(",") if "--arms" in args else None
for k in range(pairs):
    order = ["base", "cand"] if rng.random() < 0.5 else ["cand", "base"]
    if arms_arg:
        order = [a for a in order if a in arms_arg]
    if all((k, a) in done for a in order):
        continue  # resumed: this pair is already recorded (the order draw still advances)
    recs = {}
    for arm in order:
        if (k, arm) in done:
            continue
        rec = run(arm); rec["pair"] = k; rec["order"] = order; rec["extra"] = extra; rec["component"] = component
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
                      "stage_s": {a: {s: v.get("seconds") for s, v in r["stages"].items() if s != "import"} for a, r in recs.items()}}), flush=True)
