"""The silent rule of plan rev 2: a row is silent when it reads a direction that only rows with one outcome value read."""
import numpy as np
def one_value(design,w,y):
    k=w>0; d=design[k]/np.where((s:=np.sqrt(np.mean(design[k]**2,axis=0)))>0,s,1); L=np.linalg.qr(d,mode='r'); d=d@np.linalg.inv(L); p=d.shape[1]   # orthonormal columns
    v,code=np.unique(y[k],return_inverse=True); out=np.zeros(len(d),bool)
    if len(v)*p>4*len(d): idx=np.flatnonzero(np.bincount(code)>1)
    else: idx=np.arange(len(v))
    for c in idx:
        g=code==c; ev,Q=np.linalg.eigh(d[g].T@d[g])        # 1 - ev: what the other rows hold of each direction
        N=Q[:,ev>1-1e-10]
        if N.shape[1]: out|=g&(np.linalg.norm(d@N,axis=1)>1e-6*np.linalg.norm(d,axis=1))
    full=np.zeros(len(y),bool); full[np.flatnonzero(k)]=out; return full
