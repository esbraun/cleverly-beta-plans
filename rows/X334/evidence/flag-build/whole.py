"""Fit twice with identical samples and random state, with and without the bound."""
from options import *
from dataclasses import fields,is_dataclass
import struct
from unittest.mock import patch
from cleverly.inference import influence
from collections.abc import Mapping
frame,_=make_longitudinal(n=400,seed=0)
def fit():
    return IPSI(TILTS,**longitudinal_learners(simultaneous=True)).fit(frame,outcome="Y",**LONGITUDINAL_NODES)
a=fit()
with patch.object(influence,"hidden_variance",return_value=0.):
    b=fit()
seen=set()
diff=[]
count=0
def check(a,b,k="result"):
    global count
    if a is b or (id(a),id(b)) in seen:return
    seen.add((id(a),id(b)))
    count+=1
    if type(a)!=type(b):diff.append((k,"type"));return
    if is_dataclass(a) and not isinstance(a,type):
        for f in fields(a):
            if f.name!="_hidden":check(getattr(a,f.name),getattr(b,f.name),k+"."+f.name)
    elif isinstance(a,np.ndarray):
        assert a.shape==b.shape and a.dtype==b.dtype,k
        if a.dtype.hasobject:np.testing.assert_array_equal(a,b)
        elif a.tobytes()!=b.tobytes():diff.append((k,"bytes"))
    elif isinstance(a,(pd.DataFrame,pd.Series,pd.Index)):
        assert a.equals(b),k
    elif isinstance(a,Mapping):
        assert list(a)==list(b),k
        for key in a:check(a[key],b[key],k+"."+str(key))
    elif isinstance(a,(tuple,list)):
        assert len(a)==len(b),k
        for i,(x,y) in enumerate(zip(a,b)):check(x,y,k+str(i))
    elif isinstance(a,(float,np.floating)):
        if struct.pack("d",a)!=struct.pack("d",b):diff.append((k,"float"))
    elif hasattr(a,"__dict__") and not isinstance(a,type):
        check(vars(a),vars(b),k)
    elif repr(a)!=repr(b):diff.append((k,type(a).__name__))
check(a,b)
key="ate_regimen[odds x2 vs natural course]"
assert a[key]._hidden>0 and b[key]._hidden==0 and not a[key]._added
print("result fields",len(fields(a)),"distinct pairs visited",count,"differences except _hidden",len(diff),diff[:20])
assert not diff

