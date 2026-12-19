"""J2d rev 9 constants (X106 D copy: optional J2D_CEILING / J2D_CEILED cap). Usage: fit.py OUT.json GRID.jsonl ...  (PYTHONPATH = the J2d worktree's src)

Reads each completed cell's recorded FitCounts (the guard's own) and traced peak.  The count terms
are the guard's ``TERMS``; per family the draw constants are the linear program minimising the sum
of predictions (rev 11c: for the families in J2D_RELATIVE, the sum of prediction / peak, chosen after the
sum objective failed k on the continuous refit) over the fitted cells subject to prediction >= peak and c >= 0 (``c0`` included).

Fitted: completed cells of families im, f10, wide, extra (J 2 only), mtp, msm, hz_* with repeats 1,
no bootstrap, no censoring, n_jobs 1.  Checked, not fitted: censoring, repeats, bootstrap at one
worker (``predicted_bytes`` as the guard computes it), and the ext and variants families (axis
extensions).  For every cell prints MARGIN x prediction / peak, through ``draw_bytes`` and
``predicted_bytes`` with the fitted constants installed, so the path-peak max is included.
"""
import collections, dataclasses, json, sys

import numpy as np
from scipy.optimize import linprog

from cleverly.longitudinal import _memory_guard as G
import os as _os
G.MARGIN = float(_os.environ.get("J2D_MARGIN", G.MARGIN))  # rev 10: 1.35

out, paths = sys.argv[1], sys.argv[2:]
rows = [json.loads(l) for p in paths for l in open(p)]
rows = [r for r in rows if r.get("status") == "ok" and r.get("counts")]
NAMES = ["c0"] + list(G.TERMS)


def counts_of(r):
    c = dict(r["counts"]); c["horizons"] = tuple(c["horizons"])
    if r["est"] == "hz_separable":
        c["family"] = "hazard_separable"
    if r.get("density") in ("index", "classifier") and not c["family"].endswith(r["density"]):  # rev 11d: the density route's family
        c["family"] = c["family"] + "_" + r["density"]
        if r["density"] == "classifier":
            c["bins"] = 0  # the J2d guard's family for a fit with separable arms
    return G.FitCounts(**c)


def fitted(r):
    if r["family"] == "rev10" and r["est"] == "hz_separable":
        return True  # the two-arm separable cells are fitted; the box corners are checked
    return (r["family"] in ("im", "f10", "wide", "mtp", "msm", "hz_point", "hz_back", "hz_path", "hz_policy", "hz_sep", "big", "rev10_big", "rev11", "bins", "bins_low", "dens", "h_width", "h_tpair")
            or (r["family"] == "extra" and r["J"] > 1 and not r["censor"])) and r["repeats"] == 1 and not r["boot"] \
        and not r["censor"] and r["n_jobs"] == 1 and not r.get("default")


def row_terms(c):
    return np.array([1.0] + [8.0 * c.n * term(c) for term in G.TERMS.values()])


by_family = collections.defaultdict(list)
for r in rows:
    c = counts_of(r)
    if fitted(r):
        by_family[c.family].append((c, r["peak"]))
constants = {}
for fam, items in sorted(by_family.items()):
    X = np.array([row_terms(c) for c, _ in items])
    y = np.array([p for _, p in items], dtype=float)
    used = X.any(axis=0)
    scale = X[:, used].max(axis=0)
    # rev 11c (second amendment): families in J2D_RELATIVE minimise the sum of prediction / peak
    weight = 1.0 / y if fam in _os.environ.get("J2D_RELATIVE", "").split(",") else np.ones(len(y))
    # X106 D: J2D_CEILING caps MARGIN x draw at that multiple of the peak on every fitted cell.
    ceiling = float(_os.environ.get("J2D_CEILING", "0"))
    A, b = -(X[:, used] / scale), -y
    if ceiling and fam in _os.environ.get("J2D_CEILED", "").split(","):
        A = np.vstack([A, G.MARGIN * X[:, used] / scale]); b = np.concatenate([b, ceiling * y])
    res = linprog(c=((X[:, used] / scale) * weight[:, None]).sum(axis=0), A_ub=A, b_ub=b,
                  bounds=[(0, None)] * int(used.sum()), method="highs")
    if not res.success:
        sys.exit(f"{fam}: {res.message}")
    coef = np.zeros(len(NAMES)); coef[used] = res.x / scale
    constants[fam] = {name: float(v) for name, v in zip(NAMES, coef) if v > 0}
G.CONSTANTS.clear(); G.CONSTANTS.update(constants)
json.dump(constants, open(out, "w"), indent=1, sort_keys=True)

print("family / fitted / n: cells, min, median, max of MARGIN x draw / peak (fitted cells)")
table = collections.defaultdict(list)
checked = []
for r in rows:
    c = counts_of(r)
    if fitted(r):
        table[(c.family, c.n)].append(G.MARGIN * G.draw_bytes(c) / r["peak"])
    else:
        single = dataclasses.replace(c, jobs=1)
        checked.append((r, c, G.predicted_bytes(single) / r["peak"]))
for (fam, n), ratios in sorted(table.items()):
    a = np.array(ratios)
    print(f"{fam:20} {n:>7} {a.size:>4} {a.min():6.2f} {np.median(a):6.2f} {a.max():6.2f}")
print("\nchecked cells (not fitted): predicted_bytes / peak")
for r, c, ratio in sorted(checked, key=lambda x: x[2]):
    what = " ".join(f"{k}={r[k]}" for k in ("est", "T", "R", "folds", "H", "J", "P", "B", "k", "levels", "censor", "repeats", "boot"))
    print(f"{r['family']:9} {c.family:18} {c.n:>7} {ratio:6.2f}  {what}")
allr = [x for v in table.values() for x in v] + [x[2] for x in checked if not x[0].get("default")]
print(f"\nover every fitted and checked cell (default-library cells apart): min {min(allr):.2f}, max {max(allr):.2f}")
print("\nconstants:", json.dumps(constants, indent=1, sort_keys=True))
