"""X171 p08: refusals (C4) and input edge cases (C3) on small in-sample Cox fits.

Run from a cleverly-tmle clone: python <plans>/rows/X171/probes/p08_refusals_edges.py
"""
import sys, os, warnings, traceback
import numpy as np, pandas as pd
sys.path.insert(0, os.getcwd())
from cleverly.survival import ContinuousLongitudinalTMLE, CoxHazard
from cleverly.interventions import Rule
from tests.studies import continuous_time_longitudinal_law as laws

base = laws.sample_ct(600, 7)
COLS = dict(laws.COLUMNS)
cox = [CoxHazard("main")]
LIB = dict(hazard_library=cox, visit_library=cox, censoring_library=cox)

def est(**kw):
    args = dict(horizons=[10.0, 20.0], regimes={"always": 1, "never": 0}, reference="never",
                causes=laws.CAUSES, cross_fit=False, random_state=0, **LIB)
    args.update(kw)
    h = args.pop("horizons")
    return ContinuousLongitudinalTMLE(h, **args)

def case(label, build, frame=None, cols=None):
    frame = base if frame is None else frame
    try:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            r = build().fit(frame, **(cols or COLS))
        msgs = sorted({f"{x.category.__name__}: {str(x.message)[:110]}" for x in w})
        first = next(iter(r.values()))
        print(f"[OK ] {label}: {len(r)} estimates, first psi={first.psi:.4f} label={first.support.label}; warns={msgs}")
        return r
    except Exception as e:
        print(f"[ERR] {label}: {type(e).__module__}.{type(e).__name__}: {str(e)[:300]}")
        if not type(e).__module__.startswith("cleverly"):
            traceback.print_exc(limit=3)

r0 = case("baseline small fit", est)

# P16-P19 regime refusals
from cleverly import interventions as iv
print("interventions:", [n for n in dir(iv) if not n.startswith("_")][:40])
case("bare callable regime", lambda: est(regimes={"r": lambda f: (f["L"] > 0).astype(int), "never": 0}))
case("estimated rule", lambda: est(regimes={"r": Rule(lambda f: (f["L"] > 0).astype(int), "x", rule_kind="estimated"), "never": 0}))
case("rule returning 2", lambda: est(regimes={"r": Rule(lambda f: np.full(len(f), 2), "two", rule_kind="known"), "never": 0}))
case("rule returning NaN", lambda: est(regimes={"r": Rule(lambda f: np.full(len(f), np.nan), "nan", rule_kind="known"), "never": 0}))
case("level 2 static", lambda: est(regimes={"r": 2, "never": 0}))
case("level 0.5 static", lambda: est(regimes={"r": 0.5, "never": 0}))
three = base.copy(); three.loc[three.index[::7], "A"] = 2
case("three treatment levels", est, three)
txt = base.copy(); txt["W1"] = np.where(txt["W1"] > 0, "hi", "lo")
case("text baseline covariate", est, txt)
cat = base.copy(); cat["L"] = cat["L"].astype("category")
case("category time-varying covariate", est, cat)
case("horizon past follow-up", lambda: est(horizons=[10.0, 45.0]))
case("user learner cross_fit=False", lambda: est(treatment_learner=__import__("sklearn.linear_model", fromlist=["x"]).LogisticRegression()))
case("one cause only", lambda: est(causes={1: "cause1"}))

if r0 is not None:
    for label, call in [("rmst", lambda: r0.rmst(10.0)), ("rmtl", lambda: r0.rmtl(10.0)),
                        ("refute", lambda: r0.refute()), ("refit", lambda: est().refit()),
                        ("score_equations(tolerance)", lambda: r0.diagnostics.score_equations(tolerance=1e-3)),
                        ("sensitivity.evalue", lambda: r0.sensitivity.evalue()),
                        ("ratio", lambda: r0.ratio(*[k for k in r0 if k.startswith(("risk", "cif"))][:1], [k for k in r0 if "never" in k and k.startswith(("risk", "cif"))][0])),
                        ("plot", lambda: r0.plot()),
                        ("plot overlap", lambda: __import__("cleverly.plotting", fromlist=["x"]).overlap(r0)),
                        ("diagnostics.support", lambda: r0.diagnostics.support()),
                        ("diagnostics.score_equations", lambda: r0.diagnostics.score_equations()),
                        ("diagnostics.nuisance_models", lambda: r0.diagnostics.nuisance_models()),
                        ("diagnostics.influence", lambda: r0.diagnostics.influence()),
                        ("diagnostics.learners", lambda: r0.diagnostics.learners()),
                        ("assess", lambda: r0.assess()),
                        ("to_dict json", lambda: __import__("json").dumps(r0.to_dict())[:80]),
                        ("bootstrap_band/restricted", lambda: (r0.bootstrap_band, r0.restricted_horizons))]:
        try:
            out = call()
            print(f"[OK ] {label}: {type(out).__name__} {str(out)[:150]!r}")
        except Exception as e:
            print(f"[ERR] {label}: {type(e).__module__}.{type(e).__name__}: {str(e)[:250]}")

