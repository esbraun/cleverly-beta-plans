"""Write the cell lists of X142 part H (plans rows/X142/remaining/plan.md, Part H).

Sets (``cells-SET.json``):

- ``rerun``: every continuous binned and index-only case of the X106 part D refit
  (``../cases-{2000,5000,20000,100000}.json``, the 751 with an X106 record) on current main, traced. Their X106
  peaks (``../x106-grid-N.jsonl``) set the cost and whether a cell is heavy.
- ``width``: MTP ``LTMLE`` and ``SDR`` on the binned and index-only routes at width 30, 60 and
  100 (``P`` 27, 57, 97 at two nodes: width = P + 3) and bins 20, 40, 93; T 2, R 2, 3 folds,
  n 20,000, traced (36 cells).
- ``tpair``: the T rule. Width 60 and 17 at T 4 (``P`` 53 and 10: width = P + 7) and width 17 at
  T 2 (``P`` 14), bins 40, the same four routes (12 cells). Width 60 at T 2, B 40 is in ``width``.
  The rule, fixed before the run, per family (each of the four routes decides its own term):
  the term is ``TpB`` if the T 4 rise (peak at width 60 less peak at width 17) is more than 1.5
  times the T 2 rise, else ``pB``. Each rise is divided by its cells' counted bins first, so
  the rule compares rises per counted bin.
- ``allow``: learner-allowance cells at width 60 and 100, bins 40 and 93, traced and resident:
  the default library (``default=True``; traced at n 500, resident at n 500 and 2,000) and the main-terms ``GLM``
  (``default="glm"``) at n 5,000 and 20,000.

``final`` holds six sealed cells (:data:`FINAL`), out of every fit and read against it after.
``width`` also holds the off-shape cells of the design review (folds 1 and 10, R 1 and 4, T 8,
and n 5,000).

Cells whose expected traced peak is above :data:`HEAVY` bytes go to ``cells-heavy.json``, which
runs on one driver alone so that two of them never share the machine's memory; those expected
at 3 to 6 GiB go to ``cells-mid.json`` instead, which runs on two drivers.
"""
import itertools
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
UP = os.path.dirname(HERE)
HEAVY = 3 * 2**30
DEFAULTS = dict(J=1, P=2, censor=False, repeats=1, boot=0, n_jobs=1, B=None, k=0, levels=2, surv=False,
                default=False, outcome="glm", density="binned", sim=False)
FIELDS = sorted(set(DEFAULTS) | {"est", "T", "R", "folds", "H"})


def x106_peaks(n):
    out = {}
    for line in open(os.path.join(UP, f"x106-grid-{n}.jsonl")):
        row = json.loads(line)
        out[tuple(json.dumps(row.get(k, DEFAULTS.get(k))) for k in FIELDS)] = row
    return out


def width_peak(n, B, P, T, folds):
    """A rough traced peak for a new cell, from the width-100 pilot (2.35 GiB at n 20,000, B 93, P 97)."""
    return 2.35 * 2**30 * (n / 20000) * (B * (B + P + 2 * T)) / (93 * (93 + 97 + 4)) * (folds / 3) ** 0.3


heavy, sets = [], {"rerun": [], "width": [], "tpair": [], "allow": []}


def add(which, cell, peak):
    cell["cost"] = round(peak / 2**20, 1)
    (heavy if peak > HEAVY else sets[which]).append(dict(cell, origin=which))


for n in (2000, 5000, 20000, 100000):
    peaks = x106_peaks(n)
    for index, case in enumerate(json.load(open(os.path.join(UP, f"cases-{n}.json")))):
        full = {**DEFAULTS, **case}
        row = peaks.get(tuple(json.dumps(full.get(k)) for k in FIELDS))
        if not (row and row.get("peak") and row.get("status") == "ok"):
            continue  # not fitted in X106: refused there, killed, or never run
        peak = float(row["peak"])
        cell = {k: v for k, v in case.items() if k != "family"}
        cell.update(id=f"r-n{n}-{index:03d}-{case['est']}", n=n, mode="traced", family=case.get("family", "x106"))
        add("rerun", cell, peak)

ROUTES = [("mtp", "binned"), ("sdr_mtp", "binned"), ("mtp", "index"), ("sdr_mtp", "index")]
for (est, density), P, B in itertools.product(ROUTES, (27, 57, 97), (20, 40, 93)):
    cell = dict(id=f"w-{est}-{density}-w{P + 3}-B{B}", est=est, density=density, T=2, R=2, folds=3, H=1, B=B,
                P=P, n=20000, mode="traced", family="h_width")
    add("width", cell, width_peak(20000, B, P, 2, 3))
for (est, density), (T, P) in itertools.product(ROUTES, ((4, 53), (4, 10), (2, 14))):
    width = P + (7 if T == 4 else 3)
    cell = dict(id=f"t-{est}-{density}-T{T}-w{width}-B40", est=est, density=density, T=T, R=2, folds=3, H=1,
                B=40, P=P, n=20000, mode="traced", family="h_tpair")
    add("tpair", cell, width_peak(20000, 40, P, T, 3))
