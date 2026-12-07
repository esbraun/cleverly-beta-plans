"""X159 p06: input edge cases and refusals on the projection and EP fits (C3, C4).

Each case reports: ran / refused (error class and reason) and the learner fits made before the
outcome, so a refusal "before any learner" is checked by count.
"""
import os, sys, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cleverly import CausalStudy, ConditionalContrast, PointTreatment
from cleverly.bases import (Additive, Constant, Cosine, Indicators, Linear, Modifiers, Sieve,
                            Tensor, interactions)
from _law import make
from _count import CALLS, CountingLogit, CountingOLS

def kw(**extra):
    d = dict(outcome_learner=CountingOLS(), treatment_learner=CountingLogit(max_iter=1000),
             outcome_by_arm=True, random_state=0, q_bounds=(-8, 8))
    d.update(extra)
    return d

def case(name, frame, ce, method="tmle", design=None, after=None, **extra):
    CALLS["n"] = 0
    try:
        st = CausalStudy(frame, design=design or PointTreatment(outcome="Y", treatment="A", adjustment=tuple(c for c in frame.columns if c not in ("A", "Y"))))
        eff = st.identify(ce)
        r = eff.estimate(method, **kw(**extra)) if method != "tmle" else eff.estimate(**kw(**extra))
        msg = "ran"
        if after:
            msg += " | " + after(r)
        print(f"| {name} | {msg} | {CALLS['n']} |")
    except Exception as e:
        reason = getattr(getattr(e, "refusal", None), "reason", None) or getattr(e, "reason", "")
        print(f"| {name} | {type(e).__name__} {reason}: {str(e)[:200]} | {CALLS['n']} |")

base, _ = make(1500, seed=4)
M1 = Modifiers(["x1"], domains={"x1": (-1, 1)})
f = base.copy(); f["x1b"] = f["x1"]
case("duplicated modifier column in Linear (singular M)", f, ConditionalContrast(Modifiers(["x1", "x1b"]), model=Linear(["x1", "x1b"])))
case("Additive with a duplicated component", base, ConditionalContrast(M1, model=Additive(Linear(["x1"]), Linear(["x1"]))))
case("Tensor of a basis with itself", base, ConditionalContrast(M1, model=Tensor(Linear(["x1"]), Linear(["x1"]))))
f = base.copy(); f["k"] = 1.0
case("constant modifier", f, ConditionalContrast(Modifiers(["k"]), model=Linear(["k"])))
case("constant modifier, EP fixed", f, ConditionalContrast(Modifiers(["k"]), model=Linear(["k"])), method="ep")
small, _ = make(40, seed=5)
case("basis wider than n (Cosine 60 at n=40)", small, ConditionalContrast(M1, model=Cosine(["x1"], 60)))
case("n=40, Linear", small, ConditionalContrast(M1, model=Linear(["x1"])))
case("modifier not in adjustment", base, ConditionalContrast(Modifiers(["x1"]), model=Linear(["x1"])),
     design=PointTreatment(outcome="Y", treatment="A", adjustment=("x2", "x3")))
f = base.copy(); f["grp"] = np.where(f.x3 > 0, "yes", "no")
f = f.drop(columns=["x3"])
case("string categorical modifier with Indicators", f, ConditionalContrast(Modifiers(["grp"], levels={"grp": ("no", "yes")}), model=Indicators("grp")),
     after=lambda r: str(r.to_frame()[["estimand", "psi"]].values.tolist()))
case("declared level with no rows", f, ConditionalContrast(Modifiers(["grp"], levels={"grp": ("no", "yes", "maybe")}), model=Indicators("grp")))
case("string modifier, EP default sieve size 2", f, ConditionalContrast(Modifiers(["grp"], levels={"grp": ("no", "yes")})), method="ep",
     sieve=Sieve(Indicators("grp"), size=2), after=lambda r: str(r.status))
case("EP default sieve (size cv), one modifier", base, ConditionalContrast(M1), method="ep", after=lambda r: f"{r.status}")
f = base.copy(); f.loc[3, "x1"] = 1.4
case("a row outside the domain (refuse)", f, ConditionalContrast(M1, model=Cosine(["x1"], 3)))
case("a row outside the domain (refuse), EP", f, ConditionalContrast(M1), method="ep", sieve=Sieve(Cosine(["x1"], 3), size=2))
f = base.copy(); f.loc[3, "x1"] = np.nan
case("NaN in the modifier", f, ConditionalContrast(M1, model=Linear(["x1"])))
f = base.copy(); f["A"] = np.where(np.arange(len(f)) < 15, 1, 0)
case("1% treated", f, ConditionalContrast(M1, model=Linear(["x1"])), after=lambda r: r.to_frame()[["psi", "std_err"]].round(3).values.tolist().__str__())
f = base.copy(); f["Y"] = 0.0
case("constant outcome Y = 0, no q_bounds", f, ConditionalContrast(M1, model=Linear(["x1"])), q_bounds=None, after=lambda r: str(r.heterogeneity_test()))
case("constant outcome Y = 0, no q_bounds, EP", f, ConditionalContrast(M1), method="ep", sieve=Sieve(Cosine(["x1"], 3), size=2), q_bounds=None, after=lambda r: str(r.predict({"x1": [0.0]})))
f = base.copy(); f["Y"] = 3.0
case("constant outcome Y = 3, q_bounds (-8, 8)", f, ConditionalContrast(M1, model=Linear(["x1"])), after=lambda r: str(r.to_frame()[["estimand", "psi"]].round(4).values.tolist()) + " " + str(r.heterogeneity_test()))
case("constant outcome Y = 3, q_bounds (-8, 8), EP", f, ConditionalContrast(M1), method="ep", sieve=Sieve(Cosine(["x1"], 3), size=2), after=lambda r: str(r.predict({"x1": [0.0]})))
fb, _ = make(1500, seed=6, binary=True)
case("log_ratio on binary, Linear", fb, ConditionalContrast(M1, scale="log_ratio", model=Linear(["x1"])), outcome_learner=CountingLogit(max_iter=1000), q_bounds=None,
     after=lambda r: str(r.to_frame()[["estimand", "psi"]].round(3).values.tolist()))