# C3 input edge cases
def mod(f):
    d = base.copy(); f(d); return d
case("NaN in L", est, mod(lambda d: d.__setitem__("L", d["L"].where(d.index % 50 != 0))))
case("NaN in stop", est, mod(lambda d: d.__setitem__("stop", d["stop"].where(d.index != 3))))
case("inf in W2", est, mod(lambda d: d.__setitem__("W2", d["W2"].where(d.index != 5, np.inf))))
case("first row starts at 0.5", est, mod(lambda d: d.loc[d.groupby("id").head(1).index[:20], "start"].__class__ and d.__setitem__("start", np.where(d.index.isin(d.groupby("id").head(1).index[:20]), 0.5, d["start"]))))
def gap(d):
    second = d.groupby("id").nth(1).index[:20]
    d.loc[second, "start"] = d.loc[second, "start"] + 0.01
case("gap between rows", est, mod(gap))
def overlap(d):
    second = d.groupby("id").nth(1).index[:20]
    d.loc[second, "start"] = d.loc[second, "start"] - 0.01
case("overlapping rows", est, mod(overlap))
def neg(d):
    d.loc[d.index[:5], "stop"] = d.loc[d.index[:5], "start"] - 0.1
case("stop before start", est, mod(neg))
def zero(d):
    d.loc[d.index[:5], "stop"] = d.loc[d.index[:5], "start"]
case("zero-length rows", est, mod(zero))
def mid_event(d):
    first = d.groupby("id").head(1).index
    multi = d["id"].duplicated(keep=False)
    idx = [i for i in first if multi[i]][:10]
    d.loc[idx, "event"] = 1
case("event on a non-final row", est, mod(mid_event))
case("event code 3", est, mod(lambda d: d.__setitem__("event", d["event"].where(d["event"] != 2, 3))))
case("shuffled rows", est, base.sample(frac=1.0, random_state=1))
case("string ids", est, mod(lambda d: d.__setitem__("id", "u" + d["id"].astype(str))))
case("float32 columns", est, base.astype({c: "float32" for c in ["start", "stop", "W1", "W2", "L"]}))
case("bool treatment", est, mod(lambda d: d.__setitem__("A", d["A"].astype(bool))))
case("nullable Int64 treatment", est, mod(lambda d: d.__setitem__("A", d["A"].astype("Int64"))))
case("duplicate column in baseline/time_varying", est, cols={**COLS, "baseline": ["W1", "W2", "L"]})
case("decision all False", est, mod(lambda d: d.__setitem__("dec", False)), cols={**COLS, "decision": "dec"})
case("decision all True", est, mod(lambda d: d.__setitem__("dec", True)), cols={**COLS, "decision": "dec"})
def dec_carry(d):
    d["dec"] = d["start"] == 0
case("decision only at baseline (A varies at non-decision visits)", est, mod(dec_carry), cols={**COLS, "decision": "dec"})
def ties(d):
    d["start"] = np.round(d["start"]); d["stop"] = np.round(d["stop"])
case("whole-day ties (zero-length rows dropped?)", est, mod(ties))
def admin(d):
    pass
try:
    import polars as pl
    case("polars frame", est, pl.from_pandas(base))
except ImportError:
    print("polars not installed")
try:
    import pyarrow as pa
    case("pyarrow table", est, pa.Table.from_pandas(base))
except ImportError:
    print("pyarrow not installed")
