"""Same fits without msm: public status of the plan contrast(s) beside the coefficient's joint decision."""
import sys; sys.path[:0]=["/tmp/rv","/home/user/cleverly-tmle"]
import three
from three import *
from lossc import few,fl,c
from cleverly.inference.influence import bound_hides
def one(a):
    kind,s=a; warnings.simplefilter("ignore"); st="truncated_cumulative_plugin"
    if kind=="loss":
        fr=fl.draw(c.law,few.sample_rng("loss_confounded",s,0)); r=rule(fl.fit(c.law,fr))["d"]; old=fl.LTMLE
        fl.LTMLE=lambda *a,**k:old(*a,**{x:y for x,y in k.items() if x!="msm"}); 
        try: g=fl.fit(c.law,fr)
        finally: fl.LTMLE=old
    else:
        d=three.law(4000,np.random.default_rng([4402,25,4000,s]),2.5)[0]; r=rule(three.fit(d,"auto"))["W"]
        g=LTMLE(P,reference="p000",g_bounds="auto",n_folds=1,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2","A3"],baseline=["W"],time_varying=[["L1"],["L2"],["L3"]])
    es=[e for k,e in g.estimates.items() if k.startswith("ate")]
    return dict(kind=kind,held=r["hold"],n=len(es),wh=sum(e.inference==st for e in es),t1=sum(bound_hides(e.bound_ratio,e.omission_reach) for e in es))
if __name__=="__main__":
    with ProcessPoolExecutor(2) as ex: D=pd.DataFrame(list(ex.map(one,[("loss",s) for s in range(150)]+[("three",s) for s in range(90)],chunksize=5)))
    print(D.groupby(["kind","held"]).agg(fits=("n","size"),contrasts=("n","sum"),withheld=("wh","sum"),by_joint=("t1","sum"),any_joint=("t1",lambda x:(x>0).sum())))
