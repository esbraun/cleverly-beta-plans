"""Verdicts for the X106 part I section 7 measurements from results.jsonl; writes verdicts.json."""

from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = [json.loads(line) for line in (HERE / "results.jsonl").open()]
out: dict = {"7.1": [], "7.2": []}

# 7.1: worst of 5 previews against the median of 5 references (to the first learner fit).
cells = defaultdict(lambda: {"preview": [], "reference": []})
for r in rows:
    if r.get("purpose") == "7.1":
        cells[(r["case"], r["n"])][r["mode"]].append(r)
for (case, n), m in cells.items():
    pw = max(r["wall_s"] for r in m["preview"])
    rw = float(np.median([r["wall_s"] for r in m["reference"]]))
    pr = max(r["rss_inc_mib"] for r in m["preview"])
    rr = float(np.median([r["rss_inc_mib"] for r in m["reference"]]))
    wall_limit, rss_limit = 1.1 * rw + 0.5, 1.1 * rr + 32
    out["7.1"].append(dict(
        case=case, n=n, total_fits=m["preview"][0]["total_fits"],
        first_fit=sorted({r["first_fit"] for r in m["reference"]}),
        preview_worst_s=round(pw, 4), reference_median_s=round(rw, 4), wall_limit_s=round(wall_limit, 4),
        preview_worst_rss_mib=round(pr, 2), reference_median_rss_mib=round(rr, 2),
        rss_limit_mib=round(rss_limit, 2),
        verdict="PASS" if pw <= wall_limit and pr <= rss_limit else "REVISE",
    ))

# 7.2: upper 95% bounds over the acceptance pairs (pilot pairs only size the count).
for purpose, case in (("7.2 acceptance", "point_tmle"), ("7.2 acceptance floor", "long_tmle")):
    sel = [r for r in rows if r.get("purpose") == purpose and r["case"] == case]
    base = {r["rep"]: r for r in sel if r["arm"] == "base"}
    cand = {r["rep"]: r for r in sel if r["arm"] == "cand"}
    reps = sorted(base.keys() & cand.keys())
    k = len(reps)
    t = stats.t.ppf(0.975, k - 1)

    def upper(values: np.ndarray) -> float:
        return float(values.mean() + t * values.std(ddof=1) / math.sqrt(k))

    logs = np.array([math.log(cand[i]["wall_s"] / base[i]["wall_s"]) for i in reps])
    diffs = np.array([cand[i]["wall_s"] - base[i]["wall_s"] for i in reps])
    rlog = np.array([math.log(cand[i]["rss_inc_mib"] / base[i]["rss_inc_mib"]) for i in reps])
    rdiff = np.array([cand[i]["rss_inc_mib"] - base[i]["rss_inc_mib"] for i in reps])
    wall_ok = math.exp(upper(logs)) <= 1.10 or upper(diffs) <= 0.05
    rss_ok = math.exp(upper(rlog)) <= 1.05 or upper(rdiff) <= 20
    out["7.2"].append(dict(
        case=case, n=10_000, pairs=k, sizing=purpose,
        base_median_s=round(float(np.median([base[i]["wall_s"] for i in reps])), 4),
        cand_median_s=round(float(np.median([cand[i]["wall_s"] for i in reps])), 4),
        wall_ratio_mean=round(math.exp(logs.mean()), 4), wall_ratio_upper95=round(math.exp(upper(logs)), 4),
        wall_diff_upper95_s=round(upper(diffs), 4),
        rss_ratio_upper95=round(math.exp(upper(rlog)), 4), rss_diff_upper95_mib=round(upper(rdiff), 2),
        whole_process_peak_mib=dict(base=round(float(np.median([base[i]["rss_peak_mib"] for i in reps])), 1),
                                    cand=round(float(np.median([cand[i]["rss_peak_mib"] for i in reps])), 1)),
        verdict="PASS" if wall_ok and rss_ok else "REVISE",
    ))

heads = sorted({(r["arm"], r["head"], r["sentinel"]) for r in rows if "head" in r})
out["arms"] = [dict(arm=a, head=h, sentinel=s) for a, h, s in heads]
out["failed_or_censored"] = sum(1 for r in rows if r.get("failed") or r.get("censored"))
(HERE / "verdicts.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out, indent=2))
