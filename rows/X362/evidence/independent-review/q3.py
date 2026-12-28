"""Plans without a fitted policy, or with one policy in every fold: same bytes on base and head."""
import sys,hashlib; sys.argv=["x","none","none"]
src=open("diff.py").read(); exec(src[:src.index('if __name__')])
from cleverly.interventions import Stochastic,DoseQuantile
def h(r):
    m=hashlib.sha256()
    for k,f in r.fits.items():
        for nn,x in sorted(arrays(f).items()): m.update(nn.encode()); m.update(np.ascontiguousarray(np.nan_to_num(np.asarray(x,float))).tobytes())
    for e in r.estimates.values(): m.update(np.float64([e.psi,e.plugin_std_error]).tobytes())
    return m.hexdigest()[:16]
kw=dict(outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),q_bounds=(-8.,12.),random_state=0,simultaneous=False)
def go(E,nodes,tr,ct,V,**x):
    return E([L.DynamicRegimen("q",nodes),],n_folds=V,**kw,**x).fit(D,treatment=tr,baseline=["W"],time_varying=[[],["L2"],["L3"]],outcome="Y",**({"continuous_treatment":ct} if ct else {}))
st=Stochastic(lambda q:np.tile([.2,.3,.5],(len(q),1)),"s",density_kind="known"); C=["A1","A2","A3"]; Z=["A1","D2","A3"]; X=["A1",["A2","D2"],"A3"]
cap=lambda t:Shift(.5,cap=DoseQuantile(.8),target=t)
for E in (L.LTMLE,L.SDR):
    for V in (1,4):
        cases=[("mix",(CAT2[2],CAT[3],keep),C,None),("stoch",(st,CAT[1],keep),C,None),("dose",(keep,DOSE[1],keep),Z,["D2"]),("mixed",(keep,MIX[3],keep),X,["D2"]),("tuned-pop",(keep,cap("population"),keep),Z,["D2"])]
        if V>1: cases+=[("tuned-fold",(CAT[1],cap("fold_average"),keep),Z,["D2"]),("fitted-one-policy",(keep,None,keep),C,None),("fitted-dose-det",(keep,"d",keep),Z,["D2"])]
        for nm,nodes,tr,ct in cases:
            for ra in ([None] if ct is None else ["density","classifier"]):
                nd=tuple(fp((CAT[1],)*4) if z is None else fp((Shift(.5,cap=None),Shift(-.4,cap=None))*2) if isinstance(z,str) else z for z in nodes)
                try: out=h(go(E,nd,tr,ct,V,**({"ratio":ra} if ra else {})))
                except Exception as e: out=type(e).__name__+str(e)[:80]
                print(E.__name__,V,nm,ra,out,flush=True)
