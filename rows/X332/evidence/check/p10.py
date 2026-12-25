from proto import *
# a rare arm: ordinary fits run, but a pair complement lacks an arm in some splits only
from collections import Counter
for V,nt in ((3,4),(3,8),(5,6),(5,12),(10,12)):
  c=Counter()
  for s in range(12):
    r=np.random.default_rng([3,s]); n=400; w1=r.uniform(-1,1,n); w2=r.binomial(1,.5,n)*1.; a=np.zeros(n); a[r.choice(n,nt,False)]=1
    y=r.binomial(1,expit(.2+.5*w1))*1.; d=pd.DataFrame(dict(W1=w1,W2=w2,A=a,Y=y))
    try: res=fit(d,np.full(n,.02),g_bounds=(.005,.995),n_folds=V,repeats=5,seed=s)
    except Exception as e: c["ordinary fit refuses: "+type(e).__name__+" "+str(e)[:90]]+=1; continue
    bad=[any(not a[(np.asarray(q.nuisance.folds.assignment)!=u)&(np.asarray(q.nuisance.folds.assignment)!=v)].any() for u in range(V) for v in range(u)) for q in res.repeats]
    c["none" if not any(bad) else "all" if all(bad) else "some splits only"]+=1
  print("folds",V,"treated",nt,dict(c))
# what mean_over_splits does with splits of different support
from cleverly.interventions.learned import mean_over_splits
from dataclasses import replace
d,g=law(400,1); x=fit(d,g); e=x.estimates; k=list(e)[0]
y=TMLE(learned_rule=LearnedRule(),outcome_learner=lr(),treatment_learner=lr(),n_folds=2,random_state=0).fit(d,outcome="Y",treatment="A",covariates=["W1","W2"],treatment_probabilities=np.column_stack([1-g,g])).single().estimates
print(e[k].support.label,y[k].support.label)
sup=replace(e[k].support,label="supported",reason="other")
try: mean_over_splits([e,{k:replace(e[k],support=sup)}],variance=lambda c:1.)
except Exception as q: print(type(q).__name__,str(q)[:220])
