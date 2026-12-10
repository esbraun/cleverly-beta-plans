"""X151-F5 D7, the ATT/ATC floor run (X151-F15): the cells and the candidates.

D7 asks one question: what is the smallest floor F_att on the pooled ATT/ATC label count
c_lab = (n_t + S_c)^2 / (n_t + Q_c) at which a cross-fitted ATT's corrected interval meets E4
(0.935 per cell, 0.95 pooled) in every band above it? The registered study's design review found
the ATT band [F, 2F) at F = 20 covering 0.932 (X151-F15). declaration.md states the theory, the
rules and the forecast.

The cells are D5's (`../d5/d5cells.py`): every cross-fitted unclustered cell whose ATT has mass in
c_lab [20, 80) in D5 (precheck.py, "Cells"), gated; and reported cells: SATT0.01_3 (X151-F16, the
steep tail: it covers 0.924 at c_lab 40-60, which no candidate reaches), the in-sample ATT
(IS_L0.02_noid, IS_S0.03_3; F_is = 160 applies, no candidate moves them) and the clustered controls
(the clustered ATT is experimental on every estimand, X151-F4). Every cell keeps its D5 name, law,
estimands and fit settings (`C=1`, n = 2000), so truths and seeds key on the same names. Only R
and the seed stream differ.

The candidates (`CANDIDATES`): each fit is fitted once at the library's defaults (A2, b = 0,
F = 20, F_is = 160, ATT_ARM_FLOOR provisional at 40), and each candidate's ATT label is formed by
calling the library's own `with_arm_leverage` again with `ATT_ARM_FLOOR` set to the candidate
(d7.py). The interval never depends on the floor; only the label does.

`python d7cells.py` prints the cells with their cost and writes `cells.json`.
"""

from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
D5 = os.path.join(HERE, "..", "d5")
sys.path.insert(0, D5)
import d5cells as C5

F = 20.0  # ARM_SUPPORT_FLOOR (D5); not varied
F_IS = 160.0  # ARM_SUPPORT_FLOOR_IN_SAMPLE (D5); not varied
B = 0.0  # ARM_LEVERAGE_ALLOWANCE (D5); not varied
ATT_PROVISIONAL = 40.0  # ATT_ARM_FLOOR at the pinned library commit (= 2F)
CANDIDATES = (
    20.0,
    24.0,
    28.0,
    32.0,
    40.0,
)  # in selection order: the smallest that passes
TREATED = ("att", "atc")
COST = {
    "c1_cf": C5.COST["c1_cf"],
    "c1_is": C5.COST["c1_is"],
}  # CPU s a replicate (D5 smoke.md)
UNIT = 400

# gated: the cross-fitted unclustered cells whose ATT has D5 mass in c_lab [20, 80). R per cell
# is BASE_R times its weight. The weights put replicates where the boundary band and the ATT15
# residual are (declaration.md "Forecast"): SATT0.02_4 holds 0.85 of its ATT in c_lab [20, 40),
# mix6 and ATT6 about 0.17, and the two ATT15 laws carry the ATT15 residual. BASE_R is the
# project's R rule (precheck.py --size): the smallest multiple of 400 from which the family pass
# at the plausible true candidate stays >= 0.95 over the grid.
GATED_W = {
    "mix6_noid": 1.5,
    "ATT6_0.9_noid": 1.5,
    "SATT0.02_4": 2.5,
    "SATT0.02_3": 1.0,
    "SATT0.03_3": 1.0,
    "SATT0.015_3": 1.0,
    "ATT30_0.9_noid": 1.0,
    "ATT15_0.85_noid": 2.0,
    "ATT15_0.8_noid": 2.0,
    "L0.01_noid": 1.0,
    "L0.02_noid": 1.0,
    "L0.03_noid": 1.0,
}
BASE_R = 2400
GATED_R = {k: round(BASE_R * w) for k, w in GATED_W.items()}
# reported, never gated
REPORTED_R = {
    "SATT0.01_3": 4000,
    "IS_L0.02_noid": 2000,
    "IS_S0.03_3": 2000,
    "iid_equal100": 2000,
}


def _cell(name, R, gated):
    c = dict(C5.BY_NAME[name])
    assert c["kind"] == "c1" and c["phase"] == "A" and not c["report_only"], name
    assert set(TREATED) & set(c["estimands"]), name
    if gated:
        assert c["cross_fit"] and not c["id"], name
    assert R % UNIT == 0, name
    c["R"] = R
    c["unit"] = UNIT
    c["cost"] = COST["c1_cf" if c["cross_fit"] else "c1_is"]
    c["gated"] = gated
    return c


CELLS = [_cell(n, r, True) for n, r in GATED_R.items()] + [
    _cell(n, r, False) for n, r in REPORTED_R.items()
]
BY_NAME = {c["name"]: c for c in CELLS}
GATED = tuple(GATED_R)
assert len(BY_NAME) == len(CELLS) == 16


if __name__ == "__main__":
    tot = 0.0
    for c in CELLS:
        h = c["R"] * c["cost"] / 3600
        tot += h
        print(
            f"{c['name']:16s} {c['family']:18s} R {c['R']:6d} cf {int(c['cross_fit'])} id {int(c['id'])} "
            f"gated {int(c['gated'])} {h:5.2f} CPU-h"
        )
    print(
        f"{len(CELLS)} cells, {sum(c['R'] for c in CELLS)} fits, {tot:.1f} CPU-h; candidates {CANDIDATES}"
    )
    with open(os.path.join(HERE, "cells.json"), "w") as fh:
        json.dump(CELLS, fh, indent=1)
