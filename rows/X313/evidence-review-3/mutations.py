"""Broken refit files against run.py, as shipped and with fix.patch: python mutations.py REFITS"""

import pandas as pd, numpy as np, pathlib, tempfile, sys
import tests.diagnostics.x313_later_code.run as run
from tests.studies import few_cluster_point_estimands as study

C = pd.read_csv(study.STUDY.artifacts / "properties.csv").set_index("cell")
L = run._licensed()
J = set(run._judged())
n = "drtmle_known__equal10_arms__plain__15.200.parquet"
P = pathlib.Path(sys.argv[1]) / n
base = pd.read_parquet(P)
cell = "drtmle_known-plain-ey1__equal10_arms__j15"


def go(x):
    d = pathlib.Path(tempfile.mkdtemp())
    x.to_parquet(d / n)
    try:
        r = pd.DataFrame(run._read_fit(d / n, C, L, J)).set_index("cell")
        return "cells %d, all stand %s, ey1 stands %s" % (len(r), r.stands.all(), r.stands.get(cell))
    except (SystemExit, ValueError) as e:
        return "STOPS: " + str(e)[:120]


print("unchanged", go(base))
print("cell missing", go(base[~base.cell.str.startswith(cell)]))
print("5 draws missing", go(base[~base.replicate.isin(range(150, 155))]))
y = base.copy()
y.loc[y.replicate == 199, "replicate"] = 205
print("draw 199 replaced by draw 205", go(y))
x = base.copy()
a = run._before(P, cell)
m = x.cell.str.startswith(cell + "__")
hit = set(a.index[run._covers(a)][:6])
s = m & x.replicate.isin(hit)
x.loc[s, "estimate"] = x.loc[s, "truth"] + 50 * x.loc[s, "std_error"] * np.where(
    np.arange(s.sum()) % 2, 1, -1
)
print("6 of 100 shown intervals stop covering", go(x))
