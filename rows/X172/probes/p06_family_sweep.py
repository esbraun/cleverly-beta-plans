"""P06: the default three tests (placebo, random_common_cause, subset) on every result family.

Each case builds a fit through CausalStudy with GLM learners; the probe runs
``result.diagnostics.refute(estimand=key, n_replicates=R)`` on each reported estimate and
records the rung/verdict/statistic of each test, or the refusal, or the crash.
Usage: python p06_family_sweep.py [case-substring ...]; R env var (default 4).
"""
import os, sys, time, traceback, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly as c
from cleverly import (ATE, ATT, ATC, RiskRatio, OddsRatio, CounterfactualMean, NaturalCourseMean,
    PopulationAttributableRisk, PopulationAttributableFraction, CausalStudy, PointTreatment,
    LongitudinalTreatment, TimeToEvent, TMLEMethod, ModelSpec, CrossFitting, Targeting,
    CollaborativeTMLEMethod, DRTMLEMethod, AdaptiveIPTWMethod, RieszTMLEMethod, SDRMethod,
    IPSIMethod, GComputationMethod, IPWMethod, RegimeContrast, ControlledDirectEffect)
R = int(os.environ.get("R", "4"))
LIN, LOG = LinearRegression(), LogisticRegression(max_iter=1000)
models = ModelSpec(outcome_learner=LOG, treatment_learner=LOG)
gmodels = ModelSpec(outcome_learner=LIN, treatment_learner=LOG)
cf = CrossFitting(n_folds=5, learner_folds=3)
tm = TMLEMethod(models=models, cross_fitting=cf)
tm_miss = TMLEMethod(models=ModelSpec(outcome_learner=LOG, treatment_learner=LOG, missingness_learner=LOG), cross_fitting=cf)
tm_int = TMLEMethod(models=ModelSpec(outcome_learner=LOG, treatment_learner=LOG, intermediate_learner=LOG), cross_fitting=cf)
from cleverly.learners import GLM
lmodels = ModelSpec(outcome_learner=GLM(family="binomial"), treatment_learner=LOG, censoring_learner=LOG)
ipwmodels = ModelSpec(treatment_learner=LOG, censoring_learner=LOG)