# The default library under tracemalloc did not finish one n 2,000, width 60, B 40 cell in 50
# minutes (pilot of 2026-12-18), so its traced cells run at n 500 and its resident cells (no
# tracemalloc) at n 500 and 2,000.
# The width term off the n 20,000, R 2, 3-fold shape (X142 H design review, finding 4): width
# 100, B 40 at folds 1 and 10, at R 1 and 4, and at T 8 (P 85: width = P + 2T - 1); and an
# n 5,000 slice at width 100, B 20, 40, 93.
for (est, density), (tag, extra) in itertools.product(ROUTES, (
        ("F1", dict(folds=1)), ("F10", dict(folds=10)), ("R1", dict(R=1)), ("R4", dict(R=4)),
        ("T8", dict(T=8, P=85)))):
    shape = dict(T=2, R=2, folds=3, P=97)
    shape.update(extra)
    cell = dict(id=f"x-{est}-{density}-w100-B40-{tag}", est=est, density=density, H=1, B=40, n=20000,
                mode="traced", family="h_width", **shape)
    add("width", cell, width_peak(20000, 40, shape["P"], shape["T"], shape["folds"]) * shape["R"] / 2)
for (est, density), B in itertools.product(ROUTES, (20, 40, 93)):
    cell = dict(id=f"x-{est}-{density}-w100-B{B}-n5000", est=est, density=density, T=2, R=2, folds=3, H=1,
                B=B, P=97, n=5000, mode="traced", family="h_width")
    add("width", cell, width_peak(5000, B, 97, 2, 3))
for est, P, B in itertools.product(("mtp", "sdr_mtp"), (57, 97), (40, 93)):
    for n, mode in ((500, "traced"), (500, "rss"), (2000, "rss")):
        cell = dict(id=f"a-lib-{est}-w{P + 3}-B{B}-n{n}-{mode}", est=est, T=2, R=2, folds=3, H=1, B=B, P=P,
                    n=n, mode=mode, default=True, family="h_allow_lib")
        add("allow", cell, width_peak(n, B, P, 2, 3) * 3)
# GLM cells hold about 4.5 design copies (glm/allowance.jsonl), so their peak is costed, on the
# high side, at 0.5 GiB plus 20 bytes per n x counted bins x (counted bins + width) cell, with
# counted bins about 1.55 B; every n 20,000 GLM cell runs in ``heavy``. At n 20,000 the declared B is 85, not 93: 93 counts 144 bins
# there, past GLM_RANGE's 140; 85 counts about 132.
def glm_peak(n, B, P):
    counted = 1.55 * B
    return 0.5 * 2**30 + 20 * n * counted * (counted + P + 3)


for est, P, B, mode in itertools.product(("mtp", "sdr_mtp"), (57, 97), (40, 93), ("traced", "rss")):
    for n in (5000, 20000):
        B_n = 85 if (n == 20000 and B == 93) else B
        cell = dict(id=f"a-glm-{est}-w{P + 3}-B{B_n}-n{n}-{mode}", est=est, T=2, R=2, folds=3, H=1, B=B_n, P=P,
                    n=n, mode=mode, default="glm", family="h_allow_glm")
        add("allow", cell, glm_peak(n, B_n, P) if n == 5000 else max(glm_peak(n, B_n, P), HEAVY + 1))

# Sealed final cells (design review finding 6): held out of every fit, read against it after.
FINAL = {"a-lib-mtp-w60-B93-n2000-rss", "a-lib-sdr_mtp-w100-B40-n500-traced", "a-glm-sdr_mtp-w60-B40-n5000-traced",
         "a-glm-mtp-w60-B40-n5000-rss", "x-sdr_mtp-binned-w100-B93-n5000", "x-mtp-index-w100-B40-R4"}
sets["final"] = []
for which in list(sets) + ["heavy"]:
    pool = heavy if which == "heavy" else sets[which]
    if which != "final":
        sets["final"] += [c for c in pool if c["id"] in FINAL]
        pool[:] = [c for c in pool if c["id"] not in FINAL]
assert {c["id"] for c in sets["final"]} == FINAL, sorted(FINAL - {c["id"] for c in sets["final"]})
# Two memory tiers for the runner: above 6 GiB alone, 3 to 6 GiB two at a time ("mid").
mid = [c for c in heavy if c["cost"] <= 6 * 1024]
heavy = [c for c in heavy if c["cost"] > 6 * 1024]
for name, cells in list(sets.items()) + [("heavy", heavy), ("mid", mid)]:
    assert len({c["id"] for c in cells}) == len(cells), name
    with open(os.path.join(HERE, f"cells-{name}.json"), "w") as fh:
        json.dump(cells, fh, indent=1)
    print(name, len(cells), "cells; largest expected peak", round(max(c["cost"] for c in cells) / 1024, 2), "GiB")
