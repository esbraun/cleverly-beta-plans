"""Ingestion invariants across backend, index, role type and order. Seeded observational checks."""
import warnings
import numpy as np
import pandas as pd
import polars as pl
import pyarrow as pa
import cleverly as cl
from sklearn.linear_model import LogisticRegression

rng = np.random.default_rng(669)
n=2000
x = rng.normal(size=n)
a = rng.binomial(1, 1/(1+np.exp(-.4*x)))
y = rng.binomial(1, 1/(1+np.exp(-.9*x-.5*a)))
f = pd.DataFrame({'A':a,'Y':y,'x.1':x,'c':rng.choice(['a','b','c'],n),
                  'w':1+np.abs(x),'h':np.arange(n)%80},index=rng.permutation(n)+9)
def fit(frame, ref=0, keep=False, weighted=True):
    kw = dict(weights='w',cluster='h') if weighted else {}
    d = cl.PointTreatment(outcome='Y',treatment='A',adjustment=('x.1','c'),**kw)
    q=cl.CausalStudy(frame,design=d).identify(cl.ATE(reference=ref))
    r=q.estimate(outcome_learner=LogisticRegression(C=np.inf),treatment_learner=LogisticRegression(C=np.inf),
        cross_fit=False,keep_learners=keep,random_state=669)
    e=r['ate']
    return np.r_[e.psi,e.ci],e.support.label
def probe():
    for weighted in [True,False]:
        expected,label=fit(f,weighted=weighted)
        print('weighted',weighted,'expected',expected,label)
        for name,data,ref in [
          ('keep',f,0),('index',f.reset_index(drop=True),0),
          ('reverse',f.iloc[::-1,::-1],0),
          ('nullables',f.convert_dtypes(),0),
          ('boolean',f.assign(A=f.A.astype('boolean')),False),
          ('category',f.assign(A=pd.Categorical(f.A)),0),
          ('strings',f.assign(A=f.A.map({0:'no',1:'yes'})),'no'),
          ('arrow_pd',f.convert_dtypes(dtype_backend='pyarrow'),0),
          ('polars',pl.from_pandas(f),0),('arrow_table',pa.Table.from_pandas(f,preserve_index=False),0),
          ('sign control',f.assign(A=1-f.A),0),
          ('missing role',f.assign(h=f.h.where(f.index!=9)),0),
          ('duplicated name',pd.concat([f,f[['x.1']]],axis=1),0),
          ('non-string',f.rename(columns={'h':1}),0)]:
            before = data.copy(deep=True) if isinstance(data,pd.DataFrame) else None
            try:
                got,tag=fit(data,ref,name=='keep',weighted)
                print(name,tag,got,'max delta',np.abs(got-expected).max(),
                    'match expected sign',np.allclose(got,-expected[[0,2,1]] if name=='sign control'
                                                     else expected,rtol=0,atol=1e-7))
            except Exception as exc:
                print(name,type(exc).__name__,str(exc)[:240])
            if before is not None:pd.testing.assert_frame_equal(data,before)
with warnings.catch_warnings(record=True) as ws:
    probe()
    print('warning classes',sorted({w.category.__name__ for w in ws}))
