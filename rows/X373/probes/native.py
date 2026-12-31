"""Installed libraries, actual scopes. No numerical kernel runs under the test limits."""
from repro import *
import prototype as proto
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from statistics import median
from timeit import repeat
c=ThreadpoolController()
observed=c.info(debugging_info=True)
print([(p["prefix"],p["thread_limit_scope"]) for p in observed])
proto.install()
u.refresh_thread_pools()
proto.controller()
for p in observed:
    assert p["thread_limit_scope"]==("current_thread" if any(
        q.filepath==p["filepath"] for q in proto.groups[0]) else "process")

def read():
    return tuple(p.num_threads for p in c.lib_controllers)
a,b,d=[Event() for _ in range(3)]
def first():
    start=read()
    with u.thread_limit(2):
        a.set()
        assert b.wait(5)
    d.set()
    return start
def second():
    assert a.wait(5)
    with u.thread_limit(3):
        b.set()
        assert d.wait(5)
        assert set(read())=={3}
    return read()
start=read()
with ThreadPoolExecutor(2) as ex:
    x,y=ex.submit(first),ex.submit(second)
    print(start,x.result(),y.result(),read())
    assert read()==start==y.result()
print("idle us",median(repeat(proto.choose,number=100000,repeat=7))*10)
with u.thread_limit(1):
    print("nested us",median(repeat(proto.choose,number=100000,repeat=7))*10)
