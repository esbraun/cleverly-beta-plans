"""Can the reworded 1% stop fire? Stratified model of evidence/exact.py: a subgroup coefficient is withheld; is a mean or contrast of its plans withheld by the joint rule too?"""
import sys,os; sys.path[:0]=["/tmp/rv"]
from lib import *
from cleverly.inference.influence import bound_hides
CF=[("0.08",-.15,.8,8000),("auto",-1.2,-1.3,8000),("auto",-1.2,-1.8,8000)]
def one(a):
    j,s=a; b,a0,sh,n=CF[j]; g={}; sys.argv=["x","-","strat","l","1",b,str(a0),str(sh),str(n),"1","3389","1"]
    warnings.simplefilter("ignore"); exec(open("/home/user/cleverly-beta-plans/rows/X338/evidence/msmr.py").read().split("\ndef one(s)")[0],g)
    d=g["law"](n,np.random.default_rng([90214,j,s])); C,Q=g["C"],g["R"]
    try:
        r=rule(g["fit"](d,b)); f=LTMLE(g["PL"],reference="never",g_bounds=b if b=="auto" else (float(b),1.),n_folds=1,outcome_learner=C(),pseudo_learner=Q(),treatment_learner=C(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["S","W"],time_varying=[[],["L2"]])
    except Exception as e: return [dict(j=j,k="refused",held=False,plan=False)]
    p=any(bound_hides(e.bound_ratio,e.omission_reach) for e in f.estimates.values())
    return [dict(j=j,k=k,held=v["hold"],plan=p) for k,v in r.items()]
if __name__=="__main__":
    with ProcessPoolExecutor(2) as ex: D=pd.DataFrame([x for z in ex.map(one,[(j,s) for j in range(3) for s in range(60)],chunksize=3) for x in z])
    D["charge"]=D.held&~D.plan
    for (j,k),g in D.groupby(["j","k"]): print(CF[j],k,"fits",len(g),"held",g.held.sum(),"chargeable",g.charge.sum())
