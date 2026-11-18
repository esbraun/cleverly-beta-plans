"""Paired summaries. Usage: stats.py CASE N LABEL STAGE [THRESHOLD] [--metric seconds|tracemalloc_peak|incremental_rss|peak_rss] [--candidate-over-baseline]

Without the flag the ratio is baseline over candidate (acceptance: lower95 >= threshold); with it,
candidate over baseline (nonregression: upper95 <= limit, pairs_needed sized against the limit).
"""
import json, sys
import numpy as np
from scipy import stats

case, n, label, stage = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
threshold = float(sys.argv[5]) if len(sys.argv) > 5 and not sys.argv[5].startswith("--") else None
metric = sys.argv[sys.argv.index("--metric") + 1] if "--metric" in sys.argv else "seconds"
invert = "--candidate-over-baseline" in sys.argv
path = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "results.jsonl"
rows = [json.loads(l) for l in open(path)]
rows = [r for r in rows if r["case"] == case and r["n"] == n and r["label"] == label]
pairs = {}
for r in rows:
    pairs.setdefault(r["pair"], {})[r["arm"]] = r
logs, bit, reasons = [], [], []
for k, p in sorted(pairs.items()):
    if set(p) != {"base", "cand"}:
        continue
    reasons.append((p["base"]["reason"], p["cand"]["reason"]))
    bit.append(p["base"]["result"].get("digest") == p["cand"]["result"].get("digest") and p["base"]["result"].get("digest") is not None)
    try:
        if metric == "peak_rss":
            b, c = p["base"]["peak_rss"], p["cand"]["peak_rss"]
        else:
            b, c = p["base"]["stages"][stage][metric], p["cand"]["stages"][stage][metric]
        logs.append(np.log(c / b) if invert else np.log(b / c))
    except (KeyError, TypeError):
        pass
logs = np.array(logs)
out = {"case": case, "n": n, "label": label, "stage": stage, "metric": metric, "pairs": len(pairs),
       "reasons": reasons, "bitwise_all": all(bit) if bit else None, "isolation_all": all(r["isolation_ok"] for r in rows)}
if logs.size:
    out["ratio"] = "candidate/baseline" if invert else "baseline/candidate"
    out["ratio_geomean"] = float(np.exp(logs.mean()))
    out["per_pair_ratio"] = [round(float(np.exp(x)), 4) for x in logs]
if logs.size >= 2:
    m, s, k = logs.mean(), logs.std(ddof=1), logs.size
    half = stats.t.ppf(0.975, k - 1) * s / np.sqrt(k)
    out.update(lower95=float(np.exp(m - half)), upper95=float(np.exp(m + half)), sd_log=float(s))
    # 2.2 count rule from this sample treated as a pilot
    s80 = s * np.sqrt((k - 1) / stats.chi2.ppf(0.20, k - 1))
    if threshold is not None:
        gap = ((np.log(threshold) - m) / 2) if invert else ((m - np.log(threshold)) / 2)
        if gap is not None and gap > 0:
            need = next((nn for nn in range(7, 1000) if stats.t.ppf(0.975, nn - 1) * s80 / np.sqrt(nn) <= gap), None)
            out["pairs_needed"] = need
        elif gap is not None:
            out["pairs_needed"] = "REVISE (pilot at or below threshold)"
print(json.dumps(out, indent=1))
