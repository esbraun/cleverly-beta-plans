"""Rescaled and reflected outcomes; saved and reloaded results; bootstrap refit."""
from common import *
import tempfile,os,cleverly
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.estimators import TMLE
from cleverly.longitudinal import LTMLE
rng=np.random.default_rng(5); n=3000; w=rng.normal(size=n); a=rng.binomial(1,ex(w+.3*w*w)); m=lambda a,w:40*np.exp(.4*w)*(1+.5*a)
d=pd.DataFrame(dict(w=w,a=a,y=rng.gamma(3,m(a,w)/3)))
U=1e6
def fit(d,lo,hi,sgn=1.,c=1.,b=0.,**k):
    f=lambda x:((b+sgn*c*m(x[:,0],x[:,1]))-lo)/(hi-lo)
    return TMLE(outcome_learner=Known(f),treatment_learner=LogisticRegression(),q_bounds=(lo,hi),n_folds=2,random_state=0,estimands=["ate","ey"],**k).fit(d,outcome="y",treatment="a",covariates=["w"]).single()
r=fit(d,0,U); info(r); show("raw",r)
s=fit(d.assign(y=d.y*7.3),0,U*7.3,c=7.3); show("times 7.3",s); print("rel",[s[k].psi/r[k].psi/7.3-1 for k in r.estimates],[s[k].std_error/r[k].std_error/7.3-1 for k in r.estimates])
q=fit(d.assign(y=-d.y),-U,0,sgn=-1); show("reflected",q); info(q); print("sum",[q[k].psi+r[k].psi for k in r.estimates],[q[k].std_error/r[k].std_error-1 for k in r.estimates])
z=fit(d,0,2*U); print("range doubled, shift in SE",[(z[k].psi-r[k].psi)/r[k].std_error for k in r.estimates])
p=os.path.join(tempfile.mkdtemp(),"r.pkl"); r.save(p); L=cleverly.load(p)
print("reload equal",all(L[k].psi==r[k].psi and L[k].ci==r[k].ci for k in r.estimates), L.fluctuations["mean"].outcome_floor==r.fluctuations["mean"].outcome_floor)
t=L.truncation_curve() if hasattr(L,"truncation_curve") else None
x=L.diagnostics.score_equations(); print(str(x.to_frame().iloc[0].to_dict() if hasattr(x,"to_frame") else x)[:700])
