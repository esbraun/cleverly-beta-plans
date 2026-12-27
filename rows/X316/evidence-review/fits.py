"""Real three-arm fits: which ones pass every check but width at visit 3, and what they read.

usage: fits.py <library checkout>   (run with the library importable)
"""
import dataclasses, sys, warnings
import numpy as np

sys.path.insert(0, sys.argv[1])
warnings.simplefilter("ignore")
from cleverly.longitudinal import LTMLE
from cleverly._support import without_width
from tests.studies import point_survival_common as common

def fit(n=2000, scenario=common.THREE_ARM, plans=None, reference="arm0", seed=5, edit=None, **kw):
    frame = scenario.draw(n, seed)
    data_kw = {}
    if edit == "weights":
        frame = frame.assign(w=1.0 + 0.5 * frame["W1"]); data_kw["weights"] = "w"
    if edit == "clusters":
        frame = frame.assign(g=np.arange(n) // 2); data_kw["id"] = "g"
    data = scenario.container(frame, **data_kw)
    base = dict(
        outcome_learner=common.CellMeans("static", scenario), pseudo_learner=common.CellMeans("static", scenario),
        treatment_learner=common.CellProbabilities(), censoring_learner=common.CellMeans("retention", scenario),
        n_folds=1, simultaneous=False, max_iter=100, tol=1e-10, random_state=0)
    return LTMLE(plans or {"arm0": 0, "arm1": 1, "arm2": 2}, reference=reference, **(base | kw)).fit(data)

def show(title, result, names=None):
    print("==", title)
    for name, e in result.estimates.items():
        if " vs " not in name: continue
        b = without_width(e.support)
        reads = [] if e.support.width is None else [(r.plan, r.visit, r.unit, r.columns, round(r.units, 2)) for r in e.support.width.ratios if r.visit == 3]
        print("  ", name, "| pre-width", b.label, "row", b.row, "| now", e.support.label, "|", reads)

a = fit(); show("as measured", a)
r = fit(reference="arm2"); show("reference arm2", r)
x, y = a.estimates["ate_regimen[arm2 vs arm0 @ t=3]"], r.estimates["ate_regimen[arm0 vs arm2 @ t=3]"]
print("reverse: psi", x.psi, y.psi, "se", x.std_error, y.std_error, "curve max gap", float(np.max(np.abs(x.influence_curve + y.influence_curve))))
print("reverse intervals", x.ci, y.ci, "p", x.pvalue, y.pvalue)
show("two plans, renamed", fit(plans={"zero": 0, "two": 2}, reference="zero"))
from cleverly.longitudinal import DynamicRegimen
try: show("rule that sends everyone to 2", fit(plans=[DynamicRegimen("zero", (0,)), DynamicRegimen("rule", (lambda h: np.full(len(h), 2),), rule_kind="known")], reference="zero"))
except Exception as e: print("rule", type(e).__name__, str(e)[:300])
four = dataclasses.replace(common.THREE_ARM, n_times=4)
for title, kw in (("four visits", dict(scenario=four)), ("weights", dict(edit="weights")), ("clusters", dict(edit="clusters"))):
    try: show(title, fit(**kw))
    except Exception as e: print(title, type(e).__name__, str(e)[:200])
print("== supported before width, visit 3 only, across the inputs above plus other settings")
for title, kw in (("g bounds .05", dict(g_bounds=(.05, 1.0))), ("alpha .01", dict(alpha_sig=.01)), ("simultaneous", dict(simultaneous=True)),
                  ("two folds", dict(n_folds=2))):
    try:
        res = fit(**kw); show(title, res)
        band = getattr(res, "simultaneous", None)
        if band is not None: print("   band", band.support.label, "|", band.support.reason[:160])
    except Exception as e: print(title, type(e).__name__, str(e)[:160])
# an inside-limit mate: 31 columns on more than 1,550 followers, with few events
big = fit(n=7000)
show("7,000 people", big)
