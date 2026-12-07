"""X151-F1 D2: the 61 cells of plan rev 5.1 section 4, their designs, laws, estimands, R and floors.

D1's 57 cells (`../d1/cells.py`, laws and parameters unchanged) and four added: `re+_equal100`,
`ctk36_equal40`, `ctk12_equal40` and `iid_mix30`; R as plan section 4 "R" sizes it.
`python cells.py` prints the table and writes `cells.json` beside this file. The seven candidates
are `rules.CANDIDATES`.

Floors: every estimand reads the floor the library reports for it (`estimand_floor` at cleverly
`7fec4e78`): stacked TMLE ATE 9, arm means and ATT 15 (`POINT_ESTIMAND_FLOORS`); cross-fitted LTMLE
contrast 4, regimen means 9; JK1 cells the default point floor 10 (section 6). `FLOORS` below
records the expected values; `d1.py` stores the library's per replicate and the smoke checks they
agree.
"""
from __future__ import annotations

import json
import os

# ---------------------------------------------------------------- law parameters (section 4)
TAU = 0.8          # S1's `re` outcome random intercept SD (logit scale)
# `re+`: outcome random intercept b0 ~ N(0, tau0^2) and a cluster random treatment slope
# b1 = lam * b0 + N(0, tau1^2), set in the smoke so the ATE and EY1 curve ICC lies in [0.2, 0.3]
# (declaration.md, "Smoke": an independent slope tops out near an ATE curve ICC of 0.18).
RE_PLUS = {"tau0": 1.8, "tau1": 3.0, "lam": -2.0}
# `ct`: cluster treatment A_g ~ Bernoulli(expit(CT_ALPHA * V_g)), V_g ~ N(0, 1) a covariate,
# outcome logit + CT_BETA * V_g + b_g with b_g ~ N(0, TAU^2). `ct+`: the same with b_g SD CT_PLUS.
# LTMLE `re+`: a logit-scale cluster offset b0 + b1 * A1 on the last outcome, b0 ~ N(0, tau0^2),
# b1 = lam * b0 + N(0, tau1^2), set in the smoke so the contrast and always-mean curve ICC lies in
# [0.2, 0.3] (design review 1, finding 4; the floor study's latents cannot reach it).
LTMLE_RE_PLUS = {"tau0": 5.0, "tau1": 6.0, "lam": -3.0}
CT_ALPHA, CT_BETA = 0.8, 0.5
CT_PLUS = {"tau0": 1.5}
# `cv`: row-level treatment, propensity logit + CV_GAMMA * V_g, outcome logit + CT_BETA * V_g.
CV_GAMMA = 1.0
# `cvp`: row-level treatment, propensity logit + o_g, o_g ~ N(0, CVP_SD^2) (recorded as covariate v).
CVP_SD = 1.0
MIX = (6, 0.9, 0.02)   # mix6: 6 of 100 clusters at propensity 0.9, the rest 0.02
MIX30 = (30, 0.9, 0.02)  # mix30: 30 of 100 clusters at 0.9 (X151-F5's probe law)
ATT_CONC = (0.8, 0.1)  # att concentration: propensity in the giant, elsewhere

N = 2000
POINT_ESTIMANDS = ("ate", "ey1", "ey0")
ATT_ESTIMANDS = ("ate", "ey1", "ey0", "att")
LTMLE_ESTIMANDS = ("ate_regimen[always vs never]", "ey_regimen[always]", "ey_regimen[never]")
FLOORS = {"ate": 9, "ey1": 15, "ey0": 15, "att": 15,
          "ate_regimen[always vs never]": 4, "ey_regimen[always]": 9, "ey_regimen[never]": 9}
JK1_FLOOR = 10

FIXED_DESIGNS = ("giant0.1", "giant0.3", "giant0.5", "giant0.7", "giant0.9", "fewlarge", "tenlarge",
                 "equal100", "equal201", "slack10", "floor9", "floor10")
RANDOM_DESIGNS = ("geom_J20", "geom_J50", "lnorm1_J20", "lnorm1_J30", "lnorm1_J50", "lnorm1.5_J50",
                  "pois20_J100", "unif2_18_J10")


def _cell(law, design, *, kind="point", estimands=POINT_ESTIMANDS, R=2000, name=None, extra=None):
    random = design in RANDOM_DESIGNS or design in ("lnorm1_J60",)
    return {"name": name or f"{law}_{design}", "kind": kind, "law": law, "design": design,
            "estimands": list(estimands), "R": R, "random_size": random, **(extra or {})}


