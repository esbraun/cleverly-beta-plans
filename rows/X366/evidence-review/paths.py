from base import *
from cleverly.learners.crossfit import SplitPlan
from cleverly.estimators.serialize import dumps,loads
from cleverly.sensitivity.positivity import truncation_curve
from cleverly.interventions.learned import LearnedRule
z=d.copy()
z.loc[fold(0),"w"]=0.
p=SplitPlan.from_folds([random_partition(n,5,seed=i) for i in (1,2,0)])
for cv in (False,True):
    try:
        b=fit(z,estimands=("ate","ey0","ey1"),cv_evaluation=cv,targeting_scheme="fold",split_plan=p,repeats=3).single()
        b=loads(dumps(b))
        print("report",list(b.cv_targeting.fold_evaluated),list(b.cv_targeting.fold_estimates))
        b.cv_targeting.to_frame()
        b.cv_targeting.summary()
        print(b.estimates["ate"].psi,b.contrast(lambda y:y[1]-y[0],["ey0","ey1"]).psi)
        print("curve",len(truncation_curve(b,[.05,.1])))
    except Exception as e: print(type(e).__name__,str(e)[:180])
run(z,t="ey_learned_rule",learned_rule=LearnedRule(),cv_evaluation=True,split_plan=p,repeats=3)
run(z,CTMLE,selection_split=random_partition(n,5,seed=0).assignment.tolist(),selection_folds=5)
run(z,targeting_scheme="fold",max_iter=1)
run(z,targeting_scheme="fold",cross_fit=False)
for v in (2,3):
    w=np.ones(n)
    w[next(iter(random_partition(n,v,seed=0)))[1]]=0
    run(d.assign(w=w),n_folds=v,targeting_scheme="fold",t="att")
for col in (1,2):
    h=d.copy()
    for j,(_,ix) in enumerate(random_partition(n,5,seed=0)):
        if j==col: h.loc[ix,"a"]=0
    run(h,t="att",cv_evaluation=True)
    run(h,t="att")
