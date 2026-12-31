"""Observed scope on an actual change, for otherwise ambiguous setters."""
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from repro import Pool,u
from cleverly.learners.torch._core import fit_threads

def observe(p,n):
    old=p.get_num_threads()
    if n==old: return None
    # Observer reads only. Caller holds the transition lock.
    with ThreadPoolExecutor(1) as ex:
        before=ex.submit(p.get_num_threads).result()
        try:
            p.set_num_threads(n)
            after=ex.submit(p.get_num_threads).result()
            actual=p.get_num_threads()
            if old!=actual and before==after: return "local"
            if old==before and after==actual!=old: return "shared"
            raise RuntimeError("ambiguous setter")
        except BaseException:
            p.set_num_threads(old)
            raise

class Shared:
    value=8
    def get_num_threads(self): return self.value
    def set_num_threads(self,n): self.value=n

class Explicit:
    def __init__(self):
        self.stack=[]
        self.scope=None
        self.roots={}
    @contextmanager
    def enter(self,p):
        n=u.get_thread_limit()
        key=threading.get_ident()
        with u._STATE_LOCK:
            old=p.get_num_threads()
            e=(key,n,old)
            if old!=n:
                if self.scope is None: self.scope=observe(p,n)
                else: p.set_num_threads(n)
            self.roots.setdefault(key,old)
            self.roots.setdefault(None,old)
            self.stack.append(e)
        try: yield
        finally:
            with u._STATE_LOCK:
                group=[x for x in self.stack if self.scope=="shared" or x[0]==key]
                root=self.roots[None if self.scope=="shared" else key]
                self.stack.remove(e)
                if not any(x[0]==key for x in self.stack): self.roots.pop(key)
                if not self.stack: self.roots.clear()
                others=[x for x in group if x is not e]
                value=others[-1][1] if others else root
                if p.get_num_threads()!=value: p.set_num_threads(value)

def run(manager,p):
    a,b,c=[threading.Event() for _ in range(3)]
    def worker(i):
        u.set_thread_limit(2+i)
        if i: assert a.wait(5)
        with manager(p):
            if i:
                b.set()
                assert c.wait(5)
            else:
                a.set()
                assert b.wait(5)
        after=p.get_num_threads()
        if not i: c.set()
        return after
    with ThreadPoolExecutor(2) as ex:
        first=ex.submit(worker,0)
        assert a.wait(5)
        second=ex.submit(worker,1)
        return first.result(),second.result()

if __name__=="__main__":
    for p in [Shared(),Pool("local",8)]:
        print("base",run(fit_threads,p))
        explicit=Explicit()
        result=run(explicit.enter,p)
        print("candidate",explicit.scope,result)
        assert result==((3,8) if explicit.scope=="shared" else (8,8))
