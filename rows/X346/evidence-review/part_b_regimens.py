"""Findings 2 and 5: a regimen edited after the fit, by its container."""
from part_b_common import *
def s_obj(): return pd.Series([np.array(1),np.array(1)],dtype=object)
import polars as pl
C={"list":lambda:[1,1],"ndarray":lambda:np.array([1,1]),"series":lambda:pd.Series([1,1]),"series object ints":lambda:pd.Series([1,1],dtype=object),
"objarray 0d":lambda:(lambda a:(a.__setitem__(0,np.array(1)),a.__setitem__(1,np.array(1)),a)[-1])(np.empty(2,dtype=object)),
"series 0d":s_obj,"array.array":lambda:array("i",[1,1]),"bytearray":lambda:bytearray([1,1]),"memoryview":lambda:memoryview(bytearray([1,1])),
"polars":lambda:pl.Series([1,1])}
for k,mk in C.items():
    v=mk()
    try:
        e=CausalStudy(PANEL,design=LongitudinalTreatment(**NODES)).identify(RegimeMean(dict(a=v,b=[0,0])))
        r=e.estimate(**ls()); a=num(r)
        if k in("objarray 0d","series 0d"): v[1][...]=0
        else: v[1]=0
        print(f"{k:20} {a} next {num(e.estimate(**ls()))} refit {refit(r)}")
    except Exception as x: print(f"{k:20}",type(x).__name__,str(x)[:150])
v=pd.Series([1,1]); v.attrs["lock"]=threading.Lock()
try: print("F5 attrs",num(CausalStudy(PANEL,design=LongitudinalTreatment(**NODES)).identify(RegimeMean(dict(a=v,b=[0,0]))).estimate(**ls())))
except Exception as x: print("F5 attrs",type(x).__name__,x)
