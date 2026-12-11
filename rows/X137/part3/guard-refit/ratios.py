"""MARGIN x draw / peak per family and n for a constants file over a fit input (fit.py's table).

Usage (PYTHONPATH = candidate src): ratios.py CONSTANTS.json INPUT.jsonl [family ...]
"""
import collections, dataclasses, json, sys

import numpy as np

from cleverly.longitudinal import _memory_guard as G

G.MARGIN = 1.35
const, path, wanted = sys.argv[1], sys.argv[2], sys.argv[3:]
G.CONSTANTS.clear(); G.CONSTANTS.update(json.load(open(const)))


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
    return (r["family"] in ("im", "f10", "wide", "mtp", "msm", "hz_point", "hz_back", "hz_path", "hz_policy", "hz_sep", "big", "rev10_big", "rev11", "bins", "bins_low", "dens")
            or (r["family"] == "extra" and r["J"] > 1 and not r["censor"])) and r["repeats"] == 1 and not r["boot"] \
        and not r["censor"] and r["n_jobs"] == 1 and not r.get("default")



rows = [json.loads(l) for l in open(path)]
rows = [r for r in rows if r.get("status") == "ok" and r.get("counts")]
table = collections.defaultdict(list)
for r in rows:
    c = counts_of(r)
    if fitted(r) and (not wanted or c.family in wanted):
        table[(c.family, c.n)].append(G.MARGIN * G.draw_bytes(c) / r["peak"])
for (fam, n), v in sorted(table.items()):
    a = np.array(v)
    print(f"{fam:28} {n:>7} {a.size:>4} {a.min():6.2f} {np.median(a):6.2f} {a.max():6.2f}")
