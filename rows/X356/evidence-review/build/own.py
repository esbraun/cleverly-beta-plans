"""Own computation of the X356 rule, sharing no transform code with the library."""
import sys, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.base import clone
from sklearn.tree import DecisionTreeRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.bases import Modifiers, UserBasis
from cleverly.effect_modification import EffectModification
from cleverly.estimators import DRTMLE
seed=int(sys.argv[1])
def draw(seed,n=700):
    r=np.random.default_rng([77,seed]); v=r.gamma(2,1,n); u=r.binomial(1,.4,n)*1.; x=r.normal(size=n)
    p=1/(1+np.exp(-.3*(v-2)-.5*x)); p=np.clip(p,.1,.9); a=(r.random(n)<p)*1.
    y=x*v+a*(1+.5*v-u)+r.standard_t(5,n)
    w=r.exponential(size=n); w[r.random(n)<.1]=0
    return pd.DataFrame(dict(Y=y,A=a,v=v,u=u,x=x,p=p,w=w))
def gs(phi,w,const_first):
    """Modified Gram-Schmidt in long double under the weights."""
    o=[const_first]+[j for j in range(phi.shape[1]) if j!=const_first]
    w=np.asarray(w,np.longdouble); w=w/w.sum()
    Z=[]
    for j in o:
        c=phi[:,j].astype(np.longdouble)
        for _ in range(3):
            for z in Z: c=c-(w*c*z).sum()*z
        Z.append(c/np.sqrt((w*c*c).sum()))
    Z=np.column_stack(Z)
    # phi = Z @ M, M by projection
    M=(Z*w[:,None]).T@phi.astype(np.longdouble)
    return Z.astype(float),M.astype(float)
def terms(d,h,k):
    v=h+k*d["v"].to_numpy() if hasattr(d["v"],"to_numpy") else h+k*np.asarray(d["v"]); u=np.asarray(d["u"])
    return np.column_stack((v,u,np.ones(len(v)),u*v))   # constant third
f=draw(seed); worst=0
tree=DecisionTreeRegressor(min_samples_leaf=25,random_state=0)
for known in (True,False):
  for cf in (None,"pooled","foldwise"):
    for wt in (False,True):
      res=[]
      for h,k in ((0,1),(140,4)):
        b=UserBasis(lambda d,h=h,k=k: terms(d,h,k),("v","u","one","uv"),("v","u"),"known")
        inp={}
        if wt: inp["weights"]="w"
        if known and wt: inp["mechanism_law"]="target"
        r=DRTMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
          cross_fit=cf is not None,**({} if cf is None else dict(n_folds=4,reduced_crossfit=cf,q_bounds=(-200,200))),
          simultaneous=False,random_state=0,reduced_outcome_learner=tree,reduced_treatment_learner=LogisticRegression(),
          reduced_mechanism_residual_learner=tree,effect_modification=EffectModification(b,Modifiers(["v","u"]),"difference",treatment=1,reference=0)
        ).fit(f,outcome="Y",treatment="A",covariates=["v","u","x"],treatment_probabilities=f.p.to_numpy() if known else None,**inp).single()
        res.append(r)
      # invariance of slopes and u, uv contrasts, points and SE
      k=4;h=140
      L=np.array([[k,0,0,0],[0,1,0,h],[h,0,1,0],[0,0,0,k]],float)
      e0=list(res[0].estimates.values()); e1=list(res[1].estimates.values())
      P0=np.array([e.psi for e in e0]);P1=np.array([e.psi for e in e1])
      s0=np.array([e.plugin_std_error for e in e0])
      ic0=np.column_stack([e.influence_curve for e in e0]);ic1=np.column_stack([e.influence_curve for e in e1])
      dev=np.max(abs(L@P1-P0)/s0); dic=np.max(abs(ic1@L.T-ic0)/ (s0*np.sqrt(len(f))))
      out=["known" if known else "est",cf,"wt" if wt else "", "dpsi/se %.1e dcurve %.1e"%(dev,dic)]
      # own Q_r, in sample or pooled, declared form
      if known and cf!="foldwise":
        r=res[1]; fl=next(iter(r.fluctuations.values())); phi=terms(f,140,4)
        w=f.w.to_numpy() if wt else np.ones(len(f)); Z,M=gs(phi,w,2)
        ys=r.nuisance.scaler.scale(f.Y.to_numpy()); folds=[(np.arange(len(f)),)*2] if cf is None else list(r.nuisance.folds)
        g=np.column_stack((1-f.p,f.p)); qr=np.empty((len(f),2,4)); raw=np.empty_like(qr)
        q1=fl.targeted.arms
        for a in (0,1):
          resid=ys-np.asarray(q1[float(a)])
          for tr,te in folds:
            t=np.array([i for i in tr if f.A[i]==a and w[i]>0]); grid=np.unique(g[t,a])
            idx=np.array([grid[np.argmin(abs(grid-x))] for x in g[te,a]])
            for T,store in ((Z,qr),(phi,raw)):
              for j in range(4):
                m=clone(tree).fit(g[t,a][:,None],T[t,j]*resid[t],sample_weight=w[t]); store[te,a,j]=m.predict(idx[:,None])
        qr=(np.einsum("iaj,jk->iak",qr,M))
        inv=np.argsort([2,0,1,3])  # M columns are already phi's own
        lib=fl.reduction.reduced.qr
        sc=np.abs(lib).max((0,1))
        C=lambda q: sum(s*q[:,a]/g[:,a,None]*((f.A.to_numpy()==a)-g[:,a])[:,None] for a,s in((0,-1),(1,1)))
        W=w/w.mean(); G=(phi*W[:,None]).T@phi/len(f)
        corr=np.linalg.solve(G,(C(qr)*W[:,None]).mean(0)); rawc=np.linalg.solve(G,(C(raw)*W[:,None]).mean(0))
        # ordinary projection of targeted contrast
        plug=np.linalg.solve(G,(phi*(W*(np.asarray(q1[1.0])-np.asarray(q1[0.0])))[:,None]).mean(0))
        scale=np.ptp(f.Y) if cf is None else 400.
        rng=(r.nuisance.scaler.scale(np.array([0.,1.]))); scale=1/(rng[1]-rng[0])
        s1=np.array([e.plugin_std_error for e in e1])
        out+=["own Qr rel %.1e"%np.max(abs(lib-qr)/sc),"own point/se %.1e"%np.max(abs((plug-corr)*scale-P1)/s1),"raw-basis would move %.2f"%np.max(abs(rawc-corr)*scale/s1)]
      print(seed,*out,flush=True)
