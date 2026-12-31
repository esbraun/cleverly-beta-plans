import sys; seeds=range(int(sys.argv[1]),int(sys.argv[2])); sys.argv=["x","1"]
exec(open('/tmp/rev/own.py').read().split("f=draw(seed); worst=0")[0])
import cleverly.estimators.reduced as R
from cleverly.validation import score_check
o=R._pooled_column
def old(l,**k): k['fit_design']=None; return o(l,**k)
b=UserBasis(lambda d: terms(d,0,1),("v","u","one","uv"),("v","u"),"known")
for nm,L in (("linear",LinearRegression()),("tree",DecisionTreeRegressor(min_samples_leaf=25,random_state=0))):
 d=[]
 for s in seeds:
  f=draw(s);q=[]
  for fn in(old,o):
   R._pooled_column=fn
   r=DRTMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),cross_fit=True,n_folds=4,reduced_crossfit="pooled",q_bounds=(-200,200),simultaneous=False,random_state=0,reduced_outcome_learner=L,effect_modification=EffectModification(b,Modifiers(["v","u"]),"difference",treatment=1,reference=0)).fit(f,outcome="Y",treatment="A",covariates=["v","u","x"],treatment_probabilities=f.p.to_numpy()).single()
   e=list(r.estimates.values()); q.append(([x.psi for x in e],[x.plugin_std_error for x in e])); lab=e[0].support.label
  d.append(np.abs(np.array(q[0][0])-q[1][0])/np.array(q[0][1]))
 d=np.array(d); print(nm,lab,"median",np.median(d).round(4),"max",d.max().round(3),flush=True)
