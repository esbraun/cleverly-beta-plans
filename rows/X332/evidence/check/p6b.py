from proto import *
from sklearn.tree import DecisionTreeClassifier
# structural zero: where W2=1 the outcome never happens; a tree sees a tie there, the rule takes arm 0, the comparator treats all
for law_ in ("binary","continuous"):
  d,g=law(800,3); r=np.random.default_rng(1)
  d["Y"]=np.where(d.W2==1,0.,r.binomial(1,expit(-.5+2.5*d.A)))
  if law_=="continuous": d["Y"]*=2.0
  from sklearn.tree import DecisionTreeRegressor
  L=(DecisionTreeClassifier if law_=="binary" else DecisionTreeRegressor)(min_samples_leaf=20,random_state=0)
  res=fit(d,g,known=[Static(1,name="all")],outcome_learner=L)
  dv=np.asarray(res.repeats[0].nuisance.regimes.values)[:,1,0]
  nat=[e for n,e in res.estimates.items() if n.startswith("ate_learned")][0]
  lv=[n for n in res.estimates if n.startswith("ey_")]
  print(law_,"rows where rule != all",int((dv==0).sum()),"of",len(d)); print("  native psi %.3g var %.3g"%(nat.psi,nat.variance), "rel to value var %.2g"%(nat.variance/res[lv[0]].variance))
# tiny weight: one row differs with relative weight 1e-7
