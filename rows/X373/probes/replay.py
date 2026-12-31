"""Replay count at a harness learner entry by distinct dependency profile, no statistical refits."""
import csv, time
from collections import Counter
from pathlib import Path
from repro import *
from cleverly.learners.torch._core import fit_threads
import prototype as proto
from contextlib import nullcontext
from statistics import median
from timeit import repeat
from scope_check import Shared,Explicit

u.set_thread_limit(1)
base=(u._controller,u._acquire,u._release,u.refresh_thread_pools)
u._ThreadpoolController=Controller
def check(new,kind):
    visible[:]=[early]
    sys.modules.pop("torch",None)
    if new: proto.install()
    else: u._controller,u._acquire,u._release,u.refresh_thread_pools=base
    u.refresh_thread_pools()
    with u.thread_limit(1): pass
    if kind!="plain":
        sys.modules["torch"]=type(sys)("torch")
        visible.append(late)
    with u.thread_limit(1):
        outer=tuple(p.num_threads for p in visible)
        with fit_threads(late) if kind=="wrapped" else nullcontext():
            inner=tuple(p.num_threads for p in visible)
    assert (early.num_threads,late.num_threads)==(6,4)
    return outer,inner

start=time.process_time()
profiles={k:(check(False,k),check(True,k)) for k in ("plain","wrapped","sensitive")}
print(profiles)
assert profiles["sensitive"][0][1]!=profiles["sensitive"][1][1]
studies=Counter()
rows=Counter()
with Path(__file__).with_name("inventory.tsv").open(encoding="utf8") as f:
    for r in csv.DictReader(f,delimiter="\t"):
        assert r["screen"]=="clear" or r["study"] in ("cde-tmle","deep-ltmle-stack")
        kind="wrapped" if "tdtransformer" in r["screen"] else "plain"
        old,new=profiles[kind]
        key=(old[0]!=new[0],old[1]!=new[1])
        studies[key]+=1
        rows[key]+=int(r["summary"])+int(r["properties"])
print("outer and learner moved",studies,rows)
print("replay CPU seconds",time.process_time()-start)
p=Shared()
def block(manager):
    with manager(p): pass
explicit=Explicit()
print("cold observer us",median(repeat(lambda:block(Explicit().enter),number=1,repeat=15))*1e6)
for manager in [fit_threads,explicit.enter]:
    block(manager)
    print("warm explicit us",median(repeat(lambda:block(manager),number=5000,repeat=5))*200)
