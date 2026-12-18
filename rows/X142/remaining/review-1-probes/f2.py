import numpy as np, sys
sys.argv=['x','2000','10','new']
exec(open('f.py').read().split("n=int")[0])
from sklearn.preprocessing import StandardScaler
rng=np.random.default_rng(0); x=rng.standard_normal((20000,50))
o=DoseSecondOrder(dose_columns=(0,1),atom_columns=((3,),)); o.dose_mean_=x[:,[0,1]].mean(0)
nw=New(dose_columns=(0,1),atom_columns=((3,),)); nw.dose_mean_=o.dose_mean_
A=o._features(x); B=nw._features(x)
print('features equal',np.array_equal(A,B), A.flags['C_CONTIGUOUS'],B.flags['C_CONTIGUOUS'])
s1=StandardScaler().fit(A); s2=StandardScaler(copy=False).fit(B)
print('mean',np.array_equal(s1.mean_,s2.mean_),np.array_equal(s1.scale_,s2.scale_))
T1=s1.transform(A); T2=s2.transform(B); print('scaled',np.array_equal(T1,T2), 'B mutated', np.shares_memory(T2,B))
# old vs new peak scaler fit only
import tracemalloc
C=B.copy(); tracemalloc.start(); StandardScaler(copy=False).fit_transform(C); print('scaler fit_transform peak / features', tracemalloc.get_traced_memory()[1]/C.nbytes)
