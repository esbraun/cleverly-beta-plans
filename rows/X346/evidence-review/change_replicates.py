"""Design-held arrays, two-phase and case-control roles: do they follow the caller?"""
import warnings; warnings.simplefilter("ignore")
import os, sys, numpy as np, pandas as pd
sys.path.insert(0,os.environ["TREE"])
from tests.unit._container_arrays_support import arrays_of
from cleverly.data import CausalData
from cleverly.data.replicates import ReplicateDesign
from cleverly.estimators.two_phase import CaseControl
import cleverly, inspect
print(inspect.signature(CausalData.from_frame)); print(inspect.signature(CaseControl)); print(inspect.signature(ReplicateDesign))
N=120; r=np.random.default_rng(0); g=np.repeat(np.arange(30.),4)
c={"Y":r.normal(size=N),"A":(r.random(N)<.5)*1.,"W1":r.normal(size=N),"wt":r.uniform(.5,2,N),"D":(r.random(N)<.5)*1.,"m":g}
for k in range(3): c[f"rep{k}"]=np.where(g%3==k,0.,1.5)
def moved(name,build,edit):
    try: x=build()
    except Exception as e: print(name,"RAISES",type(e).__name__,str(e)[:300]); return
    b={p:a.copy() for p,a in arrays_of(x).items()}; edit()
    print(name,len(b),"arrays, moved:",[p for p,a in arrays_of(x).items() if a.dtype!=object and not np.array_equal(a,b[p],equal_nan=a.dtype.kind=="f")])
for comb in (False,True):
    f=pd.DataFrame(c); rs=np.array([.6,.7,.8])
    if comb:
        for k in range(3): f[f"rep{k}"]*=f.wt
    def ed():
        rs[:]=9
        for k in f.columns: f.loc[f.index[::2],k]=1.-f.loc[f.index[::2],k]
    moved(f"replicates combined={comb}",lambda: CausalData.from_frame(f,outcome="Y",treatment="A",covariates=["W1"],weights="wt",replicates=ReplicateDesign(columns=("rep0","rep1","rep2"),type="JKn",rscales=rs,combined=comb,degf=10)),ed)
