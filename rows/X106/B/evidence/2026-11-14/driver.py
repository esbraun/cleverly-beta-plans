"""X106 B comparison driver: pilots, count rule, acceptance pairs, single cells. Resumable."""
import json, math, os, subprocess, sys
from scipy import stats
ROOT = "/home/user/x106b-evidence"
RAW = f"{ROOT}/raw"
DONE = f"{RAW}/done.txt"
TIMEOUT = {10_000: 600, 100_000: 1800, 300_000: 1800, 1_000_000: 5400}


def done() -> set:
    return set(open(DONE).read().split()) if os.path.exists(DONE) else set()


def run(cfg, n, tag, arm):
    if f"{tag}:{arm}" in done():
        return
    env = dict(os.environ, PYTHONPATH=f"/home/user/x106b-{arm}/src", OMP_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1",
               NUMEXPR_NUM_THREADS="1")
    with open(f"{RAW}/{tag}_{arm}.log", "w") as log:
        try:
            code = subprocess.run(
                ["/home/user/cleverly-tmle/.venv/bin/python", f"{ROOT}/run_one.py",
                 f"/home/user/x106b-{arm}", cfg, str(n), f"{RAW}/records.jsonl",
                 f"{RAW}/{tag}_{arm}.csv"],
                env=env, stdout=log, stderr=subprocess.STDOUT, timeout=TIMEOUT[n]).returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
    with open(f"{RAW}/exits.txt", "a") as f:
        f.write(f"{tag} {arm} {cfg} {n} exit={code}\n")
    with open(DONE, "a") as f:
        f.write(f"{tag}:{arm}\n")
    print(tag, arm, code, flush=True)


def pair(cfg, n, tag, i):
    first, second = ("base", "cand") if i % 2 == 0 else ("cand", "base")
    run(cfg, n, tag, first)
    run(cfg, n, tag, second)


def records():
    out = {}
    if os.path.exists(f"{RAW}/records.jsonl"):
        for line in open(f"{RAW}/records.jsonl"):
            r = json.loads(line)
            if r["status"] == "completed":
                out[(os.path.basename(r["csv"]) if "csv" in r else None, r["arm_dir"])] = r
    return out


def load(tag, arm):
    for line in open(f"{RAW}/records.jsonl"):
        r = json.loads(line)
        if r.get("tag") == tag and r["arm_dir"].endswith(arm) and r["status"] == "completed":
            return r
    return None


def metrics(r, n):
    curve = r["stages"]["curve"]
    return {
        "peak": r["ru_maxrss_bytes"],
        "wall": max(curve["seconds"], 0.05) if n == 10_000 else curve["seconds"],
        "stage_mem": max(curve["incremental_peak_vmhwm_bytes"], 20 * 2**20),
    }


def logs(prefix, count, n, metric, invert=False):
    vals = []
    for i in range(count):
        b, c = load(f"{prefix}{i}", "base"), load(f"{prefix}{i}", "cand")
        mb, mc = metrics(b, n)[metric], metrics(c, n)[metric]
        vals.append(math.log(mb / mc) if invert else math.log(mc / mb))
    return vals


def count_rule(vals, limit_log):
    k = len(vals)
    mean = sum(vals) / k
    sd = stats.tstd(vals)
    s80 = sd * math.sqrt((k - 1) / stats.chi2.ppf(0.20, k - 1))
    gap = abs(mean - limit_log) / 2
    for n in range(7, 31):
        if stats.t.ppf(0.975, n - 1) * s80 / math.sqrt(n) <= gap:
            return n, mean, s80
    return 999, mean, s80


if __name__ == "__main__":
    phase = sys.argv[1]
    if phase == "pilot":
        for i in range(5):
            pair("P", 10_000, f"pilot10k-{i}", i)
            pair("P", 100_000, f"pilot100k-{i}", i)
    elif phase == "count":
        plan = {}
        for n, prefix, claims in [
            (100_000, "pilot100k-", [("peak", True, math.log(2)), ("wall", False, math.log(1.15))]),
            (10_000, "pilot10k-", [("wall", False, math.log(1.10)), ("stage_mem", False, math.log(1.05))]),
        ]:
            need = 7
            for metric, invert, limit in claims:
                vals = logs(prefix, 5, n, metric, invert)
                k, mean, s80 = count_rule(vals, limit)
                wrong_side = (mean <= limit) if invert else (mean >= limit)
                print(n, metric, "pilot mean log", round(mean, 4), "s80", round(s80, 4), "n", k,
                      "WRONG SIDE" if wrong_side else "")
                need = max(need, k)
            plan[n] = need
        json.dump(plan, open(f"{RAW}/count.json", "w"))
    elif phase == "accept":
        plan = json.load(open(f"{RAW}/count.json"))
        for n, k in plan.items():
            n = int(n)
            if k > 30:
                print("REVISE: count above 30 at", n)
                continue
            for i in range(k):
                pair("P", n, f"acc{n // 1000}k-{i}", i)
    elif phase == "singles":
        for cfg, n in [("C", 100_000), ("U", 100_000), ("K", 100_000), ("T", 100_000),
                       ("S", 100_000), ("M", 10_000)]:
            pair(cfg, n, f"{cfg}{n // 1000}k", 0)
        for cfg, n in [("A", 300_000), ("P", 300_000), ("A", 1_000_000), ("P", 1_000_000)]:
            run(cfg, n, f"{cfg}{n // 1000}k", "cand")
