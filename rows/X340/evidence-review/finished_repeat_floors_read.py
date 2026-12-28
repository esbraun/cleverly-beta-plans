"""The registered coverage verdict of the three raised keys at 39 equal clusters.  python finished_repeat_floors_read.py DIR"""
import glob, sys; sys.path[:0] = ["src", "."]
import pandas as pd
from tests.studies import few_cluster_moments as fm, few_cluster_sequential as q
d = pd.concat([pd.read_parquet(f) for f in glob.glob(sys.argv[1] + "/*.parquet")]).sort_values("i")
for (n, f), g in d.groupby(["design", "family"]):
    assert g.i.tolist() == list(range(len(g)))
    print(n, f, "newly withheld %.4f" % (~g.shown & ~g.old_withheld).mean(), "plug-in %.4f" % g.hit.mean())
    for look in q.LOOKS[:3]:
        hits = int(g.covered[:look].sum()); row = {f"hits__{fm.POSITIVE_ARM}": hits}
        b = q.coverage_bound(row, look, q.Z_FAIL); fails = look >= q.FIRST_FAIL_LOOK and q._fails("G1", b.toward_fail)
        print("  look", look, "coverage %.4f, upper end at z 3.29 %.4f" % (b.point, b.toward_fail), "FAIL" if fails else "open")
