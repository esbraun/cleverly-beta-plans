import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd, polars as pl, pyarrow as pa, narwhals as nw, traceback, copy
from sklearn.base import BaseEstimator, RegressorMixin, clone
from sklearn.linear_model import Ridge, LogisticRegression, LinearRegression
from sklearn.frozen import FrozenEstimator
from sklearn.pipeline import make_pipeline
from cleverly.learners._settled import own_copy
def t(name,f):
    try: print(name,'->',f())
    except BaseException as e: print(name,'!!',type(e).__name__,str(e)[:150])
r=Ridge()
def objarr():
    a=np.empty(1,object); a[0]=r; return own_copy(a,{})[0] is r
t('object array shares inner learner',objarr)
def objlist():
    a=np.empty(1,object); a[0]=[1]; return own_copy(a,{})[0] is a[0]
t('object array shares inner list',objlist)
t('object Series shares', lambda: own_copy(pd.Series([r]),{})[0] is r)
class Pre(BaseEstimator,RegressorMixin):
    def __init__(self,m=None): self.m=m
    def __sklearn_clone__(self): return self
    def fit(self,X,y): return self
    def predict(self,X): return self.m.predict(X)
p=Pre(r); t('own __sklearn_clone__ self is shared', lambda: own_copy(p,{}) is p)
t('.. in pipeline', lambda: own_copy(make_pipeline(p),{}).steps[0][1] is p)
class T2(tuple):
    def __new__(cls,a,b): return super().__new__(cls,(a,b))
t('tuple subclass 2 arg ctor', lambda: own_copy(T2(1,[2]),{}))
class S2(set):
    def __init__(self,a,b): super().__init__((a,b))
t('set subclass', lambda: own_copy(S2(1,2),{}))
class D2(dict):
    def __init__(self,a): super().__init__(a=a); self.x=[1]
t('dict subclass', lambda: own_copy(D2([1]),{}))
t('pd ext array shared', lambda: (lambda a: own_copy(a,{}) is a)(pd.array([1,1])))
t('nw frame', lambda: type(own_copy(nw.from_native(pd.DataFrame({'a':[1]})),{})))
t('nw series', lambda: type(own_copy(nw.from_native(pd.Series([1]),series_only=True),{})))
base=np.arange(3.); 
t('nw series polars/pandas shares', lambda: np.shares_memory(own_copy(nw.from_native(pd.Series(base,copy=False),series_only=True),{}).to_numpy(),base))
t('pd.Index share', lambda: np.shares_memory(own_copy(pd.Index(base,copy=False),{}).to_numpy(),base))
t('Series tuple name', lambda: own_copy(pd.Series([1.],name=('a','b')),{}).name)
t('Series pyarrow dtype', lambda: own_copy(pd.Series([1.],dtype='double[pyarrow]',index=[7]),{}).index[0])
t('series attrs lambda', lambda: (lambda s:(s.attrs.__setitem__('f',lambda:0), own_copy(s,{}))[1].iloc[0])(pd.Series([1.])))
t('chunked slice nbytes', lambda: own_copy(pa.chunked_array([pa.array(np.arange(1e6))]).slice(0,10),{}).get_total_buffer_size())
t('pa.array', lambda: (lambda a: own_copy(a,{}) is a)(pa.array([1.])))
import scipy.sparse as sp
t('sparse shared', lambda:(lambda a: own_copy(a,{}) is a)(sp.csr_matrix(np.eye(2))))
t('ma', lambda: type(own_copy(np.ma.array([1.,2.],mask=[0,1]),{})))
t('ma mask share', lambda: (lambda m: np.shares_memory(own_copy(m,{}).mask,m.mask))(np.ma.array([1.,2.],mask=[0,1])))
t('structured', lambda: own_copy(np.zeros(2,dtype=[('a','f8')]),{}).dtype)
t('dict key', lambda: list(own_copy({(r,):1},{}))[0][0] is r)
from cleverly.interventions import LearnedRule
t('dict key rule', lambda: list(own_copy({LearnedRule(loss="blip",learner=r):1},{}))[0].learner is r)
import functools
t('partial', lambda:(lambda f: own_copy(f,{}) is f)(functools.partial(lambda x:0,r)))
class M(BaseEstimator,RegressorMixin):
    def __init__(self,d=None): self.d=d
    def fit(self,X,y): return self
    def predict(self,X): return 0
fz=FrozenEstimator(r); m=M({'a':fz,'b':r})
c=own_copy(m,{}); t('dict in learner', lambda:(c.d['a'] is fz, c.d['b'] is r))
m=M(p); t('proxy param self-clone', lambda: own_copy(m,{}).d is p)
class Host: 
    pass
h=Host(); h.l=r; m=M(h); t('object param deep', lambda: own_copy(m,{}).d.l is r)
m=M(np.array([1.])); t('arr param', lambda: own_copy(m,{}).d is m.d)
class NoGet(BaseEstimator,RegressorMixin):  # shared state via closure
    def __init__(self, est): self.est=est
    def fit(self,X,y): return self
    def predict(self,X):return 0
a=NoGet(None); a.est=a
t('self-cyclic learner', lambda: own_copy(a,{}) is a)
from cleverly import TMLEMethod
import dataclasses
@dataclasses.dataclass(frozen=True)
class OM(TMLEMethod):
    ref: object=None
o=OM(); object.__setattr__(o,'ref',o); t('self ref dataclass', lambda: type(own_copy(o,{})))
@dataclasses.dataclass(frozen=True,slots=True)
class SM(LearnedRule):
    extra: object=None
s=SM(loss="blip",learner=r,extra=[1]); t('slots subclass extra shared', lambda: (own_copy(s,{}).learner is r, own_copy(s,{}).extra is s.extra))
import collections
t('Counter',lambda: own_copy(collections.Counter('aab'),{}))
t('UserList',lambda:(lambda a: own_copy(a,{}) is a)(collections.UserList([1])))
from sklearn.utils import Bunch
t('Bunch',lambda: own_copy(Bunch(a=[1]),{}))
