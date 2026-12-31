"""In-memory candidate. Use in a fresh process only."""
import sys, threading
from cleverly.learners import _threads as u
stamp = None
pending = False
groups = (), ()
roots = {}

def ready():
    m = sys.modules.get("torch")
    return None if m is None or getattr(getattr(m,"__spec__",None),"_initializing",False) else m

def choose():
    global stamp,pending,groups
    if not u._STACK:
        m = ready()
        if pending or u._CONTROLLER is None or m is not stamp:
            c = u._ThreadpoolController()
            local, shared = [], []
            for p in c.lib_controllers:
                (local if (p.user_api=="openmp" and p.prefix!="vcomp") or p.internal_api=="mkl" or (p.internal_api=="openblas" and
                    getattr(p,"threading_layer",None)=="openmp") else shared).append(p)
            groups = tuple(local),tuple(shared)
            u._CONTROLLER, stamp, pending = c,m,False
    return u._CONTROLLER

def refresh():
    global pending
    with u._CONTROLLER_LOCK,u._STATE_LOCK:
        pending = True
        if not u._STACK:
            u._CONTROLLER = None

def controller():
    with u._CONTROLLER_LOCK,u._STATE_LOCK:
        return choose()

def snapshot(group):
    return [(p,p.num_threads) for p in group]

def restore(pairs):
    failed = []
    for p,n in pairs:
        try:
            p.set_num_threads(n)
        except BaseException:
            failed.append((p,n))
    for p,n in failed:
        p.set_num_threads(n)

def acquire(_,n):
    with u._CONTROLLER_LOCK,u._STATE_LOCK,u._claimed():
        choose()
        e = u._Entry(n)
        key = e.owner = threading.get_ident()
        a,b = groups
        x,y = snapshot(a),snapshot(b)
        if any(v is None for _,v in x+y):
            raise RuntimeError("unknown native thread count")
        try:
            for p in a+b:
                p.set_num_threads(n)
        except BaseException:
            restore(x+y)
            raise
        if not u._STACK:
            u._ROOT = y
        roots.setdefault(key,x)
        u._STACK.append(e)
        return e

def release(_,e):
    with u._STATE_LOCK,u._claimed():
        if e not in u._STACK:
            return
        u._STACK.remove(e)
        key = e.owner
        a,b = groups
        prior = next((i for i in reversed(u._STACK) if i.owner==key),None)
        x = [(p,prior.limit) for p in a] if prior else roots.pop(key)
        y = [(p,u._STACK[-1].limit) for p in b] if u._STACK else u._ROOT
        if not u._STACK:
            u._ROOT = None
        restore(x+y)

def install():
    # Keep original contextmanager. Ignore its placeholder controller argument.
    u._controller = lambda: True
    u._acquire,u._release,u.refresh_thread_pools = acquire,release,refresh
