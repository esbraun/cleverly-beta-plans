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
