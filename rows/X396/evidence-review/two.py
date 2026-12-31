"""A contrast of two affected ATEs equals the difference of the two means. Same number, which variance?"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np
from reproduce import ai,Static,Rule
from trial import draws,addition
from dataclasses import replace
R=lambda f,n: Rule(f,name=n,rule_kind="known")
f,_=ai(4,1,interventions=[Static(0,name="never"),R(lambda w:np.asarray(w["S"]).astype(int),"d"),R(lambda w:(np.asarray(w["S"])*(np.asarray(w["X"])>0)).astype(int),"h")])
print(list(f.estimates))
A=[k for k in f.estimates if k.startswith("ate")]; M=[k for k in f.estimates if k.startswith("ey")]
a=f.contrast(lambda v:v[0]-v[1],[A[0],A[1]]); b=f.contrast(lambda v:v[1]-v[2],M)
for z in (a,b): print(z.psi,z.std_error,z.interval_scale,z.support.reason[:230])
print("T for d vs h",addition(draws[-1],one=1,zero=2)**.5)
