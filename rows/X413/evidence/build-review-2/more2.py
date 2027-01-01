from more import *
from sklearn.linear_model import LinearRegression
def t(name,fn):
    try: f,b,l=cap(fn); show(name,f,b,l); return f
    except Exception as e: print(name,repr(e)[:250])
t("DRTMLE",lambda:Es.DRTMLE(cross_fit=False,estimands=("ey1","ey0","ate"),reduced_outcome_learner=LinearRegression(),**opt).fit(d,**kw).single())
t("LTMLE 5 folds",lambda:LTMLE({"always":1,"never":0},reference="never",n_folds=5,outcome_learner=S.logistic(),pseudo_learner=GLM(),treatment_learner=S.logistic(),simultaneous=False,random_state=1).fit(d,outcome="Y",baseline=["X"],treatment=["A"],time_varying=[[]]))
# weights: 2x weights equal twice-scaled; normalization and use once
r=np.random.default_rng(4); w=np.where(d.X==1,3.,1.); dw=d.assign(w=w); f=t("weights",lambda:TMLE(cross_fit=False,estimands=("ey1","ey0","ate"),**opt).fit(dw,weights="w",**kw).single())
if f is not None:
    g=np.asarray(f.nuisance.propensity.values)[:,1]; W=w/w.mean(); c=W/np.maximum(g,.05); s=np.sqrt((np.asarray(f["ey1"].influence_curve)**2).sum()); print("script",half(c,g),unit(c,g,W,1.,s))
# clusters, treatment by cluster, chance varies within cluster: row order must not matter
r=np.random.default_rng(8); J=80; m=12; cl=np.repeat(np.arange(J),m); A=np.repeat(r.binomial(1,.5,J),m); x=r.normal(size=J*m); dc=pd.DataFrame(dict(X=x,A=A,cl=cl,Y=r.binomial(1,1/(1+np.exp(-x+.3*A)))))
o2={**opt,"g_bounds":(.01,.99)}
for o in (dc,dc.sample(frac=1,random_state=1)): t("cluster",lambda:TMLE(cross_fit=False,estimands=("ey1","ey0","ate"),**o2).fit(o,id="cl",**kw).single())
