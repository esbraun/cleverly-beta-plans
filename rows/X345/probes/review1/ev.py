import warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
from dataclasses import replace
from cleverly.estimators import TMLE
from cleverly.targets import register
import cleverly.targets as T
from cleverly.targets.base import Target
rng=np.random.default_rng(5); n=1500
W=rng.normal(size=n);V=rng.binomial(1,.5,n);A=rng.binomial(1,.5,n)
# custom target without recorded reads
def build(ctx):
    a,b=ctx.means[1.0],ctx.means[0.0]
    return [ctx.finish("mydiff",a.psi-b.psi,a.influence_curve-b.influence_curve,"difference")]
register(Target(name="mydiff",group="mean",scale="difference",build=build,description="custom",**({"identification":__import__("cleverly.targets.builtin",fromlist=["x"]).BUILTIN_TARGETS[0].identification})),replace=True)
for kind in ("cost","yesno"):
    y=rng.gamma(2,2.5,n) if kind=="cost" else rng.binomial(1,.4,n)
    d=pd.DataFrame(dict(W=W,V=V,A=A,Y=np.where(A==1,y,0. if kind=="yesno" else 5.)))
    k=dict(outcome_learner=Lin() if kind=="cost" else Log(),treatment_learner=Log(),random_state=1,simultaneous=False)
    if kind=="cost": k["q_bounds"]=(0,100)
    r=TMLE(estimands=("ate","mydiff"),**k).fit(d,outcome="Y",treatment="A",covariates=["W","V"]).single()
    print(kind,"custom",{q:(e.inference,round(e.plugin_std_error,3)) for q,e in r.estimates.items()})
    # rounding
# near-constant by rounding, X345 prototype
Y=np.where(A==1,rng.gamma(2,2.5,n),np.where(V==1,.1+.2,.3)); d=pd.DataFrame(dict(W=W,V=V,A=A,Y=Y))
r=TMLE(estimands=("ate","ey0"),outcome_learner=Lin(),treatment_learner=Log(),random_state=1,q_bounds=(0,100),simultaneous=False).fit(d,outcome="Y",treatment="A",covariates=["W","V"]).single()
print("rounding",{q:(e.inference,e.plugin_std_error,e.support.label) for q,e in r.estimates.items()})
# bootstrap: does a constant-arm refit fail?
Y=np.where(A==1,rng.gamma(2,2.5,n),0.); Y[np.flatnonzero(A==0)[0]]=50.
d=pd.DataFrame(dict(W=W,V=V,A=A,Y=Y))
r=TMLE(estimands=("ate","ey0"),outcome_learner=Lin(),treatment_learner=Log(),random_state=1,q_bounds=(0,100),simultaneous=False,n_bootstrap=30,cross_fit=False).fit(d,outcome="Y",treatment="A",covariates=["W","V"]).single()
print("bootstrap, one varying row: failed",r.bootstrap.n_failed if getattr(r,"bootstrap",None) is not None else r.bootstrap, "expected share constant",round((1-1/n)**n,3))