f = fb.copy(); f.loc[f.A == 1, "Y"] = 0.0
case("log_ratio, treated arm all zero", f, ConditionalContrast(M1, scale="log_ratio", model=Linear(["x1"])), outcome_learner=CountingLogit(max_iter=1000), q_bounds=None,
     after=lambda r: str(r.to_frame().round(3).to_dict("records")))
case("log_ratio continuous with q_bounds (-8, 8)", base, ConditionalContrast(M1, scale="log_ratio", model=Linear(["x1"])))
case("heterogeneity test, Constant basis", base, ConditionalContrast(M1, model=Constant()), after=lambda r: str(r.heterogeneity_test()))
case("heterogeneity test, no intercept", base, ConditionalContrast(M1, model=Linear(["x1"], intercept=False)), after=lambda r: str(r.heterogeneity_test()))
case("effect_curve grid outside domain", base, ConditionalContrast(M1, model=Cosine(["x1"], 2)), after=lambda r: str(r.effect_curve(grid={"x1": [0.0, 3.0]})))
case("effect_curve grid missing modifier", base, ConditionalContrast(Modifiers(["x1", "x2"]), model=Linear(["x1", "x2"])), after=lambda r: str(r.effect_curve(grid={"x1": [0.0, 0.5]})))
case("effect_curve grid one point", base, ConditionalContrast(M1, model=Linear(["x1"])), after=lambda r: r.effect_curve(grid={"x1": [0.3]}).summary().__str__().split("critical value")[1][:12])
case("effect_curve n_replicates=1", base, ConditionalContrast(M1, model=Linear(["x1"])), after=lambda r: str(r.effect_curve(grid={"x1": [0.0, 0.5]}, n_replicates=1).to_frame().shape))
case("effect_curve alpha=1.5", base, ConditionalContrast(M1, model=Linear(["x1"])), after=lambda r: str(r.effect_curve(grid={"x1": [0.0, 0.5]}, alpha=1.5)))
case("effect_curve kind='bogus'", base, ConditionalContrast(M1, model=Linear(["x1"])), after=lambda r: str(r.effect_curve(grid={"x1": [0.0, 0.5]}, kind="bogus")))
case("predict missing column", base, ConditionalContrast(M1, model=Linear(["x1"])), after=lambda r: str(r.effect_curve().predict({"x2": [0.0]})))
case("predict empty", base, ConditionalContrast(M1, model=Linear(["x1"])), after=lambda r: str(r.effect_curve().predict({"x1": []}, interval=True)))
case("predict NaN", base, ConditionalContrast(M1, model=Linear(["x1"])), after=lambda r: str(r.effect_curve().predict({"x1": [np.nan]}, interval=True)))
case("predict alpha=0", base, ConditionalContrast(M1, model=Linear(["x1"])), after=lambda r: str(r.effect_curve().predict({"x1": [0.1]}, interval=True, alpha=0)))
case("heterogeneity_test(stratum='nope') without strata", base, ConditionalContrast(M1, model=Linear(["x1"])), after=lambda r: str(r.heterogeneity_test(stratum="nope")))
case("EP sieve size larger than the basis", base, ConditionalContrast(M1), method="ep", sieve=Sieve(Cosine(["x1"], 3), size=9))
case("EP sieve size lambda returning 0", base, ConditionalContrast(M1), method="ep", sieve=Sieve(Cosine(["x1"], 3), size=lambda n: 0))
case("EP sieve size lambda returning a float", base, ConditionalContrast(M1), method="ep", sieve=Sieve(Cosine(["x1"], 3), size=lambda n: 2.5))
case("EP sieve size lambda raising", base, ConditionalContrast(M1), method="ep", sieve=Sieve(Cosine(["x1"], 3), size=lambda n: 1 / 0))
case("EP with strata", base, ConditionalContrast(M1), method="ep", sieve=Sieve(Cosine(["x1"], 3), size=2),
     design=PointTreatment(outcome="Y", treatment="A", adjustment=("x1", "x2", "x3"), strata=["x3"]))
case("EP on ATE estimand", base, __import__("cleverly").ATE(), method="ep")
case("EP with n_bootstrap=10", base, ConditionalContrast(M1), method="ep", sieve=Sieve(Cosine(["x1"], 3), size=2), n_bootstrap=10)
case("EP with cross_fit=False", base, ConditionalContrast(M1), method="ep", sieve=Sieve(Cosine(["x1"], 3), size=2), cross_fit=False)
case("EP with n_folds=2", base, ConditionalContrast(M1), method="ep", sieve=Sieve(Cosine(["x1"], 3), size=2), n_folds=2, after=lambda r: r.status)
