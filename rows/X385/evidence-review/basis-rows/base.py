import numpy as np, cleverly, subprocess, types
from pathlib import Path
from cleverly import _model_scope as new
assert Path(cleverly.__file__).resolve() == Path('tmle/src/cleverly/__init__.py').resolve()
old=types.ModuleType('old')
exec(subprocess.check_output(['git','-C','tmle','show','91437cd3:src/cleverly/_model_scope.py']),vars(old))
from scipy.linalg import qr
def piv(a):
    return qr(a.T,mode='r',pivoting=True)[1][:a.shape[1]].tolist(),new._basis_rows(a)
def both(x,w=1,m=1,s=1):
    x=np.asarray(x)
    b=lambda a:np.broadcast_to(a,(len(x),)).astype(float)
    out=[]
    for f in (old,new):
        g,l,u=f._row_support(x[:,None,:],b(w),b(m)[:,None],b(s)[:,None])
        ids={-1:-1}
        out.append(([ids.setdefault(i,len(ids)-1) for i in g.ravel().tolist()],l[:,0].astype(int).tolist(),u.astype(int).tolist()))
    return out
