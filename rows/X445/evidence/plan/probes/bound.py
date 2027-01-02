import numpy as np
from cleverly.inference import _hidden as H
z=H.reference_quantile(.05)
# Independent rows or clusters, one empty cut on arm 1, noise only on arm 0.
for c in (0,.99,1):
    d=.1
    s=.1*c
    print(c,round((d/z)**2,8),round(((d+z*s)**2-(z*s)**2)/z**2,8))
# Zero-mean node credit geometry
for g in ([1,0],[0,1],[1,-1]):
    print(g,max(0,(np.dot(g,[1,-1]))**2-(sum(g))**2))
