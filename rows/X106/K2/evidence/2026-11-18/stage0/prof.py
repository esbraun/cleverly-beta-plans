import sys, time, cProfile, pstats, numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly.learners import GLM
from cleverly.estimators import CTMLE
n=int(sys.argv[1]); strategy=sys.argv[2] if len(sys.argv)>2 else 'greedy'; prof=len(sys.argv)>3
rng=np.random.default_rng(20261114)
w=rng.normal(size=(n,4)); t=rng.binomial(1,expit(.2*w[:,0]-.2*w[:,1])); y=rng.binomial(1,expit(-.4+.5*t+.3*w[:,0]-.2*w[:,1]))
f=pd.DataFrame(w,columns=['W1','W2','W3','W4']); f['A']=t; f['Y']=y
kw=dict(outcome_learner=GLM(family='binomial'),treatment_learner=LogisticRegression(max_iter=1000),n_folds=3,random_state=20261114,strategy=strategy)
if strategy=='discrete': kw['candidates']=[[],['W1'],['W1','W2','W3','W4']]
if strategy in('lasso','derivative'): kw['lambdas']=[.1,.01]
if strategy=='learners': kw['treatment_candidates']=[LogisticRegression(max_iter=1000)]
e=CTMLE(estimands=('ate',),**kw)
p=cProfile.Profile()
s=time.perf_counter()
if prof: p.enable()
r=e.fit(f,outcome='Y',treatment='A',covariates=['W1','W2','W3','W4'])
if prof: p.disable()
print('elapsed',time.perf_counter()-s, r.estimates if hasattr(r,'estimates') else '')
if prof:
    st=pstats.Stats(p); st.sort_stats('cumulative').print_stats(45); st.sort_stats('tottime').print_stats(30)
if prof:
    p.dump_stats(f'/tmp/claude-0/k2/{strategy}-{n}.pstats')
