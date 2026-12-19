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
  17; bins 40, T 2, R 2, 3 folds; and off T 2 / B 40: ``LTMLE`` at n 300,000 with T 4 B 160, T 4 and
  10 folds, T 2 B 93 and 10 folds, an index cell at T 4 width 60, ``SDR`` at n 200,000 with T 4;
  traced.
- ``rss``: resident-rise checks (``rss_gap.py``) at width 17 and 100, n 20,000 and 100,000, both
  estimators; the B 320 corner; ``LTMLE`` at n 1,000,000 and ``SDR`` at 500,000; unpinned threads.

The sealed cells (:data:`FINAL`) carry ``seal: "final"`` and run in whichever list their cost puts them.

- ``jobs``: cold parallel fits, resident, at jobs 2 and 4 and folds 3 and 10, n 20,000 (width 17
  and 100) and n 100,000 (width 17), both estimators: the worker share.

Costs (:func:`cost`) are the larger of a width part (``SDR`` 220, ``LTMLE`` 120 bytes per unit per
(width + 64), times T / 2) and a refined-bins part (27 bytes per unit, node and counted bin, from
``pilotbig/``), with no R factor and ``SDR`` times 1.5: on the high side of every pilot.  Cells are
tiered by cost apart from their set: above 6 GiB in ``cells-heavy.json`` (one driver alone), 3 to
6 GiB in ``cells-mid.json`` (two drivers).  Exact duplicate fits (one case under two X106 family
labels) run once.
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


def counted(n, B):
    """Roughly the refined bins the density counts for ``B`` declared (None: the default 20)."""
    B = B or 20
    return B * (1.55 if n <= 20000 else 2.1)


def cost(est, n, width, T=2, R=2, folds=3, B=40):
    """The expected traced peak, on the high side of the pilots (design review finding 2).

    A width part (``SDR`` 220, ``LTMLE`` 120 bytes per unit per (width + 64), times T / 2) and a
    refined-bins part of 27 bytes per unit per node per counted bin (``pilotbig/``: 1.64 GiB at
    n 20,000, T 8, B 320).  No R factor: the B 320 pilots read 1,636 and 1,657 MiB at R 1 and 4.
    """
    per = 220 if est == "sdr_mtp" else 120
    width_part = per * n * (width + 64) * (T / 2) * (folds / 3) ** 0.2
    return max(width_part, 27 * n * T * counted(n, B)) * (1.5 if est == "sdr_mtp" else 1.0)


sets = {"rerun": [], "width": [], "scale": [], "rss": []}


def add(which, cell, peak):
    cell["cost"] = round(peak / 2**20, 1)
    sets[which].append(dict(cell, origin=which))


seen = set()
for n in (2000, 5000, 20000, 100000):
    ok = x106_ok(n)
    for index, case in enumerate(json.load(open(os.path.join(H, f"cases-{n}.json")))):
        full = {**DEFAULTS, **case}
        if case["est"] not in ESTS or full["density"] not in ROUTE:
            continue
        if tuple(json.dumps(full.get(k)) for k in FIELDS) not in ok:
            continue
        merged = json.dumps({k: full.get(k) for k in FIELDS}, sort_keys=True)
        if (n, merged) in seen:
            continue  # the same fit under another X106 family label (design review 2, finding 4)
        seen.add((n, merged))
        cell = {k: v for k, v in case.items() if k != "family"}
        cell.update(id=f"r-n{n}-{index:03d}-{case['est']}", n=n, mode="traced", family="ib_rerun",
                    density=ROUTE[full["density"]])
        if full["default"]:
            continue  # the default library: not a table-free fit (design review finding 10)
        add("rerun", cell, cost(case["est"], n, full["P"] + 2 * case["T"] - 1, case["T"], case["R"], case["folds"],
                                full["B"]))

ROUTES = list(itertools.product(ESTS, ("tablefree", "tablefree_index")))
for (est, density), P, B in itertools.product(ROUTES, (27, 57, 97), (20, 40, 93)):
    cell = dict(id=f"w-{est}-{density}-w{P + 3}-B{B}", est=est, density=density, T=2, R=2, folds=3, H=1, B=B,
                P=P, n=20000, mode="traced", family="ib_width")
    add("width", cell, cost(est, 20000, P + 3, B=B))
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
    add("width", cell, cost(est, 20000, 100, shape["T"], shape["R"], shape["folds"], 40))
for (est, density), B in itertools.product(ROUTES, (20, 40, 93)):
    cell = dict(id=f"x-{est}-{density}-w100-B{B}-n5000", est=est, density=density, T=2, R=2, folds=3, H=1,
                B=B, P=97, n=5000, mode="traced", family="ib_width")
    add("width", cell, cost(est, 5000, 100, B=B))

# The bins-heavy corner on both bin designs, including the cells X106's table made infeasible
# (design review finding 4): T 8, 10 folds, B 320 at n 20,000, R 1 and 4.
for (est, density), R in itertools.product(ROUTES, (1, 4)):
    if (est, density) == ("mtp", "tablefree_index"):
        continue  # the X106 rerun cells r-n20000-024 and -027 are these fits
    cell = dict(id=f"c-{est}-{density}-T8-R{R}-F10-B320", est=est, density=density, T=8, R=R, folds=10, H=1,
                B=320, P=2, n=20000, mode="traced", family="ib_corner")
    add("width", cell, cost(est, 20000, 17, 8, R, 10, 320))
# The sealed corner, off the fitted lattice in five counts: T 6, R 3, 5 folds, B 240, n 30,000.
cell = dict(id="c-sdr_mtp-tablefree-T6-R3-F5-B240-n30000", est="sdr_mtp", density="tablefree", T=6, R=3, folds=5,
            H=1, B=240, P=2, n=30000, mode="traced", family="ib_corner")
