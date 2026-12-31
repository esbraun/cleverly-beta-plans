"""In-sample arms: coverage by the arm's effective rows (the count the 160 floor reads). Correct models, 3 covariates, no cross-fitting."""
import os,sys
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[v]="1"
import warnings,numpy as np,pandas as pd; from multiprocessing import Pool
warnings.filterwarnings("ignore")
from cleverly.estimators import TMLE
from sklearn.linear_model import LinearRegression,LogisticRegression
ex=lambda x:1/(1+np.exp(-x)); Z=np.random.default_rng(0).normal(size=(500_000,3))
B=np.array([.5,.3,-.3]); G=np.array([.4,.3,.2])
def one(z):
    n,share,arms,kind,i=z; r=np.random.default_rng([413,31,i,n,int(100*share),arms]); x=r.normal(size=(n,3)); c=np.log(share/(1-share))
    e1=np.exp(c+x@B); e2=np.exp(-.3*x[:,0]) if arms==3 else 0*x[:,0]; p=np.column_stack([np.ones(n),e1,e2]); p/=p.sum(1)[:,None]
    a=(r.random(n)[:,None]>p.cumsum(1)).sum(1); m=lambda x,a:(-1+x@G+.5*(a==1))
    mu=m(x,a); y=r.binomial(1,ex(mu)) if kind=="bin" else mu+r.normal(size=n)
    t=np.mean(ex(m(Z,1))) if kind=="bin" else np.mean(m(Z,1)); t0=np.mean(ex(m(Z,0))) if kind=="bin" else np.mean(m(Z,0))
    d=pd.DataFrame(x,columns=list("UVW")); d["A"]=a; d["Y"]=y
    try: f=TMLE(cross_fit=False,estimands=("ate",),reference=0,outcome_learner=LogisticRegression(C=1e6) if kind=="bin" else LinearRegression(),treatment_learner=LogisticRegression(C=1e6),random_state=1).fit(d,outcome="Y",treatment="A",covariates=list("UVW")).single()
    except Exception as e: return [(n,share,arms,kind,"lost",np.nan,np.nan,np.nan,np.nan,repr(e)[:80])]
    k=next(k for k in f.estimates if k.startswith("ate") and ("1" in k or k=="ate")); e=f[k]; ci=e.plugin_interval
    ev=min(min((y[a==j]>.5).sum(),(y[a==j]<.5).sum()) for j in (0,1)) if kind=="bin" else 99
    return [(n,share,arms,kind,k,float(ci[0]<=t-t0<=ci[1]),e.leverage.label_count if e.leverage else np.nan,ev,(e.psi-t+t0)/np.sqrt(e.variance),e.inference)]
if __name__=="__main__":
    N=int(sys.argv[1]); C=[(n,s,arms,k,i) for n,s in((150,.2),(300,.1),(300,.3),(600,.1),(600,.2),(1500,.05)) for arms in(2,3) for k in("bin","cont") for i in range(N)]
    with Pool(4) as p: o=pd.DataFrame([r for x in p.map(one,C,chunksize=10) for r in x],columns="n share arms kind est cover count events z msg".split())
    o.to_csv("insample.csv.gz",index=False); o["bin"]=pd.cut(o["count"],[0,10,20,40,80,160,1e9])
    q=o[o.events>=10]; print(q.groupby(["arms","kind","bin"],observed=True).agg(n=("cover","size"),cover=("cover","mean"),sdz=("z","std")).round(3).to_string()); print(o[o.est=="lost"].msg.value_counts().head(3).to_string())
