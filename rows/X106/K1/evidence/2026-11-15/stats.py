"""Paired summaries. Usage: stats.py CASE N LABEL STAGE LIMIT MODE [--floor S]

MODE accept: ratio baseline/candidate, judged on its lower 95% bound >= LIMIT.
MODE nonreg: ratio candidate/baseline, judged on its upper 95% bound <= LIMIT; a mean absolute
difference below the floor (seconds, default 0.05) passes regardless.
Also prints the plan 2.2 pair count for this sample read as a pilot.
"""
import json, sys
import numpy as np
from scipy import stats

case, n, label, stage, limit, mode = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], float(sys.argv[5]), sys.argv[6]
floor = float(sys.argv[sys.argv.index("--floor") + 1]) if "--floor" in sys.argv else 0.05
rows = [json.loads(l) for l in open(__file__.rsplit("/", 1)[0] + "/results.jsonl")]
rows = [r for r in rows if r["case"] == case and r["n"] == n and r["label"] == label]
pairs = {}
for r in rows:
    pairs.setdefault(r["pair"], {})[r["arm"]] = r
logs, diffs, bit, reasons = [], [], [], []
for k, p in sorted(pairs.items()):
    if set(p) != {"base", "cand"}:
        continue
    reasons.append((p["base"]["reason"], p["cand"]["reason"]))
    db, dc = p["base"]["result"].get("digest"), p["cand"]["result"].get("digest")
    bit.append(db is not None and db == dc)
    b, c = p["base"]["stages"][stage]["seconds"], p["cand"]["stages"][stage]["seconds"]
    logs.append(np.log(b / c) if mode == "accept" else np.log(c / b))
    diffs.append(c - b)
logs = np.array(logs)
out = {"case": case, "n": n, "label": label, "stage": stage, "mode": mode, "limit": limit, "pairs": int(logs.size),
       "reasons": sorted(set(map(tuple, reasons))), "bitwise_all": all(bit) if bit else None,
       "isolation_all": all(r["isolation_ok"] for r in rows)}
if logs.size:
    out["ratio_geomean"] = float(np.exp(logs.mean()))
    out["per_pair_ratio"] = [round(float(np.exp(x)), 4) for x in logs]
    out["mean_abs_diff_s"] = float(np.mean(diffs))
if logs.size >= 2:
    m, s, k = logs.mean(), logs.std(ddof=1), logs.size
    half = stats.t.ppf(0.975, k - 1) * s / np.sqrt(k)
    out.update(lower95=float(np.exp(m - half)), upper95=float(np.exp(m + half)), sd_log=float(s))
    s80 = s * np.sqrt((k - 1) / stats.chi2.ppf(0.20, k - 1))
    gap = (m - np.log(limit)) / 2 if mode == "accept" else (np.log(limit) - m) / 2
    if gap > 0:
        out["pairs_needed"] = next((nn for nn in range(7, 1000) if stats.t.ppf(0.975, nn - 1) * s80 / np.sqrt(nn) <= gap), None)
    else:
        out["pairs_needed"] = "REVISE (pilot at or beyond the limit)"
    if mode == "accept":
        out["verdict_if_acceptance"] = bool(out["lower95"] >= limit)
    else:
        out["verdict_if_acceptance"] = bool(out["upper95"] <= limit or abs(out["mean_abs_diff_s"]) < floor)
print(json.dumps(out, indent=1))