def base(n=1500, seed=0, arms=2):
    rng = np.random.default_rng(seed)
    W = rng.normal(size=(n, 3))
    if arms == 2:
        A = rng.binomial(1, 1 / (1 + np.exp(-(0.5 * W[:, 0]))))
    else:
        A = rng.integers(0, arms, size=n)
    lin = -0.3 + 0.6 * A + W[:, 0] - 0.5 * W[:, 1]
    Y = rng.binomial(1, 1 / (1 + np.exp(-lin))).astype(float)
    df = pd.DataFrame({"W1": W[:, 0], "W2": W[:, 1], "W3": W[:, 2], "A": A, "Y": Y})
    df["Yc"] = lin + rng.normal(size=n)
    df["cl"] = np.repeat(np.arange(n // 10), 10)[:n]
    df["w"] = rng.uniform(0.5, 2.0, size=n)
    df["R"] = rng.binomial(1, 0.85, size=n)
    df.loc[df.R == 0, "Y"] = np.nan
    df["Yfull"] = Y
    df["Z"] = rng.binomial(1, 1 / (1 + np.exp(-(0.3 * A + 0.3 * W[:, 0]))), size=n)
    return df

df = base()
PT = lambda **k: PointTreatment(outcome=k.pop("outcome", "Yfull"), treatment="A", adjustment=("W1", "W2", "W3"), **k)
cases = {
    "point tmle ate binary": lambda: CausalStudy(df, design=PT()).estimate(ATE(), method=tm, random_state=1),
    "point tmle rr": lambda: CausalStudy(df, design=PT()).estimate(RiskRatio(), method=tm, random_state=1),
    "point tmle or": lambda: CausalStudy(df, design=PT()).estimate(OddsRatio(), method=tm, random_state=1),
    "point tmle att": lambda: CausalStudy(df, design=PT()).estimate(ATT(), method=tm, random_state=1),
    "point tmle atc": lambda: CausalStudy(df, design=PT()).estimate(ATC(), method=tm, random_state=1),
    "point tmle levels": lambda: CausalStudy(df, design=PT()).estimate(CounterfactualMean(), method=tm, random_state=1),
    "point tmle natural course": lambda: CausalStudy(df, design=PT()).estimate(NaturalCourseMean(), method=tm, random_state=1),
    "point tmle par": lambda: CausalStudy(df, design=PT()).estimate(PopulationAttributableRisk(reference=0), method=tm, random_state=1),
    "point tmle paf": lambda: CausalStudy(df, design=PT()).estimate(PopulationAttributableFraction(reference=0), method=tm, random_state=1),
    "point tmle gaussian": lambda: CausalStudy(df, design=PT(outcome="Yc")).estimate(ATE(), method=TMLEMethod(models=gmodels, cross_fitting=cf, targeting=Targeting(q_bounds=(-8, 8))), random_state=1),
    "point tmle multi-arm": lambda: CausalStudy(base(arms=3), design=PT()).estimate(ATE(reference=0), method=tm, random_state=1),
    "point tmle clustered": lambda: CausalStudy(df, design=PT(cluster="cl")).estimate(ATE(), method=tm, random_state=1),
    "point tmle weights": lambda: CausalStudy(df, design=PT(weights="w")).estimate(ATE(), method=tm, random_state=1),
    "point tmle missing outcome": lambda: CausalStudy(df, design=PT(outcome="Y", missingness="R")).estimate(ATE(), method=tm_miss, random_state=1),
    "point tmle randomized": lambda: CausalStudy(df.assign(A=np.random.default_rng(3).binomial(1, 0.5, len(df))), design=PT(randomized=True)).estimate(ATE(), method=tm, random_state=1),
    "point tmle strata": lambda: CausalStudy(df.assign(S=(df.W3 > 0).astype(int)), design=PointTreatment(outcome="Yfull", treatment="A", adjustment=("W1","W2","W3","S"), strata=("S",))).estimate(ATE(), method=tm, random_state=1),
    "point tmle cde": lambda: CausalStudy(df, design=PT(intermediate="Z")).estimate(ControlledDirectEffect(intermediate=0.0), method=tm_int, random_state=1),
    "point ctmle": lambda: CausalStudy(df, design=PT()).estimate(ATE(), method=CollaborativeTMLEMethod(models=models, cross_fitting=cf), random_state=1),
    "point drtmle": lambda: CausalStudy(df, design=PT()).estimate(ATE(), method=DRTMLEMethod(models=models, cross_fitting=cf), random_state=1),
    "point adaptive_iptw": lambda: CausalStudy(df, design=PT()).estimate(ATE(), method=AdaptiveIPTWMethod(models=models, cross_fitting=cf), random_state=1),
    "point riesz": lambda: CausalStudy(df, design=PT()).estimate(ATE(), method=RieszTMLEMethod(models=ModelSpec(outcome_learner=LOG), cross_fitting=cf), random_state=1),
    "point tmle in-sample": lambda: CausalStudy(df, design=PT()).estimate(ATE(), method=TMLEMethod(models=models, cross_fitting=CrossFitting(enabled=False)), random_state=1),
}
from cleverly.datasets import make_longitudinal, make_point_survival, make_exact_readmission, make_shift_dose, make_treatment_rules
lf, _ = make_longitudinal(n=1200, seed=0)
def long_study():
    return CausalStudy(lf, design=LongitudinalTreatment(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=[c for c in lf.columns if c.startswith("C")] or None))
plans = {"always": 1, "never": 0}
for label, meth in {"ltmle": TMLEMethod, "sdr": SDRMethod, "gcomp": GComputationMethod, "ipw": IPWMethod}.items():
    cases[f"long {label}"] = (lambda meth=meth: long_study().estimate(RegimeContrast(plans, reference="never"), method=meth(models=ipwmodels if meth is IPWMethod else lmodels, cross_fitting=CrossFitting(n_folds=3, learner_folds=2) if meth in (TMLEMethod, SDRMethod) else CrossFitting(enabled=False)), random_state=1))
select = sys.argv[1:]
print("lf columns:", list(lf.columns))
for name, build in cases.items():
    if select and not any(s in name for s in select):
        continue
    try:
        res = build()
    except Exception as e:
        print(f"[{name}] BUILD {type(e).__name__}: {str(e)[:200]}"); continue
    keys = list(dict.fromkeys(str(k) for k in res.to_frame()["estimand"]))[:4]
    for key in keys:
        t0 = time.time()
        try:
            rep = res.diagnostics.refute(estimand=key, n_replicates=R, random_state=1)
            msg = "OK " + "; ".join(f"{t.name}:{t.rung}/{t.verdict}/{'-' if t.statistic is None else f'{t.statistic:.3g}'}" for t in rep.tests)
            str(rep.summary()); rep.to_frame()
        except Exception as e:
            msg = f"{type(e).__name__}: {str(e)[:240]}"
            if type(e).__name__ not in ("CapabilityError", "DataError"):
                msg += " @ " + traceback.format_exc().strip().splitlines()[-3].strip()[:160]
        print(f"[{name}] {key}: {time.time()-t0:.1f}s {msg}", flush=True)
