"""Reviewer's own implementation of both forms, from the estimating equations. own.py form law first last [n] [opts]"""
import sys, warnings, numpy as np, pandas as pd
from scipy.special import expit, logit
from scipy.linalg import qr
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin
from tests.conftest import _first_order_curves
from cleverly.bases import Linear, Modifiers
from cleverly.effect_modification import EffectModification
from cleverly.estimators import DRTMLE
warnings.simplefilter("ignore")
def irls(X,y,w,off=0.,lo=0.,hi=1.):
    """Newton for sum w X (y-clip(expit(off+Xb))) = 0 on independent columns of X, halving."""
    X=np.asarray(X,float); s=np.sqrt(np.average(X**2,axis=0,weights=w)); s[s==0]=1
    _,R,p=qr(X/s*np.sqrt(w)[:,None],mode="economic",pivoting=True); d=abs(np.diag(R)); k=p[:int((d>1e-9*d[0]).sum())]
    Z=X[:,k]/s[k]; b=np.zeros(len(k)); f=lambda b:np.clip(expit(off+Z@b),lo,hi); sc=lambda b:Z.T@(w*(y-f(b)))/w.sum()
    n0=np.linalg.norm(sc(b))
    for _ in range(60):
        m=f(b); v=w*m*(1-m)*((m>lo)&(m<hi)); st=np.linalg.lstsq((Z*v[:,None]).T@Z/w.sum(),sc(b),rcond=None)[0]; t=1.
        while np.linalg.norm(sc(b+t*st))>n0 and t>1e-6: t/=2
        b=b+t*st; n1=np.linalg.norm(sc(b))
        if n1<1e-15 or np.max(abs(t*st))<1e-15: break
        n0=n1
    out=np.zeros(X.shape[1]); out[k]=b/s[k]; return out,n1
class Logit(ClassifierMixin,BaseEstimator):
    def _x(s,X): X=np.asarray(X,float).reshape(len(X),-1); return np.column_stack([np.ones(len(X)),X])
    def fit(s,X,y,sample_weight=None):
        w=np.ones(len(y)) if sample_weight is None else np.asarray(sample_weight,float); s.classes_=np.array([0.,1.]); s.b_,_=irls(s._x(X),np.asarray(y,float),w); return s
    def predict_proba(s,X): p=expit(s._x(X)@s.b_); return np.column_stack([1-p,p])
class Cubic(RegressorMixin,BaseEstimator):
    """Cubic by orthonormal columns of a centred design."""
    def __init__(self,deg=3): self.deg=deg
    def fit(s,X,y,sample_weight=None):
        x=np.asarray(X,float).ravel(); w=np.ones(len(x)) if sample_weight is None else np.asarray(sample_weight,float)
        s.m_,s.s_=x.mean(),x.std() or 1.; V=np.vander((x-s.m_)/s.s_,s.deg+1); r=np.sqrt(w)[:,None]; s.c_=np.linalg.lstsq(V*r,np.asarray(y,float)*r[:,0],rcond=1e-10)[0]; return s
    def predict(s,X): return np.vander((np.asarray(X,float).ravel()-s.m_)/s.s_,s.deg+1)@s.c_
