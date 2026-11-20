"""Rev 10: the worker term against the concurrent footprint (workers-conc-100k.jsonl).
w(F) and m(F) per family: piecewise linear through the measured folds (F 3, 5, 10 for SDR and IPSI), flat
outside the measured folds; the largest measured value where a family has one fold measured.
Prints MARGIN (m(F) + min(j, F) w(F)) draw / concurrent, with draw the one-worker traced peak.  Usage: workerterm.py"""
import collections, json
import numpy as np
from pathlib import Path
HERE = Path(__file__).parent
MARGIN = 1.35
FAMILY = {"ltmle_eos": "ltmle", "ltmle_surv": "ltmle", "sdr": "sdr", "ipsi": "ipsi", "mtp": "ltmle_continuous",
          "sdr_mtp": "sdr_continuous", "hz_point": "hazard_one_node", "hz_back": "hazard_backward",
          "hz_path": "hazard_paths", "hz_separable": "hazard_separable"}
pts = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 1.0]))
for f in ("workers-100k", "workers-f5-100k", "workers-f10-100k", "workers-conc-100k"):
    rows = [json.loads(l) for l in open(HERE / f"{f}.jsonl")]
    base = {(r["est"], r["T"], r["folds"], r.get("boot", 0)): r["parent_traced"] for r in rows if r["n_jobs"] == 1}
    for r in rows:
        if r["n_jobs"] == 1 or r.get("boot"):
            continue
        b = base[(r["est"], r["T"], r["folds"], 0)]
        p = pts[FAMILY[r["est"]]][r["folds"]]
        p[0] = max(p[0], r["worker_max"] / b); p[1] = max(p[1], r["parent_traced"] / b)
table = {}
for fam, d in sorted(pts.items()):
    F = sorted(d)
    table[fam] = [(f, round(d[f][0], 2), round(d[f][1], 2)) for f in F]
    print(fam, table[fam])
json.dump(table, open(HERE / "worker-share.json", "w"), indent=1)


def term(fam, F, j):
    t = table[fam]
    fs = [x[0] for x in t]
    w = float(np.interp(F, fs, [x[1] for x in t])); m = float(np.interp(F, fs, [x[2] for x in t]))
    return m + min(j, F) * w


print("\nMARGIN (m + min(j, F) w) draw / concurrent footprint")
worst = 9
rows = [json.loads(l) for l in open(HERE / "workers-conc-100k.jsonl")]
base = {(r["est"], r["folds"]): r["parent_traced"] for r in rows if r["n_jobs"] == 1}
for r in rows:
    if r["n_jobs"] == 1:
        continue
    b = base[(r["est"], r["folds"])]
    ratio = MARGIN * term(FAMILY[r["est"]], r["folds"], r["n_jobs"]) * b / r["concurrent"]
    worst = min(worst, ratio)
    print(f"{r['est']:10} F{r['folds']:>2} j{r['n_jobs']}  {ratio:.2f}")
print(f"lowest: {worst:.2f}")
