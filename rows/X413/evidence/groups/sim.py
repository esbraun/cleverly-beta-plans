"""Laws x draws: does the interval cover, and what do the candidate counts say? python sim.py <set> <draws> <seed>"""
import sys, os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[v]="1"
import warnings, numpy as np, pandas as pd
from multiprocessing import Pool
warnings.filterwarnings("ignore")
from cleverly.estimators import TMLE
from sklearn.linear_model import LinearRegression, LogisticRegression
from reach import scan
ex=lambda x:1/(1+np.exp(-x)); LR=lambda:LogisticRegression(C=1e6)
def grp(n,s,p,b,d,known=False,bounds=(.005,.995),est="ey1"):
    def f(r):
        x=r.binomial(1,s,n); g=np.where(x,p,.5); a=r.binomial(1,g); y=r.binomial(1,b+d*x*a)
        t={"ey1":b+d*s,"ate":d*s}[est]
        return dict(X=x[:,None]*1.,g=g,a=a,y=y,t=t,known=known,bounds=bounds,est=est)
    return f
Z=np.random.default_rng(0).normal(size=(1_000_000,3))
def smooth(n,b,sd=None,est="ey1",bin0=-1.,p=1,cf=False,q=None):
    lin=lambda x:b*x[:,0]+(.3*x[:,1]-.3*x[:,2] if p==3 else 0)
    m=(lambda x,a: ex(bin0+.5*x[:,0]+.4*a)) if q is None else q
    if sd is not None: m=lambda x,a:x[:,0]+.3*a
    g0=ex(lin(Z)); 
    if est=="ey1": t=np.mean(m(Z,1))
    elif est=="ate": t=np.mean(m(Z,1)-m(Z,0))
    else: t=np.sum(g0*(m(Z,1)-m(Z,0)))/g0.sum()
    def f(r):
        x=r.normal(size=(n,3)); g=ex(lin(x)); a=r.binomial(1,g); mu=m(x,a)
        y=mu+sd*r.normal(size=n) if sd is not None else r.binomial(1,mu)
        return dict(X=x[:,:p],g=g,a=a,y=y,t=t,known=False,bounds="auto",est=est,cf=cf)
    return f
wrong=lambda x,a: ex(-1.5+.5*x[:,0]+a*(1.2*(x[:,0]<-1.2)))     # effect only where treatment is rare
wr2=lambda x,a: ex(-2+2.5*a*(x[:,0]>1.5))                       # control arm? effect where treated common
DEV={ "grp4 .65 lim.05":grp(6000,.04,.01,.1,.55,bounds=(.05,.95)),"grp4 .35 lim.05":grp(6000,.04,.01,.1,.25,bounds=(.05,.95)),
 "grp8 decl n1200":grp(1200,.08,.01,.1,.55,True),"grp2.1 decl n4000":grp(4000,.021,.015,.05,.8,True),
 "grp0.4 lim.05":grp(6000,.004,.003,.015,.835,bounds=(.05,.95)),"grp1 decl":grp(4000,.01,.02,.05,.8,True),"grp5 decl n2000":grp(2000,.05,.03,.1,.4,True),
 "good n200":smooth(200,.5),"good n1000":smooth(1000,.5),"fair n1000":smooth(1000,1.),"1.5 n1000":smooth(1000,1.5),"1.5 n5000":smooth(5000,1.5),
 "poor n1000":smooth(1000,2.),"poor n5000":smooth(5000,2.),"normal n200":smooth(200,.5,1.),"normal n1000":smooth(1000,.5,1.)}
