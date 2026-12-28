"""Every fit label of the six corrected study modules: widths, labels and numbers. Arguments: tree, output."""
import json, sys, warnings, traceback
warnings.simplefilter("ignore"); root, out = sys.argv[1:3]; sys.path[:0] = [root + "/src", root]
import numpy as np
from cleverly.longitudinal import estimator
from tests.studies import point_survival_common as common, point_survival_properties as x13
from tests.studies import point_survival_hazard_properties as haz, point_survival_curve_properties as cur
from tests.studies import point_survival_policies_properties as pol, canonical_point_survival_crossfit as cf
from tests.studies import survival_node_bounds_properties as nb
O = {}; calls = []; real = estimator._FitWidths.label
def spy(w, e):
    calls.append([w.widths.unread, w.row] + sorted([r.role, r.plan, r.cause, r.horizon, r.visit, r.ratio.unit, r.ratio.columns, round(float(r.ratio.units), 6), r.lower_bound] for r in w.widths.ratios) if False else [w.widths.unread, w.row, [[r.role, r.plan, r.cause, r.horizon, r.visit, r.ratio.unit, r.ratio.columns, round(float(r.ratio.units), 6), r.lower_bound] for r in w.widths.ratios]])
    return real(w, e)
estimator._FitWidths.label = spy
declared = []
for C in (common.CellMeans, common.CellProbabilities):
    if hasattr(C, "cleverly_design_columns"):
        def wrap(C=C, f=C.cleverly_design_columns):
            def g(self, columns, **k):
                declared.append((type(self).__name__, getattr(self, "role", ""), getattr(getattr(self, "scenario", None), "name", ""), columns)); return f(self, columns, **k)
            C.cleverly_design_columns = g
        wrap()
def rec(e):
    return [float(e.psi).hex(), float(e.std_error).hex(), e.support.label, e.support.reason, e.support.row, str(e.inference), [rec(c) for c in e.components or ()]]
def go(tag, f):
    calls.clear()
    try: r = f()
    except Exception as x: O[tag] = ["ERR", type(x).__name__, str(x)[:200]]; print(tag, O[tag], flush=True); return
    O[tag] = dict(est={k: rec(e) for k, e in r.estimates.items()}, widths=json.loads(json.dumps(calls)), band=r.simultaneous.support.label if r.simultaneous is not None else None)
for name, m, conf in (("x13", x13, True), ("haz", haz, True), ("cur", cur, True)):
    labels = list(m.LABELS) if hasattr(m, "LABELS") and name != "cur" else list(m.ESTIMAND)
    for l in labels:
        for c in ("both_correct", "outcome_correct", "mechanism_correct"):
            def f():
                fr = m.draw(l, 2000, 7) if hasattr(m, "draw") else x13.draw(l, 2000, 7)
                try: return m.fit_label(l, fr, configuration=c)
                except TypeError: return m.fit_label(l, fr)
            go(f"{name} {l} {c}", f)
for l in pol.SCENARIO_OF: go("pol " + l, lambda: pol.fit_label(l, pol.study.SCENARIOS[pol.SCENARIO_OF[l]].draw(2000, 7)))
for s in cf.SCENARIOS: go("cf " + s, lambda: cf.fit(s, cf.SCENARIOS[s].draw(2000, 7)))
sys.path.append(root)
from tests.unit import test_survival_node_bounds_design as t
go("necessity", lambda: t._weighted_fit(t.study.MEAN_MODEL, **nb.necessity_learners()))
json.dump(O, open(out, "w")); print("declarations read:", sorted(set(declared)))
