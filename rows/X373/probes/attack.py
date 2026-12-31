from repro import *
import prototype as proto
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from cleverly.estimators.serialize import dumps,loads

class Shared(Pool):
    user_api = "blas"
    internal_api = "openblas"
    threading_layer = "pthreads"
    def get_num_threads(self): return self.initial
    def set_num_threads(self,n): self.initial=n
    num_threads=property(get_num_threads)

shared = Shared("blas",12)
visible.append(shared)
u._ThreadpoolController=Controller
u.refresh_thread_pools()
def read(): return early.num_threads,shared.num_threads
def pair(reverse):
    a,b=threading.Event(),threading.Event()
    first,second=threading.Event(),threading.Event()
    def f(i):
        early.set_num_threads(7+2*i)
        if i: assert a.wait(5)
        try:
            with u.thread_limit(2+i):
                if not i:
                    a.set()
                    assert b.wait(5)
                else: b.set()
                if i!=reverse: assert first.wait(5)
                if i==0: raise ArithmeticError
        except ArithmeticError: pass
        out=read()
        if i==reverse: first.set()
        else: second.set()
        assert second.wait(5)
        return out,read()
    with ThreadPoolExecutor(2) as ex:
        return list(ex.map(f,[0,1]))

print("base overlap",pair(0))
old=u._controller()
visible.append(late)
u.refresh_thread_pools()
new=u._controller()
a=u._acquire(old,2)
b=u._acquire(new,3)
u._release(new,b)
u._release(old,a)
print("base stale root",late.num_threads)
assert late.num_threads==2
late.set_num_threads(4)
visible.remove(late)
proto.install()
u.refresh_thread_pools()
for k in [0,1]:
    v=pair(k)
    print("fixed overlap",k,v)
    assert [x[1] for x in v]==[(7,12),(9,12)]
    assert v[k][0]==(7+2*k,3-k)
with u.thread_limit(2):
    visible.append(late)
    sys.modules["torch"]=type(sys)("torch")
    before=u._CONTROLLER
    u.refresh_thread_pools()
    with u.thread_limit(3):
        assert read()==(3,3) and late.num_threads==4 and before is u._CONTROLLER
    assert read()==(2,2)
with u.thread_limit(1):
    assert read()==(1,1) and late.num_threads==1
assert read()==(6,12) and late.num_threads==4
print("mid import late 4/4/1/4")
original=late.set_num_threads
def fault(n):
    original(n)
    if n==3: raise RuntimeError
late.set_num_threads=fault
with u.thread_limit(2):
    try:
        with u.thread_limit(3): assert False
    except RuntimeError: pass
    assert read()==(2,2) and late.num_threads==2
late.set_num_threads=original
for n in [0,-1,True,1.2]:
    try:
        with u.thread_limit(n): assert False
    except ValueError: pass
t._Logged._note=lambda *_: None
t._openmp=late.get_num_threads
for case in ["weights","clusters","repeat","constant","scale","folds","saved"]:
    frame=t._frame()
    est=t._tmle(Path("unused"),.04,threads_per_fit=2,n_jobs=1,repeats=2 if case=="repeat" else 1)
    est.n_folds=3 if case=="folds" else 5
    kw={}
    if case=="weights":
        frame["w"]=(np.arange(300)%5!=0).astype(float)
        kw["weights"]="w"
    if case=="clusters":
        frame["id"]=np.arange(300)//3
        kw["id"]="id"
    if case=="constant": frame["Y"]=2.
    if case=="scale":
        frame["Y"]*=10
        est.q_bounds=(-300.,300.)
        est.outcome_learner.shift=.04  # normalized units
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r=est.fit(frame,outcome="Y",treatment="A",covariates=["W1","W2"],**kw).single()
            value=r.estimates["ate"].psi
            t._openmp=lambda: 2
            oracle=est.fit(frame,outcome="Y",treatment="A",covariates=["W1","W2"],**kw).single()
            t._openmp=late.get_num_threads
            print(case,value,"oracle diff",value-oracle.estimates["ate"].psi)
            assert value==oracle.estimates["ate"].psi
            if case=="saved":
                s=loads(dumps(r))
                print("contrast",s.contrast(lambda x:2*x[0],["ate"]).psi)
                z=s.estimator.refit(s.data,random_state=1)
                print("refit",z.estimates["ate"].psi)
    except (ValueError,t.cleverly.exceptions.MethodConfigurationError) as exc: print(case,type(exc).__name__,str(exc)[:120])
    assert not u._STACK and not proto.roots and read()==(6,12) and late.num_threads==4
