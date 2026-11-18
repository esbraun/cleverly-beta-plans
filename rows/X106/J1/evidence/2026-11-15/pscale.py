"""Growth gates of the J1 plan, read from results.jsonl. Usage: pscale.py RESULTS

p gate: the candidate's median incremental fit RSS on s1 (p = 6) over s1p2 (p = 2), both at 10k,
label pscale, at most 1.25, or a difference of at most 20 MiB.
Wide gate: the candidate's incremental fit RSS on s1 at 50k (label wide) at most 5 times its
median s1 10k pscale value plus 20 MiB, and the run completed.
Prints one JSON object; "pass" is True only when both gates pass on completed runs.
"""
import json, sys
import numpy as np

MIB = 2**20
rows = [json.loads(l) for l in open(sys.argv[1])]


def values(case, n, label, arm="cand"):
    out, reasons = [], []
    for r in rows:
        if r["case"] == case and r["n"] == n and r["label"] == label and r["arm"] == arm:
            reasons.append(r["reason"])
            if r["reason"] == "completed" and r["stages"]["fit"].get("incremental_rss") is not None:
                out.append(r["stages"]["fit"]["incremental_rss"])
    return out, reasons


p6, p6r = values("s1", 10000, "pscale")
p2, p2r = values("s1p2", 10000, "pscale")
wide, wider = values("s1", 50000, "wide")
out = {"s1_10k_reasons": p6r, "s1p2_10k_reasons": p2r, "wide_reasons": wider}
ok = bool(p6) and bool(p2) and len(p6) == len(p6r) and len(p2) == len(p2r)
if p6 and p2:
    m6, m2 = float(np.median(p6)), float(np.median(p2))
    out.update(s1_10k_incremental_mib=m6 / MIB, s1p2_10k_incremental_mib=m2 / MIB, p_ratio=m6 / m2)
    out["p_gate"] = m6 / m2 <= 1.25 or (m6 - m2) <= 20 * MIB
    ok = ok and out["p_gate"]
if p6 and wide:
    limit = 5 * float(np.median(p6)) + 20 * MIB
    out.update(wide_incremental_mib=wide[0] / MIB, wide_limit_mib=limit / MIB)
    out["wide_gate"] = wider == ["completed"] and wide[0] <= limit
    ok = ok and out["wide_gate"]
else:
    ok = False
out["pass"] = ok
for case, n, label in (("s1", 10000, "pscale"), ("s1p2", 10000, "pscale"), ("s1", 50000, "wide")):
    b, _ = values(case, n, label, "base")
    out[f"baseline_{case}_{n}_{label}_incremental_mib"] = [x / MIB for x in b]
print(json.dumps(out, indent=1))
