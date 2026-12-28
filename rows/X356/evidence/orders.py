"""X356: exact tie (a balanced factor of 3) and rows of weight zero: move of the first dummy's coefficient, in SE, over row orders and over units of the dummies,
in the user's and the canonical basis. python orders.py [seeds]"""
import sys,warnings,numpy as np,pandas as pd
from multiprocessing import Pool
from scipy.special import expit
import canon as C,size as S
BS={"own":np.eye(3),"units":np.array([[1.,5,-2],[0,10,0],[0,0,.01]])}
def go(t):
    kind,zero,known,s=t;n=600;r=np.random.default_rng(300+s);F=np.arange(n)%3;W=r.normal(size=n);g=expit(.7*W+.4*(F==1));A=(r.random(n)<g)*1.
    f=pd.DataFrame(dict(F1=(F==1)*1.,F2=(F==2)*1.,W=W,A=A,Y=W**2+W+A*(1+(F==1)+.5*W)+r.normal(size=n),p0=1-g,p1=g,w=(r.random(n)>.15)*1. if zero else 1.));o={}
    kw=dict(treatment_probabilities={0:"p0",1:"p1"}) if known else {}
    if zero: kw.update(weights="w",**(dict(mechanism_law="target") if known else {}))
    for b in("mix","canon"):
        for lab,B,perm in(("own",BS["own"],0),("o1",BS["own"],1),("o2",BS["own"],2),("units",BS["units"],0)):
            h=f if not perm else f.iloc[np.random.default_rng(perm).permutation(n)].reset_index(drop=True);C.CFG.update(BASIS=b,B=B,DIGITS=10)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                z=S.DRTMLE(outcome_learner=S.LinearRegression(),**({} if known else dict(treatment_learner=S.LogisticRegression(C=np.inf))),simultaneous=False,cross_fit=False,q_bounds=(-40.,40.),random_state=0,effect_modification=S.EffectModification(S.Linear(["F1","F2"]),S.Modifiers(["F1","F2"]),"difference"),**S.learners(kind)).fit(h,outcome="Y",treatment="A",covariates=["F1","F2","W"],**kw).single()
            T=C.LAST["T"];E=list(z.estimates.values());o[b,lab]=(T@[e.psi for e in E])[1];se=(np.column_stack([e.influence_curve for e in E])@T.T)[:,1].std()/n**.5
        for m,ls in(("orders",("own","o1","o2")),("units",("own","units"))): o[b,m]=np.ptp([o[b,l] for l in ls])/se
    return t[:3],{k:v for k,v in o.items() if k[1] in("orders","units") and not np.isnan(v)}
if __name__=="__main__":
    n=int(sys.argv[1]);R={}
    with Pool(4) as p:
        for k,o in p.imap(go,[(k,z,q,s) for k in("tree","linear") for z in(0,1) for q in(0,1) for s in range(n)],2): R.setdefault(k,[]).append(o)
    for (k,z,q),v in R.items(): print(k,"weights 0 and 1" if z else "no weights","declared" if q else "estimated","| largest move, SE:",", ".join(f"{'user' if b=='mix' else 'canonical'} {m} {max(o[b,m] for o in v):.0e}" for b in("mix","canon") for m in("orders","units")),flush=True)
