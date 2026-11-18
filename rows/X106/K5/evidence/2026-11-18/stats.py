"""Paired summaries. Usage: stats.py CASE N LABEL STAGE [THRESHOLD] [--metric seconds|tracemalloc_peak] [--arms A,B] [--case-b CASE]

The ratio is arm A over arm B (baseline over candidate). A nonregression limit L on B over A is
passed as THRESHOLD = 1/L.
"""
import json, sys
import numpy as np
from scipy import stats

case, n, label, stage = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
threshold = float(sys.argv[5]) if len(sys.argv) > 5 and not sys.argv[5].startswith("--") else None
metric = sys.argv[sys.argv.index("--metric") + 1] if "--metric" in sys.argv else "seconds"
A, B = (sys.argv[sys.argv.index("--arms") + 1] if "--arms" in sys.argv else "base,cand").split(",")
case_b = sys.argv[sys.argv.index("--case-b") + 1] if "--case-b" in sys.argv else case
rows = [json.loads(l) for l in open("results.jsonl")]
rows = [r for r in rows if r["n"] == n and r["label"] == label and ((r["arm"] == A and r["case"] == case) or (r["arm"] == B and r["case"] == case_b)) and set(r["order"]) == {A, B}
        and (r["arm"] != A or case_b == case or True)]
# A cell is one (label, n, arms, cases); when two cells share a label, n and arm A's case (the
# default and option K7 cells), pass --seed to pick one.
if "--seed" in sys.argv:
    seed = int(sys.argv[sys.argv.index("--seed") + 1])
    rows = [r for r in rows if r.get("seed", seed) == seed]
pairs = {}
for r in rows:
    pairs.setdefault(r["pair"], {})[r["arm"]] = r
logs, bit, reasons = [], [], []
for k, p in sorted(pairs.items()):
    if set(p) != {A, B}:
        continue
    reasons.append((p[A]["reason"], p[B]["reason"]))
    bit.append(p[A]["result"].get("digest") == p[B]["result"].get("digest") and p[A]["result"].get("digest") is not None)
    try:
        b, c = p[A]["stages"][stage][metric], p[B]["stages"][stage][metric]
        logs.append(np.log(b / c))
    except (KeyError, TypeError):
        pass
logs = np.array(logs)
out = {"case": case, "n": n, "label": label, "stage": stage, "metric": metric, "pairs": len(pairs),
       "reasons": reasons, "bitwise_all": all(bit) if bit else None, "isolation_all": all(r["isolation_ok"] for r in rows)}
if logs.size:
    out["ratio_base_over_cand_geomean"] = float(np.exp(logs.mean()))
    out["per_pair_ratio"] = [round(float(np.exp(x)), 4) for x in logs]
if logs.size >= 2:
    m, s, k = logs.mean(), logs.std(ddof=1), logs.size
    half = stats.t.ppf(0.975, k - 1) * s / np.sqrt(k)
    out.update(lower95=float(np.exp(m - half)), upper95=float(np.exp(m + half)), sd_log=float(s))
    # 2.2 count rule from this sample treated as a pilot
    s80 = s * np.sqrt((k - 1) / stats.chi2.ppf(0.20, k - 1))
    if threshold is not None:
        gap = (m - np.log(threshold)) / 2
        if gap is not None and gap > 0:
            need = next((nn for nn in range(7, 1000) if stats.t.ppf(0.975, nn - 1) * s80 / np.sqrt(nn) <= gap), None)
            out["pairs_needed"] = need
        elif gap is not None:
            out["pairs_needed"] = "REVISE (pilot at or below threshold)"
print(json.dumps(out, indent=1))
