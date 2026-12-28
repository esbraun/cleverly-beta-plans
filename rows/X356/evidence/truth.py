"""X356: which coding is right? Error of the slope against the truth (1) over draws, by coding, DRTMLE against TMLE, and the shares that exit on tolerance or warn. Both bases, two codings. python truth.py [seeds] [n]"""
import sys,warnings,numpy as np
from multiprocessing import Pool
import size as S
from cleverly.estimators import TMLE
def tm(t):
    import canon;canon.CFG["BASIS"]="raw";kind,law,mod,guard,known,seed,(lo,hi),kw=t;f=S.frame(seed,kw,law,mod);f.pop("G")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r=TMLE(outcome_learner=S.LinearRegression(),treatment_learner=S.LogisticRegression(C=np.inf),cross_fit=False,simultaneous=False,q_bounds=(-15.,35.),random_state=0,effect_modification=S.EffectModification(S.Linear(["V"]),S.Modifiers(["V"]),"difference")).fit(f,outcome="Y",treatment="A",covariates=["V","W"]).single()
    e=list(r.estimates.values())[-1];return t,(e.psi,e.plugin_std_error,"","newton",0)
if __name__=="__main__":
    import canon as C,coding as K
    n=int(sys.argv[1]);m=int(sys.argv[2]) if len(sys.argv)>2 else 600
    K.BS[2]={"own":K.BS[2]["own"],"50+10V":K.BS[2]["50+10V"]};R={}
    with Pool(4) as p:
        for t,o in p.imap(K.go,[(k,l,"normal",2,("Q","g"),s,m) for l in("both","g_wrong") for k in("linear","tree") for s in range(n)],2):
            if isinstance(o,str): print(t,o);continue
            for q,x in o.items(): R.setdefault((t[1],t[0],*q),[]).append(x)
        T=p.map(tm,[("tmle",l,"normal",0,0,s,(0,1),m) for l in("both","g_wrong") for s in range(n)])
    for t,o in T: R.setdefault((t[1],"tmle","",""),[]).append(o)
    for k,v in sorted(R.items()):
        e=np.array([o[0] for o in v])-1;se=np.array([o[1] for o in v]);print(*k,"n",len(v),f"bias {e.mean():+.3f} sd {e.std():.3f} rmse {np.sqrt((e**2).mean()):.3f} mean se {se.mean():.3f}")
