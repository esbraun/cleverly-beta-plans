"""Prototype C: correct the curve with PSU groups as units under a replicate design, cap the df."""
import math, numpy as np
from dataclasses import replace
import cleverly.inference._projection_leverage as pl, cleverly.inference.replicate as rep
import sys, cleverly.estimators; T=sys.modules["cleverly.estimators.tmle"]
from cleverly.inference.influence import deciding_reference
from cleverly._inference_status import supplies_inference
orig=T.TMLE._projection_leverage
def lev(self,data,group,fl,index):
    if data.replicates is None: return orig(self,data,group,fl,index)
    out=orig(self,replace(data,replicates=None),group,fl,index); FLAG.append(1); return out
FLAG=[]
cf=pl._centring_factor
def nofactor(cluster,centring): return np.ones(np.asarray(cluster).size)
wl=rep.with_linearized
def capped(e,rw,**k):
    out=wl(e,rw,**k)
    if e.deciding and supplies_inference(out.inference):
        st,df=deciding_reference(e.deciding)
        if st: return replace(out,inference=st,reference_df=None)
        if df is not None: out=replace(out,reference_df=min(df,out.reference_df))
    return out
def on():
    T.TMLE._projection_leverage=lev; pl._centring_factor=nofactor; rep.with_linearized=capped
def off():
    T.TMLE._projection_leverage=orig; pl._centring_factor=cf; rep.with_linearized=wl
