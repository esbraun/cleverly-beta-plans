"""P07: verdict labels (C5) on the registered refuter configurations, and the axis the nearest row differs on otherwise."""
import sys, warnings
warnings.simplefilter("ignore")
sys.argv = [sys.argv[0], "__none__"]
exec(open(__file__.replace("p07_labels.py", "p06_family_sweep.py")).read().split("select = sys.argv[1:]")[0])
from cleverly.datasets import make_longitudinal
df2 = base(n=2400, seed=5)
configs = {
    "T-binary n2400 5 folds GLM": lambda: CausalStudy(df2, design=PT()).estimate(ATE(), method=tm, random_state=1),
    "T-gauss n2400 5 folds GLM": lambda: CausalStudy(df2, design=PT(outcome="Yc")).estimate(ATE(), method=TMLEMethod(models=gmodels, cross_fitting=cf, targeting=Targeting(q_bounds=(-8, 8))), random_state=1),
    "T-binary n2400 10 folds GLM": lambda: CausalStudy(df2, design=PT()).estimate(ATE(), method=TMLEMethod(models=models, cross_fitting=CrossFitting(n_folds=10, learner_folds=3)), random_state=1),
    "T-binary n2400 RR": lambda: CausalStudy(df2, design=PT()).estimate(RiskRatio(), method=tm, random_state=1),
    "LTMLE n1200 no censoring": lambda: CausalStudy(make_longitudinal(n=1200, seed=0, censoring=False)[0], design=LongitudinalTreatment(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]])).estimate(RegimeContrast(plans, reference="never"), method=TMLEMethod(models=ModelSpec(outcome_learner=GLM(family="binomial"), treatment_learner=LOG), cross_fitting=CrossFitting(n_folds=5, learner_folds=2)), random_state=1),
}
for name, build in configs.items():
    res = build()
    key = str(res.to_frame()["estimand"].iloc[0])
    rng = np.random.default_rng(2)
    ctrl = rng.binomial(1, 0.4, size=res.data.n).astype(float)
    rep = res.diagnostics.refute(estimand=key, random_state=1, tests=("placebo", "random_common_cause", "subset", "negative_control_outcome"), negative_control_outcome=ctrl)
    print(f"== {name} [{key}] support={res.to_frame()['support'].iloc[0]}")
    for t in rep.tests:
        print(f"   {t.name}: rung={t.rung} verdict={t.verdict} passed={t.passed} stat={t.statistic}")
    full = str(rep.summary(detail="full"))
    i = full.find("What each test was compared with")
    print("   " + full[i:i + 1400].replace("\n", "\n   "))
