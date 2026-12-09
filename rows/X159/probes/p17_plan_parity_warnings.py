"""X159 p17: planned_fits refuses what estimate refuses (C4), and each warning is emitted once (C7).

Each case runs ``planned_fits`` then ``estimate`` with the same arguments and prints both
outcomes: the refusal class or the planned count against the counted learner fits. Then it
counts the warnings a projection and an EP fit emit, by message, to catch a repeat per fold.
"""
import os, sys, warnings
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cleverly import CausalStudy, ConditionalContrast, PointTreatment
from cleverly.bases import Cosine, Indicators, Linear, Modifiers, Sieve
from _law import make
from _count import CALLS, CountingLogit, CountingOLS

def kw(**extra):
    d = dict(outcome_learner=CountingOLS(), treatment_learner=CountingLogit(max_iter=1000),
             outcome_by_arm=True, random_state=0, q_bounds=(-8, 8))
    d.update(extra)
    return d

def outcome(call):
    CALLS["n"] = 0
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            out = call()
        if hasattr(out, "total_fits"):
            return f"ok(planned {out.total_fits}, exact={out.exact})"
        return f"ok(fits made {CALLS['n']})"
    except Exception as e:
        return f"{type(e).__name__}"

base, _ = make(1500, seed=4)
M1 = Modifiers(["x1"], domains={"x1": (-1, 1)})
adj = ("x1", "x2", "x3")
cases = []
f = base.copy(); f.loc[3, "x1"] = 1.4
cases.append(("row outside the domain", f, ConditionalContrast(M1, model=Cosine(["x1"], 3)), "tmle", {}))
cases.append(("row outside the domain, EP", f, ConditionalContrast(M1), "ep", {"sieve": Sieve(Cosine(["x1"], 3), size=2)}))
f = base.copy(); f.loc[3, "x1"] = np.nan
cases.append(("NaN in the modifier", f, ConditionalContrast(M1, model=Linear(["x1"])), "tmle", {}))
cases.append(("model=None with TMLE", base, ConditionalContrast(M1), "tmle", {}))
f = base.copy(); f["g"] = np.where(f.x3 > 0.5, "maybe", np.where(f.x3 > 0, "yes", "no"))
cases.append(("undeclared level", f, ConditionalContrast(Modifiers(["g"], levels={"g": ("no", "yes")}), model=Indicators("g")), "tmle", {}))
cases.append(("EP on a projection with model=", base, ConditionalContrast(M1, model=Linear(["x1"])), "ep", {"sieve": Sieve(Cosine(["x1"], 3), size=2)}))
cases.append(("valid projection", base, ConditionalContrast(M1, model=Linear(["x1"])), "tmle", {}))
cases.append(("valid EP", base, ConditionalContrast(M1), "ep", {"sieve": Sieve(Cosine(["x1"], 3), size=2)}))
print("| case | planned_fits | estimate |\n| --- | --- | --- |")
for name, frame, ce, method, extra in cases:
    adjust = tuple(c for c in frame.columns if c not in ("A", "Y"))
    try:
        st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=adjust))
        eff = st.identify(ce)
    except Exception as e:
        print(f"| {name} | study or identify {type(e).__name__} | (same) |"); continue
    args = (method,) if method != "tmle" else ()
    plan = outcome(lambda: eff.planned_fits(*args, **kw(**extra)))
    fit = outcome(lambda: eff.estimate(*args, **kw(**extra)))
    print(f"| {name} | {plan} | {fit} |")

print("\nwarnings per fit (message: count)")
f = base.copy(); f["A"] = np.where(np.arange(len(f)) < 40, 1, 0)
for label, ce, method, extra in (("projection, 40 treated", ConditionalContrast(M1, model=Linear(["x1"])), "tmle", {}),
                                 ("EP, 40 treated", ConditionalContrast(M1), "ep", {"sieve": Sieve(Cosine(["x1"], 3), size=2)})):
    st = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=adj))
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            st.identify(ce).estimate(*((method,) if method != "tmle" else ()), **kw(**extra))
        except Exception as e:
            print(label, type(e).__name__, str(e)[:120])
    counts = Counter(f"{w.category.__name__}: {str(w.message)[:80]}" for w in caught)
    print(label, dict(counts))

print("\npath agreement: keyword shortcuts against the method objects (C2)")
from cleverly import EPMethod, TMLEMethod  # noqa: E402
st = CausalStudy(base, design=PointTreatment(outcome="Y", treatment="A", adjustment=adj))
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    eff = st.identify(ConditionalContrast(M1, model=Linear(["x1"])))
    a = eff.estimate(**kw()).to_frame()[["psi", "std_err"]].to_numpy()
    b = eff.estimate(TMLEMethod().with_overrides(**kw())).to_frame()[["psi", "std_err"]].to_numpy()
    print("projection TMLE max |diff|", float(np.max(np.abs(a - b))))
    eff = st.identify(ConditionalContrast(M1))
    sieve = Sieve(Cosine(["x1"], 3), size=2)
    g = {"x1": [-0.5, 0.0, 0.5]}
    a = eff.estimate("ep", sieve=sieve, **kw()).predict(g)
    b = eff.estimate(EPMethod(sieve=sieve).with_overrides(**kw())).predict(g)
    print("EP max |diff|", float(np.max(np.abs(np.asarray(a) - np.asarray(b)))))

print("\nband label, supported branch (C5): binary outcome, per-arm regression, Rademacher, 1,000 draws")
fb, _ = make(4000, seed=12, binary=True)
st = CausalStudy(fb, design=PointTreatment(outcome="Y", treatment="A", adjustment=adj))
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    r = st.identify(ConditionalContrast(M1, model=Linear(["x1"]))).estimate(**kw(outcome_learner=CountingLogit(max_iter=1000), q_bounds=None))
    print("coefficients:", sorted({str(e.support.label) for e in r.estimates.values()}))
    for label, extra in (("default band", {}), ("500 draws", {"n_replicates": 500}), ("normal multiplier", {"kind": "normal"})):
        c = r.effect_curve(grid={"x1": np.linspace(-0.8, 0.8, 9)}, **extra)
        print(label, "->", c.band.support.label, "|", c.band.support.reason[:90])
