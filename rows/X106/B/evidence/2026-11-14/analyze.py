"""Acceptance summary for X106 B from raw/records.jsonl and the CSVs."""
import filecmp, json, math, os
from scipy import stats
RAW = "/home/user/x106b-evidence/raw"
recs = {}
for line in open(f"{RAW}/records.jsonl"):
    r = json.loads(line)
    if r["status"] == "completed":
        recs[(r["tag"], r["arm_dir"][-4:])] = r
failed = [json.loads(l) for l in open(f"{RAW}/records.jsonl") if json.loads(l)["status"] not in ("completed", "running")]
print("non-completed records:", [(f["tag"], f["arm_dir"][-4:], f["status"]) for f in failed])
print(open(f"{RAW}/exits.txt").read().count("exit=0"), "runs exited 0 of", sum(1 for _ in open(f"{RAW}/exits.txt")))


def metric(r, n, name):
    c = r["stages"]["curve"]
    return {"peak": r["ru_maxrss_bytes"], "wall": max(c["seconds"], 0.05 if n == 10_000 else 0),
            "stage_mem": max(c["incremental_peak_vmhwm_bytes"], 20 * 2**20 if n == 10_000 else 0)}[name]


def ci(prefix, n, name, invert):
    vals = []
    i = 0
    while (f"{prefix}{i}", "base") in recs:
        b, c = recs[(f"{prefix}{i}", "base")], recs[(f"{prefix}{i}", "cand")]
        mb, mc = metric(b, n, name), metric(c, n, name)
        vals.append(math.log(mb / mc) if invert else math.log(mc / mb))
        i += 1
    k = len(vals); m = sum(vals) / k; se = stats.tstd(vals) / math.sqrt(k)
    t = stats.t.ppf(0.975, k - 1)
    return k, math.exp(m), math.exp(m - t * se), math.exp(m + t * se)


rows = [("acc100k-", 100_000, "peak", True, "lower >= 2"),
        ("acc100k-", 100_000, "wall", False, "upper <= 1.15"),
        ("acc10k-", 10_000, "wall", False, "upper <= 1.10"),
        ("acc10k-", 10_000, "stage_mem", False, "upper <= 1.05"),
        ("acc100k-", 100_000, "stage_mem", False, "(reported)")]
for prefix, n, name, invert, limit in rows:
    k, gm, lo, hi = ci(prefix, n, name, invert)
    label = "baseline/candidate" if invert else "candidate/baseline"
    print(f"{prefix}{name}: pairs={k} geo-mean {label}={gm:.4f} 95% CI [{lo:.4f}, {hi:.4f}] limit {limit}")
tags = sorted({t for t, a in recs})
print("\nequality (byte-identical CSV, float.hex):")
for t in tags:
    b, c = f"{RAW}/{t}_base.csv", f"{RAW}/{t}_cand.csv"
    if os.path.exists(b) and os.path.exists(c):
        same = filecmp.cmp(b, c, shallow=False)
        cv = recs[(t, "base")]["critical_value"] == recs[(t, "cand")]["critical_value"]
        print(f"  {t}: {'identical' if same and cv else 'DIFFERENT'}")
print("\nsingle cells (curve stage s, whole-process peak MiB, stage incremental peak MiB):")
for t in tags:
    if t.startswith(("acc", "pilot")):
        continue
    for a in ("base", "cand"):
        if (t, a) in recs:
            r = recs[(t, a)]; c = r["stages"]["curve"]
            extra = {k: round(v["seconds"], 1) for k, v in r["stages"].items() if k.startswith("control")}
            print(f"  {t} {a}: {c['seconds']:.1f} s, {r['ru_maxrss_bytes'] >> 20} MiB, {c['incremental_peak_vmhwm_bytes'] >> 20} MiB {extra or ''}")
