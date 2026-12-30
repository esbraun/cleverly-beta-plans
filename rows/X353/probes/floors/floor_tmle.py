"""few-cluster-floor-tmle, the in-sample LTMLE cells: every draw with an arm where no row, or every row, has the event.

Its share by count, and on those draws the standard error with the former term and with the new one.
    PYTHONPATH=src:. python floor_tmle.py"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
import warnings; warnings.simplefilter("ignore")
import numpy as np
from tests.studies import few_cluster_floor_tmle as F
from tests.studies import few_cluster_floor_tmle_properties as P

keys = [k for k in P.keys() if k[3] == "ltmle_in_sample"]
found = {}
for k in keys:
    frame = P._draw(k)
    names = {c.upper(): c for c in frame.columns}
    a, y = (frame[names[c]].to_numpy() for c in ("A", "Y"))
    flat = any(np.unique(y[a == arm]).size == 1 for arm in np.unique(a))
    s = found.setdefault(k[:2], [0, []]); s[0] += 1
    if flat:
        s[1].append(k)
for (law, j), (n, flat) in found.items():
    if not flat:
        continue
    out = []
    for k in flat[:60]:
        try:
            e = F.fit_ltmle_estimate(P._draw(k))
        except Exception as error:
            out.append(type(error).__name__); continue
        moved = e.node is not None and e.node.node_variance > e.node.decision_variance
        out.append(f"{e.inference}{' moved' if moved and e.supplies_inference else ''}")
    print(law, j, "draws", n, "flat arm", len(flat), {x: out.count(x) for x in sorted(set(out))}, flush=True)
print("cells without one:", sum(not f for _, f in found.values()), "of", len(found))
