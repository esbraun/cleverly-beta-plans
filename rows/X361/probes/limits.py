"""A finite witness with two outcome values in each arm. Run python limits.py."""
from forms import M, np, fit, hook, base, original, OutcomeScaler, warnings, nearest, reduced
from sklearn.base import ClassifierMixin, BaseEstimator
class Fixed(ClassifierMixin, BaseEstimator):
    cleverly_learner_family="donsker"
    def fit(self,X,y,sample_weight=None):
        self.classes_=np.array([0.,1.])
        return self
    def predict_proba(self,X):
        a,v,w=np.asarray(X).T
        p=.5+.49*a*v
        return np.c_[1-p,p]
def example():
    g=np.repeat([.04,.05,.5],[150,10,100])
    a=np.r_[np.zeros(150),1.,np.zeros(9),np.ones(50),np.zeros(50)]
    y=np.r_[np.arange(150)%2,1.,np.arange(9)%2,np.ones(20),np.zeros(30),np.arange(50)%2]
    return M.pd.DataFrame(dict(A=a,V=1.*(g==.04),W=g,Y=y,p0=1-g,p1=g))
if __name__=="__main__":
    f=example()
    warnings.simplefilter("ignore")
    for form in ("today","plain","near","shift"):
        base.counterfactual_means=original if form=="today" else hook(f,"cubic",form,OutcomeScaler.identity())
        try:
            r=fit(f,"cubic",True,guard=("Q","g") if form=="today" else (),
                  g_bounds=(.01,.99),outcome_learner=Fixed())
            for key,e in r.estimates.items():
                print(form,key,e.psi,e.plugin_std_error,e.inference)
            if form=="plain":
                q=r.fluctuations["mean"].targeted.arms[1.]
                g=f.p1.to_numpy()
                b=f.A.to_numpy()==1
                y=f.Y.to_numpy()
                z=reduced("cubic")["reduced_outcome_learner"].fit(g[b,None],(y-q)[b])
                c=((b/g-1)*z.predict(nearest(g,g[b])[:,None])).mean()
                print("raw C",((b/g-1)*z.predict(g[:,None])).mean())
                print("q",q.mean(),"C",c,"additive",q.mean()-c,"range",np.mean(b/g*(y-1)),np.mean(b/g*y))
        except Exception as ex:
            print(form,type(ex).__name__,str(ex)[:180])
