"""X361: which support label do the undercovering arm-mean fits read? Default guards, declared mechanism, 1,000 rows, in sample or (CF=1) cross-fitted. Coverage by the library's own interval, split by label.
python armlabel.py draws first_seed laws outcomes learners"""
import sys,os;CF=os.environ.get("CF","0")=="1"
import measure as M,numpy as np,warnings
from collections import Counter
from multiprocessing import Pool
from cleverly.estimators import DRTMLE
from sklearn.linear_model import LinearRegression,LogisticRegression
def go(t):
    law,out,k,s=t;f,_=M.draw(law,out,1000,np.random.default_rng([s,1000]));warnings.simplefilter("ignore")
    r=DRTMLE(outcome_learner=LogisticRegression(C=np.inf,max_iter=2000) if out=="binary" else LinearRegression(),cross_fit=CF,simultaneous=False,random_state=0,estimands=("ate",),**M.reduced(k)).fit(f,outcome="Y",treatment="A",covariates=["V","W"],treatment_probabilities={0:"p0",1:"p1"}).single();e=next(iter(r.estimates.values()))
    try: ci=tuple(map(float,e.ci))
    except Exception as z: ci=None
    x=e.support;return t[:3],(e.psi,ci,str(getattr(x,"value",getattr(x,"label",x)))[:60],str(getattr(x,"reason",""))[:400],str(getattr(x,"row",getattr(x,"key","")))[:80])
if __name__=="__main__":
    m,s0=map(int,sys.argv[1:3]);L=[x.split(",") for x in sys.argv[3:6]];R={};b={(l,o):1. if o!="binary" else np.mean([M.draw(l,o,10**6,np.random.default_rng(i))[1].mean() for i in range(8)]) for l in L[0] for o in L[1]}
    with Pool(4) as p:
        for k,v in p.imap_unordered(go,[(l,o,k,s0+s) for l in L[0] for o in L[1] for k in L[2] for s in range(m)],4): R.setdefault(k,[]).append(v)
    for k,V in sorted(R.items()):
        for lab in sorted({v[2] for v in V}):
            W=[v for v in V if v[2]==lab and v[1]];print(*k,"|",lab,"| fits",len(W),"| cover",round(np.mean([v[1][0]<=b[k[:2]]<=v[1][1] for v in W]),3),"|",Counter(v[4] for v in W).most_common(1),"|",Counter(v[3] for v in W).most_common(1)[0][0],flush=True)
