"""Write the cell lists of X142 part I-b (plans rows/X142/remaining/I/b/design.md).

Every cell runs MTP ``LTMLE`` (``mtp``) or ``SDR`` (``sdr_mtp``) with the table-free treatment
learner: ``density="tablefree"`` (``PooledHazardLogistic()``, bin indicators) or
``"tablefree_index"`` (``PooledHazardLogistic(bin_design="index")``), see ``cases_ext.py``.

Sets (``cells-SET.json``):

- ``rerun``: every ``mtp``/``sdr_mtp`` case of the X106 part D refit with an X106 record
  (``../../H/cases-{2000,5000,20000,100000}.json``), its binned cases as ``tablefree`` and its index
  cases as ``tablefree_index``; traced.
- ``width``: part H's width grid on the two table-free routes: width 30, 60, 100 at bins 20, 40,
  93 (n 20,000, T 2, R 2, 3 folds), the T = 4 pair (width 17 and 60), the off-shape width-100
  cells (folds 1 and 10, R 1 and 4, T 8) and an n 5,000 slice; traced.
- ``scale``: the sizes the learner exists for: n 100,000 at width 17, 60, 100; n 300,000 at width
  17 (both estimators) and 60 (``LTMLE``); ``SDR`` at n 500,000 and ``LTMLE`` at n 1,000,000, width
  17; bins 40, T 2, R 2, 3 folds; traced.
- ``rss``: resident-rise checks (``rss_gap.py``) at width 17 and 100, n 20,000 and 100,000, both
  estimators, ``tablefree``.

``final`` holds the sealed cells (:data:`FINAL`), out of every fit and read against it after.

Costs come from the pilots (``pilot/``, ``pilot100k/``): about 220 bytes per unit per (width + 64)
at T 2, R 2 for ``SDR`` (``LTMLE`` about half), scaled by T / 2 and sqrt(R / 2).  A cell expected
above 3 GiB runs in ``mid`` (two drivers), above 6 GiB in ``heavy`` (one driver alone).
"""
import itertools
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
H = os.path.join(os.path.dirname(os.path.dirname(HERE)), "H")
DEFAULTS = dict(J=1, P=2, censor=False, repeats=1, boot=0, n_jobs=1, B=None, k=0, levels=2, surv=False,
                default=False, outcome="glm", density="binned", sim=False)
FIELDS = sorted(set(DEFAULTS) | {"est", "T", "R", "folds", "H"})
ROUTE = {"binned": "tablefree", "index": "tablefree_index"}
ESTS = ("mtp", "sdr_mtp")


def x106_ok(n):
    out = set()
    for line in open(os.path.join(H, f"x106-grid-{n}.jsonl")):
        row = json.loads(line)
        if row.get("peak") and row.get("status") == "ok":
            out.add(tuple(json.dumps(row.get(k, DEFAULTS.get(k))) for k in FIELDS))
    return out


def cost(est, n, width, T=2, R=2, folds=3):
    per = 220 if est == "sdr_mtp" else 120
    return per * n * (width + 64) * (T / 2) * (R / 2) ** 0.5 * (folds / 3) ** 0.2


sets = {"rerun": [], "width": [], "scale": [], "rss": []}


def add(which, cell, peak):
    cell["cost"] = round(peak / 2**20, 1)
    sets[which].append(dict(cell, origin=which))


for n in (2000, 5000, 20000, 100000):
    ok = x106_ok(n)
    for index, case in enumerate(json.load(open(os.path.join(H, f"cases-{n}.json")))):
        full = {**DEFAULTS, **case}
        if case["est"] not in ESTS or full["density"] not in ROUTE:
            continue
        if tuple(json.dumps(full.get(k)) for k in FIELDS) not in ok:
            continue
        cell = {k: v for k, v in case.items() if k != "family"}
        cell.update(id=f"r-n{n}-{index:03d}-{case['est']}", n=n, mode="traced", family="ib_rerun",
                    density=ROUTE[full["density"]])
        add("rerun", cell, cost(case["est"], n, full["P"] + 2 * case["T"] - 1, case["T"], case["R"], case["folds"]))

