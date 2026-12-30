"""Variant: the tilt's Q_r is trained and read at the bounded index that divides it."""
import importlib; from cleverly.estimators import targeting as T; TM=importlib.import_module("cleverly.estimators.tmle")
import numpy as np
once,inp=T.solve_projection_once,T._reduction_inputs; st={"k":9,"b":None}
def solve(*a,**k):
    st.update(k=0,b=k["bounds"]); return once(*a,**k)
def inputs(nu,targeted,raw,reduced,slabs):
    if st["k"]==0: nu=T._retargeted_mechanism(nu,np.clip(raw,*st["b"]),nu.arms,None)
    st["k"]+=1; return inp(nu,targeted,raw,reduced,slabs)
def on(): T.solve_projection_once=TM.solve_projection_once=solve; T._reduction_inputs=inputs
