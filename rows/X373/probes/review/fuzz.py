"""Random blocks on three threads, in any exit order, with learners that set torch themselves, against a model written
from the plan's rule alone. Every scope is checked after each step."""
import sys,random,threading,contextvars,queue
import tests.unit.test_thread_limit as tl
from cleverly.learners import _threads as u
class Worker(threading.Thread):
    def __init__(s): super().__init__(daemon=True); s.q=queue.Queue(); s.r=queue.Queue(); s.start()
    def run(s):
        while True:
            try: s.r.put((True,s.q.get()()))
            except BaseException as e: s.r.put((False,e))
    def __call__(s,f):
        s.q.put(f); ok,v=s.r.get(timeout=20)
        if not ok: raise v
        return v
def trial(seed):
    g=random.Random(seed); m=tl.Torch(); loc=tl.Pool("libomp",5); sh=type("S",(),dict(prefix="x",internal_api="unknown",num_threads=12))()
    sh.set_num_threads=lambda n: setattr(sh,"num_threads",n)
    m.set_num_threads(4); default=4; pools=[m.omp,loc,sh]; sys.modules["torch"]=m
    u._ThreadpoolController=lambda: tl.StubController(pools); u.refresh_thread_pools()
    ws=[Worker() for _ in range(3)]; roots=[]
    for i,w in enumerate(ws):
        w(lambda i=i: loc.set_num_threads(7+i)); a=g.choice([None,None,6])          # one may have its own torch count
        if a: w(lambda: m.set_num_threads(a)); m.default=4
        roots.append([a or 4,7+i])
    stack=[]; torch_now=[r[0] for r in roots]
    for step in range(40):
        i=g.randrange(3); mine=[e for e in stack if e[0]==i]; act=g.choice(["in","in","out","out","set","refresh"])
        if act=="in" and len(stack)<6:
            k=g.randint(1,3); c=contextvars.Context(); b=u.thread_limit(k); ws[i](lambda: c.run(b.__enter__)); stack.append((i,k,c,b)); torch_now[i]=k
        elif act=="out" and mine:
            e=g.choice(mine); ws[i](lambda: e[2].run(e[3].__exit__,None,None,None)); stack.remove(e)
            left=[x for x in stack if x[0]==i]; torch_now[i]=left[-1][1] if left else roots[i][0]
        elif act=="set" and mine:
            k=g.randint(1,8); ws[i](lambda: m.set_num_threads(k)); torch_now[i]=default=k
        elif act=="refresh": u.refresh_thread_pools()
        for j,w in enumerate(ws):
            left=[x for x in stack if x[0]==j]
            assert w(m.pair)==(torch_now[j],)*2,(seed,step,act,j,w(m.pair),torch_now[j])
            assert w(loc.get_num_threads)==(left[-1][1] if left else roots[j][1]),(seed,step,"local")
        assert sh.num_threads==(stack[-1][1] if stack else 12),(seed,step,"shared",sh.num_threads,[e[1] for e in stack])
        assert tl.fresh(m.pair)==(default,default),(seed,step,"default")
    for e in list(stack): ws[e[0]](lambda: e[2].run(e[3].__exit__,None,None,None))
    assert u._ROOT is None and not u._STACK and not u._TORCH_ROOTS and sh.num_threads==12
for s in range(int(sys.argv[1])): trial(s)
print("fuzz: all trials agree,",sys.argv[1])
