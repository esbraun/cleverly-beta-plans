"""X151-F5 development study D3: the cells (plan rev 4.1, section 6).

Named `d3cells.py`, apart from D2's `cells.py`, which `d2.py` imports for the two control cells.

Three blocks, by phase:

- phase A, `C=1` (the floor-selection cells, plan section 6 item 1): 43 cells, R = 2000 each,
  D2's learners (`LogisticRegression(C=1)`), n = 2000, the library's default bounds. Cell names
  follow `probes/oc_floor2.py`, whose part A froze the routed set (`routed.json`).
- phase A, `boot` (the bootstrap pilot, item 3): `TMLE(n_bootstrap=200)`, in-sample and
  cross-fitted, on k = 30 lo 0.02 with and without `id` and on mix6 without `id`, R = 600 each.
- phase A-SL and B, `sl` (the default SuperLearner block, item 2; decision E2): the count
  pre-pilot (k = 30 lo 0.03, 0.04, 0.05, 0.07, no id, R = 10 each), mix6 no id at R = 300
  (report-only), and the detector cell (phase B: k = 30 no id at the lo `detector.json` records,
  R = 600).

`python d3cells.py` prints the cells with their cost and writes `cells.json`.
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
N = 2000
J, M = 100, 20                      # 100 clusters of 20 rows (D2's equal100 design)
BIN = ("ate", "ey1", "ey0")
BIN_ATT = ("ate", "ey1", "ey0", "att")
WEIGHTED = ("ey0", "ey1", "ate")    # T06's estimands without rr and or (not read by the floor rule)
ARM3 = ("ey[0.0]", "ey[1.0]", "ey[2.0]", "ate[1.0 vs 0.0]", "ate[2.0 vs 0.0]")
CANDIDATES = (60, 80, 100, 120, 150)
EXTENDED = (200, 300)

# CPU seconds a replicate, measured on the smoke machine (4 cores, 4 jobs; smoke.md "Timing"); balances shards
COST = {"c1_cf": 0.24, "c1_is": 0.16, "boot_is": 4.7, "boot_cf": 29.0, "sl": 155.0}


def _cell(name, family, law, *, ident, estimands, R=2000, cross_fit=True, kind="c1", phase="A",
          n_bootstrap=0, unit=250, learner="c1"):
    ck = ("c1_cf" if cross_fit else "c1_is") if kind == "c1" else \
         ("boot_cf" if cross_fit else "boot_is") if kind == "boot" else "sl"
    return {"name": name, "family": family, "law": law, "id": ident, "estimands": list(estimands), "R": R,
            "cross_fit": cross_fit, "kind": kind, "phase": phase, "n_bootstrap": n_bootstrap, "unit": unit,
            "learner": learner, "cost": COST[ck]}


def _mix(k, hi, lo):
    return {"type": "mix", "k": k, "hi": hi, "lo": lo}


def c1_cells():
    C = []
    for lo in (0.01, 0.02, 0.03, 0.04, 0.05, 0.07, 0.10, 0.12):
        C.append(_cell(f"L{lo}_id", "ladder", _mix(30, 0.9, lo), ident=True, estimands=BIN))
        C.append(_cell(f"L{lo}_noid", "ladder", _mix(30, 0.9, lo), ident=False, estimands=BIN_ATT))
    C.append(_cell("mix6_id", "mix", _mix(6, 0.9, 0.02), ident=True, estimands=("ate",)))
    C.append(_cell("mix6_noid", "mix", _mix(6, 0.9, 0.02), ident=False, estimands=BIN_ATT))
    for k, hi, ids in ((30, 0.85, (True, False)), (30, 0.8, (True, False)), (30, 0.7, (True, False)),
                       (15, 0.8, (False,)), (30, 0.6, (False,))):
        for ident in ids:
            C.append(_cell(f"ATT{k}_{hi}_{'id' if ident else 'noid'}", "ATT ladder", _mix(k, hi, 0.02),
                           ident=ident, estimands=BIN if ident else BIN_ATT))
    for gmin, b in ((0.01, 2), (0.01, 4), (0.02, 2), (0.02, 3), (0.02, 4), (0.03, 3), (0.04, 4)):
        C.append(_cell(f"S{gmin}_{b}", "smooth", {"type": "smooth", "gmin": gmin, "b": b, "mirror": False},
                       ident=False, estimands=BIN_ATT))
    for gmin, b in ((0.01, 3), (0.02, 2), (0.02, 3), (0.03, 3)):
        C.append(_cell(f"SATT{gmin}_{b}", "mirror", {"type": "smooth", "gmin": gmin, "b": b, "mirror": True},
                       ident=False, estimands=BIN_ATT))
    for name, lo in (("W", 0.05), ("W0.16", 0.16)):
        C.append(_cell(name, "weighted", {"type": "weighted", "k": 30, "hi": 0.9, "lo": lo, "sig": 0.5, "fac": 1.5},
                       ident=False, estimands=WEIGHTED, cross_fit=False))
    for name, plow in (("A3", 0.03), ("A3_0.12", 0.12)):
        C.append(_cell(name, "3-arm", {"type": "arm3", "k": 30, "p_low": plow, "p_high": 0.2, "shift": 0.3},
                       ident=False, estimands=ARM3, cross_fit=False))
    C.append(_cell("iid_equal100", "control", {"type": "d2", "d2": "iid_equal100"}, ident=True, estimands=BIN_ATT))
    C.append(_cell("ct_equal100", "control", {"type": "d2", "d2": "ct_equal100"}, ident=True, estimands=BIN_ATT))
    return C


def boot_cells():
    C = []
    for tag, cf, unit in (("is", False, 50), ("cf", True, 25)):
        for base, law, ident in (("L0.02_id", _mix(30, 0.9, 0.02), True), ("L0.02_noid", _mix(30, 0.9, 0.02), False),
                                 ("mix6_noid", _mix(6, 0.9, 0.02), False)):
            est = ("ate", "ey1") if ident else ("ate", "ey1", "att")
            C.append(_cell(f"BOOT{tag}_{base}", "bootstrap pilot", law, ident=ident, estimands=est, R=600,
                           cross_fit=cf, kind="boot", n_bootstrap=200, unit=unit))
    return C


def sl_cells(detector_lo=None):
    C = [_cell(f"SLpre_L{lo}_noid", "SL pre-pilot", _mix(30, 0.9, lo), ident=False, estimands=("ate", "ey1"),
               R=10, kind="sl", phase="A-SL", unit=10, learner="default") for lo in (0.03, 0.04, 0.05, 0.07)]
    C.append(_cell("SL_mix6_noid", "SL report", _mix(6, 0.9, 0.02), ident=False, estimands=BIN_ATT, R=300,
                   kind="sl", phase="A-SL", unit=10, learner="default"))
    if detector_lo is not None:
        C.append(_cell("SLdet_noid", "SL detector", _mix(30, 0.9, detector_lo), ident=False, estimands=("ate", "ey1"),
                       R=600, kind="sl", phase="B", unit=10, learner="default"))
    return C


def detector_lo():
    """lo of the detector cell, from detector.json (written by `d3_select.py detector`), or None."""
    path = os.path.join(HERE, "detector.json")
    if not os.path.exists(path):
        return None
    with open(path) as fh:
        return float(json.load(fh)["lo"])


C1 = c1_cells()
BOOT = boot_cells()
SL = sl_cells(detector_lo())
CELLS = C1 + BOOT + SL
BY_NAME = {c["name"]: c for c in CELLS}
# the floor rule's estimand display names (oc_floor2.py) for the library keys
DISPLAY = {"ate": "ATE", "ey1": "EY1", "ey0": "EY0", "att": "ATT", "ey[0.0]": "EY[0]", "ey[1.0]": "EY[1]",
           "ey[2.0]": "EY[2]", "ate[1.0 vs 0.0]": "ATE[1v0]", "ate[2.0 vs 0.0]": "ATE[2v0]"}
GROUP = {"ate": "contrast", "ate[1.0 vs 0.0]": "contrast", "ate[2.0 vs 0.0]": "contrast",
         "ey1": "arm mean", "ey0": "arm mean", "ey[0.0]": "arm mean", "ey[1.0]": "arm mean", "ey[2.0]": "arm mean",
         "att": "ATT"}


if __name__ == "__main__":
    tot = 0.0
    for c in CELLS:
        h = c["R"] * c["cost"] / 3600; tot += h
        print(f"{c['phase']:5s} {c['name']:22s} {c['family']:16s} R {c['R']:5d} cf {int(c['cross_fit'])} "
              f"id {int(c['id'])} {','.join(c['estimands']):45s} {h:5.2f} CPU-h")
    for ph in ("A", "A-SL", "B"):
        cs = [c for c in CELLS if c["phase"] == ph]
        print(f"phase {ph}: {len(cs)} cells, {sum(c['R'] for c in cs)} fits, "
              f"{sum(c['R'] * c['cost'] for c in cs) / 3600:.1f} CPU-h")
    print(f"C=1 cells {len(C1)}, cell-estimands {sum(len(c['estimands']) for c in C1)}; total {tot:.1f} CPU-h")
    with open(os.path.join(HERE, "cells.json"), "w") as fh:
        json.dump(CELLS, fh, indent=1)
