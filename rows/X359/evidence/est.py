"""X359 prototype, estimated mechanism: one pass in place of the alternation, against the shipped loop. In sample, laws of measure.py, basis (1, V, W) or (1, age, sex).
 pass: (8) at g_n; Q_r on g_n; tilt with the covariate held at g_n; g_r1, g_r2 on the targeted regression; (8) and (10) together, on the span of their columns.
Prints the bias, spread and root mean square error of the point, and its move in SE when the logit of the mechanism is perturbed by eps * N(0,1).
python est.py draws first_seed law outcome learners size [glm|wrong]"""
import sys;import fixed as F,measure as M,numpy as np,warnings
from multiprocessing import Pool
import os;XC=os.environ.get("XCLAMP","0")=="1"   # read Q_r at the index clamped to its range in arm a
from scipy.special import expit,logit
from sklearn.base import BaseEstimator,ClassifierMixin
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.estimators import DRTMLE
class Jit(ClassifierMixin,BaseEstimator):
    def __init__(self,cols=None,eps=0.): self.cols=cols;self.eps=eps
    def fit(self,X,y,sample_weight=None): X=np.asarray(X,float);self.m_=X.mean(0);self.s_=X.std(0);self.c_=self.cols or list(range(X.shape[1]));self.classes_=np.array([0.,1.]);self.f_=LogisticRegression(C=np.inf,tol=1e-10,max_iter=2000).fit(self._x(X),y);return self
    def _x(self,X): return ((np.asarray(X,float)-self.m_)/self.s_)[:,self.c_]
    def predict_proba(self,X): p=self.f_.predict_proba(self._x(X))[:,1];p=expit(logit(p)+self.eps*np.random.default_rng(1).normal(size=len(p)));return np.column_stack([1-p,p])
def span_fit(y,off,H,Hs,cut=1e-9):
    """Logistic fit along H on the span of its columns; the same move applied to each block of Hs."""
    s=np.sqrt((H**2).mean(0));s[s==0]=1;U,d,V=np.linalg.svd(H/s,full_matrices=False);k=d>cut*max(d[0],1e-300);B=(V[k].T/d[k])*np.sqrt(len(H))/s[:,None];X=H@B;eta,_=F.tilt(y,off,X);e=np.linalg.lstsq(X,eta-off,rcond=None)[0]
    return [h@(B@e) for h in Hs]
def one(A,y,span,phi,q,g,T,k,se=False,g_lo=None):
    n=len(A);I=[1-A,A];lo=g_lo or 5/(np.sqrt(n)*np.log(n));g=np.clip(g,lo,1-lo);G=[1-g,g];obs=lambda h:np.where((A==1)[:,None],h[1],h[0]);oq=lambda q:np.where(A==1,q[1],q[0])
    h8=lambda G:[-phi/G[0][:,None],phi/G[1][:,None]];h=h8(G);mv=span_fit(y,oq(q),obs(h),h);qs=[q[a]+mv[a] for a in(0,1)]
    Qr=[np.column_stack([M.reduced(k)["reduced_outcome_learner"].fit(G[a][I[a]==1,None],(phi[:,j]*(y-expit(qs[a])))[I[a]==1]).predict((G[a].clip(G[a][I[a]==1].min(),G[a][I[a]==1].max()) if XC else G[a])[:,None]) for j in range(phi.shape[1])]) for a in(0,1)]
    gs=np.clip(expit(F.tilt(A,logit(g),np.column_stack([-Qr[0]/G[0][:,None],Qr[1]/G[1][:,None]]))[0]),lo,1-lo);Gs=[1-gs,gs];h=h8(Gs);h10=[]
    for a in(0,1):
        x=expit(qs[a])[:,None];L=M.reduced(k);g1=np.clip(L["reduced_treatment_learner"].fit(x,I[a]).predict_proba(x)[:,1],lo,1-lo)
        h10.append(np.column_stack([L["reduced_mechanism_residual_learner"].fit(x,phi[:,j]*(I[a]-Gs[a])/Gs[a]).predict(x) for j in range(phi.shape[1])])/g1[:,None])
    Z=np.zeros_like(phi);both=[np.column_stack([h[0],h10[0],Z]),np.column_stack([h[1],Z,h10[1]])];mv=span_fit(y,oq(qs),obs(both),both);qs=[qs[a]+mv[a] for a in(0,1)]
    Q=[expit(v) for v in qs];t=Q[1]-Q[0];Mi=np.linalg.inv(phi.T@phi/n);b=Mi@(phi.T@t/n);r=(y-np.where(A==1,Q[1],Q[0]))[:,None];D=phi*(t-phi@b)[:,None]
    for a,sg in((0,-1),(1,1)): i=I[a][:,None];D=D+sg*(phi*i/Gs[a][:,None]*r-Qr[a]/G[a][:,None]*(i-Gs[a][:,None])-i*h10[a]*r)
    if se: return b*span,(D@Mi).std(0,ddof=1)/np.sqrt(n)*span
    return T@b*span
