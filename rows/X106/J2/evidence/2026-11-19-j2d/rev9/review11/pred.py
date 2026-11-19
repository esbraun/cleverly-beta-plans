import json, numpy as np
E = "/home/user/cleverly-beta-plans/rows/X106/J2/evidence/2026-11-19-j2d/rev9/"
ws = json.load(open(E + "worker-share.json")); W, Hh = ws["worker_bytes"], ws["helper_bytes"]; tab = ws["share"]
def wm(fam, F):
    t = tab[fam]; fs = [x[0] for x in t]
    if len(t) > 1 and F > fs[-1]:
        (f0, w0, m0), (f1, w1, m1) = t[-2], t[-1]
        return (max(max(x[1] for x in t), w1 + (w1 - w0) * (F - f1) / (f1 - f0)), max(max(x[2] for x in t), m1 + (m1 - m0) * (F - f1) / (f1 - f0)))
    return float(np.interp(F, fs, [x[1] for x in t])), float(np.interp(F, fs, [x[2] for x in t]))
rows = [json.loads(l) for l in open("/tmp/claude-0/scratch/review11/cold.jsonl")]
base = {(r["case"], r["n"]): r["parent_traced"] for r in rows if r["n_jobs"] == 1 and r["status"] == "ok"}
for r in rows:
    if r["n_jobs"] == 1 or r["status"] != "ok": continue
    c = r["counts"]; fam = c["family"]; F = c["folds"]; j = r["n_jobs"]; w, m = wm(fam, F); k = min(j, F)
    for label, d in (("model", r["draw"]), ("traced", base[(r["case"], r["n"])])):
        pred = 1.35 * (m * d + k * (w * d + W) + Hh)
        print(f"{json.loads(r['case'])['est']:10} F{F:>2} n{r['n']:>6} j{j} fam={fam:16} w={w:.2f} m={m:.2f} draw[{label}]={d/2**20:6.1f}MiB  pred={pred/2**20:7.1f}  adj={r['adjusted']/2**20:7.1f}  ratio={pred/r['adjusted']:.2f}  workers_started={len(r['idle_children'])-2}")
