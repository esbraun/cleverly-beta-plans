import numpy as np, pandas as pd, time, warnings, sys
warnings.simplefilter("ignore")
from scipy.stats import norm
from sklearn.base import BaseEstimator, ClassifierMixin
from cleverly.dose_response import DoseResponse, equivalent_kernel
from cleverly.estimators import DoseResponseTMLE
from cleverly.learners.density import bin_edges, default_density_bins
sys.path.insert(0,"/home/user/cleverly-tmle"); from tests.studies.dose_response import hazard_learner
def Qf(a,w1,w2): return 1/(1+np.exp(-(-0.5+0.6*np.sin(a)+0.5*w1-0.4*w2)))
class OracleQ(ClassifierMixin, BaseEstimator):
    def fit(self,X,y,sample_weight=None): self.classes_=np.array([0.,1.]); return self
    def predict_proba(self,X):
        X=np.asarray(X); p=Qf(X[:,0],X[:,1],X[:,2]); return np.column_stack([1-p,p])
class OracleHazard(ClassifierMixin, BaseEstimator):
    def __init__(self, edges=None): self.edges=edges
    def fit(self,X,y,sample_weight=None): self.classes_=np.array([0.,1.]); return self
    def predict_proba(self,X):
        X=np.asarray(X); e=np.asarray(self.edges); b=X[:,2].astype(int); m=2.5+0.6*X[:,0]-0.5*X[:,1]
        lo=np.where(b==0,-np.inf,e[b]); hi=e[b+1]
        ls_lo=norm.logsf(lo-m); ls_hi=norm.logsf(hi-m)
        lam=-np.expm1(ls_hi-ls_lo); return np.column_stack([1-lam,lam])
C=DoseResponse(doses=[2.5,4.0],bandwidths=[0.8,1.2],support=(0.5,4.5))
S=(0.5,4.5)
for seed in range(1000,1000+int(sys.argv[1])):
    n=2000; rng=np.random.default_rng(seed)
    w1=rng.normal(size=n); w2=rng.binomial(1,.4,n).astype(float); m=2.5+0.6*w1-0.5*w2; a=m+rng.normal(size=n)
    y=rng.binomial(1,Qf(a,w1,w2)).astype(float); f=pd.DataFrame(dict(W1=w1,W2=w2,A=a,Y=y))
    e=bin_edges(a,default_density_bins(n))
    for arm,learner in (("a",OracleHazard(edges=e)),("b",hazard_learner(2))):
        t=time.time()
        r=DoseResponseTMLE(C,outcome_learner=OracleQ(),treatment_learner=learner,random_state=seed).fit(f,outcome="Y",treatment="A",covariates=["W1","W2"])
        fr=r.to_frame(); dt=time.time()-t
        row=fr[(fr.dose==4.0)&(fr.bandwidth==0.8)].iloc[0]
        # one-step with true g
        x,wq=np.polynomial.legendre.leggauss(48); pts=[3.2,4.0,4.5]; A=[];D=[]
        for lo,hi in zip(pts[:-1],pts[1:]): A.append(0.5*(hi-lo)*x+0.5*(hi+lo)); D.append(0.5*(hi-lo)*wq)
        nodes=np.concatenate(A); da=np.concatenate(D); w=equivalent_kernel(nodes,4.0,0.8,S)
        H=equivalent_kernel(a,4.0,0.8,S)/norm.pdf(a,m,1); Dv=H*(y-Qf(a,w1,w2))+(Qf(nodes[None,:],w1[:,None],w2[:,None])*w*da).sum(1)
        print(seed,arm,"%.1fs"%dt,"tmle psi %.4f se %.4f kish %.1f %s | onestep psi %.4f se %.4f kish %.1f"%(row.psi,row.std_err,row.kish,row.support,Dv.mean(),Dv.std()/np.sqrt(n),np.abs(H).sum()**2/(H**2).sum()))
