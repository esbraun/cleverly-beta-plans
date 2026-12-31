"""Hold the second real TMLE inside its first learner until the first raises or returns."""
from repro import *
import prototype as proto
from concurrent.futures import ThreadPoolExecutor
from threading import Event,local

setup()
proto.install()
state=local()
def note(_,step):
    assert (early.num_threads,late.num_threads)==(state.n,state.n)
    if state.started: return
    state.started=True
    if state.n==2:
        first.set()
        assert second.wait(20)
        if fails: raise ArithmeticError("fit failure")
        state.n=1
        try: fit(1)
        finally: state.n=2
        assert (early.num_threads,late.num_threads)==(2,2)
    else:
        second.set()
        assert done.wait(20)

t._Logged._note=note
def worker(n):
    if n==3: assert first.wait(20)
    state.started=False
    state.n=n
    early.set_num_threads(n+5)
    late.set_num_threads(n+7)
    try:
        r,_=fit(n)
        value=r.estimates["ate"].psi
        assert not (n==2 and fails)
    except ArithmeticError:
        assert n==2 and fails
        value="error"
    finally:
        if n==2: done.set()
    assert (early.num_threads,late.num_threads)==(n+5,n+7)
    return value,early.num_threads,late.num_threads

for fails in (False,True):
    first,second,done=[Event() for _ in range(3)]
    with ThreadPoolExecutor(2) as ex:
        print(list(ex.map(worker,[2,3])))
    assert not u._STACK and not proto.roots and u._ROOT is None
