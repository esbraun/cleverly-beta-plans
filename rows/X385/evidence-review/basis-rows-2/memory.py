from base import *
import tracemalloc,gc,scipy
print(np.__version__,scipy.__version__)
def peak(f):
    gc.collect()
    tracemalloc.start()
    f()
    size=tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return round(size/1e6,3)
for n in (1000,10000,40000,80000):
    a=np.random.default_rng(3).normal(size=(n,5))
    w=np.ones(n)
    def support(mod):
        return mod._row_support(a[:,None,:],w,w[:,None],w[:,None])
    print(n,a.nbytes/1e6,peak(lambda:qr(a.T,mode='r',pivoting=True)),peak(lambda:new._basis_rows(a)),peak(lambda:np.linalg.cond(np.linalg.qr(a,mode='r'))),peak(lambda:support(old)),peak(lambda:support(new)))
for p in (5,16,32):
    a=np.tile(np.eye(p),(512,1))
    print("ties",p,a.nbytes/1e6,peak(lambda:new._basis_rows(a)))
