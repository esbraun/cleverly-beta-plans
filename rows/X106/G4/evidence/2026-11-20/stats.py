"""Paired summaries. Usage: stats.py CASE N LABEL STAGE [THRESHOLD] [--metric seconds|tracemalloc_peak]"""
import json, sys
import numpy as np
from scipy import stats

case, n, label, stage = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
threshold = float(sys.argv[5]) if len(sys.argv) > 5 and not sys.argv[5].startswith("--") else None
metric = sys.argv[sys.argv.index("--metric") + 1] if "--metric" in sys.argv else "seconds"
rows = [json.loads(l) for l in open("results.jsonl")]
SENT = json.load(open("sentinels.json"))
OLD = {"base": {"b5c5c0f3f8b280ba73f83f218245e44c668820105f38a5d8dd7a3e67fb2314a8"},
       "cand": {"a4897d67681651e67f1dbdcf43b0a6a448018602a3b498d164606a960c18fde6",
                "fa564ed8497e8c951e27789c5fd5c100ae98748509c02516294a596ffb5958a4"}}


def recheck(r):
    root = {"base": "/home/user/g4-base/", "cand": "/home/user/g4-cand/"}[r["arm"]]
    key = "G4b" if r["case"].startswith("marg") else "G4a"
    value = r["identity"].get("sentinels", {}).get(key)
    allowed = {SENT[r["arm"]][key]}
    if r["label"] == "pilot" and r["case"] == "tip" and r["n"] == 10000 and key == "G4a":
        allowed |= OLD[r["arm"]]
    return r["identity"].get("imported", "").startswith(root) and value in allowed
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
        b, c = p["base"]["stages"][stage][metric], p["cand"]["stages"][stage][metric]
        logs.append(np.log(b / c))
    except (KeyError, TypeError):
        pass
logs = np.array(logs)
out = {"case": case, "n": n, "label": label, "stage": stage, "metric": metric, "pairs": len(pairs),
       "reasons": reasons, "bitwise_all": all(bit) if bit else None, "isolation_all": all(r["isolation_ok"] for r in rows),
       # Re-check (NOTES.md): imported path, and the sentinel against sentinels.json, or for the
       # first pilot cell the per-arm values of the unstable first hash.
       "isolation_recheck": all(recheck(r) for r in rows)}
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
        gap = (m - np.log(threshold)) / 2 if threshold >= 1 else None
        if gap is not None and gap > 0:
            need = next((nn for nn in range(7, 1000) if stats.t.ppf(0.975, nn - 1) * s80 / np.sqrt(nn) <= gap), None)
            out["pairs_needed"] = need
        elif gap is not None:
            out["pairs_needed"] = "REVISE (pilot at or below threshold)"
print(json.dumps(out, indent=1))
