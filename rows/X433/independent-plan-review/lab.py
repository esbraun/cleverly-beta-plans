import sys,warnings; warnings.simplefilter("ignore")
from pathlib import Path
P=Path(__file__).resolve().parents[2]; sys.path[:0]=[f"{P}/X428/independent-plan-review"]
import clus,collections
c=collections.Counter()
for i in range(70000,70040):
    d,cov,t0,o=clus.draw("small12",i)
    f=clus.c.TMLE(outcome_learner=clus.c.ix(),treatment_learner=clus.LR(),missingness_learner=clus.c.ix(),cross_fit=False,simultaneous=False,random_state=i,estimands=("par",)).fit(d,outcome="Y",treatment="A",delta="R",covariates=cov).single()
    e=f["par"]; c[(e.support.label,str(e.support.reason)[:110],e.ci[0]<=o-t0<=e.ci[1])]+=1
print(*c.items(),sep="\n")
