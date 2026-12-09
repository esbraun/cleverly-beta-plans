"""Write routed.json: the routed set of the floor rule (plan section 6 item 5, rule 5), fixed before the run.

It executes `probes/oc_floor2.py` up to its part A printout (the pre-run Monte Carlo of the bounding
counts, generator seed 20261210, deterministic) and applies the plan's rule: a cell-estimand is routed
when the first percentile of its kappa is at least 450. The two controls are routed on every estimand.
Display names are mapped to the library's estimand keys (`d3cells.DISPLAY`).

  python make_routed.py          # rewrites routed.json; the committed file is the declaration
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import d3cells as C  # noqa: E402

SRC = os.path.join(HERE, "..", "probes", "oc_floor2.py")


def main():
    with open(SRC) as fh:
        text = fh.read()
    head = text[: text.index('print("A. Bounding counts')]
    ns = {"__name__": "oc_floor2_partA", "__file__": SRC}
    old = sys.argv; sys.argv = [SRC]
    try:
        exec(compile(head, SRC, "exec"), ns)
    finally:
        sys.argv = old
    key = {v: k for k, v in C.DISPLAY.items()}
    routed, gated, p1 = [], [], {}
    for cell, es in ns["cells"].items():
        for disp, k in es.items():
            q1 = float(np.percentile(k, 1))
            est = key[disp]
            p1[f"{cell}:{est}"] = round(q1, 1)
            (routed if q1 >= 450 else gated).append([cell, est])
    for c in C.C1:
        if c["family"] == "control":
            routed += [[c["name"], e] for e in c["estimands"]]
    declared = {(c["name"], e) for c in C.C1 for e in c["estimands"]}
    listed = {tuple(x) for x in routed + gated}
    assert listed == declared, (sorted(declared - listed), sorted(listed - declared))
    out = {"rule": "kappa p1 >= 450 under probes/oc_floor2.py part A (seed 20261210); controls on every estimand",
           "routed": sorted(routed), "gated": sorted(gated), "p1": p1}
    with open(os.path.join(HERE, "routed.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"cells {len(C.C1)}, cell-estimands {len(listed)}: routed {len(routed)} "
          f"({len(routed) - 8} by the rule + 8 control), gated {len(gated)}")


if __name__ == "__main__":
    main()
