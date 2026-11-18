"""Rev 3.5 M2: cluster_warning rates with the shipped grid and with the thin-stretch factor 3,
using the package helper isolated_dose_clusters(A, min_rows=3) on the same doses.
usage: clus35.py LAW N DRAWS"""
import sys, json
import m2patch
import cleverly.learners.density as dm
from tests import mtp_density_tails_law as law
from tests.studies import canonical_mtp_density_tails as study
from tests.studies.evidence.seeds import stream_seed
L, n, D = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
shipped = dm._refine
hits = {"shipped": 0, "thin3": 0}; diff = []
for d in range(D):
    f = law.draw(L, n, stream_seed(study.STUDY, "rev35_clusters", L, n, d))
    a = law.columns(f)[2]
    res = {}
    for v, r in (("shipped", shipped), ("thin3", m2patch._refine)):
        m2patch.THIN = 3.0; dm._refine = r
        try:
            res[v] = [c.rows for c in dm.isolated_dose_clusters(a, min_rows=3)]
        finally:
            dm._refine = shipped
        hits[v] += bool(res[v])
    if res["shipped"] != res["thin3"]:
        diff.append((d, res["shipped"], res["thin3"]))
print(json.dumps({"law": L, "n": n, "draws": D, "warn": hits, "differ": diff}))
