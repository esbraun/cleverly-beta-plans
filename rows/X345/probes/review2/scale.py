import numpy as np
eps=np.finfo(float).eps
one=lambda v: np.ptp(v)<=8*eps*np.max(np.abs(v))
raw=np.array([100+(.1+.2),100+.3]); print("raw 100.3:",np.ptp(raw),one(raw))
for lo,hi in((0,1000),(100,1000),(100.2,1000)):
    v=np.array([.1+.2+lo,.3+lo]) if False else (np.array([99.1+1.1+.1,100.3])-lo)/(hi-lo); print("raw",one(np.array([99.1+1.1+.1,100.3])),"unit scale lo",lo,np.ptp(v)/np.max(abs(v))/eps,"eps",one(v))
chg=np.array([(.1+.2)-.3, 0.,100.3-100.3]); print("change score, truly 0:",chg,one(chg))