def go(t):
    law,out,k,n,s,wrong=t;f,_=M.draw(law,out,n,np.random.default_rng([s,n]));warnings.simplefilter("ignore");cov=["V","W"] if law in M.TWO else ["age","sex","W"];A,y,span,phi,q,_,T=F.prep(f,law,out);X=f[cov].to_numpy(float);o={}
    for eps in(0.,1e-12,1e-6):
        J=Jit([0] if wrong else None,eps);g=J.fit(X,A).predict_proba(X)[:,1]
        o["pass",eps]=one(A,y,span,phi,q,g,T,k)
        for nm,gd in(("loop",("Q","g")),("tmle",())):
            if nm=="tmle" and eps: continue
            r=DRTMLE(outcome_learner=LogisticRegression(C=np.inf,max_iter=2000) if out=="binary" else LinearRegression(),treatment_learner=J,cross_fit=False,simultaneous=False,random_state=0,guard=gd,effect_modification=M.EffectModification(M.Linear(M.MOD(law)),M.Modifiers(M.MOD(law)),"difference"),**(M.reduced(k) if gd else {})).fit(f,outcome="Y",treatment="A",covariates=cov).single();E=list(r.estimates.values());o[nm,eps]=np.array([e.psi for e in E])
            if nm=="tmle": o["se"]=np.array([e.plugin_std_error for e in E])
    return k,o
if __name__=="__main__":
    m,s0=map(int,sys.argv[1:3]);law,out=sys.argv[3:5];n=int(sys.argv[6]);wr=sys.argv[7:]==["wrong"];b=M.truth(out,law);z=lambda v:" ".join(f"{x:.2f}" for x in v);e=lambda v:" ".join(f"{x:.0e}" for x in v)
    with Pool(4) as p: X=list(p.imap_unordered(go,[(law,out,k,n,s0+s,wr) for k in sys.argv[5].split(",") for s in range(m)],2))
    for k in sys.argv[5].split(","):
        R=[o for a,o in X if a==k];S=np.array([o["tmle",0.] for o in R]).std(0)
        for nm in("tmle","loop","pass"):
            d=np.array([o[nm,0.] for o in R])-b;print(law,out,k,n,sys.argv[7:],f"{nm:4s} draws {len(R)} bias/sd",z(d.mean(0)/d.std(0)),"| spread/tmle",z(d.std(0)/S),"| rmse/tmle sd",z(np.sqrt((d**2).mean(0))/S),*[f"| move at {q:g}, SE: median "+e(np.median(v,0))+" max "+e(v.max(0)) for q in((1e-12,1e-6) if nm!="tmle" else ()) for v in [np.array([abs(o[nm,q]-o[nm,0.])/o["se"] for o in R])]],flush=True)
