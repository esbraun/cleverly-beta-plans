"""Reviewer's candidate: torch is a per-thread handle of every limited block; a helper thread keeps
torch's process default (what a thread gets on its first torch call) at the user's value."""
import threading
from cleverly.learners import _threads as u
import prototype as proto
own={}                      # thread -> [count before its first block, open entries]
def helper(f):
    out=[]; t=threading.Thread(target=lambda: out.append(f())); t.start(); t.join(); return out[0]
def put(m,n,default):       # caller's OpenMP and MKL counts, then the process default back
    m.set_num_threads(n)
    helper(lambda: m.set_num_threads(default))
def acquire(c,n):
    m=proto.ready()
    if m is None: return proto.acquire(c,n)
    old=m.get_num_threads()          # first torch call of a new thread happens here, before the limit
    e=proto.acquire(c,n)
    with u._STATE_LOCK:
        if "default" not in own: own["default"]=helper(m.get_num_threads)
        own.setdefault(e.owner,[old,[]])[1].append(e); e.torch=m
        if len(own[e.owner][1])<2 or m.get_num_threads()!=n: put(m,n,own["default"])   # nested at the same count: nothing to write
    return e
def release(c,e):
    m=getattr(e,"torch",None)
    if m is not None:
        with u._STATE_LOCK:
            root,open_=own[e.owner]; open_.remove(e)
            back=open_[-1].limit if open_ else root
            if not open_ or m.get_num_threads()!=back: put(m,back,own["default"])
            if not open_: del own[e.owner]
            if set(own)=={"default"}: own.clear()
    proto.release(c,e)
def install():
    proto.install(); u._acquire,u._release=acquire,release; u.refresh_thread_pools()
