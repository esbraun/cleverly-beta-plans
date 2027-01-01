"""One data set, one rarely treated group, limit .05: every route must read the same people. First count and shift of E[Y(1)] as the library reads them, and the cautions that stay on the estimate."""
from more import *
from sklearn.linear_model import LinearRegression
n="ey1"; q=dict(cross_fit=False,estimands=("ey1","ey0","ate"),**opt)
def r(t,fn,name="ey1",site="arm 1"):
    f,b,l=cap(fn); e=f.estimates[name]; print(f"{t:22s} half {b[site][0]:8.1f} shift {b[site][1]:6.3f} limit {l.get(site,l.get(name)):6.3f} on the estimate {[c.code for c in e.cautions if c.code in('poor_overlap','limits_bind')]}"); return f
f=r("TMLE",lambda:TMLE(**q).fit(d,**kw).single()); g=np.asarray(f.nuisance.propensity.values)[:,1]; s=np.sqrt((np.asarray(f["ey1"].influence_curve)**2).sum()); c=1/np.maximum(g,.05); print("   plan's script on it",round(half(c,g),1),round(unit(c,g,np.ones(len(g)),1.,s),3))
r("AdaptiveIPTW default",lambda:Es.AdaptiveIPTW(**q).fit(d,**kw).single()); r("AdaptiveIPTW one_step",lambda:Es.AdaptiveIPTW(form="one_step",**q).fit(d,**kw).single())
r("DRTMLE",lambda:Es.DRTMLE(reduced_outcome_learner=LinearRegression(),reduced_mechanism_residual_learner=LinearRegression(),**q).fit(d,**kw).single())
r("LTMLE one visit",lambda:LTMLE({"always":1,"never":0},reference="never",n_folds=1,outcome_learner=S.logistic(),pseudo_learner=GLM(),treatment_learner=S.logistic(),simultaneous=False,random_state=1,g_bounds=(.05,1.)).fit(d,outcome="Y",baseline=["X"],treatment=["A"],time_varying=[[]]),"ey_regimen[always]","ey_regimen[always], visit 1")
