import sys,hashlib,warnings; warnings.simplefilter('ignore')
import numpy as np, check as ck
import cleverly.learners as L
from sklearn.base import BaseEstimator
from sklearn.linear_model import LogisticRegression as A, LinearRegression as B
import cleverly.learners.density, cleverly
H=[]
def h(*a):
    m=hashlib.sha1()
    for x in a:
        if x is not None: x=np.asarray(x); m.update(str((x.dtype,x.shape)).encode()); m.update(x.tobytes() if x.dtype!=object else repr(x.tolist()).encode())
    H.append(m.hexdigest())
def sp(c):
    o=c.fit
    def f(self,X,y=None,*a,**k):
        h(X,y,k.get('sample_weight')); return o(self,X,y,*a,**k)
    c.fit=f
from cleverly.learners import GLM
from cleverly.survival import CoxHazard
for c in (A,B,GLM,CoxHazard): sp(c)
for r in sys.argv[1].split(','):
    H.clear(); a=ck.run(r,'base'); x=list(H); H.clear(); b=ck.run(r,'B'); y=list(H)
    print(r,len(x),'learner fits; inputs byte-identical:',x==y,flush=True)