add("width", cell, cost("sdr_mtp", 30000, 13, 6, 3, 5, 240))
SCALE = [(est, 100000, P) for est in ESTS for P in (14, 57, 97)]
SCALE += [("mtp", 300000, 14), ("sdr_mtp", 300000, 14), ("mtp", 300000, 57), ("sdr_mtp", 500000, 14),
          ("mtp", 1000000, 14)]
for est, n, P in SCALE:
    cell = dict(id=f"s-{est}-tablefree-w{P + 3}-B40-n{n}", est=est, density="tablefree", T=2, R=2, folds=3,
                H=1, B=40, P=P, n=n, mode="traced", family="ib_scale")
    add("scale", cell, cost(est, n, P + 3))
# Large-n shapes off T 2 / B 40 (design review finding 7), each about 5 GiB or less.
# ``SDR`` holds about three times ``LTMLE``'s peak (pilot100k/), so its T 4 cell runs at n 200,000.
for est, density, T, B, folds, P, n in (("mtp", "tablefree", 4, 160, 3, 10, 300000),
                                        ("mtp", "tablefree", 4, 40, 10, 10, 300000),
                                        ("sdr_mtp", "tablefree", 4, 40, 3, 10, 200000),
                                        ("mtp", "tablefree_index", 4, 40, 3, 53, 300000),
                                        ("mtp", "tablefree", 2, 93, 10, 14, 300000)):
    width = P + 2 * T - 1
    cell = dict(id=f"s-{est}-{density}-T{T}-F{folds}-w{width}-B{B}-n{n}", est=est, density=density, T=T, R=2,
                folds=folds, H=1, B=B, P=P, n=n, mode="traced", family="ib_scale")
    add("scale", cell, cost(est, n, width, T, 2, folds, B))
for est, n, P in itertools.product(ESTS, (20000, 100000), (14, 97)):
    cell = dict(id=f"m-{est}-tablefree-w{P + 3}-B40-n{n}-rss", est=est, density="tablefree", T=2, R=2, folds=3,
                H=1, B=40, P=P, n=n, mode="rss", family="ib_rss")
    add("rss", cell, cost(est, n, P + 3))
# Resident checks at the corners (design review finding 8): B 320 on both designs, the two
# largest scale shapes, and one cell with BLAS threads unpinned.
for est, density in ROUTES:
    cell = dict(id=f"m-{est}-{density}-T8-R1-F10-B320-rss", est=est, density=density, T=8, R=1, folds=10, H=1,
                B=320, P=2, n=20000, mode="rss", family="ib_rss")
    add("rss", cell, cost(est, 20000, 17, 8, 1, 10, 320))
for est, n in (("mtp", 1000000), ("sdr_mtp", 500000)):
    cell = dict(id=f"m-{est}-tablefree-w17-B40-n{n}-rss", est=est, density="tablefree", T=2, R=2, folds=3, H=1,
                B=40, P=14, n=n, mode="rss", family="ib_rss")
    add("rss", cell, cost(est, n, 17))
for est in ESTS:
    cell = dict(id=f"m-{est}-tablefree-w100-B40-n20000-rss-threads", est=est, density="tablefree", T=2, R=2,
                folds=3, H=1, B=40, P=97, n=20000, mode="rss", threads="default", family="ib_rss")
    add("rss", cell, cost(est, 20000, 100))
# The worker term (design review finding 1): cold parallel fits, resident, jobs 2 and 4 at 3 and 10
# folds, widths 17 and 100, n 20,000, both estimators.  Each worker holds its fold's fit, so the
# expected resident peak is the parent's plus one fit per worker.
sets["jobs"] = []
# A second n (100,000, width 17) gives fitshare.py's growth constraint two sizes per shape (design
# review 2, finding 1), as X157-F7's 200k linearity cell did.
for est, jobs, folds, (n, P) in itertools.product(ESTS, (2, 4), (3, 10), ((20000, 14), (20000, 97), (100000, 14))):
    tag = f"w{P + 3}" + ("" if n == 20000 else f"-n{n}")
    cell = dict(id=f"j-{est}-tablefree-{tag}-F{folds}-j{jobs}-rss", est=est, density="tablefree", T=2, R=2,
                folds=folds, H=1, B=40, P=P, n=n, mode="rss", jobs=jobs, family="ib_jobs")
    sets["jobs"].append(dict(cell, origin="jobs", cost=round(cost(est, n, P + 3, folds=folds) * (1 + jobs) / 2**20, 1)))

# Sealed final cells (design review finding 3): a corner and a large-n cell, off the fitted lattice,
# held out of every fit and read against it after.  Each carries ``seal: "final"``, which the
# runner records as the cell's set whatever tier it runs in.
FINAL = {"c-sdr_mtp-tablefree-T6-R3-F5-B240-n30000", "s-mtp-tablefree_index-T4-F3-w60-B40-n300000"}
sealed = [c for cells in sets.values() for c in cells if c["id"] in FINAL]
assert {c["id"] for c in sealed} == FINAL
for c in sealed:
    c["seal"] = "final"
twins = {c["id"].replace("tablefree_index", "tablefree") for c in sealed} | {
    c["id"].replace("tablefree", "tablefree_index") for c in sealed if "tablefree_index" not in c["id"]}
# A sealed cell's twin on the other bin design reads the same peak, so it leaves the grid too.
for name in sets:
    sets[name] = [c for c in sets[name] if c["id"] not in twins - FINAL]
# Memory tiers for the runner, by expected peak and apart from the set: above 6 GiB alone ("heavy"),
# 3 to 6 GiB two at a time ("mid"); every other cell in its set's list.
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
