from base import *
from sklearn.base import BaseEstimator, RegressorMixin
class Exact(RegressorMixin, BaseEstimator):
    def fit(self,X,y,sample_weight=None):
        self.fitted_=True
        return self
    def predict(self,X):
        a,x=np.asarray(X).T
        assert set(a)<= {0,1}, X[:2]
        return (5+x+a*(1+x))/20
def sample(m,seed,V=10,pad=False):
    rng=np.random.default_rng(seed)
    N=V*(max(m,2) if pad else m)
    x=rng.uniform(-1,1,N)
    a=rng.integers(2,size=N)
    w=np.ones(N)
    for i,(_,j) in enumerate(random_partition(N,V,seed=0)):
        a[j]=((np.arange(len(j))+i)%2)
        w[j[m:]]=0.
    return pd.DataFrame(dict(x=x,a=a,y=5+x+a*(1+x),w=w))
def trial(m,seed=391,V=10,scheme='pooled',**extra):
    z=sample(m,seed,V,m==1)
    t=('ey_obs','ey1','ey0','ate','par')+(('att','atc') if m>1 else ())
    return fit(z,estimands=t,n_folds=V,cv_evaluation=True,targeting_scheme=scheme,
               outcome_learner=Exact(),g_bounds=(.05,.95),**extra).single()
if __name__=='__main__':
 for m in (1,2,3,5,10):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        b=trial(m)
        for k,v in b.estimates.items():
            u=b.cv_targeting.pooled[k]
            print(m,k,v.psi,v.std_error,v.ci,v.inference,v.support.label,v.interval_scale,u.interval_scale,u.std_error)
        print(set(str(w.message)[:110] for w in caught))
