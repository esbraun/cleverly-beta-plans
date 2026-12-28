"""The contrasts that rev 10 newly shows, against single means that the same cutoff shows.

python sel.py LAW SEED REPS OUT.  Two visits, n = 1,000, half treated first, a late start has chance .001,
samples without one. Declared treatment probabilities.
skew: the report's law.  normal: its normal twin (same means and SDs).  binary: risk .3 everywhere.
hi and lo are (first, late, stay)."""
import sys
from common import *
from tests.unit.test_unseen_history_shared import plan, mean, LEARNERS
law,seed,R,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
PS={"skew":{"hi":(.5,.137,.9),"lo":(.5,.1,.1)}}
PS["normal"]=PS["binary"]=PS["skew"]
PS["rare"]=PS["even"]=PS["skewb"]={"hi":(.5,.070,.9),"lo":(.5,.036,.1)}
PS["skewc"]={"hi":(.5,.018,.9),"lo":(.5,.018,.5)}
PS["skewd"]={"hi":(.5,.043,.9),"lo":(.5,.043,.5)}
rng=np.random.default_rng([seed,355]); rows=[]
n=1000; a=np.arange(n)%2
for j in range(R):
    b=rng.integers(2,size=n)*a
    if law in ("skew","skewb","skewc","skewd"): y=np.where(b,(rng.binomial(1,.04,n)-.04)/np.sqrt(.0384),rng.normal(size=n)*np.where(a,.3,.8))
    elif law=="normal": y=rng.normal(size=n)*np.where(b,1,np.where(a,.3,.8))
    else: y=rng.binomial(1,.04 if law=="rare" else .3,n)
    f=pd.DataFrame(dict(A1=a,A2=b,W=rng.normal(size=n),half=.5,Y=y)); f["g"]=np.where(a,.5,.001); f["ng"]=1-f.g
    r=quiet(lambda:LTMLE({k:plan(k,*v) for k,v in PS[law].items()},**(LEARNERS|dict(n_folds=1,reference="lo",outcome_learner=logistic() if law in ("binary","rare","even") else LinearRegression()))).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W"],treatment_probabilities={"A1":{0:"half",1:"half"},"A2":{0:"ng",1:"g"}}))
    row=[]
    x=r["ate_regimen[hi vs lo]"]
    for e,old in ((x,sum(r[mean(k)].unseen.shift for k in PS[law])),(r[mean("hi")],None),(r[mean("lo")],None)):
        row+=[e.psi,e.plugin_std_error,e.unseen.shift,e.unseen.shift if old is None else old,*e.plugin_interval]
    rows.append(row)
np.save(out,np.array(rows))
