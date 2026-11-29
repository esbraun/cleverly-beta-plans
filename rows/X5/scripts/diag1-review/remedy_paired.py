"""Paired difference wtd - tmle in SE ratio and coverage, with paired bootstrap / McNemar-style SE.

PYTHONPATH=<repo> python remedy_paired.py FILE ARM
"""
import sys, json
import numpy as np
from tests.studies import mediation_static as study
from tests.studies import _mediation_static_law as law
recs = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]; arm = sys.argv[2]
name, n = recs[0]["law"], recs[0]["n"]; tr = study.truths(name); eff = law.effect_names(law.LAWS[name])
rows = {"theta10": [0, 1, 0.], eff[0]: [0, 1, -1.], eff[1]: [1, -1, 0.], eff[2]: [1, 0, -1.]}
rng = np.random.default_rng(9)
def get(v, c):
    P = np.array([r["arms"][arm][v]["psi"] for r in recs]); G = np.array([r["arms"][arm][v]["gram"] for r in recs])
    c = np.array(c); return P @ c, np.sqrt(np.einsum("i,rij,j->r", c, G, c) / (n - 1))
print(f"{name} arm {arm} draws {len(recs)}: wtd - tmle (paired)")
for lab, c in rows.items():
    e0, s0 = get("tmle", c); e1, s1 = get("wtd", c)
    f = lambda i: s1[i].mean() / e1[i].std(ddof=1) - s0[i].mean() / e0[i].std(ddof=1)
    d = f(np.arange(len(e0))); bs = np.std([f(rng.integers(0, len(e0), len(e0))) for _ in range(500)])
    c0 = np.abs(e0 - tr[lab]) <= 1.96 * s0; c1 = np.abs(e1 - tr[lab]) <= 1.96 * s1
    dc = (c1.astype(float) - c0).mean(); se = (c1.astype(float) - c0).std(ddof=1) / np.sqrt(len(c0))
    print(f"  {lab:8s} SE ratio {d:+.3f} ({bs:.3f})  coverage {dc:+.4f} ({se:.4f})")
