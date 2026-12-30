# finding 2: only draws where the 4% site has no treated row; binary outcome; library label and coverage, nearest from the prototype
import warnings;warnings.simplefilter('ignore')
import measure as m
from form import *
from collections import Counter
from sklearn.dummy import DummyClassifier
rng=np.random.default_rng(3);n=1000;R=150;C={'()':Counter(),'Qg':Counter()};hit=[]
for i in range(R):
    while True:
        p=rng.uniform(.45,.8,n);rare=rng.random(n)<.04;p[rare]=.05;a=rng.binomial(1,p)
        if not a[rare].any():break
    y=rng.binomial(1,.5+.6*(.6-p)).astype(float);v=rng.normal(size=n);f=m.pd.DataFrame(dict(a=a,v=v,y=y,p=p,b=1-p));h=[]
    for nm,gd in(('()',()),('Qg',('Q','g'))):
        e=next(iter(m.DRTMLE(outcome_learner=DummyClassifier(strategy='prior'),guard=gd,**m.reduced('linear'),cross_fit=False,simultaneous=False,random_state=1,effect_modification=m.EffectModification(m.Linear(['v']),m.Modifiers(['v']),'difference')).fit(f,outcome='y',treatment='a',covariates=['v'],treatment_probabilities={0:'b',1:'p'}).single().estimates.values()))
        C[nm][e.support.label,e.inference]+=1;h.append(abs(e.psi)<1.96*e.plugin_std_error)
    g=np.c_[1-p,p];x=np.c_[np.ones(n),v];q=np.tile(y.mean(),(n,2));b,t,d,u,_,Q=fit(x,a,y,g,q,np.ones(n));_,r,_,w,*_=fit(x,a,y,g,Q,np.ones(n),nearest=False,solve=False)
    hit.append(h+[abs(t[0])<1.96*u[:,0].std()/n**.5,abs(r[0])<1.96*w[:,0].std()/n**.5])
print(C);print('cover: guard=() , shipped, nearest, linear read directly',np.mean(hit,0).round(3))
