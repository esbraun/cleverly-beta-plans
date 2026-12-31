"""One visit, rule of rev 2, on the library's fitted chances and predictions. Shown intervals only. Three estimates per ATE law: both means and the contrast, whose
mark is the union of its means. python sim2.py <draws> <seed> <part of 4>"""
import os,sys
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[v]="1"
import numpy as np,pandas as pd,warnings
from multiprocessing import Pool
warnings.filterwarnings("ignore")
import sim; from sim import LR,LinearRegression,TMLE,ex
from rule2 import limit_bias
from simple import half,unit
def mixed(n,s,p,lo,hi,known=True,est="ey1",split=.5,rest=.1,g0=.5):
    "a rarely treated group, half with risk hi in both arms, half with lo untreated and hi-.08 treated; the outcome model has main effects only"
    def f(r):
        x=r.binomial(1,s,n); z=r.binomial(1,split,n)*x; g=np.where(x,p,g0); a=r.binomial(1,g); m1=np.where(x,np.where(z,hi,hi-.08),rest); m0=np.where(x,np.where(z,hi,lo),rest)
        y=r.binomial(1,np.where(a,m1,m0)); t=dict(ey1=(1-s)*rest+s*(split*hi+(1-split)*(hi-.08)),ate=s*(1-split)*(hi-.08-lo))[est]
        return dict(X=np.c_[x,z]*1.,g=g,a=a,y=y,t=t,known=known,bounds=(.005,.995),est=est)
    return f
X={"X1 mixed 5% n4000":mixed(4000,.05,.02,.01,.99),"X2 mixed 3.2% n6250":mixed(6250,.032,.02,.01,.99),"X3 mixed 8% n2000 est":mixed(2000,.08,.04,.1,.9,known=False),"X4 mixed 4% n3000 ate":mixed(3000,.04,.03,.05,.85,est="ate"),
   "X5 mixed 10% n1500 ate":mixed(1500,.10,.05,.1,.7,known=False,est="ate",rest=.3)}
def rare(n,s,p,b,l,t,est="ey1"):
    def f(r):
        x=r.binomial(1,s,n); g=np.where(x,p,.5); a=r.binomial(1,g); y=r.binomial(1,np.where(x,np.where(a,t,l),b)); return dict(X=x[:,None]*1.,g=g,a=a,y=y,t=(1-s)*b+s*t if est=="ey1" else s*(t-l),known=True,bounds=(.005,.995),est=est)
    return f
X.update({"R6490":rare(3000,.32,.03,.04,.001,.05),"R6491":rare(3000,.32,.03,.04,.04,.04),"R6492":rare(4000,.2,.04,.02,.002,.04),"R6495":rare(3000,.35,.03,.05,.005,.06),"R8641":rare(3000,.32,.03,.04,.04,.04,"ate"),"R8643":rare(2000,.08,.04,.1,.12,.72,"ate"),"R8644":rare(2000,.05,.5,.1,.1,.6,"ate")})
ALL={**sim.SETS["dev"],**{k:v for s in sim.SETS if s!="dev" for k,v in sim.SETS[s].items()},**X}
def one(z):
    k,i,seed=z; L=ALL[k](np.random.default_rng([415,seed,i])); n=len(L["y"]); est=L["est"]
    d=pd.DataFrame(L["X"],columns=[f"X{j}" for j in range(L["X"].shape[1])]); cov=list(d.columns); d["A"]=L["a"]; d["Y"]=L["y"]; b=set(np.unique(L["y"]))<={0,1}
    try: f=TMLE(cross_fit=L.get("cf",False),estimands=(est,),outcome_learner=LR() if b else LinearRegression(),treatment_learner=LR(),g_bounds=L["bounds"],random_state=1).fit(d,outcome="Y",treatment="A",covariates=cov,**({"treatment_probabilities":L["g"]} if L["known"] else {})).single(); e=f[est]
    except Exception as x: return k,np.nan,np.nan,np.nan,np.nan,np.nan,0
    ci=e.ci if e.supplies_inference else None; N=f.nuisance; g0=np.asarray(N.propensity.values); lo=5/(np.sqrt(n)*np.log(n)) if L["bounds"]=="auto" else L["bounds"][0]; G=np.clip(g0,lo,1-lo); g0=np.clip(g0,1e-9,1)
    arms=[1] if est=="ey1" else [0,1] if est=="ate" else [0]; D=np.asarray(e.influence_curve); R=1. if b else 4*L["y"].std(); own=un=bias=0.; dec=9e9; A=L["a"]
    for a in arms:
        Q=np.asarray(N.outcome.arms[float(a)]); h=np.ones(n) if est!="att" else g0[:,1]/A.mean(); c=h/G[:,a]; q=np.clip(Q,0,1) if b else None
        DA=(h*(A==a)/G[:,a]*(L["y"]-Q)+(Q-Q.mean())) if est=="ate" else D
        own=0.; un=max(un,unit(c,g0[:,a],h,R,np.sqrt((DA**2).sum())))
        bias=max(bias,limit_bias(h,g0[:,a],G[:,a],q if b else np.full(n,.5),R)/np.sqrt((DA**2).sum()/n/n)); dec=min(dec,half(c,g0[:,a]))
    return k,float(ci[0]<=L["t"]<=ci[1]) if ci is not None else np.nan,own,un,bias,dec,int(e.support.label=="supported")
def table(o):
    def s(d):
        w=~d.cover.isna(); r=dict(cover=d.cover.mean())
        for nm,f in dict(half12=d.dec<12,half20=d.dec<20,unit=d.un>1,limit=d.bias>.65,g12=(d.dec<12)|(d.un>1)|(d.bias>.65),g20=(d.dec<20)|(d.un>1)|(d.bias>.65),today=d["sup"]==0).items():
            r[nm]=f[w].mean()
            if nm in("g12","g20","today"): q=~f&w; r[nm+"_cs"]=d.cover[q].mean(); r[nm+"_n"]=q.sum()
        return pd.Series(r)
    return o.groupby("law",sort=False).apply(s,include_groups=False).round(3)
if __name__=="__main__":
    n,seed,part=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; ks=list(ALL); ks=ks[int(part)::4] if part.isdigit() else [k for k in ks if k.split()[0] in part.split(",")]
    with Pool(4) as p: o=pd.DataFrame(p.map(one,[(k,i,seed) for k in ks for i in range(n)],chunksize=10),columns="law cover own un bias dec sup".split())
    o.to_csv(f"simple1-{seed}-{part}.csv.gz",index=False); pd.set_option("display.width",220); print(table(o).to_string())
