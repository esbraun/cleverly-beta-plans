"""Six-point law of the scope, own seeds: coverage of the slope before and after, P and A."""
from h import *
from joblib import Parallel,delayed
from sklearn.base import BaseEstimator,ClassifierMixin
x=np.array([.1,1.,3.]);s=np.r_[-x,x];e=expit(2*s);u=np.cross(x*(expit(2*x)-.5),np.ones(3))
q=np.c_[1-e,e]*.5;wr=q*(1+.84*np.tile(u/u.max(),2))[:,None]
class Fx(ClassifierMixin,BaseEstimator):
    def fit(self,X,y,**k):self.classes_=np.arange(2);return self
    def predict_proba(self,X):
        X=np.asarray(X);c=int(set(np.unique(X[:,0]))<={0.,1.});i=np.abs(X[:,c,None]-s).argmin(1);p=wr[i,X[:,1-c].astype(int)];return np.c_[1-p,p]
def one(n,j,proj):
    r=np.random.default_rng([555,n,j]);i=r.integers(6,size=n);a=r.integers(2,size=n)
    d=pd.DataFrame(dict(S=s[i],A=a,Y=r.binomial(1,q[i,a]),p0=.5,p1=.5));return modes(d,q[i].sum(1),proj,("base","blend"),learner=Fx())
for n in(2000,6000):
  for proj in(True,False):
    r=Parallel(2)(delayed(one)(n,j,proj) for j in range(int(sys.argv[1])))
    r=[z for z in r if not any(isinstance(v,str) for v in z.values())];o=f"{n} {'P' if proj else 'A'} fits {len(r)} "
    for m in("base","blend"):
        a=np.array([z[m][1] for z in r],float);k=~np.isnan(a[:,1]);o+=f"{m} shown {k.sum()} cover {((a[:,2]<=2)&(2<=a[:,3]))[k].mean():.3f} se/sd {a[k,1].mean()/a[k,0].std():.3f}  "
    print(o,flush=True)
