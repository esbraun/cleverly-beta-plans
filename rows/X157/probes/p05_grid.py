"""X157 C4/C5 composition grid for point incremental estimands.

Every design x estimand x available-or-not method x option set: identify, planned_fits,
estimate (fit / refused / crash), learner calls made before a refusal, labels, and
summary/to_frame/plot. One JSON line per case to argv[1].
"""
import sys, os, json, time, traceback, warnings
sys.path.insert(0, os.path.dirname(__file__))
from _common import *
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.base import clone

CALLS = {"n": 0}
class CLog(LogisticRegression):
    def fit(self, X, y, sample_weight=None):
        CALLS["n"] += 1
        return super().fit(X, y, sample_weight=sample_weight)
class CLin(LinearRegression):
    def fit(self, X, y, sample_weight=None):
        CALLS["n"] += 1
        return super().fit(X, y, sample_weight=sample_weight)

def designs():
    fb, g, Q = point_law(800, seed=2)
    fc, _, _ = point_law(800, seed=2, outcome="continuous")
    f3, _, _ = point_law(800, seed=2, arms=3, outcome="continuous")
    f3b, _, _ = point_law(800, seed=2, arms=3)
    base = dict(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"))
    out = {}
    out["bin-bin"] = (fb, base, True)
    out["bin-cont"] = (fc, base, False)
    out["arms3-cont"] = (f3, base, False)
    out["arms3-bin"] = (f3b, base, True)
    fk = fb.copy(); fk["p0"], fk["p1"] = g[:, 0], g[:, 1]
    out["bin-bin-knowng"] = (fk, {**base, "treatment_probabilities": {0: "p0", 1: "p1"}}, True)
    fw = fb.copy(); fw["w"] = np.random.default_rng(1).uniform(0.5, 2, len(fw))
    out["bin-bin-weights"] = (fw, {**base, "weights": "w"}, True)
    fcl = fb.copy(); fcl["cl"] = np.arange(len(fcl)) // 10
    out["bin-bin-cluster80"] = (fcl, {**base, "cluster": "cl"}, True)
    fm = fb.copy(); fm["R"] = np.random.default_rng(2).binomial(1, 0.85, len(fm)); fm.loc[fm.R == 0, "Y"] = np.nan
    out["bin-bin-missingY"] = (fm, {**base, "missingness": "R"}, True)
    fs = fb.copy(); fs["S"] = (fs.W1 > 0).astype(int)
    out["bin-bin-strata"] = (fs, {**base, "adjustment": ("W1", "W2", "W3", "S"), "strata": ("S",)}, True)
    fstr = fb.copy(); fstr["A"] = np.where(fb.A == 1, "on", "off")
    out["bin-bin-strlabels"] = (fstr, base, True)
    return out

OPTIONS = {
    "default": {},
    "in_sample": {"cross_fit": False},
    "simultaneous": {"simultaneous": True},
    "bootstrap20": {"n_bootstrap": 20},
    "repeats2": {"repeats": 2},
    "n_folds3": {"n_folds": 3},
    "linear_fluct": {"fluctuation": "linear"},
    "g_bounds": {"g_bounds": (0.05, 0.95)},
}

def estimands():
    tilts = [Incremental(1.0), Incremental(2.0)]
    tilts3 = [Incremental({1.0: 1.0}, name="nc"), Incremental({1.0: 2.0, 2.0: 0.5}, name="t")]
    return {"mean": lambda k: cv.IncrementalMean(tilts3 if k else tilts),
            "effect": lambda k: cv.IncrementalEffect(tilts3 if k else tilts)}

def case(dname, frame, dkw, binary, ename, mk, method, oname, opts):
    rec = dict(design=dname, estimand=ename, method=method, option=oname)
    k3 = dname.startswith("arms3")
    olearner = CLog(C=1e6, max_iter=1000) if binary else CLin()
    kw = dict(outcome_learner=olearner, treatment_learner=CLog(C=1e6, max_iter=1000), random_state=0, **opts)
    if not binary:
        lo, hi = float(np.nanmin(frame.Y)) - 1, float(np.nanmax(frame.Y)) + 1
        kw.setdefault("q_bounds", (lo, hi))
    if "missingness" in dkw:
        kw["missingness_learner"] = CLog(C=1e6, max_iter=1000)
    try:
        study = cv.CausalStudy(frame, design=cv.PointTreatment(**dkw))
        eff = study.identify(mk(k3))
        am = {r.name: r.available for r in eff.available_methods()}
        rec["available"] = am.get(method)
    except Exception as x:
        rec["identify"] = f"{type(x).__name__}: {str(x)[:200]}"
        return rec
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            pf = eff.planned_fits(method=method, **kw); rec["planned"] = getattr(pf, "fits", str(pf))
        except Exception as x:
            rec["planned"] = f"{type(x).__name__}: {str(x)[:200]}"
        CALLS["n"] = 0
        t0 = time.time()
        try:
            res = eff.estimate(method=method, **kw)
            rec["fit"] = "ok"; rec["calls"] = CALLS["n"]; rec["wall"] = round(time.time() - t0, 2)
            rec["estimates"] = {kk: [float(v.psi), float(v.std_error), getattr(v.support, "label", None), getattr(v.support, "row", None)] for kk, v in res.estimates.items()}
            for surf in ("summary", "to_frame", "plot"):
                try:
                    out = getattr(res, surf)()
                    if surf == "summary": str(out)
                    rec[surf] = "ok"
                except Exception as x:
                    rec[surf] = f"{type(x).__name__}: {str(x)[:160]}"
            plt.close("all")
        except Exception as x:
            rec["fit"] = f"{type(x).__name__}: {str(x)[:300]}"; rec["calls_before_raise"] = CALLS["n"]
            reason = getattr(x, "reason", None); rec["reason"] = str(reason) if reason else None
        rec["n_warnings"] = len(w); rec["warnings"] = sorted({str(i.category.__name__) + ": " + str(i.message)[:120] for i in w})[:6]
    return rec

if __name__ == "__main__":
    out = open(sys.argv[1], "w")
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    for dname, (frame, dkw, binary) in designs().items():
        if only and dname not in only: continue
        try:
            study = cv.CausalStudy(frame, design=cv.PointTreatment(**dkw))
            names = [r.name for r in study.identify(estimands()["effect"](dname.startswith("arms3"))).available_methods()]
        except Exception as x:
            out.write(json.dumps(dict(design=dname, identify=f"{type(x).__name__}: {x}"[:300])) + "\n"); continue
        for ename, mk in estimands().items():
            for method in names:
                for oname, opts in OPTIONS.items():
                    if method != "tmle" and oname != "default":
                        continue
                    out.write(json.dumps(case(dname, frame, dkw, binary, ename, mk, method, oname, opts)) + "\n"); out.flush()
