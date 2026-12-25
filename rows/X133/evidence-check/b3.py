import sys;sys.path.insert(0,'../../../../cleverly-tmle/src')
import numpy as np,pandas as pd,warnings;warnings.simplefilter('ignore')
import pilot_dictionary as pd2
from pilot import third_order,critical
from sklearn.base import BaseEstimator,RegressorMixin,ClassifierMixin
from cleverly import ATE,CausalStudy,PointTreatment
class Q(RegressorMixin,BaseEstimator):
    def __init__(self,c=0.):self.c=c
    def fit(self,X,y):self.n_features_in_=X.shape[1];return self
    def predict(self,X):
        X=np.asarray(X);return (X[:,-1] if 0 else X@np.array(COEF)) /24+.5+self.c/24
class G(ClassifierMixin,BaseEstimator):
    def __init__(self,g=.5):self.g=g
    def fit(self,X,y):self.classes_=np.array([0,1]);return self
    def predict_proba(self,X):return np.tile([1-self.g,self.g],(len(X),1))
for cal in(False,True):
  out=[]
  for s in range(100):
    rng=np.random.default_rng(s);n=5000;W=rng.random((n,2));A=(rng.random(n)<.5)*1;Y=W[:,0]+.0*A+rng.normal(size=n)
    f=pd.DataFrame({'W1':W[:,0],'W2':W[:,1],'A':A,'Y':Y})
    if s==0:
        class P(Q):
            def predict(self,X):
                PROBE.append(np.asarray(X)[:3]);return np.full(len(X),.5)
    COEF=None
    eff=CausalStudy(f,design=PointTreatment(outcome='Y',treatment='A',adjustment=('W1','W2'))).identify(ATE(reference=0))
    if s==0 and not cal:
        PROBE=[];eff.estimate(outcome_learner=P(),treatment_learner=G(.5),cross_fit=True,n_folds=5,q_bounds=(-12,12),calibrate_propensity=False,random_state=0)
        x=PROBE[0];COL=next(j for j in range(x.shape[1]) if len(set(x[:,j])-{0,1}) and True);print(x.round(2),COL)
    COEF=np.zeros(3);COEF[COL]=1
    r=eff.estimate(outcome_learner=Q(.4),treatment_learner=G(.35),cross_fit=True,n_folds=5,q_bounds=(-12,12),calibrate_propensity=cal,random_state=0)
    e=r['ate'];gb=r.nuisance.propensity.bounded(r.config.g_bounds);nu=r.nuisance
    h={a:-12+24*nu.outcome.arms[a] for a in(0.,1.)};fold=np.unique(nu.folds.assignment,return_inverse=True)[1]
    t=ss=0;cs=sum(np.sqrt(np.mean(.5*(h[a]-W[:,0])**2)*np.mean(.5*(1/gb[:,int(a)]-2)**2)) for a in(0.,1.))
    for v in range(5):
        te,tr=fold==v,fold!=v;Z=pd2.dictionary(W,tr,[A,1-A],te.sum(),.07,Y)
        L=[(sg,B[te],(B*(m-Y))[te],(B/g)[te]-1,(Z[tr]*B[tr][:,None]).T@Z[tr]/tr.sum()) for sg,B,m,g in((1,A*1.,h[1.],gb[:,1]),(-1,1.-A,h[0.],gb[:,0]))]
        T,V=third_order(Z[te],L);t+=T/5;ss+=V**.5/5
    out.append((e.psi/e.std_error,cs/e.std_error,abs(t)/e.std_error,.75+critical(5)*ss/e.std_error,gb[:,1].mean()))
  o=np.array(out);print('calibrate',cal,'bias/SE %.2f cover %.2f CS/SE %.2f |T| %.2f thr %.2f rej %.2f g %.3f'%(o[:,0].mean(),np.mean(abs(o[:,0])<1.96),o[:,1].mean(),o[:,2].mean(),o[:,3].mean(),np.mean(o[:,2]>o[:,3]),o[:,4].mean()))
