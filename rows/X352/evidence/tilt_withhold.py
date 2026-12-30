"""Tilted `par` and `paf` with missing outcomes: package fits (X334's build), the added part of plan rev 10, and the condition that withholds the bound.
The bound is withheld where the ratio is over LIMIT.
ratio = standard error with the exact change over that with the slope (`tilt_check`). Arguments: fits, seed, then the names of laws."""
import sys
from paf_tilt import *
from cleverly.sensitivity._tilt_targeting import TiltInputs
from ratio_hidden import tilt_check
#  rows, P(W=1), chance of treatment, risk [arm][W], chance to be observed [arm][W], gammas
def cells(q0,q1,r0,r1): return [[.7*q0,1.3*q0],[.7*q1,1.3*q1]],[[r0,r0-.2],[r1,r1-.2]]
LAW={"paf_missing":(3000,.5,.04,*cells(.05,.05,.9,.7),(-1,1,2)),"second":(4000,.5,.04,*cells(.03,.08,.95,.5),(-1,1,2)),"third":(4000,.5,.03,*cells(.05,.15,.9,.7),(-1,1,2)),"plain":(3000,.5,.3,*cells(.1,.2,.9,.7),(-1,1,2)),
 "edge":(2000,.25,.4,[[.05,.05],[.05,.22]],[[.9,.9],[.9,.01]],(2,)),"confirm":(1200,.30,.4,[[.05,.05],[.05,.27]],[[.9,.9],[.9,.01]],(2,)),
 "edge_one":(2000,.25,.4,[[.05,.05],[.05,.22]],[[.9,.9],[.9,.01]],(-1,1,)),"edge_mirror":(2000,.25,.4,[[.95,.95],[.95,.78]],[[.9,.9],[.9,.01]],(-2,-1))}
# just outside: the expected responders of the stratum (4, 8, 16, 30) are too many to be withheld often, and its risk makes one outcome value for all likely
for _m,_r,_u in((4,.02,.47),(8,.04,.69),(16,.08,.83),(30,.15,.90)):
    LAW["near_%d"%_m]=(2000,.25,.4,[[.05,.05],[.05,_u]],[[.9,.9],[.9,_r]],(1,2));LAW["near_%d_mirror"%_m]=(2000,.25,.4,[[.95,.95],[.95,round(1-_u,2)]],[[.9,.9],[.9,_r]],(-1,))
LIMIT=1.1   # fixed before the draws of seed 3550: the bound is withheld where the exact change raises the standard error by over this factor
def one(a):
    name,i,seed=a;n,w,g,q,p,GAM_=LAW[name];q=np.array(q);p=np.array(p);r=np.random.default_rng([seed,list(LAW).index(name),i]);W=r.binomial(1,w,n);A=r.binomial(1,g,n);R=r.binomial(1,p[A,W]);Y=np.where(R==1,r.binomial(1,q[A,W]),np.nan);obs=R==1;row=np.arange(n);pw=np.array([1-w,w]);pa=np.array([1-g,g])
    try:
        f=TMLE(outcome_learner=IX(),treatment_learner=LR(),missingness_learner=IX(),cross_fit=False,simultaneous=False,random_state=0,estimands=("ey0","ey_obs","paf","par")).fit(pd.DataFrame(dict(Y=Y,A=A,W=W,R=R)),delta="R",outcome="Y",treatment="A",covariates=["W"]).single();names=[k for k in f.estimates if k.startswith("par") or k.startswith("paf")];EST.clear();fr=missingness_tilt(f,list(map(float,GAM_)),estimands=names).to_frame()
    except Exception as x: return [(name,s,G,type(x).__name__,*[np.nan]*13) for s in("paf","par") for G in GAM_]
    rec=next(v for m,v in f.estimates.items() if m.startswith("ey0") or m.startswith("ey["))._record;I=TiltInputs(f,f.repeats[0]);grp=next(x for x in f.repeats[0].fluctuations if x!="natural_course");gb=I.propensity(grp);gh=LR().fit(W[:,None],A).predict_proba(W[:,None])[:,1];G=np.column_stack([1-gh,gh]);raw=rec.population.nodes[0].raw;yy=np.nan_to_num(Y);out=[]
    for gam in GAM_:
        es,cap=EST[float(gam)];s1,s0=cap["a"],cap["n"];Q,pi=s1.outcome,s1.mechanism;t=np.exp(gam);ka=pi+(1-pi)*t/(1+(t-1)*Q)**2;h=lambda u:t*u/(1+(t-1)*u);mm_=p*q+(1-p)*h(q);t0=(pw*mm_[0]).sum();to=(pa@mm_*pw).sum()
        tr=lambda s:tt.tilted_regression(s.outcome,s.mechanism,np.full((1,2),float(gam)));p0=tr(s1)[:,0].mean();po=tr(s0)[row,A].mean()
        for nm in names:
            e=es[nm];paf=nm.startswith("paf");truth=1-t0/to if paf else to-t0;b1,b0=(-1/po,p0/po**2) if paf else (-1.,1.)
            T,X,(m,v)=tilt_check(A,obs,Y,0,G,gb*pi,raw,pi,np.where(obs,yy-Q[row,A],0.),np.where(obs,yy-s0.outcome[row,A],0.),rec.predictions[0],b1,b0,ka,pi,gam)
            V=e._default_variance();P=lambda h:replace(e,scale="difference",bounds=None,skew_interval=True,variance=V+h,components=None,_record=None)._interval_limits(.05,0.);M=lambda z:(float(z[0]>truth),float(z[1]<truth));z,x,u=P(T),P(X),e.plugin_interval
            out.append((name,nm[:3],gam,fr[(fr.gamma==gam)&(fr.estimand==nm)].interval_status.iloc[0],*M(u),*M(z),*M(x),np.sqrt((V+X)/(V+T)),m,v,(z[1]-z[0])/(u[1]-u[0]),(x[1]-x[0])/(z[1]-z[0]),float(T>0),float(obs[(W==1)&(A==1)].sum()*100+yy[(W==1)&(A==1)&obs].sum())))
    return out
COL=["law","s","gamma","st","today_l","today_h","slope_l","slope_h","exact_l","exact_h","ratio","m","v","len","xlen","added","cell"]
if __name__=="__main__":
    N,seed=int(sys.argv[1]),int(sys.argv[2]);ks=sys.argv[3:] or list(LAW)
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame([x for y in P.map(one,[(k,i,seed) for k in ks for i in range(N)],chunksize=10) for x in y],columns=COL)
    D.to_csv("/tmp/x352/r10/last.csv")
    c=lambda f,a:"%.3f (%.3f, %.3f)"%(1-f[a+"_l"].mean()-f[a+"_h"].mean(),f[a+"_l"].mean(),f[a+"_h"].mean()) if len(f) else "-"
    for (k,s,gm),g in D.groupby(["law","s","gamma"],sort=False):
        f=g.dropna(subset=["ratio"]);print(k,s,"gamma %+g"%gm,len(f),g.st.value_counts().to_dict(),"| all: today",c(f,"today"),"slope",c(f,"slope"),"exact",c(f,"exact"),"length exact/slope %.2f"%f.xlen.mean())
        for F in(LIMIT,): u=f[f.ratio<=F];o=f[f.ratio>F];print("     limit %.1f: withheld %.4f | shown: today %s slope %s | withheld: slope %s"%(F,len(o)/len(f),c(u,"today"),c(u,"slope"),c(o,"slope")))
