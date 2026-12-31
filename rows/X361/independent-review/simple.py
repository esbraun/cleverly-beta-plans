"""python simple.py 200. Declared probabilities, in sample: the cubic the plan calls simple against no guard, on three harder laws.
Run from any folder. Set TMLE to a cleverly-tmle checkout at f692d5fe."""
import os,sys,time,warnings
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
H=os.path.dirname(os.path.abspath(__file__)); T=os.environ.get("TMLE","/home/user/cleverly-tmle")
sys.path[:0]=[H,H+"/../probes",H+"/../evidence",T]
warnings.simplefilter("ignore")
import screen as S, numpy as np
M=S.M
from cleverly.estimators import DRTMLE
# simple (cubic, 4 coefficients, plan keeps the guard) against no guard, declared g, in sample, hard laws
from scipy.special import expit
log=lambda:S.LogisticRegression(C=np.inf,max_iter=2000)
def law(name,n,r):
    V,W=r.normal(size=(2,n)); X=r.normal(size=n)
    if name=="flat":  # outcome model sees X only: its prediction is almost constant
        g=expit(.6*V-.4*W); m=lambda a:expit(.5*V+.5*W+.75*V*W+a*(.5+.5*V+.25*W)); cov=["X"]
    if name=="lowg":
        g=np.clip(expit(-1.5+1.2*V),.05,.95); m=lambda a:expit(-.5+V*V*.6+a*.5*V+.5*W); cov=["V","W"]
    if name=="trial":
        g=np.full(n,.5); m=lambda a:expit(.5*V+.5*W+.75*V*W+a*(.5+.5*V+.25*W)); cov=["V","W"]
    A=(r.random(n)<g)*1.; Y=(r.random(n)<m(A))*1.
    return M.pd.DataFrame(dict(Y=Y,A=A,V=V,W=W,X=X,p0=1-g,p1=g)),(m(1)-m(0)).mean(),cov
def one(a):
    nm,n,k,s=a
    f,_,cov=law(nm,n,np.random.default_rng([771361,s,n]))
    kw=dict(guard=()) if k=="plain" else M.reduced(k)
    try:
        r=DRTMLE(outcome_learner=log(),treatment_learner=log(),cross_fit=False,simultaneous=False,estimands=("ate",),random_state=0,g_bounds=(.01,.99),**kw).fit(f,outcome="Y",treatment="A",covariates=cov,treatment_probabilities={0:"p0",1:"p1"}).single()
        e=r.estimates["ate"]; return [nm,n,k,e.psi,e.plugin_std_error,*e.ci,e.support.label]
    except Exception as x: return [nm,n,k,None,None,None,None,type(x).__name__]
if __name__=="__main__":
    import multiprocessing as mp
    T={nm:np.mean([law(nm,2_000_000,np.random.default_rng([5,i]))[1] for i in range(4)]) for nm in("flat","lowg","trial")}
    J=[(nm,n,k,s) for nm in T for n in (500,1000) for k in("cubic","linear","plain") for s in range(int(sys.argv[1]))]
    with mp.Pool(4) as p: R=M.pd.DataFrame(p.map(one,J,20),columns="law n k psi se lo hi lab".split())
    R.to_csv("small.csv",index=False)
    for key,g in R.groupby(["law","n","k"]):
        ok=g.dropna(subset=["psi"]); t=T[key[0]]; h=(ok.lo<=t)&(t<=ok.hi)
        print(*key,"n",len(ok),"cov %.3f"%h.mean(),"SE/SD %.3f"%(ok.se.mean()/ok.psi.std()),"SD %.4f"%ok.psi.std(),"supported",int((ok.lab=="supported").sum()),"hits",int((h&(ok.lab=="supported")).sum()))
