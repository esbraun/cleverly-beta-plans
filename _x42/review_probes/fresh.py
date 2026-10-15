import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
import sys, warnings
from concurrent.futures import ProcessPoolExecutor
def one(seed):
    warnings.filterwarnings("ignore")
    import numpy as np
    from sklearn.linear_model import LinearRegression, LogisticRegression
    from cleverly import CausalStudy, CrossFitting, LongPanel, ModelSpec, RegimeMean, Runtime, TMLEMethod, IPWMethod
    from cleverly.datasets import OFFER_WEEKS, make_sequential_offers, offers_protocol, win_back, win_back_then_ship
    from cleverly.learners import GLM
    from cleverly.longitudinal import DynamicRegimen, each_node
    panel,_=make_sequential_offers(20_000, seed=seed)
    logged={"none":"p_none","discount":"p_discount","shipping":"p_shipping"}
    design=LongPanel(unit="customer",time="week",treatment="offer",baseline=["tenure"],time_varying=["engaged"],censoring="consent",outcome="full_price",treatment_probabilities=logged)
    def rule(label,f): return DynamicRegimen(label, each_node(lambda h,week: f(h[f"engaged@{week}"]), OFFER_WEEKS), rule_kind="known")
    plans={"none":("none",)*3,"discount":("discount",)*3,"shipping":("shipping",)*3,"win_back":rule("win_back",win_back),"win_back_ship":rule("win_back_ship",win_back_then_ship)}
    lg=LogisticRegression(max_iter=1000,random_state=42)
    m=TMLEMethod(models=ModelSpec(outcome_learner=lg,pseudo_learner=LinearRegression(),censoring_learner=lg),cross_fitting=CrossFitting(n_folds=2),runtime=Runtime(random_state=42,n_jobs=1))
    eff=CausalStudy(panel,design=design,protocol=offers_protocol()).identify(RegimeMean(plans))
    r=eff.estimate(method=m)
    ip=eff.estimate(method=IPWMethod(models=ModelSpec(censoring_learner=GLM()),runtime=m.runtime))
    out={"seed":seed}
    for k in plans:
        out["ltmle_"+k]=r[f"ey_regimen[{k}]"].psi; out["ipw_"+k]=ip[f"ey_regimen[{k}]"].psi
    return out
if __name__=="__main__":
    import pandas as pd
    a,b=int(sys.argv[1]),int(sys.argv[2])
    with ProcessPoolExecutor(4) as ex: rows=list(ex.map(one,range(a,a+b)))
    pd.DataFrame(rows).to_csv(f"fresh_{a}.csv",index=False)