ROUTES = list(itertools.product(ESTS, ("tablefree", "tablefree_index")))
for (est, density), P, B in itertools.product(ROUTES, (27, 57, 97), (20, 40, 93)):
    cell = dict(id=f"w-{est}-{density}-w{P + 3}-B{B}", est=est, density=density, T=2, R=2, folds=3, H=1, B=B,
                P=P, n=20000, mode="traced", family="ib_width")
    add("width", cell, cost(est, 20000, P + 3))
for (est, density), (T, P) in itertools.product(ROUTES, ((4, 53), (4, 10), (2, 14))):
    width = P + (7 if T == 4 else 3)
    cell = dict(id=f"t-{est}-{density}-T{T}-w{width}-B40", est=est, density=density, T=T, R=2, folds=3, H=1,
                B=40, P=P, n=20000, mode="traced", family="ib_width")
    add("width", cell, cost(est, 20000, width, T))
for (est, density), (tag, extra) in itertools.product(ROUTES, (
        ("F1", dict(folds=1)), ("F10", dict(folds=10)), ("R1", dict(R=1)), ("R4", dict(R=4)),
        ("T8", dict(T=8, P=85)))):
    shape = dict(T=2, R=2, folds=3, P=97)
    shape.update(extra)
    cell = dict(id=f"x-{est}-{density}-w100-B40-{tag}", est=est, density=density, H=1, B=40, n=20000,
                mode="traced", family="ib_width", **shape)
    add("width", cell, cost(est, 20000, 100, shape["T"], shape["R"], shape["folds"]))
for (est, density), B in itertools.product(ROUTES, (20, 40, 93)):
    cell = dict(id=f"x-{est}-{density}-w100-B{B}-n5000", est=est, density=density, T=2, R=2, folds=3, H=1,
                B=B, P=97, n=5000, mode="traced", family="ib_width")
    add("width", cell, cost(est, 5000, 100))

SCALE = [(est, 100000, P) for est in ESTS for P in (14, 57, 97)]
SCALE += [("mtp", 300000, 14), ("sdr_mtp", 300000, 14), ("mtp", 300000, 57), ("sdr_mtp", 500000, 14),
          ("mtp", 1000000, 14)]
for est, n, P in SCALE:
    cell = dict(id=f"s-{est}-tablefree-w{P + 3}-B40-n{n}", est=est, density="tablefree", T=2, R=2, folds=3,
                H=1, B=40, P=P, n=n, mode="traced", family="ib_scale")
    add("scale", cell, cost(est, n, P + 3))
for est, n, P in itertools.product(ESTS, (20000, 100000), (14, 97)):
    cell = dict(id=f"m-{est}-tablefree-w{P + 3}-B40-n{n}-rss", est=est, density="tablefree", T=2, R=2, folds=3,
                H=1, B=40, P=P, n=n, mode="rss", family="ib_rss")
    add("rss", cell, cost(est, n, P + 3))

# Sealed final cells: held out of every fit, read against it after.
FINAL = {"x-sdr_mtp-tablefree-w100-B93-n5000", "x-mtp-tablefree_index-w100-B40-R4",
         "s-mtp-tablefree-w60-B40-n300000"}
sets["final"] = []
for which in [w for w in sets if w != "final"]:
    sets["final"] += [c for c in sets[which] if c["id"] in FINAL]
    sets[which][:] = [c for c in sets[which] if c["id"] not in FINAL]
assert {c["id"] for c in sets["final"]} == FINAL
# Memory tiers for the runner: above 6 GiB alone, 3 to 6 GiB two at a time ("mid").
everything = [c for cells in sets.values() for c in cells]
heavy = [c for c in everything if c["cost"] > 6 * 1024]
mid = [c for c in everything if 3 * 1024 < c["cost"] <= 6 * 1024]
for name in list(sets):
    sets[name] = [c for c in sets[name] if c["cost"] <= 3 * 1024]
for name, cells in list(sets.items()) + [("heavy", heavy), ("mid", mid)]:
    assert len({c["id"] for c in cells}) == len(cells), name
    with open(os.path.join(HERE, f"cells-{name}.json"), "w") as fh:
        json.dump(cells, fh, indent=1)
    print(name, len(cells), "cells; largest expected peak",
          round(max((c["cost"] for c in cells), default=0) / 1024, 2), "GiB")
