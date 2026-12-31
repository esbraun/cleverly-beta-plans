"""Shared helpers. PYTHONPATH picks the tree; key names the paired row."""
import os,sys,warnings,itertools
warnings.simplefilter('ignore')
os.environ['PYTHONWARNINGS']='ignore'
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ.setdefault(v,'1')
import numpy as np,pandas as pd
import tests.unit.test_score_silent_cells as t
from sklearn.dummy import DummyClassifier,DummyRegressor
ec=t.ec; SCALES=t.SCALES; assess=t.assess; DataError=t.DataError
frame,pattern=t.frame,t.pattern
key='risk_difference[S - Z]'
TREE=ec.__file__.split('/')[2]
def balanced(c):
    s,a,b,r=np.tile(np.indices((2,2,2,2)).reshape(4,-1),c).astype(float)
    return s,a,(2*b-1)*(1-s),2*r-1
def read(d,scale='difference',**k):
    try:
        q=assess(d,scale,**k); p=q[key]
        return q.status,p.psi,p.plugin_std_error,int(q.span['rank'])
    except Exception as e:
        return ('refused' if 'too close' in str(e) else type(e).__name__+':'+str(e)[:60]),np.nan,np.nan,None
