"""Neighbouring fits. Arguments: source tree, output. Tests always come from the branch tree (third argument)."""
import json, sys, warnings
src, out, tests = sys.argv[1:4]; warnings.simplefilter("ignore"); sys.path[:0] = [src + "/src", tests]
import numpy as np, pandas as pd, cleverly
assert cleverly.__file__.startswith(src)
from cleverly.longitudinal import LTMLE, LongitudinalData
from tests.studies import point_survival_common as common, point_survival_properties as p
law = common.THREE_ARM; O = {}; S0 = p._seed("interval_calibration", "three_arm_t3", 0)
def rec(e):
    s = e.support
    d = [float(e.psi).hex(), float(e.std_error).hex(), [float(x).hex() for x in e.ci], repr(e.pvalue), s.label, s.row, s.reason, list(s.evidence)]
    if e.bootstrap is not None: d.append(["boot", e.bootstrap.support.label, e.bootstrap.support.reason])
    return d + [[rec(c) for c in e.components or ()]]
def run(tag, r):
    x = {f"{v}:{k}": rec(e) for v, es in (("est", r.estimates), ("rep", r.repeats[0].estimates)) for k, e in es.items()}
    if r.simultaneous is not None: x["band"] = [r.simultaneous.support.label, r.simultaneous.support.reason]
    x["warn"] = [str(w.message) for w in r.fit_warnings]; O[tag] = x
def go(tag, n=2000, s=S0, plans=None, data=None, change=None, scen=law, post=None, frame_kw=None, **kw):
    a = dict(reference="arm0", outcome_learner=common.CellMeans("static", law), pseudo_learner=common.CellMeans("static", law),
             treatment_learner=common.CellProbabilities(), censoring_learner=common.CellMeans("retention", law),
             n_folds=1, simultaneous=False, max_iter=100, tol=1e-10, random_state=0) | kw
    try:
        if data is None:
            f = scen.draw(n, s, **(frame_kw or {})); f = change(f) if change else f
            data = scen.container(f, weights="w" if "w" in f else None, id="id" if "id" in f and frame_kw else None)
        r = LTMLE(plans or {"arm0": 0, "arm1": 1, "arm2": 2}, **a).fit(data); run(tag, r); post and post(r)
    except Exception as e: O[tag] = f"{type(e).__name__}: {str(e)[:170]}"
go("plain")
for r in ("arm1", "arm2"): go("reference " + r, reference=r)
go("two plans, reversed order", plans={"arm2": 2, "arm0": 0}); go("renamed plans crossing", plans={"arm2": 0, "arm1": 1, "arm0": 2})
go("duplicate plan of arm 2", plans={"arm0": 0, "arm2": 2, "again": 2})
for h in ((3,), (2, 3), (1, 2)): go(f"horizons {h}", horizons=h)
go("weights equal 1", change=lambda f: f.assign(w=1.0)); go("weights equal 3", change=lambda f: f.assign(w=3.0))
go("weights vary", change=lambda f: f.assign(w=np.where(f.W1 == 1, 1.4, .8))); go("weights vary, n 4000", n=4000, change=lambda f: f.assign(w=np.where(f.W1 == 1, 1.4, .8)))
go("clusters of 4", frame_kw={"cluster_size": 4})
go("two folds", n_folds=2); go("five folds", n_folds=5)
go("percentile bootstrap", n_bootstrap=40); go("BCa bootstrap", n_bootstrap=40, bootstrap_interval="bca")
go("band", simultaneous=True); go("alpha .01", alpha=.01); go("alpha .10", alpha=.10)
go("one step", targeting="one_step"); go("isotonic", isotonic=True); go("node bounds", node_bounds={1: (0, .9), 2: (0, .9), 3: (0, .9)})
for n in (1200, 1700, 2000, 3000, 7000, 16000): go(f"n {n}, seed 9", n=n, s=9)
def relabel(m, name): return lambda f: f.assign(A=f.A.map(m))
go("levels 1 2 3", change=relabel({0: 1, 1: 2, 2: 3}, 0), plans={"arm0": 1, "arm1": 2, "arm2": 3})
go("levels strings", change=relabel({0: "a", 1: "b", 2: "c"}, 0), plans={"arm0": "a", "arm1": "b", "arm2": "c"})
go("levels strings reversed", change=relabel({0: "c", 1: "b", 2: "a"}, 0), plans={"arm0": "c", "arm1": "b", "arm2": "a"})
go("levels strings rotated", change=relabel({0: "b", 1: "c", 2: "a"}, 0), plans={"arm0": "b", "arm1": "c", "arm2": "a"})
go("third level absent (two arms)", change=lambda f: f[f.A != 1].assign(A=lambda g: g.A // 2), plans={"arm0": 0, "arm2": 1})
def four(f):
    r = np.random.default_rng(1).random(len(f)); return f.assign(A=np.where((f.A == 1) & (r < .5), 3, f.A))
go("four levels", change=four, plans={"arm0": 0, "arm1": 1, "arm2": 2, "arm3": 3}); go("four levels n 5000", n=5000, change=four, plans={"arm0": 0, "arm2": 2})
go("dynamic plan always giving 2", plans={"arm0": 0, "arm2": lambda h: np.full(len(np.asarray(h)), 2)})
from cleverly.longitudinal import SDR
for cls, tag in ((SDR, "SDR"),):
    try: run(tag, cls({"arm0": 0, "arm1": 1, "arm2": 2}, reference="arm0", outcome_learner=common.CellMeans("static", law), treatment_learner=common.CellProbabilities(), censoring_learner=common.CellMeans("retention", law), n_folds=1, random_state=0).fit(law.container(law.draw(2000, S0))))
    except Exception as e: O[tag] = f"{type(e).__name__}: {str(e)[:170]}"
# four visits: the exception must not reach visit 4 nor change the visit-3 rule
import dataclasses
L4 = dataclasses.replace(law, n_times=4)
class Cells(common.CellMeans):
    def cleverly_design_columns(self, columns, **k): return 8 * 2 ** (columns - 2) - 1 if self.role == "static" else 1
for n in (2000, 5000): go(f"four visits n {n}", n=n, scen=L4, outcome_learner=Cells("static", law), pseudo_learner=Cells("static", law), censoring_learner=Cells("retention", law))
class Wide(common.CellMeans):
    extra = 0
    def cleverly_design_columns(self, columns, **k): return super().cleverly_design_columns(columns) + (self.extra if columns == 4 else 0)
for x in (-1, -7, -8, 1): 
    C = type(f"Wide{x}".replace("-", "m"), (Wide,), {"extra": x}); go(f"{31 + x} declared columns", outcome_learner=C("static", law), pseudo_learner=C("static", law))
def contrasts(r):
    n = "ate_regimen[arm2 vs arm0 @ t=3]"; m = "ate_regimen[arm1 vs arm0 @ t=3]"
    for t, f, a in (("minus", lambda v: v[0] - v[1], ["risk_regimen[arm2 @ t=3]", "risk_regimen[arm0 @ t=3]"]), ("negated", lambda v: -v[0], [n]), ("mixed", lambda v: v[0] - v[1], [n, m])):
        O["contrast " + t] = rec(r.contrast(f, a))
go("contrasts", post=contrasts)
json.dump(O, open(out, "w"))
