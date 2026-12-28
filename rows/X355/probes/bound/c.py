"""generic: n visits, moves in one empty cell only"""
import proto3 as z, sys, itertools
from late import *
from cleverly.longitudinal import IPSI
from cleverly.interventions import Incremental
from sklearn.dummy import DummyClassifier
from sklearn.base import BaseEstimator,ClassifierMixin,RegressorMixin
BUMP={}   # {'cell':(a1..ak),'eps':e,'ncol':m}
DEC=None
def hit(x):
    if not BUMP or x.shape[1]!=BUMP['ncol']: return 0.
    A=DEC(x,len(BUMP['cell'])); h=np.ones(len(x),bool)
    for j,a in enumerate(BUMP['cell']): h&=A[:,j]==a
    if BUMP.get('w') is not None: h&=x[:,0]==BUMP['w']
    return BUMP['eps']*h
SAT=True
def feat(x):
    x=np.asarray(x,float)
    if not SAT: return x
    c=[x]+[ (x[:,i]*x[:,j])[:,None] for i in range(x.shape[1]) for j in range(i)]
    return np.hstack(c)
class O(ClassifierMixin,BaseEstimator):
    def fit(self,x,y,sample_weight=None): self.m=LogisticRegression(C=1.,max_iter=3000).fit(feat(x),y,sample_weight); self.classes_=self.m.classes_; return self
    def predict_proba(self,x): x=np.asarray(x,float); p=self.m.predict_proba(feat(x))[:,1]+hit(x); return np.c_[1-p,p]
class R(RegressorMixin,BaseEstimator):
    def fit(self,x,y,sample_weight=None): self.m=LinearRegression().fit(feat(x),y,sample_weight); return self
    def predict(self,x): x=np.asarray(x,float); return self.m.predict(feat(x))+hit(x)
def one(d,plan,tl,horizon=None,h=None,**kw):
    r=IPSI({"q":plan} if not isinstance(plan,dict) else plan,outcome_learner=O(),pseudo_learner=R(),treatment_learner=tl,random_state=0,simultaneous=False,n_folds=kw.pop("n_folds",1),**({"horizons":horizon} if horizon else {}),**({"g_bounds":kw.pop("g_bounds")} if "g_bounds" in kw else {})).fit(d,**kw)
    return r
def compare(nm,d,plan,tl,ncol,eps=.01,horizon=None,sl=None,**kw):
    BUMP.clear(); r=one(d,plan,tl,horizon,**dict(kw)); data=z.CAP["data"]; pl=z.CAP["plans"]["q"]
    for key,f in r.fits.items():
        H=f.horizon; c=z.cells_steps(data,pl,f); U=z.shift(c,data.weights); UF=U; psi=f.psi_scaled
        ow=np.asarray(data.weights,float); ow=ow/ow.mean()
        # empty cells, by true history tuple
        codes=[np.nan_to_num(data.node_codes(k)).astype(int) for k in range(1,H+1)]
        mv={}; form={}
        m_=pl.masks(data); C_=np.zeros(len(d),int); full=[]
        for k in range(1,H+1):
            ob=codes[k-1]; L=len(data.treatment_levels[k-1]) if k<=len(data.treatment_levels) else 1
            rk=m_.at_risk(k)&(ow>0); fk=m_.following(k)&(ow>0)
            for gg in np.unique(C_[rk]):
                for a in range(L):
                    if not (fk&(C_==gg)&(ob==a)).any():
                        v=next((np.atleast_2d(s)[0] for kk,cc,aa,s in c if kk==k and aa==a),np.zeros(len(d))); full.append((k,C_.copy(),a,v,gg))
            _,C_=np.unique(C_*L+ob,return_inverse=True)
        for k,code,a,s,g in full:
            for g in [g]:
                i=np.flatnonzero(code==g)[0]; cell=tuple(int(codes[j][i]) for j in range(k-1))+(a,)
                form[cell]=(ow*s*(code==g)).mean()
        for cell in form:
            BUMP.update(cell=cell,eps=eps,ncol=ncol(len(cell)))
            r2=one(d,plan,tl,horizon,**dict(kw)); BUMP.clear(); mv[cell]=(r2.fits[key].psi_scaled-psi)/eps
        se=np.std(f.influence_curve_scaled)/len(d)**.5; e=[v for v in r.estimates.values()]; B=(max(psi*(1-psi),0))**.5/se
        M=sum(abs(v) for v in mv.values())
        print(f"{nm} h{H}: U {U:.5f} Ufix {UF:.5f} move {M:.5f} | B {U*B:.2f} Bmove {M*B:.2f} psi {psi:.3f} {e[0].inference}"); 
        print("    ",{k:(round(form[k],5),round(mv[k],5)) for k in form},flush=True)
    return r
