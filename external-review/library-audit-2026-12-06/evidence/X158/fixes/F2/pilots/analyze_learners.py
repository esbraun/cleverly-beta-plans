"""usage: analyze.py link n file [file...]; pairs with f2p true-g / sieve arms by r."""
import json, sys, glob, numpy as np
from tests.studies import stratified_alternating_law as law
P = "/tmp/claude-0/-home-user/82527caa-359b-5aaf-b864-f549ed39ef20/scratchpad/f2p/"
link, n = sys.argv[1], int(sys.argv[2])
rows = [json.loads(l) for f in sys.argv[3:] for l in open(f)]
ref = {}
for f in glob.glob(P + f"{link}{n}*.jsonl"):
    for l in open(f):
        r = json.loads(l); ref[r["r"]] = r
for r in rows:
    if "trueg" in r:
        ref.setdefault(r["r"], {})["trueg"] = r["trueg"]
truth = law.l2_truths(link)
CELL = {"msm[(intercept)]": "marg int", "msm[a]": "marg a"}
for s in (0, 1, 2):
    CELL[f"msm[(intercept)][V={s}]"] = f"v{s} int"; CELL[f"msm[a][V={s}]"] = f"v{s} a"
cand = rows[0]["cand"]
pair = [r for r in rows if r["r"] in ref and "trueg" in ref[r["r"]]]
sv = [r for r in rows if r["r"] in ref and "hazard" in ref[r["r"]]]
print(f"== {cand} {link} n={n}: R={len(rows)}, paired with true-g R={len(pair)}, with sieve R={len(sv)}; "
      f"median sec/fit {np.median([r['hazard']['sec'] for r in rows]):.1f}; max shift {max(abs(r['hazard']['shift'] or 0) for r in rows):.1e}")
print(f"{'cell':9s} {'cov':>6s} {'SEratio':>13s} {'bias/sd':>7s} | {'trueg cov':>9s} {'ratio':>6s} | {'SE/SE_tg':>8s} {'SD/SD_tg':>8s} | {'sieve SE/SE_tg':>14s} {'SD/SD_tg':>8s} {'cand ratio':>10s} {'sieve ratio':>11s}")
def st(es, t):
    e = np.array([x[0] for x in es]); se = np.array([x[1] for x in es]); R = e.size
    sd = e.std(ddof=1); cov = np.mean(np.abs(e - t) <= 1.96 * se)
    return cov, se.mean() / sd, (e.mean() - t) / sd, se.mean(), sd, R
for k, lab in CELL.items():
    t = truth[k]
    c = st([r["hazard"][k] for r in rows], t)
    line = f"{lab:9s} {c[0]:6.3f} {c[1]:6.3f}({c[1]/np.sqrt(2*(c[5]-1)):.3f}) {c[2]:+7.3f} |"
    if pair:
        g = st([ref[r["r"]]["trueg"][k] for r in pair], t)
        cp = st([r["hazard"][k] for r in pair], t)
        line += f" {g[0]:9.3f} {g[1]:6.3f} | {cp[3]/g[3]:8.3f} {cp[4]/g[4]:8.3f} |"
        sp = [r for r in pair if "hazard" in ref[r["r"]]]
        if sp:
            g2 = st([ref[r["r"]]["trueg"][k] for r in sp], t)
            s2 = st([ref[r["r"]]["hazard"][k] for r in sp], t)
            c2 = st([r["hazard"][k] for r in sp], t)
            line += f" {s2[3]/g2[3]:14.3f} {s2[4]/g2[4]:8.3f} {c2[1]:10.3f} {s2[1]:11.3f}"
    print(line)
z = np.array([[(r["hazard"][k][0] - truth[k]) / r["hazard"][k][1] for k in CELL] for r in rows])
print(f"pooled: cov {np.mean(np.abs(z) <= 1.96):.3f}  sd z {z.std(ddof=1):.3f}")
print("density (mean over fits): 1/g-weighted mean|log ghat/g0| at obs; min ratio at obs (mean, worst); node min (mean, worst); node max (mean, worst)")
for name, rs in ((cand, rows), ("sieve same draws", [ref[r["r"]] for r in sv])):
    if not rs: continue
    for s in ("v0", "v1", "v2"):
        d = [r["derr"][s] for r in rs]
        f = lambda key, agg=np.mean: agg([x[key] for x in d])
        print(f"  {name:16s} {s}: wabslog {f('obs_wmean_abslog'):.3f}  obs_min {f('obs_min'):.3f} ({f('obs_min', np.min):.3f})  "
              f"node_min {f('node_min'):.3f} ({f('node_min', np.min):.3f})  node_max {f('node_max'):.3f} ({f('node_max', np.max):.3f})  node mean|log| {f('node_mean_abslog'):.3f}")
