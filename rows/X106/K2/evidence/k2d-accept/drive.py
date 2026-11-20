"""Drive X106 K2d pairs (copied from the K2c drive.py; worktrees under /tmp/claude-0/wtk2d).

Arm ``base`` is main ``4fca3008`` (the old built-in solver); arm ``cand`` is the K2d head (the new
built-in solver). The digests differ by design (mode E, not bitwise): agreement is judged by the
replay, and the drive reports each arm's psi. G3 runs the K2d head against itself (arms ``cand``
and ``cand2``, a second worktree of the same commit, with ``--case-b CASE:glmstar``) and passes
``--same-head``, which drops the sentinel-difference half of the isolation check.

Usage: drive.py CASE N PAIRS LABEL --arms A,B [--case-b CASE] [--trace] [--budget S] [--seed K]

Runs PAIRS pairs of arms A and B (worktrees under /tmp/claude-0/wtk2d/<arm>), each a fresh child with
PYTHONPATH set to that worktree's src, arm order per pair from a seeded generator. Arm B runs
--case-b when given (for example the candidate's keep_fits=False against the baseline's default).
Polls the child's process-tree RSS every 20 ms, kills it on the wall budget or above 12 GiB, and
appends one JSON line per run to results.jsonl. Isolation holds when the import comes from the
arm's worktree and the component's sentinel differs between the two arms.
"""
import json, os, subprocess, sys, threading, time
import numpy as np, psutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = "/tmp/claude-0/wtk2d"
PY = "/home/user/cleverly-tmle/.venv/bin/python"
args = sys.argv[1:]
case, n, pairs, label = args[0], int(args[1]), int(args[2]), args[3]


def opt(name, default=None):
    return args[args.index(name) + 1] if name in args else default


arm_a, arm_b = opt("--arms").split(",")
case_of = {arm_a: case, arm_b: opt("--case-b", case)}
trace = "--trace" in args
budget = float(opt("--budget", 900 if n >= 300_000 else 300))
seed = int(opt("--seed", 20261115))
GUARD = 12 * 2**30
component = "K2d"
same_head = "--same-head" in args


def run(arm):
    env = dict(os.environ, PYTHONPATH=os.path.join(ROOT, arm, "src"), OMP_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1",
               NUMEXPR_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    cmd = [PY, os.path.join(HERE, "child.py"), os.path.join(ROOT, arm), case_of[arm], str(n)] + (["--trace"] if trace else [])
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
                            "samples": len(inside), "tracemalloc_peak": rec.get("tracemalloc_peak"),
                            "retained": rec.get("retained")}
            open_stage = None
    ident = next((r for r in lines if r.get("event") == "identity"), {})
    result = next((r for r in lines if r.get("event") == "result"), {})
    last = next((r["stage"] for r in reversed(lines) if r.get("event") == "stage_start"), None)
    return {"label": label, "case": case_of[arm], "n": n, "arm": arm, "component": component, "reason": reason,
            "returncode": proc.returncode, "wall": time.perf_counter() - start,
            "peak_rss": max((r for _, r in samples), default=None), "stages": stages, "identity": ident,
            "result": result, "last_stage_started": last, "stderr_tail": err[-2000:] if reason != "completed" else ""}


rng = np.random.default_rng(seed)
# Resume: pairs already written whole for this cell (same label, n, arms and cases) are skipped,
# with the order generator advanced past them, so a restarted script continues the same pairs.
done = {}
path = os.path.join(HERE, "results.jsonl")
if os.path.exists(path):
    for line in open(path):
        r = json.loads(line)
        if (r["label"] == label and r["n"] == n and set(r.get("order", ())) == {arm_a, arm_b}
                and r["arm"] in case_of and r["case"] == case_of[r["arm"]]):
            done.setdefault(r["pair"], set()).add(r["arm"])
complete = {k for k, arms in done.items() if arms == {arm_a, arm_b}}
out = open(path, "a")
for k in range(pairs):
    order = [arm_a, arm_b] if rng.random() < 0.5 else [arm_b, arm_a]
    if k in complete:
        continue
    recs = {arm: run(arm) for arm in order}
    sent = {arm: recs[arm]["identity"].get("sentinels", {}).get(component) for arm in order}
    for arm in order:
        rec = recs[arm]; rec["pair"] = k; rec["order"] = order; rec["seed"] = seed
        rec["isolation_ok"] = (rec["identity"].get("imported", "").startswith(os.path.realpath(os.path.join(ROOT, arm)) + os.sep)
                               and sent[arm_a] is not None and (same_head or sent[arm_a] != sent[arm_b]))
        out.write(json.dumps(rec) + "\n"); out.flush()
    same = recs[arm_a]["result"].get("digest") == recs[arm_b]["result"].get("digest")
    print(json.dumps({"label": label, "case": case, "pair": k, "order": order,
                      "reasons": [recs[a]["reason"] for a in (arm_a, arm_b)],
                      "isolation": [recs[a]["isolation_ok"] for a in (arm_a, arm_b)], "same_digest": same,
                      "stages": {a: {s: (v["seconds"], v["tracemalloc_peak"], v["retained"]) for s, v in recs[a]["stages"].items()} for a in (arm_a, arm_b)},
                      "peak_rss": {a: recs[a]["peak_rss"] for a in (arm_a, arm_b)}}), flush=True)
