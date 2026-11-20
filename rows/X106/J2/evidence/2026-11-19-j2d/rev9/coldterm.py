"""Rev 11: the worker term from the cold footprint (coldworkers.jsonl).

children <= min(j, F) w(F) draw + j WORKER + HELPER (loky starts all j workers), parent <= m(F) draw, with draw the one-worker traced
peak of the same case and n, WORKER = 240 MiB (a started worker's idle RSS, 213 to 238 measured) and
HELPER = 64 MiB (loky's two helper processes, 14 + 39 measured).  w(F) and m(F) per family are the
largest over n and j of the rows' minimal values; then MARGIN (m draw + min(j, F) (w draw + WORKER) +
HELPER) over the adjusted footprint (max(parent part, parent traced) + children part) is printed for
every row.  Writes worker-share.json.  Usage: coldterm.py"""
import collections, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
MARGIN, WORKER, HELPER = 1.35, 240 * 2**20, 64 * 2**20
FAMILY = {"ltmle_eos": "ltmle", "ltmle_surv": "ltmle", "sdr": "sdr", "ipsi": "ipsi", "mtp": "ltmle_continuous", "sdr_mtp": "sdr_continuous",
          "hz_point": "hazard_one_node", "hz_back": "hazard_backward", "hz_path": "hazard_paths", "hz_separable": "hazard_separable"}
fitrows = [json.loads(l) for l in open(HERE / "coldworkers.jsonl")]  # w and m come from the rev 11 rows only
# rev 11d: the density-route families take w and m from their own 20k rows (coldworkers-d.jsonl); the 5k rows check.
if (HERE / "coldworkers-d.jsonl").exists():
    fitrows += [r for r in map(json.loads, open(HERE / "coldworkers-d.jsonl")) if r["n"] == 20000]


def fam_of(c):
    fam = FAMILY[c["est"]]
    return fam + "_" + c["density"] if c.get("density") in ("index", "classifier") else fam

rows = fitrows + [json.loads(l) for f in ("coldworkers-b.jsonl", "coldworkers-c.jsonl") if (HERE / f).exists() for l in open(HERE / f)]
rows += [r for r in map(json.loads, open(HERE / "coldworkers-d.jsonl")) if r["n"] != 20000] if (HERE / "coldworkers-d.jsonl").exists() else []
base = {(r["case"], r["n"]): r["parent_traced"] for r in rows if r["n_jobs"] == 1}
pts = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 1.0]))
for r in fitrows:
    c = json.loads(r["case"])
    if r["n_jobs"] == 1 or c.get("boot"):
        continue
    d = base[(r["case"], r["n"])]; k = min(r["n_jobs"], c["folds"])
    p = pts[fam_of(c)][c["folds"]]
    p[0] = max(p[0], (r["children_part"] - r["n_jobs"] * WORKER - HELPER) / (k * d))
    p[1] = max(p[1], max(r["parent_part"], r["parent_traced"]) / d)
# The warm rows (rev 9 and 10: a worker's RSS above its idle RSS, the parent's traced peak, at 100k) give
# the working share directly; at each measured fold the larger of the cold and warm figures is taken.
WARM = dict(FAMILY, ltmle_surv="ltmle")
for f in ("workers-100k", "workers-f5-100k", "workers-f10-100k", "workers-conc-100k"):
    warm = [json.loads(l) for l in open(HERE / f"{f}.jsonl")]
    wb = {(r["est"], r["T"], r["folds"], r.get("boot", 0)): r["parent_traced"] for r in warm if r["n_jobs"] == 1}
    for r in warm:
        if r["n_jobs"] == 1 or r.get("boot"):
            continue
        b = wb[(r["est"], r["T"], r["folds"], 0)]
        p = pts[WARM[r["est"]]][r["folds"]]
        p[0] = max(p[0], r["worker_max"] / b); p[1] = max(p[1], r["parent_traced"] / b)
table = {fam: [(F, round(max(v[0], 0.0) + 0.005, 2), round(v[1] + 0.005, 2)) for F, v in sorted(d.items())] for fam, d in sorted(pts.items())}
# Only SDR and IPSI were measured at four folds and grow with F; every other family takes its largest w
# and m over the measured folds, flat in F.
for fam in list(table):
    if fam not in ("sdr", "ipsi"):
        t = table[fam]
        table[fam] = [(max(x[0] for x in t), max(x[1] for x in t), max(x[2] for x in t))]
json.dump(dict(worker_bytes=WORKER, helper_bytes=HELPER, share=table), open(HERE / "worker-share.json", "w"), indent=1)
for fam, t in table.items():
    print(f"{fam:18} (F, w, m): {t}")


def wm(fam, F):
    t = table[fam]; fs = [x[0] for x in t]
    if len(t) > 1 and F > fs[-1]:  # beyond the last measured fold: the last segment's slope
        (f0, w0, m0), (f1, w1, m1) = t[-2], t[-1]
        top_w, top_m = max(x[1] for x in t), max(x[2] for x in t)  # never below the largest measured
        return (max(top_w, w1 + (w1 - w0) * (F - f1) / (f1 - f0)),
                max(top_m, m1 + (m1 - m0) * (F - f1) / (f1 - f0)))
    return float(np.interp(F, fs, [x[1] for x in t])), float(np.interp(F, fs, [x[2] for x in t]))


print("\nMARGIN (m draw + min(j, F) (w draw + WORKER) + HELPER) / adjusted cold footprint")
low = 9
for r in rows:
    c = json.loads(r["case"])
    if r["n_jobs"] == 1:
        continue
    d = base[(r["case"], r["n"])]; fam = fam_of(c)
    if c.get("boot"):
        k = min(r["n_jobs"], c["boot"])  # parallel replicates: draw + panel each, not measured panel here: draw only
        pred = MARGIN * (d + k * d + r["n_jobs"] * WORKER + HELPER)
    else:
        w, m = wm(fam, c["folds"]); k = min(r["n_jobs"], c["folds"])
        pred = MARGIN * (m * d + k * w * d + r["n_jobs"] * WORKER + HELPER)
    ratio = pred / r["adjusted"]; low = min(low, ratio)
    label = f"{c.get('density', 'binned')} B{c['B']}" if c["est"] in ("mtp", "sdr_mtp") else ""  # rev 11e: route and B
    print(f"{c['est']:12} {label:16} F{c['folds']:>2} boot{c.get('boot', 0)} n{r['n']:>6} j{r['n_jobs']}  {ratio:.2f}")
print(f"lowest: {low:.2f}")
