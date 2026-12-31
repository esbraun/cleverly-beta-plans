"""python crossfit.py out.csv learners modes n first last [pooled] [strong]. Modes: ec estimated and cross-fitted, e estimated in sample, kc declared and cross-fitted.
Run from any folder. Set TMLE to a cleverly-tmle checkout at f692d5fe."""
import os,sys,time,warnings
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
H=os.path.dirname(os.path.abspath(__file__)); T=os.environ.get("TMLE","/home/user/cleverly-tmle")
sys.path[:0]=[H,H+"/../probes",H+"/../evidence",T]
warnings.simplefilter("ignore")
import screen as S, numpy as np
M=S.M
from cleverly.estimators import DRTMLE
from grid import Means,Shares
from sklearn.tree import DecisionTreeRegressor as TR,DecisionTreeClassifier as TC
A=sys.argv
LAW="strong" if "strong" in A else "two"
K=("reduced_outcome_learner","reduced_treatment_learner","reduced_mechanism_residual_learner")
lin=lambda:dict(zip(K,(S.LinearRegression(),S.LogisticRegression(C=np.inf,max_iter=2000),S.LinearRegression())))
def red(k):
    d=lin()
    if k=="lin": return d
    if k[0]=="r": d[K[2]]=Means(int(k[1:]))
    if k[0]=="q": d[K[0]]=Means(int(k[1:]))
    if k[0]=="t": d=dict(zip(K,(TR(min_samples_leaf=int(k[1:])),TC(min_samples_leaf=int(k[1:])),TR(min_samples_leaf=int(k[1:])))))
    return d
log=lambda:S.LogisticRegression(C=np.inf,max_iter=2000)
def one(a):
    k,known,cf,n,s=a
    f,_=M.draw(LAW,"binary",n,np.random.default_rng([991361,s,n])); t0=time.time()
    kw=dict(guard=()) if k=="plain" else red(k)
    try:
        r=DRTMLE(outcome_learner=log(),treatment_learner=log(),cross_fit=cf,reduced_crossfit="pooled" if "pooled" in A else "foldwise",n_folds=10,simultaneous=False,estimands=("ey0","ey1","ate"),random_state=0,**kw).fit(f,outcome="Y",treatment="A",covariates=["V","W"],treatment_probabilities={0:"p0",1:"p1"} if known else None).single()
        e=r.estimates["ate"]; t=S.truth(LAW); T=dict(ey0=t[0],ey1=t[1],ate=t[1]-t[0])
        h=[int(r.estimates[q].ci[0]<=T[q]<=r.estimates[q].ci[1]) for q in T]
        return [k,known,cf,n,s,e.psi-T["ate"],e.plugin_std_error,np.ptp(e.ci),*h,int(e.support.label=="supported"),time.time()-t0]
    except Exception as x: return [k,known,cf,n,s,None,None,None,None,None,None,type(x).__name__+str(x)[:80],time.time()-t0]
if __name__=="__main__":
    import multiprocessing as mp,csv
    out,ks,modes,n,a,b=A[1],A[2].split(","),A[3].split(","),int(A[4]),int(A[5]),int(A[6])
    J=[(k,"k" in m,"c" in m,n,s) for s in range(a,b) for k in ks for m in modes]
    with mp.Pool(4) as p,open(out,"a",newline="") as h:
        w=csv.writer(h)
        for r in p.imap_unordered(one,J): w.writerow(r);h.flush()