def one(z):
    S,k,i,seed=z; L=SETS[S][k](np.random.default_rng([413,seed,i])); n=len(L["y"]); est=L["est"]
    d=pd.DataFrame(L["X"],columns=[f"X{j}" for j in range(L["X"].shape[1])]); cov=list(d.columns); d["A"]=L["a"]; d["Y"]=L["y"]
    binary=set(np.unique(L["y"]))<={0,1}
    try:
        f=TMLE(cross_fit=L.get("cf",False),estimands=(est,),outcome_learner=LR() if binary else LinearRegression(),treatment_learner=LR(),g_bounds=L["bounds"],random_state=1).fit(d,outcome="Y",treatment="A",covariates=cov,**({"treatment_probabilities":L["g"]} if L["known"] else {})).single()
        e=f[est]; ci=e.plugin_interval
    except Exception as x: return k,np.nan,*[np.nan]*7,repr(x)[:60]
    N=f.nuisance; G=np.asarray(N.propensity.values)
    raw=G; lo=5/(np.sqrt(n)*np.log(n)) if L["bounds"]=="auto" else L["bounds"][0]; G=np.clip(raw,lo,1-lo)
    Q=np.column_stack([np.asarray(N.outcome.arms[x]) for x in sorted(N.outcome.arms)]) if est!="ey1" else np.column_stack([np.zeros(n),np.asarray(N.outcome.arms[1.0])])
    D=np.asarray(e.influence_curve); R=1.
    if not binary: R=4*L["y"].std(); Q=np.full_like(G,.5)
    best=(0,np.nan,np.nan); bias=0.; dec=np.inf
    arms=[1] if est=="ey1" else [0,1] if est=="ate" else [0]
    for a in arms:
        h=np.ones(n) if est!="att" else raw[:,1]/L["a"].mean()
        gb,gr=G[:,a],np.clip(raw[:,a],1e-9,1); c=h/gb
        DA=D
        if est=="ate" and os.environ.get("ARM"): y0=Q[:,a] if binary else np.asarray(N.outcome.arms[float(a)]); DA=(L["a"]==a)/gb*(L["y"]-y0)+y0-y0.mean()  # the mean's own curve
        best=max(best,scan(c,gr,h,Q[:,a],DA,R),key=lambda v:v[0])
        b=np.abs(h*(1-gr/gb)); 
        if b.sum()>1e-12: qq=(b*Q[:,a]).sum()/b.sum(); bias=max(bias,b.mean()*R*max(qq,1-qq))
        o=np.argsort(-c*c*gr); v=np.cumsum((c*c*gr)[o]); dec=min(dec,gr[o][:np.searchsorted(v,v[-1]/2)+1].sum())
    se=np.sqrt(e.variance)
    return k,float(ci[0]<=L["t"]<=ci[1]),best[0],best[1],best[2],bias/se,dec,(ci[1]-ci[0]),e.support.label!="supported",""
SETS={"dev":DEV}
import holdout; SETS.update(holdout.sets(grp,smooth,ex))
def report(o):
    o=o.copy(); o["g1"]=o.r>1; o["lim"]=o.bias>.66; o["old"]=o.dec<20
    def s(d):
        x=dict(cover=d.cover.mean(),err=d.cover.isna().mean(),today=d.today.mean(),group=d.g1.mean(),limit66=d.lim.mean(),limit25=(d.bias>.25).mean(),half20=d.old.mean(),r50=d.r.median(),m50=d.m.median(),share=d.share.median())
        for nm,fl in (("group|lim",d.g1|d.lim),("+half20",d.g1|d.lim|d.old)):
            q=~fl; x["fire "+nm]=fl.mean(); x["n "+nm]=q.sum(); x["cov silent "+nm]=d.cover[q].mean()
        return pd.Series(x)
    pd.set_option("display.width",250,"display.max_columns",40); print(o.groupby("law",sort=False).apply(s,include_groups=False).round(3).to_string())
if __name__=="__main__":
    S,n,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); keys=[k for k in SETS[S] if len(sys.argv)<5 or k.split()[0] in sys.argv[4].split(",")]
    with Pool(4) as p: o=pd.DataFrame(p.map(one,[(S,k,i,seed) for k in keys for i in range(n)],chunksize=10),columns="law cover r m share bias dec width today msg".split())
    o.to_csv(f"{S}-{seed}{os.environ.get('ARM','')}.csv.gz",index=False); report(o); print(o.msg[o.msg!=""].value_counts().head())
