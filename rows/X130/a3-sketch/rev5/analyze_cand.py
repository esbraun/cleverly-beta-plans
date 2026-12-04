"""Pair probe_c.jsonl (candidates) with probe_b.jsonl (P-ok2 and the diagnosis variants) by draw.
Bias estimates on the full scale: P-ok2's 2000-draw entry bias (0.157 SD) plus the paired difference."""
import json

import numpy as np

SD, TRUTH, OK2_ENTRY = 0.02230, 0.13363, 0.157
b = {r["j"]: r for r in map(json.loads, open("probe_b.jsonl"))}
c = [r for r in map(json.loads, open("probe_c.jsonl")) if r["j"] in b]
c.sort(key=lambda r: r["j"])
print(f"paired draws {len(c)}")
ok2 = np.array([b[r["j"]]["ok2"]["psi"] for r in c])
names = [k for k, v in c[0].items() if isinstance(v, dict)]
for v in ["ok2", "sl_pair", "oracleq_hgb2"] + names:
    src = (lambda r: b[r["j"]][v]) if v in b[c[0]["j"]] else (lambda r: r[v])
    psi = np.array([src(r)["psi"] for r in c]); se = np.array([src(r)["se"] for r in c])
    r2 = np.array([src(r)["r2"] for r in c])
    d = (psi - ok2) / SD; k = len(d)
    sd = psi.std(ddof=1)
    print(f"{v:13s} minus-ok2 {d.mean():+.3f}±{1.96*d.std(ddof=1)/np.sqrt(k):.3f} -> full-scale bias {OK2_ENTRY + d.mean():+.3f}"
          f"  r2 {r2.mean()/SD:+.3f}±{1.96*r2.std(ddof=1)/np.sqrt(k)/SD:.3f}  sd {sd:.4f} meanse {se.mean():.4f}"
          f" ratio {se.mean()/sd:.3f}  cov {np.mean(np.abs(psi-TRUTH) <= 1.959964*se):.3f}"
          f"  rmse_g {np.mean([src(r)['rmse_g'] for r in c]):.4f} secs {np.mean([src(r)['secs'] for r in c]):.1f}")
