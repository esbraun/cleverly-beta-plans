"""Does choosing intervals by B = shift / SE < .5 lose coverage for a single mean too?

    PYTHONPATH=src:. python selection.py SEED REPS LATE LATE ...      (from a cleverly-tmle checkout)

The law is the one of the independent review of plan rev 10: two visits, n = 1,000, half treated
first, nobody at (0, 1). Each LATE is the chance of a late start of one policy (.5, LATE, .9), read
as a single mean. The last quantity is that review's difference of two policies. Saves psi, plug-in
SE, shift and shown for each quantity. selection_read.py prints the coverage.
"""
import sys, numpy as np, warnings

from tests.unit.test_unseen_history_shared import *
from sklearn.linear_model import LinearRegression
seed,reps=int(sys.argv[1]),int(sys.argv[2]); n=1000; rng=np.random.default_rng(seed)
Q=[float(x) for x in sys.argv[3:]]; out=[]
ps={**{f"m{q}":(.5,q,.9) for q in Q},"hi":(.5,.137,.9),"lo":(.5,.1,.1)}
opts=LEARNERS|dict(n_folds=1,reference="lo",outcome_learner=LinearRegression())
for _ in range(reps):
    a=np.r_[np.zeros(500,int),np.ones(500,int)]
    b=np.where(a==1,rng.binomial(1,.5,n),0)
    f=pd.DataFrame(dict(W=rng.normal(size=n),A1=a,A2=b,half=.5))
    rare=(rng.binomial(1,.04,n)-.04)/np.sqrt(.04*.96)
    f["Y"]=np.where((a==1)&(b==1),rare,rng.normal(size=n)*np.where(a==1,.3,.8))
    f["g"]=np.where(a==1,.5,.001); f["ng"]=1-f.g
    r=quiet(lambda: LTMLE({k:plan(k,*v) for k,v in ps.items()},**opts).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W"],treatment_probabilities={"A1":{0:"half",1:"half"},"A2":{0:"ng",1:"g"}}))
    row=[]
    for name in [mean(f"m{q}") for q in Q]+["ate_regimen[hi vs lo]"]:
        x=r[name]; row+=[x.psi,x.plugin_std_error,x.unseen.shift,x.inference!=UNSEEN]
    out.append(row)
np.save(f"selection-{seed}.npy",np.array(out,float))
