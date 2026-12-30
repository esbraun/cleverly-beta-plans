"""How large is a column that is zero in truth, relative to its natural size? Saturated outcome model on cells, uncentred sklearn cubic, many mechanisms."""
import sys; sys.path.insert(0,"/home/user/runs/rev"); from own import *
from sklearn.pipeline import make_pipeline; from sklearn.preprocessing import PolynomialFeatures; from sklearn.linear_model import LinearRegression
from cleverly.estimators import targeting as T
class Cells(ClassifierMixin,BaseEstimator):
    def fit(s,X,y,sample_weight=None):
        X=np.asarray(X,float); s.classes_=np.array([0.,1.]); s.k_,i=np.unique(X.round(9),axis=0,return_inverse=True); w=np.ones(len(X)) if sample_weight is None else sample_weight; s.p_=np.bincount(i.ravel(),w*np.asarray(y,float))/np.bincount(i.ravel(),w); return s
    def predict_proba(s,X): d={tuple(k):p for k,p in zip(s.k_,s.p_)}; p=np.array([d.get(tuple(x),.5) for x in np.asarray(X,float).round(9)]); return np.column_stack([1-p,p])
R=[]; o=T.span_basis
def cap(h,w,z): u,b=o(h,w,z); s=np.sqrt(np.average(h**2,axis=0,weights=w)); R.append((s/np.where(z>0,z,1),u.shape[1])); return u,b
T.span_basis=cap; cub=lambda:make_pipeline(PolynomialFeatures(3,include_bias=False),LinearRegression())
for spread in (.4,.05,.005,.0005):
  for origin,scale in ((0,1),(98.2,.9)):
    worst=0; kept=0; conv=0; mv=0
    for s in range(12):
        r=np.random.default_rng([s,3]); n=2000; c=r.integers(0,6,n); p=.5+spread*(c-2.5)/2.5; v=origin+scale*(c%3); w=(c//3).astype(float); a=(r.random(n)<p)*1.; y=(r.random(n)<.3+.05*c+.1*a)*1.
        f=pd.DataFrame(dict(V=v,W=w,A=a,Y=y)); R.clear()
        class G(Logit):
            def fit(self,X,y,sample_weight=None): self.classes_=np.array([0.,1.]); return self
            def predict_proba(self,X): X=np.asarray(X,float); k=(X[:,0]-origin)/scale+3*X[:,1]; q=.5+spread*(k-2.5)/2.5; return np.column_stack([1-q,q])
        e=DRTMLE(outcome_learner=Cells(),treatment_learner=G(),reduced_outcome_learner=cub(),reduced_mechanism_residual_learner=cub(),reduced_treatment_learner=Logit(),cross_fit=False,simultaneous=False,random_state=0,effect_modification=EffectModification(Linear(["V","W"]),Modifiers(["V","W"]),"difference"))
        x=e.fit(f,outcome="Y",treatment="A",covariates=["V","W"]).single(); e.guard=(); z=e.fit(f,outcome="Y",treatment="A",covariates=["V","W"]).single(); worst=max(worst,R[0][0].max()); kept=max(kept,R[0][1]); conv+=x.fluctuations["effect_modification"].reduction.converged
        mv=max(mv,max(abs(i.psi-j.psi)/j.plugin_std_error for i,j in zip(x.estimates.values(),z.estimates.values())))
    print("g spread",spread,"V",origin,"+",scale,"| Q_r zero in truth: largest column/size %.1e"%worst,"directions kept",kept,"converged",conv,"/ 12, largest move of the point from guard=() %.1e SE"%mv,flush=True)
