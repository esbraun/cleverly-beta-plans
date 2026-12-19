"""Capabilities, signatures and quickstart audit. Use pages.py's root argument."""
import ast, inspect, re, sys
from pathlib import Path
import numpy as np
import cleverly as c
from sklearn.linear_model import LogisticRegression
from cleverly.datasets import make_binary_outcome
np.random.seed(72113)
root = Path(sys.argv[1])
df, _ = make_binary_outcome(n=2000,seed=11)
study = c.CausalStudy(df, design=c.PointTreatment(outcome="Y",treatment="A",adjustment=("W1","W2","W3")))
e = study.identify(c.ATE())
print("Quickstart expects experimental for Riesz; capabilities expects supported on binary ATE")
r = e.estimate(method="riesz_tmle",outcome_learner=LogisticRegression(max_iter=1000), random_state=7)
s = r.estimates["ate"].support
print("Observed", s.label, s.row,s.reason, r.estimates["ate"].ci)
print("Expected five available methods, including Riesz and four named alternatives")
print(e.available_methods().summary())
print("Expected 360 (default learners) versus 20 (two explicit learners) candidate fits")
from sklearn.ensemble import HistGradientBoostingClassifier
print(e.planned_fits(random_state=7))
print(e.planned_fits(outcome_learner=HistGradientBoostingClassifier(max_iter=50,random_state=0), treatment_learner=LogisticRegression(max_iter=1000),random_state=7))
print("Expected group defaults to match settings.md")
guide=(root/"docs/user-guide/settings.md").read_text(encoding="utf8")
for group in ["ModelSpec","CrossFitting","Targeting","Inference","Runtime"]:
    signature = inspect.signature(getattr(c,group))
    rows = re.findall(r"^\| \x60(\w+)\x60 \| \x60(\w+)\x60 \| \x60([^\x60]+)\x60", guide.split("## Method options")[0], re.M)
    actual = {k:v.default for k,v in signature.parameters.items()}
    missing = actual.keys()-{k for k,kw,d in rows}
    print(group,len(actual),"not tabulated:",sorted(missing))
    for key,kw,d in rows:
        if key not in actual: continue
        try: val=ast.literal_eval(d)
        except (SyntaxError,ValueError): val=d
        if val!=actual[key]: print(group,key,"expected",repr(val),"observed",repr(actual[key]))
    try: signature.bind_partial(efa_bad_kw=True)
    except TypeError: pass
    else: raise AssertionError("missed control")
print("Expected arm estimands listed on capabilities page to admit TMLE")
for name in ["CounterfactualMean","ATE","RiskRatio","OddsRatio","ATT","ATC","NaturalCourseMean","PopulationAttributableRisk","PopulationAttributableFraction"]:
    try:
        m=study.identify(getattr(c,name)()).available_methods()
        print(name,[(v.name,v.available) for v in m])
    except Exception as error: print(name,type(error).__name__,error)