def draw(law,n,seed,cont=False):
    r=np.random.default_rng([seed,n,7]); v,w=r.normal(size=(2,n)); g=dict(trial=0*v+.5,score=expit(.4*v-.3*w),strong=expit(1.2*v-.8*w))
    if law=="strata": s=r.integers(0,3,n); p=np.array([1/3,.5,2/3])[s]; v=v+s
    elif law=="tail": p=np.clip(expit(2*v),1e-3,1-1e-3)
    else: p=g[law]
    a=(r.random(n)<p).astype(float); m=-.3+.4*a*(1+v)+.8*v*w+.5*w
    y=m+r.normal(size=n) if cont else (r.random(n)<expit(m)).astype(float)
    return pd.DataFrame(dict(V=v,W=w,A=a,Y=y,p=p,wt=np.exp(.6*r.normal(size=n)),cl=r.integers(0,n//8,n)))
def lib(f,form,guard=("Q","g"),weights=False,cont=False,mods=("V","W"),learner=None,**kw):
    from sklearn.linear_model import LinearRegression
    e=DRTMLE(outcome_learner=LinearRegression() if cont else Logit(),treatment_learner=learner or Logit(),reduced_outcome_learner=Cubic(),reduced_mechanism_residual_learner=Cubic(),reduced_treatment_learner=Logit(),guard=guard,cross_fit=False,simultaneous=False,random_state=0,**({"g_bounds":(5e-4,1-5e-4)} if form=="declared" else {}),effect_modification=EffectModification(Linear(list(mods)),Modifiers(list(mods)),"difference"),**kw)
    x=dict(weights="wt",id="cl") if weights else {}
    if weights and form=="declared": x["mechanism_law"]="target"
    return e.fit(f,outcome="Y",treatment="A",covariates=["V","W"],treatment_probabilities=f.p.to_numpy() if form=="declared" else None,**x).single()
def own(r,f,form,mods=("V","W"),weights=False):
    n=len(f); w=f.wt.to_numpy() if weights else np.ones(n); w=w/w.mean(); A=f.A.to_numpy(); I=[A==0,A==1]; nu=r.nuisance
    phi=np.column_stack([np.ones(n),f[list(mods)]]); y=nu.scaler.scale(r.data.outcome); q=[logit(nu.outcome.arms[a]) for a in (0.,1.)]; g1=np.asarray(nu.propensity.arm(1.))
    M=(phi*w[:,None]).T@phi/n; obs=lambda c:np.where(I[1][:,None],c[1],c[0]); red=r.fluctuations["effect_modification"].reduction; lo,hi=red.bounds; ok=True
    gb=np.clip(g1,lo,hi) if form!="declared" else g1; G=[1-gb,gb]; H=[-phi/G[0][:,None],phi/G[1][:,None]]
    e,s8=irls(obs(H),y,w,np.where(I[1],q[1],q[0])); q=[q[a]+H[a]@e for a in (0,1)]; Q=[expit(x) for x in q]
    raw=[1-gb,gb]; Qr=[]
    for a in (0,1):
        tr=raw[a][I[a]&(w>0)]; at=raw[a]
        if form=="declared": u=np.unique(tr); at=u[np.argmin(abs(u[None]-raw[a][:,None]),1)]
        Qr.append(np.column_stack([Cubic().fit(raw[a][I[a]],(phi[:,j]*(y-Q[a]))[I[a]],w[I[a]]).predict(at) for j in range(phi.shape[1])]))
    if form=="declared":
        # AIPW with the outcome regression Q + Q_r, term by term
        D=sum((2*a-1)*(phi*Q[a][:,None]+Qr[a]+(I[a]/G[a])[:,None]*(phi*(y-Q[a])[:,None]-Qr[a])) for a in (0,1)); b=np.linalg.solve(M,(w[:,None]*D).mean(0))
        # the library's plug-in reads P phi tau - P C, equal up to the residual of (8)
        D=D-phi*(phi@b)[:,None]
    else:
        C=np.column_stack([-Qr[0]/G[0][:,None],Qr[1]/G[1][:,None]]); d,s9=irls(C,A,w,logit(g1),lo,hi); gs=np.clip(expit(logit(g1)+C@d),lo,hi); Gs=[1-gs,gs]; ok=s9<1e-12
        rl=red.reduced.g_bounds; h10=[]
        for a in (0,1):
            t=np.clip(Gs[a],*rl); gr1=np.clip(Logit().fit(Q[a],I[a].astype(float),w).predict_proba(Q[a])[:,1],lo,hi)
            h10.append(np.column_stack([Cubic().fit(Q[a],phi[:,j]*(I[a]-t)/t,w).predict(Q[a]) for j in range(phi.shape[1])])/gr1[:,None])
        Z=0*phi; B=[np.column_stack([-phi/Gs[0][:,None],h10[0],Z]),np.column_stack([phi/Gs[1][:,None],Z,h10[1]])]
        e,s10=irls(obs(B),y,w,np.where(I[1],q[1],q[0])); Q=[expit(q[a]+B[a]@e) for a in (0,1)]; ok&=s10<1e-12
        b=np.linalg.solve(M,(w[:,None]*phi*(Q[1]-Q[0])[:,None]).mean(0)); D=phi*(Q[1]-Q[0]-phi@b)[:,None]
        for a in (0,1): D=D+(2*a-1)*(I[a][:,None]*(phi/Gs[a][:,None]-h10[a])*(y-Q[a])[:,None]-Qr[a]/G[a][:,None]*(I[a]-Gs[a])[:,None])
    k=nu.scaler.range; return b*k,w[:,None]*(D@np.linalg.inv(M))*k,ok
def gaps(r,b,D,cl=None):
    E=list(r.estimates.values()); p=np.array([e.psi for e in E]); C=np.column_stack([e.influence_curve for e in E]); n=len(D); sd=D.std(0,ddof=1); se=sd/np.sqrt(n); d=abs(C-D)
    return max(abs(p-b)/se),max((d/se).max(0)),max(np.sqrt((d**2).mean(0))/sd),max(abs(C.std(0,ddof=1)/sd-1))
if __name__=="__main__":
    form,law,a,z=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); n=int(sys.argv[5]) if len(sys.argv)>5 else 1000; o=sys.argv[6:]; W="w" in o; c="c" in o; R=[];bad=0
    with _first_order_curves():
        for s in range(a,z):
            f=draw(law,n,s,c); r=lib(f,form,weights=W,cont=c); b,D,ok=own(r,f,form,weights=W); fl=r.fluctuations["effect_modification"]
            conv=fl.reduction.converged
            if not ok or not conv: bad+=1; print("  excluded",s,"own ok",ok,"library",conv,gaps(r,b,D)[:3]); continue
            R.append(gaps(r,b,D))
    R=np.array(R); print(form,law,n,o,"counted",len(R),"excluded",bad,"max point/SE %.1e row/SE %.1e rms/SD %.1e SE rel %.1e"%tuple(R.max(0)),"over 1e-8: original measure",int((R[:,1]>1e-8).sum()),"new",int((R[:,2]>1e-8).sum()),"point",int((R[:,0]>1e-8).sum()))
