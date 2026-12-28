"""Finding 6: copies of a prefitted model in a longitudinal bootstrap."""
from part_b_common import *
import time,tracemalloc
from sklearn.dummy import DummyRegressor
class M(DummyRegressor):
    c=0
    def __getstate__(self): M.c+=1; return super().__getstate__()
for mb in(0,32):
    m=M().fit(X,Y); m.cache_=np.ones(mb*131072)
    for nb in (4,):
        e=LTMLE(dict(a=[1,1],b=[0,0]),**ls(n_bootstrap=nb,pseudo_learner=FrozenEstimator(m)))
        M.c=0; tracemalloc.start(); t=time.perf_counter(); r=e.fit(PANEL,**NODES)
        print(mb,"MiB boot",nb,"copies",M.c,round(time.perf_counter()-t,3),"s",[round(z/2**20,1) for z in tracemalloc.get_traced_memory()],num(r)); tracemalloc.stop()
