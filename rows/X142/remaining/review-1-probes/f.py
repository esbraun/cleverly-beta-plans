import sys, time, tracemalloc, numpy as np
from cleverly.learners.library import DoseSecondOrder
from cleverly.learners._sklearn_logistic import logistic_regression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
import os
ORDER=os.environ.get("ORD","C")
class New(DoseSecondOrder):
    def _features(self, X):
        x = np.asarray(X, dtype=float)
        dose = list(self.dose_columns); a = x[:, dose] - self.dose_mean_
        rest = [j for j in range(x.shape[1]) if j not in set(dose)]
        owned = [set(self.atom_columns[k]) if k < len(self.atom_columns) else set() for k in range(len(dose))]
        d=a.shape[1]; keeps=[[m for m,c in enumerate(rest) if c not in owned[j]] for j in range(d)]
        width=2*d+d*(d-1)//2+len(rest)+sum(2*len(k) for k in keeps)
        out=np.empty((x.shape[0],width),order=ORDER); c=0
        out[:,c:c+d]=a; c+=d; np.power(a,2,out=out[:,c:c+d]); c+=d
        for j in range(d):
            for k in range(j+1,d): np.multiply(a[:,[j]],a[:,[k]],out=out[:,c:c+1]); c+=1
        out[:,c:c+len(rest)]=x[:,rest]; c+=len(rest)
        for j in range(d):
            kp=[rest[m] for m in keeps[j]]
            if kp:
                h=x[:,kp]  # copy!
                np.multiply(a[:,[j]],h,out=out[:,c:c+len(kp)]); c+=len(kp)
                np.multiply(a[:,[j]]**2,h,out=out[:,c:c+len(kp)]); c+=len(kp)
                del h
        return out
    def fit(self,X,y,sample_weight=None):
        x=np.asarray(X,dtype=float); self.dose_mean_=x[:,list(self.dose_columns)].mean(axis=0)
        self.model_=Pipeline([("scale",StandardScaler(copy=False)),("model",logistic_regression(C=self.C,max_iter=self.max_iter))])
        self.model_.fit(self._features(x),np.asarray(y),model__sample_weight=sample_weight)
        self.classes_=self.model_.classes_; return self
DC=(0,) if os.environ.get("ONE") else (0,1); AC=() if os.environ.get("ONE") else ((3,),)
n=int(sys.argv[1]);p=int(sys.argv[2]); which=sys.argv[3]
rng=np.random.default_rng(0); x=rng.standard_normal((n,p)); y=(rng.random(n)<0.5+0.1*np.tanh(x[:,0])).astype(int)
w=rng.random(n) if len(sys.argv)>4 else None
cls=New if which=='new' else DoseSecondOrder
tracemalloc.start(); m=cls(dose_columns=DC,atom_columns=AC,C=1.0).fit(x,y,sample_weight=w); pk=tracemalloc.get_traced_memory()[1]
print(which,'peak/design',round(pk/x.nbytes,2))
pp=m.predict_proba(x[:500]); np.save(f'{which}_coef.npy',np.r_[m.model_[-1].coef_.ravel(),pp.ravel()])
