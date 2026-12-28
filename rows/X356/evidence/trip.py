"""X356: the reductions kept in the canonical columns, or stored in the user's columns and mapped back on entry to the loop. Largest move over codings. python trip.py [seeds]"""
import sys,warnings,numpy as np
from multiprocessing import Pool
from dataclasses import replace
import canon as C,size as S,coding as K
M=sys.modules["cleverly.estimators.tmle"];_f=M.solve_with_reduction;TRIP=[False]
def loop(*a,**k):
    def m(n):
        if not TRIP[0] or getattr(n,"reduced",None) is None: return n
        T=C.LAST["T"];p=len(T);I=np.linalg.inv(T);R=n.reduced
        def t(x):
            x=np.asarray(x)                                                     # (row, arm, term)
            return (x@I)@T
        return replace(n,reduced=replace(R,qr=t(R.qr),gr2=t(R.gr2)))
    return _f(*[m(x) if hasattr(x,"reduced") else x for x in a],**{q:m(x) if hasattr(x,"reduced") else x for q,x in k.items()})
M.solve_with_reduction=loop
def go(t):
    trip,law,p,g,s=t;TRIP[0]=trip;f=S.frame(s,600,law,"normal");f.pop("G");c=["V","W"][:p-1];o=[]
    for B in K.BS[p].values():
        C.CFG.update(BASIS="canon",B=B,DIGITS=10)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore");z=S.DRTMLE(outcome_learner=S.LinearRegression(),treatment_learner=S.LogisticRegression(C=np.inf),cross_fit=False,simultaneous=False,q_bounds=(-15.,35.),random_state=0,guard=g,effect_modification=S.EffectModification(S.Linear(c),S.Modifiers(c),"difference"),**S.learners("linear")).fit(f,outcome="Y",treatment="A",covariates=["V","W"]).single()
        T=C.LAST["T"];E=list(z.estimates.values());o.append((T@[e.psi for e in E])[-1]);se=(np.column_stack([e.influence_curve for e in E])@T.T)[:,-1].std()/600**.5
    return trip,np.ptp(o)/se
if __name__=="__main__":
    R={}
    with Pool(4) as q:
        for k,v in q.imap(go,[(t,l,p,g,s) for t in(False,True) for l in("both","q_wrong") for p in(2,3) for g in(("Q",),("Q","g")) for s in range(int(sys.argv[1]))]): R.setdefault(k,[]).append(v)
    for k,v in R.items(): print("through the user's columns" if k else "canonical columns kept",f"largest {max(v):.1e} SE, above 0.01 SE in {sum(x>.01 for x in v)} of {len(v)}")