def build_cells():
    C = []
    # iid: 12 fixed point designs, 8 random, mix6 (21)
    C += [_cell("iid", d) for d in FIXED_DESIGNS]
    C += [_cell("iid", d) for d in RANDOM_DESIGNS]
    C += [_cell("mix6", "equal100", estimands=ATT_ESTIMANDS, name="iid_mix6")]
    C += [_cell("mix30", "equal100", estimands=ATT_ESTIMANDS, name="iid_mix30")]          # D2
    # re (7)
    C += [_cell("re", d) for d in ("giant0.3", "giant0.5", "fewlarge", "tenlarge", "equal100", "lnorm1_J30", "geom_J50")]
    # re+ (2)
    C += [_cell("re+", d) for d in ("fewlarge", "giant0.3", "equal100")]                   # D2: equal100
    # ct (5), ct+ (3): treatment per cluster, ATT read too
    C += [_cell("ct", d, estimands=ATT_ESTIMANDS) for d in ("equal100", "equal40", "fewlarge", "lnorm1_J30", "geom_J50")]
    C += [_cell("ct+", d, estimands=ATT_ESTIMANDS) for d in ("fewlarge", "giant0.3", "lnorm1_J30")]
    # cv (2) and cvp (1)
    C += [_cell("cv", d) for d in ("equal100", "fewlarge")]
    C += [_cell("cvp", "equal12x15")]
    # ctk (4): exactly k treated clusters, complete cluster randomisation, ct's outcome law
    C += [_cell(f"ctk{k}", d, estimands=ATT_ESTIMANDS, name=f"ctk{k}_{d}")
          for k, d in ((4, "equal40"), (6, "equal40"), (20, "equal40"), (6, "equal100"),
                       (36, "equal40"), (12, "equal40"))]                                    # D2: 36, 12
    # weighted: iid (2), re (1)
    C += [_cell("iid", "equal100", name="iid_w10_equal100", extra={"weights": "w10"}),
          _cell("iid", "lnorm1.5_J50", name="iid_invN_lnorm1.5_J50", extra={"weights": "invN"}),
          _cell("re", "equal100", name="re_w10_equal100", extra={"weights": "w10"})]
    # att concentration (1)
    C += [_cell("attc", "giant0.3", estimands=ATT_ESTIMANDS, name="iid_attc_giant0.3")]
    # LTMLE cross-fitted on two nodes (6): iid = no latent, re = the floor study's scaled latent,
    # re+ = a logit-scale cluster offset (LTMLE_RE_PLUS; declaration "Readings")
    C += [_cell(f"ltmle_{law}", d, kind="ltmle", estimands=LTMLE_ESTIMANDS)
          for law, d in (("iid", "giant0.5"), ("re", "giant0.5"), ("iid", "lnorm1_J30"), ("re", "lnorm1_J30"),
                         ("iid", "ltmle5"), ("re+", "ltmle5"))]
    # JK1 replicate weights, PSU = cluster (2)
    C += [_cell("jk1_iid", d, kind="jk1") for d in ("psu_giant0.5", "lnorm1_J60")]
    # R (plan rev 5.1 section 4 "R"): D1's (4,000 on the 22 calibration cells, 12,000 on fewlarge
    # re+, 2,000 elsewhere), the three new calibration cells at 4,000, and four raised cells
    r4000 = {"iid_giant0.1", "iid_giant0.3", "iid_fewlarge", "iid_tenlarge", "iid_equal100", "iid_equal201",
             "iid_floor9", "iid_floor10", "iid_slack10", "iid_mix6",
             "re_giant0.3", "re_fewlarge", "re_tenlarge", "re_equal100", "re+_giant0.3",
             "ct_equal100", "ct_equal40", "cv_equal100", "cv_fewlarge", "ctk20_equal40",
             "ltmle_iid_ltmle5", "ltmle_re+_ltmle5",
             "re+_equal100", "ctk12_equal40", "iid_mix30"}
    raised = {"re+_fewlarge": 12000, "re_lnorm1_J30": 16000, "ct_lnorm1_J30": 4000, "ct+_lnorm1_J30": 5600,
              "ct_geom_J50": 8000}
    names = [c["name"] for c in C]
    assert len(names) == len(set(names)) == 61, len(names)
    assert r4000 <= set(names) and len(r4000) == 25 and set(raised) <= set(names)
    for c in C:
        c["R"] = raised.get(c["name"], 4000 if c["name"] in r4000 else 2000)
        # rule 1 cells: equal sizes, row-level treatment (section 4 rule 1)
        c["rule1"] = c["name"] in ("iid_equal100", "re_equal100", "re+_equal100", "cv_equal100", "iid_equal201",
                                   "iid_floor9", "iid_floor10")
        c["floors"] = {e: (JK1_FLOOR if c["kind"] == "jk1" else FLOORS[e]) for e in c["estimands"]}
    return C


CELLS = build_cells()
BY_NAME = {c["name"]: c for c in CELLS}

if __name__ == "__main__":
    from rules import CANDIDATES
    tot = 0
    for c in CELLS:
        print(f"{c['name']:26s} {c['kind']:6s} {c['law']:9s} {c['design']:14s} R={c['R']:6d} "
              f"{'random' if c['random_size'] else 'fixed '} {'rule1' if c['rule1'] else '     '} {c['floors']}")
        tot += c["R"]
    print("cells", len(CELLS), "fits", tot, "candidates", len(CANDIDATES))
    out = {"cells": CELLS, "candidates": list(CANDIDATES),
           "params": {"TAU": TAU, "RE_PLUS": RE_PLUS, "LTMLE_RE_PLUS": LTMLE_RE_PLUS, "CT_ALPHA": CT_ALPHA, "CT_BETA": CT_BETA,
                      "CT_PLUS": CT_PLUS, "CV_GAMMA": CV_GAMMA, "CVP_SD": CVP_SD, "MIX": MIX, "MIX30": MIX30,
                      "ATT_CONC": ATT_CONC, "N": N}}
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cells.json"), "w") as fh:
        json.dump(out, fh, indent=1)
