"""Force contention while the old pool is selected and the root is still empty."""
from repro import *
import prototype as proto
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from types import SimpleNamespace
u._ThreadpoolController=Controller
proto.install()
u.refresh_thread_pools()
proto.controller()
old=u._CONTROLLER
original=proto.choose
chosen,waiting,published,entered=[Event() for i in range(4)]
def pause():
    controller=original()
    if not chosen.is_set():
        assert u._CONTROLLER_LOCK.locked() and u._STATE_LOCK.locked()
        assert not u._STACK and u._ROOT is None
        chosen.set()
        assert waiting.wait(5)
    return controller
proto.choose=pause
def a():
    with u.thread_limit(2):
        published.set()
        assert entered.wait(5)
        assert u._CONTROLLER is old
    return early.num_threads,late.num_threads
def b():
    assert chosen.wait(5)
    visible.append(late)
    sys.modules["torch"]=type(sys)("torch")
    waiting.set()
    u.refresh_thread_pools()
    assert published.wait(5)
    with u.thread_limit(3):
        assert u._CONTROLLER is old
        assert (early.num_threads,late.num_threads)==(3,4)
        entered.set()
    return early.num_threads,late.num_threads
with ThreadPoolExecutor(2) as ex:
    x,y=ex.submit(a),ex.submit(b)
    assert x.result()==y.result()==(6,4)
with u.thread_limit(1):
    assert u._CONTROLLER is not old and late.num_threads==1
assert late.num_threads==4
u.refresh_thread_pools()
m=sys.modules["torch"]
m.__spec__=SimpleNamespace(_initializing=True)
visible.remove(late)
proto.controller()
visible.append(late)
m.__spec__._initializing=False
with u.thread_limit(1):
    assert late.num_threads==1
assert late.num_threads==4
print("contended refresh and partial import passed")
