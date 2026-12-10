"""X151-F5 D5, the fresh selection and validation run (plan rev 5.2, section 6b.5): the cells.

Three phases:

- phase A, `C=1` (plan 6b.5 "Cells"): the 43 D3 phase A cells with D3's fit settings
  (`d3cells.c1_cells`), and the 17 new cells, R = 2000 each, D2's learners
  (`LogisticRegression(C=1)`), n = 2000, the library's default bounds.
- phase SL, runnable with phase A (plan 6b.6): the residual cell S0.01_4 under the default
  SuperLearner (R = 600, report-only) and the pre-pilot extension at lo 0.015 and 0.02 (R = 10
  each; declaration.md "Readings": every F of the grid has 1.5 F under 39, so the extension
  always runs).
- phase B, after the selection: the SuperLearner calibration cell, k = 30 no id at the lo that
  `calibration.json` records (written by `d5_select.py calibration`, committed; RUN_B pins that
  commit), R = 600, ATE and EY1.

Names: a D5 cell keeps its D3 name when it is a D3 cell. The new in-sample twins carry an `IS_`
prefix, so that no new cell name ends in `_noid` by accident of the twin test's name matching.
Two ATT controls draw a law that a D3 cell already draws (ATT30_0.9_noid is L0.02_noid's law,
ATT6_0.9_noid is mix6_noid's); their names differ, so their seeds and draws do
(declaration.md "Readings").

`python d5cells.py` prints the cells with their cost and writes `cells.json`.
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
D3 = os.path.join(HERE, "..", "d3")
sys.path.insert(0, D3)
import d3cells as C3  # noqa: E402

N, J, M = C3.N, C3.J, C3.M
BIN, BIN_ATT, WEIGHTED, ARM3 = C3.BIN, C3.BIN_ATT, C3.WEIGHTED, C3.ARM3
BS = (0, 1, 2, 3, 4)                 # the allowance grid b
FS = (10, 15, 20, 25)                # the floor grid F, on c_lab

# CPU seconds a replicate (smoke.md "Timing"); balances shards and prices the phases
COST = {"c1_cf": 0.22, "c1_is": 0.14, "sl": 158.0}


def _cell(name, family, law, *, ident, estimands, R=2000, cross_fit=True, kind="c1", phase="A", unit=250,
          learner="c1", report_only=False, d3=False):
    ck = ("c1_cf" if cross_fit else "c1_is") if kind == "c1" else "sl"
    return {"name": name, "family": family, "law": law, "id": ident, "estimands": list(estimands), "R": R,
            "cross_fit": cross_fit, "kind": kind, "phase": phase, "n_bootstrap": 0, "unit": unit,
            "learner": learner, "cost": COST[ck], "report_only": report_only, "d3": d3}


def _mix(k, hi, lo):
    return C3._mix(k, hi, lo)


def _weighted(lo):
    return {"type": "weighted", "k": 30, "hi": 0.9, "lo": lo, "sig": 0.5, "fac": 1.5}


def _smooth(gmin, b, mirror):
    return {"type": "smooth", "gmin": gmin, "b": b, "mirror": mirror}


def d3_cells():
    """The 43 D3 phase A cells, with D3's settings (cross-fitted except W, W0.16, A3, A3_0.12)."""
    out = []
    for c in C3.c1_cells():
        out.append(_cell(c["name"], c["family"], c["law"], ident=c["id"], estimands=c["estimands"],
                         cross_fit=c["cross_fit"], d3=True))
    return out


def new_cells():
    """The 17 new `C=1` cells of plan 6b.5."""
    C = [
        # weighted and in-sample (eight)
        _cell("W_cf", "weighted", _weighted(0.05), ident=False, estimands=WEIGHTED, report_only=True),
        _cell("W_w1", "weighted", _mix(30, 0.9, 0.05), ident=False, estimands=WEIGHTED, cross_fit=False),
    ]
    for lo in (0.02, 0.03, 0.08, 0.10):
        C.append(_cell(f"W{lo}", "weighted", _weighted(lo), ident=False, estimands=WEIGHTED, cross_fit=False))
    for lo in (0.02, 0.05):
        C.append(_cell(f"IS_L{lo}_noid", "ladder in sample", _mix(30, 0.9, lo), ident=False, estimands=BIN_ATT,
                       cross_fit=False))
    # in-sample top rung (two)
    C.append(_cell("IS_S0.03_3", "smooth in sample", _smooth(0.03, 3, False), ident=False, estimands=BIN_ATT,
                   cross_fit=False))
    C.append(_cell("IS_iid_equal100_noid", "control in sample", {"type": "d2", "d2": "iid_equal100"}, ident=False,
                   estimands=BIN_ATT, cross_fit=False))
    # ATT controls (six)
    C.append(_cell("ATT30_0.9_noid", "ATT control", _mix(30, 0.9, 0.02), ident=False, estimands=BIN_ATT))
    C.append(_cell("ATT6_0.9_noid", "ATT control", _mix(6, 0.9, 0.02), ident=False, estimands=BIN_ATT))
    for hi in (0.7, 0.85):
        C.append(_cell(f"ATT15_{hi}_noid", "ATT control", _mix(15, hi, 0.02), ident=False, estimands=BIN_ATT))
    for gmin, b in ((0.015, 3), (0.02, 4)):
        C.append(_cell(f"SATT{gmin}_{b}", "ATT control", _smooth(gmin, b, True), ident=False, estimands=BIN_ATT))
    # unclustered control (one)
    C.append(_cell("iid_equal100_noid", "control", {"type": "d2", "d2": "iid_equal100"}, ident=False,
                   estimands=BIN_ATT))
    return C


