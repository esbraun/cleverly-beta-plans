# sample tracemalloc current memory with a stack snapshot at peak via a polling thread is hard; instead use snapshots at points via monkeypatch.
import sys, os, tracemalloc, numpy as np, pandas as pd, linecache
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly.learners import GLM
from cleverly.estimators import TMLE
n=int(sys.argv[1]); ests=tuple(sys.argv[2].split(','))
rng=np.random.default_rng(20261114)
p=int(sys.argv[3]); w=rng.normal(size=(n,p)); a=rng.binomial(1,expit(.2*w[:,0]-.2*w[:,1]));y=rng.binomial(1,expit(-.4+.5*a+.3*w[:,0]-.2*w[:,1]))
cols=[f'W{i+1}' for i in range(p)]; f=pd.DataFrame(w,columns=cols);f['A']=a;f['Y']=y
eng=TMLE(estimands=ests,outcome_learner=GLM(family='binomial'),treatment_learner=LogisticRegression(max_iter=1000),n_folds=3,random_state=20261114,simultaneous=False)
# profile memory with a sys.setprofile hook recording the stack at max current
best=[0,None]
def hook(frame,event,arg):
    if event in ('return','c_return'):
        cur=tracemalloc.get_traced_memory()[0]
        if cur>best[0]:
            best[0]=cur; best[1]=tracemalloc.take_snapshot()
tracemalloc.start(8)
base=tracemalloc.get_traced_memory()[0]
sys.setprofile(hook)
r=eng.fit(f,outcome='Y',treatment='A',covariates=cols)
sys.setprofile(None)
print('base MiB',base/2**20,'peak current MiB',best[0]/2**20)
snap=best[1].filter_traces([tracemalloc.Filter(False,tracemalloc.__file__)])
for st in snap.statistics('traceback')[:25]:
    if st.size<2**20: break
    print(f'{st.size/2**20:8.1f} MiB  n={st.count}')
    for fr in st.traceback.format()[-8:]:
        if 'cleverly' in fr or 'sklearn' in fr or 'numpy' in fr: print('   ',fr.strip().replace('/home/user/cleverly-tmle/src/cleverly/','').replace('/home/user/cleverly-tmle/.venv/lib/python3.13/site-packages/',''))
