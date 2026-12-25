"""Natural clustered laws, fitted (misspecified) propensity: base against now."""
from common import *
from sklearn.linear_model import LogisticRegression, LinearRegression, PoissonRegressor
from cleverly.estimators import TMLE
law, D, seed0 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv)>3 else 0
M,K=150,20
def draw(s):
    r=np.random.default_rng(s); c=np.repeat(np.arange(M),K)
    w=r.normal(size=M)[c] if law!="within" else r.normal(size=M*K)
    a=r.binomial(1, ex(np.where(w>0,1.2,-1.2)*np.minimum(np.abs(w),1.5)+.3*w*w-.3))
    if law=="rare":
        b=r.normal(size=M)[c]*.8
        mu=lambda a: np.exp(-7.2+1.2*np.clip(w,-3,3)+.4*a)
        p=np.minimum(mu(a)*np.exp(b-.32),.9); y=r.binomial(1,p).astype(float); up=1.
        t=[mu(0).mean(),mu(1).mean()]; q=lambda x: np.exp(-7.2+1.2*np.clip(x[:,1],-3,3)+.4*x[:,0]); 
    else:   # cost: half the clusters near zero, strong shared effect, wide bounds
        b=np.exp(r.normal(size=M)[c]*.6-.18)
        f=lambda a,w: 40*np.exp(1.2*np.clip(w,-3,3))*(1+.4*a)
        y=f(a,w)*b*r.gamma(8,1/8,size=M*K); up=1e5
        t=[f(0,w).mean(),f(1,w).mean()]; q=lambda x: f(x[:,0],x[:,1])
    return pd.DataFrame(dict(id=c,w=w,a=a,y=y)),up,t,q
out={}
for s in range(seed0,seed0+D):
    d,up,t,q=draw(s)
    if law=="rare" and min(d.y[d.a==1].sum(),d.y[d.a==0].sum())<1: continue
    for tag,al in (("auto",None),("1e-9",1-1e-9)):
        kw={} if al is None else {"alpha":al}
        lr=KnownClass(q) if law=="rare" else Known(q,up)
        try: r=TMLE(outcome_learner=lr,treatment_learner=LogisticRegression(),q_bounds=None if law=="rare" else (0,up),n_folds=2,random_state=0,estimands=["ate","ey"],**kw).fit(d,outcome="y",treatment="a",covariates=["w"],id="id").single()
        except Exception as e: print(s,tag,type(e),str(e)[:100]); continue
        for k,tr in (("ate",t[1]-t[0]),("ey[0]",t[0]),("ey[1]",t[1])):
            e=r[k]; out.setdefault((tag,k),[]).append((e.psi-tr,e.plugin_std_error,e.ci[0]<=tr<=e.ci[1],r.fluctuations["mean"].converged))
for k,v in sorted(out.items()):
    v=np.array(v,float); m=v[:,1].mean(); print(law,k,len(v),f"bias/SE={v[:,0].mean()/m:.3f} SD/SE={v[:,0].std()/m:.3f} SD={v[:,0].std():.5g} cover={np.nanmean(v[:,2]):.3f} conv={v[:,3].mean():.2f}")
