"""Two-visit iterated-mean LTMLE under five rules: now, plan (the floor of 2.2), resid (with the residual limit), start (plan's pair on the start only, logits carried), residstart, tiny.
argv: mode n first last [learner folds]. mode bias (cost), rare (binary, true Q), contrast (outcome nearly fixed by W), stab (learner nn, tree, nn+glm; right propensity)."""
import sys, os; from repro import *
from cleverly.longitudinal import LTMLE; import cleverly.longitudinal.sequential as sq, cleverly.fluctuation.iterative as it
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier; from sklearn.neighbors import KNeighborsRegressor as KR, KNeighborsClassifier as KC
B=[5e-4,1-5e-4]; RULES=("now","plan","resid","start","residstart","tiny"); K=["now"]
it.shrink_probabilities=lambda p,a: np.clip(np.asarray(p,float),*B); S=sq.solve_fluctuation; AP=it.apply_logistic
def side(y,e,res):
    if y.sum()<=0: return 5e-4
    E=y.sum()**2/(y*y).sum(); s=np.sqrt((y*y).sum())
    if res: s=min(s,np.sqrt((e*e).sum()))
    return max(min(5e-4,s/len(y)/max(1,np.log(E))),1e-12)
def ap(*a,**k):
    if not K[0].endswith("start"): return AP(*a,**k)
    old=B[:]; B[:]=(1e-14,1-1e-14)
    try: return AP(*a,**k)
    finally: B[:]=old
it.apply_logistic=ap
def wrapped(y,init,sub,w,obs=None,**k):
    z=np.clip(np.asarray(y)[obs],0,1); e=z-np.asarray(init.observed)[obs]; r=K[0].startswith("resid")
    B[:]={"now":(5e-4,1-5e-4),"tiny":(1e-9,1-1e-9)}.get(K[0]) or (side(z,e,r),1-side(1-z,e,r)); FL.append(B[0]); f=S(y,init,sub,w,obs,**k); CV.append(bool(f.converged)); return f
FL=[]; CV=[]; sq.solve_fluctuation=wrapped
mode,n,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); lr=sys.argv[5] if len(sys.argv)>5 else ""; folds=int(sys.argv[6]) if len(sys.argv)>6 else 2
B_=1e6 if mode=="bias" else 1.
D=2e-4
f={"bias":lambda w:np.exp(6.5+1.2*w)/B_,"rare":lambda w:np.minimum(.0008*np.exp(1.3*w),.9),"contrast":lambda w:np.where(w>0,1-D,D),"stab":lambda w:np.minimum(.01*np.exp(1.3*w),.9)}[mode]
class QL(Q):
    def predict(self,X): return f(np.asarray(X,float)[:,0])
class QB(QC):
    def predict_proba(self,X): p=f(np.asarray(X,float)[:,0]); return np.c_[1-p,p]
    def predict(self,X): return self.predict_proba(X)[:,1]
g=(lambda w:np.where(w>0,.65,.35)) if mode=="contrast" else (lambda w:1/(1+np.exp(-.7*w)))
class GG(G):
    def predict_proba(self,X): w=np.asarray(X,float)[:,0]; p=np.full(len(w),.5) if self.wrong else g(w); return np.c_[1-p,p]
class Mix(ClassifierMixin,BaseEstimator):
    def __init__(self,eps=.001): self.eps=eps
    def fit(self,X,y,sample_weight=None): self.classes_=np.array([0.,1.]); self.n_features_in_=np.shape(X)[1]; self.m_=KR(1).fit(X,y); return self
    def predict(self,X): return (1-self.eps)*self.m_.predict(X)+self.eps*f(np.asarray(X,float)[:,0])
    def predict_proba(self,X): p=self.predict(X); return np.c_[1-p,p]
class MixR(RegressorMixin,BaseEstimator):
    def __init__(self,eps=.001): self.eps=eps
    fit=Mix.fit; predict=Mix.predict
def se(e):
    try: return e.std_error
    except Exception: return np.nan
def draw(s):
    q=np.random.default_rng(s); w=np.clip(q.normal(size=n),-3,3); A1=(q.random(n)<g(w))*1.; L=q.normal(size=n); A2=(q.random(n)<g(w))*1.
    y=f(w)*B_*q.gamma(4,.25,n) if mode=="bias" else (q.random(n)<f(w))*1.
    return pd.DataFrame(dict(W=w,A1=A1,L=L,A2=A2,Y=y))
w=np.clip(np.random.default_rng(0).normal(size=4*10**6),-3,3); Tr=f(w).mean()*B_; Z=[]; import time; t0=time.time(); lim=float(os.environ.get("LIM","1e9"))
for s in range(a,b):
    if time.time()-t0>lim: break
    d=draw(s); o=[]
    if mode=="bias": k=dict(outcome_learner=QL(0,B_),pseudo_learner=QL(0,B_),q_bounds=(0,B_),treatment_learner=GG(True))
    elif mode!="stab": k=dict(outcome_learner=Mix(1.),pseudo_learner=MixR(1.),treatment_learner=GG(True))
    else: k=dict(zip(("outcome_learner","pseudo_learner"),{"nn":(KC(1),KR(1)),"tree":(DecisionTreeClassifier(random_state=0),DecisionTreeRegressor(random_state=0)),"nn+glm":(Mix(),MixR())}[lr]),treatment_learner=GG(False))
    for K[0] in RULES:
        FL.clear(); CV.clear()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            res=LTMLE({"t":1,"c":0},reference="c",n_folds=folds,random_state=0,simultaneous=False,**k).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L"]])
        kk=[x for x in res.estimates if x.startswith("ate")][:1]
        e=[res.estimates["ey_regimen[t]"],res.estimates["ey_regimen[c]"]]+[res.estimates[x] for x in kk]
        o.append([x for u in e for x in (u.psi,se(u) if se(u) is not None else np.nan)]+[np.mean(CV),min(FL)])
    Z.append(o)
Z=np.array(Z,float); J=(Z.shape[2]-2)//2
print(mode,lr,folds,n,"draws",len(Z))
for i,nm in enumerate(RULES): print(f"  {nm:10s}"," | ".join(f"bias/se {np.nanmean(Z[:,i,2*j]-(Tr if j<2 else 0))/np.nanmean(Z[:,i,2*j+1]):7.2f} bias/sd {np.mean(Z[:,i,2*j]-(Tr if j<2 else 0))/Z[:,i,2*j].std():6.2f} sd/now {Z[:,i,2*j].std()/Z[:,0,2*j].std():.3f}" for j in range(J)),f"| conv {Z[:,i,-2].mean():.2f} floor {np.median(Z[:,i,-1]):.1e}")
np.save(f"sr_{mode}{lr}{folds}_{n}_{a}.npy",Z)
