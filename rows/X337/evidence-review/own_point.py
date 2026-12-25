"""Motivating laws, base against now: bias, SD, coverage. Fitted learners, propensity of the wrong form."""
from common import *
from sklearn.linear_model import LogisticRegression, LinearRegression, GammaRegressor
from cleverly.estimators import TMLE
law,D,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
class LogLin(RegressorMixin,BaseEstimator):
    def fit(self,x,y,sample_weight=None):
        self.m=GammaRegressor(alpha=0,max_iter=500).fit(np.asarray(x),np.maximum(y,1e-30)/np.mean(y)); self.s=np.mean(y); return self
    def predict(self,x): return np.minimum(self.m.predict(np.asarray(x))*self.s,1.)
def gen(s):
    r=np.random.default_rng(s); w=r.normal(size=n); a=r.binomial(1,ex(np.where(w>0,1.,-1.)+.2*w*w-.2))
    if law=="rare2": m=lambda a:np.exp(-6+.6*w+.5*a); y=r.binomial(1,np.minimum(m(a),1)); t=(np.exp(-6+.18),np.exp(-5.5+.18))
    elif law=="cost": m=lambda a:40*np.exp(.5*w)*(1+.5*a); y=r.gamma(2,m(a)/2); t=(40*np.exp(.125),60*np.exp(.125))
    elif law=="rare": m=lambda a:np.exp(-7.5+.6*w+.5*a); y=r.binomial(1,np.minimum(m(a),1)); t=(np.exp(-7.5+.18),np.exp(-7+.18))
    else: m=lambda a:ex(-.3+.5*w+.4*a); y=r.binomial(1,m(a)); g=np.random.default_rng(0).normal(size=10**6); t=(ex(-.3+.5*g).mean(),ex(.1+.5*g).mean())
    return pd.DataFrame(dict(w=w,a=a,y=y)),t
R={}
for s in range(D):
    d,t=gen(s)
    kw=dict(q_bounds=(0,1e6),outcome_learner=LogLin()) if law=="cost" else dict(outcome_learner=LogisticRegression())
    try: r=TMLE(treatment_learner=LogisticRegression(),n_folds=2,random_state=0,estimands=["ate","ey"],**kw).fit(d,outcome="y",treatment="a",covariates=["w"]).single()
    except Exception as e: print(s,type(e).__name__,str(e)[:100]); continue
    for k,tr in (("ate",t[1]-t[0]),("ey[0]",t[0]),("ey[1]",t[1])):
        e=r[k]
        try: c=e.ci[0]<=tr<=e.ci[1]
        except Exception: c=np.nan
        R.setdefault(k,[]).append((e.psi-tr,e.plugin_std_error,c,r.fluctuations["mean"].converged,e.support.label=="supported"))
for k,v in R.items():
    v=np.array(v,float); m=v[:,1].mean(); np.save(f"{sys.argv[4]}_{law}_{k}.npy",v)
    print(law,n,k,len(v),f"bias/SE {v[:,0].mean()/m:.3f} SD/SE {v[:,0].std()/m:.3f} cover {np.nanmean(v[:,2]):.3f} withheld {np.isnan(v[:,2]).mean():.2f} conv {v[:,3].mean():.2f} supported {v[:,4].mean():.2f}")
