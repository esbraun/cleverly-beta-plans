# finding 2: the same rare site, library label of guard=() and the default; binary and continuous outcome
import sys,warnings;warnings.simplefilter('ignore')
import measure as m,numpy as np
from collections import Counter
from sklearn.dummy import DummyClassifier,DummyRegressor
from sklearn.linear_model import LogisticRegression
for out in ('binary','continuous'):
  for ol in ('dummy','glm'):
    C=Counter();why=None
    for i in range(25):
        rng=np.random.default_rng(i);n=1000
        p=rng.uniform(.45,.8,n);rare=rng.random(n)<.04;p[rare]=.05
        a=rng.binomial(1,p);mu=.5+.6*(.6-p);y=rng.binomial(1,mu).astype(float) if out=='binary' else mu+rng.uniform(-.1,.1,n)
        f=m.pd.DataFrame(dict(a=a,v=rng.normal(size=n),y=y,p=p,b=1-p))
        L={('binary','dummy'):DummyClassifier(strategy='prior'),('binary','glm'):LogisticRegression(C=1e6),('continuous','dummy'):DummyRegressor(),('continuous','glm'):m.LinearRegression()}[out,ol]
        e=next(iter(m.DRTMLE(outcome_learner=L,guard=('Q','g'),**m.reduced('linear'),cross_fit=False,simultaneous=False,random_state=1,effect_modification=m.EffectModification(m.Linear(['v']),m.Modifiers(['v']),'difference')).fit(f,outcome='y',treatment='a',covariates=['v'],treatment_probabilities={0:'b',1:'p'}).single().estimates.values()))
        k=a[rare].sum();C[(('0' if k==0 else '1-2' if k<3 else '3+'),e.support.label,e.inference)]+=1
        if why is None or (e.support.label!='supported'and why[0]!='experimental'):why=(e.support.label,e.support)
    print(out,ol);[print('  ',k,v) for k,v in sorted(C.items())];print('  ',str(why[1])[:900],flush=True)
