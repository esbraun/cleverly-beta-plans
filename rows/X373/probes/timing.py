import statistics,time,timeit
from repro import *
import prototype as proto
u.set_thread_limit(1)
t._Logged._note=lambda *_: None
t._openmp=lambda: 1
base=(u._controller,u._acquire,u._release,u.refresh_thread_pools)
def switch(i):
    if i: proto.install()
    else: u._controller,u._acquire,u._release,u.refresh_thread_pools=base
    u.refresh_thread_pools()
    with u.thread_limit(1): pass

def block():
    with u.thread_limit(1): pass

def med(f,n):
    return statistics.median(timeit.repeat(f,number=n,repeat=7))*1e6/n
for i in [0,1]:
    switch(i)
    print(i,"us/block",med(block,3000))
print("pools",[(p.internal_api,p.num_threads) for p in u._CONTROLLER.lib_controllers])
print("warm choose us",med(proto.choose,100000))
print("scan us",med(ThreadpoolController,5))
fit(1)
count=[0,0]
def counted():
    count[bool(u._STACK)]+=1
    return proto.choose_saved()
proto.choose_saved=proto.choose
proto.choose=counted
fit(1)
proto.choose=proto.choose_saved
print("idle/nested",count)
values=[[],[]]
for i in [0,1,1,0]*5:
    switch(i)
    start=time.perf_counter()
    for j in range(3): fit(1)
    values[i].append((time.perf_counter()-start)*1000/3)
for v in values: print("ms",statistics.median(v),min(v),max(v))
