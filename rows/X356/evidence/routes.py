"""X356: other routes of the DRTMLE projection, slope by coding (own, 50+10V, V/100) in the user's and the canonical basis. python routes.py"""
import warnings,numpy as np
from multiprocessing import Pool
import canon as C,size as S,coding as K
R={"cross-fitted, pooled":dict(cross_fit=True,n_folds=5,reduced_crossfit="pooled"),"cross-fitted, foldwise":dict(cross_fit=True,n_folds=5,reduced_crossfit="foldwise"),"weights":dict(cross_fit=False),"clusters":dict(cross_fit=False),"three arms":dict(cross_fit=False),"known mechanism":dict(cross_fit=False,g_bounds=(.001,.999)),
 "scaled_var":dict(cross_fit=False,stopping="scaled_var"),"step_bound":dict(cross_fit=False,step_bound=.05),"order benkeser":dict(cross_fit=False,update_order="benkeser")}
def go(t):
    name,kind,seed=t;f=S.frame(seed,600,"q_wrong","normal");r=np.random.default_rng(99+seed);fk={};o=[]
    g=f.pop("G")
    if name=="weights": f["w"]=np.exp(.7*r.normal(size=600));fk=dict(weights="w")
    if name=="clusters": f["c"]=np.arange(600)//4;fk=dict(id="c")
    if name=="three arms": f["A"]=np.where(r.random(600)<.3,2,f["A"])
    if name=="known mechanism": f["p0"]=1-g;f["p1"]=g;fk=dict(treatment_probabilities={0:"p0",1:"p1"})
    for basis in("mix","canon"):
        v=[]
        for k in("own","50+10V","V/100"):
            C.CFG.update(BASIS=basis,B=K.BS[2][k],DIGITS=10)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                try: z=S.DRTMLE(outcome_learner=S.LinearRegression(),treatment_learner=S.LogisticRegression(C=np.inf),simultaneous=False,q_bounds=(-15.,35.),random_state=0,effect_modification=S.EffectModification(S.Linear(["V"]),S.Modifiers(["V"]),"difference",**(dict(treatment=1,reference=0) if name=="three arms" else {})),**S.learners(kind),**R[name]).fit(f,outcome="Y",treatment="A",covariates=["V","W"],**fk).single()
                except Exception as e: return t,type(e).__name__+": "+str(e)[:220]
            b=C.LAST["T"]@np.array([e.psi for e in z.estimates.values()]);v.append(b[1]);se=list(z.estimates.values())[1].plugin_std_error
            if basis=="mix" and k=="own": s0=se
        o.append(np.ptp(v)/s0)
    return t,o
if __name__=="__main__":
    with Pool(4) as p:
        for t,o in p.imap(go,[(n,k,0) for n in R for k in("linear","tree")]): print(*t[:2],o if isinstance(o,str) else f"moves, SE: user {o[0]:.1e}, canonical {o[1]:.1e}",flush=True)
