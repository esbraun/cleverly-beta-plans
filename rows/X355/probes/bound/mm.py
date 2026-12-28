"""Working model over tilts (IPSI, msm=). shift = sum over cells and loading signs, against the coefficient of a refit."""
GB="auto"
from base import *; from cleverly.msm import MSM
F=lambda *x:Incremental({i:float(v) for i,v in enumerate(x)})
P=lambda n,t2,t1=Incremental(1.):DynamicRegimen(n,(t1,t2))
def M(z_,link): return MSM(design=lambda lab,t,w:np.column_stack([np.ones(len(w)),np.full(len(w),z_[lab]),np.asarray(w["W"],float),z_[lab]*np.asarray(w["W"],float)]),terms=("one","z","W","z:W"),design_kind="known",weights=lambda l,h,w:np.ones(len(w)),weights_kind="known",link=link)
def law3(seed,n=1500,miss=((0,2),)):
    g=np.random.default_rng(seed); w=g.integers(0,2,n); a=(g.random(n)<.3+.3*w).astype(int)
    s=np.c_[np.zeros(n),-.5+.8*w*a-.6*w*(1-a),.4*w-.3]; pr=np.exp(s)
    for h,l in miss: pr[a==h,l]=0
    pr/=pr.sum(1,keepdims=True); b=(g.random(n)[:,None]>pr.cumsum(1)).sum(1); return pd.DataFrame(dict(W=w,A1=a,A2=b,Y=(g.random(n)<.2+.1*w).astype(int)))
def go(plans,z_,link,d,e=(),w=None,tl=None):
    return IPSI(plans,msm=M(z_,link),outcome_learner=B(tuple(e),w),pseudo_learner=LinearRegression(),treatment_learner=tl or lr(),n_folds=1,random_state=0,simultaneous=False,g_bounds=GB).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]])
def case(nm,plans,z_,link,d,emp,tl):
    r=go(plans,z_,link,d,tl=tl); f=r.repeats[0].msm_fits[0]; J=f.projection.jacobian; eps=.005; nT=len(f.model.terms); ow=z.CAP["data"].weights
    cs=[z.cells_steps(z.CAP["data"],z.CAP["plans"][x.regimen.label],x) for x in f.fits]; lam=[np.linalg.solve(J,f.model.weighted_design[:,j,:].T) for j in range(len(f.fits))]
    U=np.array([sum(z.shift(c,ow,l[t]) for c,l in zip(cs,lam)) for t in range(nT)])
    unit=np.array([sum((ow/ow.mean()*np.abs(l[t]*s)).mean() for c,l in zip(cs,lam) for *_,s in c) for t in range(nT)])
    E=list(r.estimates); b0=np.array([r.estimates[k].psi for k in E]); se=np.array([r.estimates[k].plugin_std_error for k in E])
    com=[]; grp=[]
    for a in emp:
        q=[(np.array([go(plans,z_,link,d,[(a[0],a[1],eps,0)],w,tl).estimates[k].psi for k in E])-b0)/eps for w in (0,1)]; com.append(np.abs(q[0]+q[1])); grp.append(np.abs(q[0])+np.abs(q[1]))
    # sum over groups of W is the move when the two groups may err in opposite directions
    print(nm,link,[x.inference for x in r.estimates.values()][-1]); print(pd.DataFrame(dict(term=E,shift=U,common=np.sum(com,0),opposite=np.sum(grp,0),per_unit_abs=unit,B=U*.45/se)).round(5).to_string(),flush=True)








from cov import half
class V(ClassifierMixin,BaseEstimator):
    """logistic at visit 1 (fits), marginal shares afterwards (does not fit)"""
    def fit(self,x,y,sample_weight=None):
        self.m=(LogisticRegression(C=1e6) if np.asarray(x).shape[1]==1 else DummyClassifier()).fit(x,y,sample_weight); self.classes_=self.m.classes_; return self
    def predict_proba(self,x): return self.m.predict_proba(x)
def lohi(data,pl,f,l):
    ow=np.asarray(data.weights,float); ow=ow/ow.mean(); n=data.n; o=z.raw; bw=lambda ff,j: np.asarray(ff.steps[j-1].clever); K=z.KNOWN
    z.raw=bw; b=z.cells_steps(data,pl,f); z.KNOWN=set(range(1,9)); bk=z.cells_steps(data,pl,f); z.raw=o; rk=z.cells_steps(data,pl,f); z.KNOWN=K; t=0
    for (k,code,a,s),(_,_,_,x),(_,_,_,y) in zip(b,rk,bk):
        for side in (l>0,l<0):
            A=np.bincount(code[side],weights=(ow*l*s)[side],minlength=1)/n; H=np.bincount(code[side],weights=(ow*l*(s+x-y))[side],minlength=1)/n; t+=np.maximum(abs(A),abs(H)).sum()
    return t
C=V()
dd=law3(5,n=2500); g=np.random.default_rng(9)
keep=(dd.A1==1)|(g.random(len(dd))<.08); dd=dd[keep].reset_index(drop=True)
for GB in ("auto",.2):
  case(f"policy first, last visit tilted or natural, bound {GB}",{"t":P("t",F(1,4,.5),half),"n":P("n",F(1,1,1),half)},{"t":1.,"n":0.},"identity",dd,[(0,2)],C)
