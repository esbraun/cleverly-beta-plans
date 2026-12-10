"""X151-F5 D6, the clustered-arm run (d5 result, finding A): the cells and the arms.

D6 asks one question: the clustered near-floor stratum of the L-ladder (L0.02_id, L0.03_id) covered
below its unclustered twins in D5. Does a clustered-only term on the factor count, or the twin
label, close it, while every other reading stays where D5 put it? declaration.md states the theory,
the rules and the forecast.

The cells are D5's: the 12 clustered cross-fitted D3 sparse cells (`d5cells.TWIN_STRATUM`), their
12 unclustered twins, and the two clustered controls. Every cell keeps its D5 name, law, estimands
and fit settings (`C=1` learners, cross-fitted, n = 2000), so truths and seeds key on the same
names. Only R and the seed stream differ. R is sized by supported fits in the c_fac < F stratum
(precheck-output.txt, "Sizing").

The arms (`ARMS`): each fit is fitted once at the library's defaults, and the five arms are formed
from that fit by the library's own `with_arm_leverage` under the arm's constants (d6.py):

- A0, the D5 rule: no clustered term. It is the null arm: it may pass ("did not replicate").
- A1, the transfer: allowance + kappa max(0, 1 - c_fac / r_fac). The theory arm, expected to fail.
- A2, the bracket: allowance + kappa.
- A3, the wide bracket: allowance + 4 (A_TOP, the top of D5's b grid, on clustered fits only).
- T, the twin label: A0's interval, labelled where the clustered factor count is under F. Measured,
  not expected selectable (rule 4's outcome-blind cost).

kappa = (z^2 + 1) / 2 at z = z_0.975 (2.4207), the first-order t term (declaration "Theory").

`python d6cells.py` prints the cells with their cost and writes `cells.json`.
"""
from __future__ import annotations

import json
import os
import sys

from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
D5 = os.path.join(HERE, "..", "d5")
sys.path.insert(0, D5)
import d5cells as C5  # noqa: E402

F = 20.0                               # ARM_SUPPORT_FLOOR at the D5 selection; not varied in D6
B = 0.0                                # ARM_LEVERAGE_ALLOWANCE at the D5 selection; not varied in D6
Z = float(norm.ppf(0.975))
KAPPA = (Z * Z + 1.0) / 2.0            # t_{0.975, nu}^2 ~ z^2 (1 + (z^2 + 1) / (2 nu)): the 1/nu term
A_TOP = 4.0                            # the top of D5's pre-declared b grid (d5cells.BS): arm A3's allowance
COST = {"c1_cf": C5.COST["c1_cf"]}     # CPU s a replicate (d5 smoke.md; D6's smoke.md re-measures)

# (name, CLUSTER_ARM_ALLOWANCE, CLUSTER_ARM_TRANSFER, CLUSTER_ARM_LABEL), in selection order
ARMS = (("A0", 0.0, True, False),
        ("A1", KAPPA, True, False),
        ("A2", KAPPA, False, False),
        ("A3", A_TOP, False, False),
        ("T", 0.0, True, True))
ARM_NAMES = tuple(a[0] for a in ARMS)
LABEL_ARM = "T"

STRATUM = C5.TWIN_STRATUM               # the 12 clustered D3 sparse cells
TWINS = tuple(c.replace("_id", "_noid") for c in STRATUM)
CONTROLS_CL = C5.CONTROLS_CL            # iid_equal100 (treatment varies in a cluster), ct_equal100 (constant)
GATED = STRATUM + CONTROLS_CL           # rules 1' and 2' read these, per arm
GROUP = C5.GROUP

# R per cell: the near-floor laws, where the c_fac < F stratum is large, carry 10000; the rest 4000
# (precheck-output.txt, "Sizing": supported and stratum fits per cell at these R)
R_NEAR = 10000
R_REST = 4000
NEAR_LAWS = ("L0.02", "L0.03", "L0.04", "L0.05", "ATT30_0.7", "ATT30_0.8", "ATT30_0.85")
UNIT = 250


def law_of(name):
    """The law a cell draws: its name without the `_id` or `_noid` suffix."""
    for s in ("_noid", "_id"):
        if name.endswith(s):
            return name[: -len(s)]
    return name


def _cell(name):
    c = dict(C5.BY_NAME[name])
    assert c["cross_fit"] and c["kind"] == "c1" and c["phase"] == "A" and not c["report_only"], name
    c["R"] = R_NEAR if law_of(name) in NEAR_LAWS else R_REST
    c["unit"] = UNIT
    c["cost"] = COST["c1_cf"]
    c["gated"] = name in GATED
    return c


NAMES = STRATUM + TWINS + CONTROLS_CL
CELLS = [_cell(n) for n in NAMES]
BY_NAME = {c["name"]: c for c in CELLS}
assert len(CELLS) == 26 and len(BY_NAME) == 26
assert all(n in C5.BY_NAME for n in TWINS)
assert all(set(BY_NAME[s]["estimands"]) <= set(BY_NAME[t]["estimands"]) for s, t in zip(STRATUM, TWINS))

# rule 3, the per-law twin comparison: every (law, estimand) a stratum cell carries; 34 pairs
TWIN_FAMILY = tuple((law_of(s), est) for s in STRATUM for est in BY_NAME[s]["estimands"])
assert len(TWIN_FAMILY) == 34, len(TWIN_FAMILY)


if __name__ == "__main__":
    tot = 0.0
    for c in CELLS:
        h = c["R"] * c["cost"] / 3600
        tot += h
        print(f"{c['name']:16s} {c['family']:10s} R {c['R']:6d} id {int(c['id'])} gated {int(c['gated'])} "
              f"{','.join(c['estimands']):18s} {h:5.2f} CPU-h")
    print(f"{len(CELLS)} cells, {sum(c['R'] for c in CELLS)} fits, {tot:.1f} CPU-h at {COST['c1_cf']} s a fit; "
          f"twin family {len(TWIN_FAMILY)} pairs; kappa {KAPPA:.4f}")
    with open(os.path.join(HERE, "cells.json"), "w") as fh:
        json.dump(CELLS, fh, indent=1)
