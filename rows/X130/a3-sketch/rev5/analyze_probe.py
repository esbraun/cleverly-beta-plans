"""Summarize probe_b.jsonl: each variant's bias, SE ratio, coverage and mean remainder, in SD units of
P-ok2's recorded entry SD (0.02230), with paired differences against P-ok2."""
import json
import sys

import numpy as np

TRUTH = 0.13363  # L2 ATE at slope 0.5 (core.truth("L2"))
SD = 0.02230     # P-ok2's SD over stage 0's 2000 entry draws
path = sys.argv[1]
recs = [json.loads(x) for x in open(path)]
names = [k for k, v in recs[0].items() if isinstance(v, dict)]
print(f"draws {len(recs)}")
base = np.array([r["ok2"]["psi"] for r in recs])
for v in names:
    psi = np.array([r[v]["psi"] for r in recs]); se = np.array([r[v]["se"] for r in recs])
    r2 = np.array([r[v]["r2"] for r in recs])
    k = len(psi); sd = psi.std(ddof=1)
    bias = (psi.mean() - TRUTH) / SD; hb = 1.96 * sd / np.sqrt(k) / SD
    d = psi - base; hd = 1.96 * d.std(ddof=1) / np.sqrt(k) / SD
    cov = np.mean(np.abs(psi - TRUTH) <= 1.959964 * se)
    resid = psi - TRUTH - r2
    print(f"{v:13s} bias {bias:+.3f}±{hb:.3f}  minus-ok2 {d.mean()/SD:+.3f}±{hd:.3f}  r2 {r2.mean()/SD:+.3f}±{1.96*r2.std(ddof=1)/np.sqrt(k)/SD:.3f}"
          f"  bias-r2 {resid.mean()/SD:+.3f}  sd {sd:.5f} meanse {se.mean():.5f} ratio {se.mean()/sd:.3f} cov {cov:.3f}"
          f"  rmse_g {np.mean([r[v]['rmse_g'] for r in recs]):.4f} rmse_q1 {np.mean([r[v]['rmse_q1'] for r in recs]):.4f}"
          f" rmse_q0 {np.mean([r[v]['rmse_q0'] for r in recs]):.4f} plugin {(np.mean([r[v]['plugin'] for r in recs])-TRUTH)/SD:+.3f}"
          f" secs {np.mean([r[v]['secs'] for r in recs]):.1f}")