def sl_cells(calibration_lo=None):
    C = [_cell("SL_S0.01_4", "SL residual", _smooth(0.01, 4, False), ident=False, estimands=BIN_ATT, R=600,
               kind="sl", phase="SL", unit=10, learner="default", report_only=True)]
    for lo in (0.015, 0.02):
        C.append(_cell(f"SLpre_L{lo}_noid", "SL pre-pilot", _mix(30, 0.9, lo), ident=False,
                       estimands=("ate", "ey1"), R=10, kind="sl", phase="SL", unit=10, learner="default",
                       report_only=True))
    if calibration_lo is not None:
        C.append(_cell("SLcal_noid", "SL calibration", _mix(30, 0.9, calibration_lo), ident=False,
                       estimands=("ate", "ey1"), R=600, kind="sl", phase="B", unit=10, learner="default",
                       report_only=True))
    return C


def calibration_lo():
    """lo of the calibration cell, from calibration.json (`d5_select.py calibration`), or None."""
    path = os.path.join(HERE, "calibration.json")
    if not os.path.exists(path):
        return None
    with open(path) as fh:
        return float(json.load(fh)["lo"])


D3CELLS = d3_cells()
NEW = new_cells()
C1 = D3CELLS + NEW
SL = sl_cells(calibration_lo())
CELLS = C1 + SL
BY_NAME = {c["name"]: c for c in CELLS}
assert len(D3CELLS) == 43 and len(NEW) == 17 and len(BY_NAME) == len(CELLS)
DISPLAY = C3.DISPLAY
GROUP = C3.GROUP
CONTROLS_CL = ("iid_equal100", "ct_equal100")          # the clustered controls: always gated
CONTROLS_3A = ("iid_equal100", "iid_equal100_noid", "ct_equal100")   # rule 3' (a)
# rule 3' (a)'s laws: a law's share pools its cells; the laws are averaged with equal weight
LAWS_3A = (("iid_equal100", "iid_equal100_noid"), ("ct_equal100",))
assert sorted(c for law in LAWS_3A for c in law) == sorted(CONTROLS_3A)
assert all(len({BY_NAME[c]["law"]["d2"] for c in law}) == 1 for law in LAWS_3A)
CONTROL_3B = "iid_equal100_noid"                       # rule 3' (b)
# the twin test's stratum laws: the 12 clustered D3 sparse cells (not the controls)
TWIN_STRATUM = tuple(c["name"] for c in D3CELLS if c["id"] and c["name"] not in CONTROLS_CL)
assert len(TWIN_STRATUM) == 12, TWIN_STRATUM

# Routing (plan 6b.4, 6b.5; declaration "The rules", Routing). A cross-fitted reading is routed when
# both the first percentile of its factor count and that of its label count, on the true bounded g,
# are at least ROUTE_MIN: the factor count bounds the multiplier, the label count the df cap. On
# the ATT and the ATC the label reads the pooled count (D5), which can fall far below the factor
# count where treatment is rare; routing on the factor alone would leave the df cap D5 changes
# unread by rules 1' and 2' (design review F-1).
ROUTE_MIN = 400.0


def routed(name, p1_fac, p1_lab):
    """True when the cross-fitted reading of cell `name` is routed: min(p1 t_c_fac, p1 t_c_lab) >=
    ROUTE_MIN, never for a clustered control or a report-only cell. A NaN count never routes."""
    cell = BY_NAME[name]
    return bool(p1_fac >= ROUTE_MIN and p1_lab >= ROUTE_MIN) and name not in CONTROLS_CL and not cell["report_only"]


if __name__ == "__main__":
    tot = 0.0
    for c in CELLS:
        h = c["R"] * c["cost"] / 3600; tot += h
        print(f"{c['phase']:3s} {c['name']:22s} {c['family']:18s} R {c['R']:5d} cf {int(c['cross_fit'])} "
              f"id {int(c['id'])} ro {int(c['report_only'])} {','.join(c['estimands']):45s} {h:5.2f} CPU-h")
    for ph in ("A", "SL", "B"):
        cs = [c for c in CELLS if c["phase"] == ph]
        print(f"phase {ph}: {len(cs)} cells, {sum(c['R'] for c in cs)} fits, "
              f"{sum(c['R'] * c['cost'] for c in cs) / 3600:.1f} CPU-h")
    print(f"C=1 cells {len(C1)} ({len(D3CELLS)} D3 + {len(NEW)} new), cell-estimands "
          f"{sum(len(c['estimands']) for c in C1)}; total {tot:.1f} CPU-h (phase B priced only once calibration.json exists)")
    with open(os.path.join(HERE, "cells.json"), "w") as fh:
        json.dump(CELLS, fh, indent=1)
