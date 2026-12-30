"""Which varying plans does a study that the list leaves out really build? Runtime trace of one primary replicate and one property fit."""
import sys,warnings,inspect,importlib,signal; warnings.simplefilter("ignore")
import pandas as pd
import cleverly, cleverly.interventions as I
seen={}
def wrap(c):
    o=c.__init__
    def f(self,*a,**k):
        fr=sys._getframe(1); w=[]
        while fr and len(w)<4:
            n=fr.f_code.co_filename
            if "tests/studies" in n: w.append(n.split("/")[-1]+":"+str(fr.f_lineno)); break
            fr=fr.f_back
        if w: seen.setdefault(c.__name__,set()).add(w[0])
        return o(self,*a,**k)
    c.__init__=f
for n,c in vars(I).items():
    if inspect.isclass(c) and n not in("Static",) and c.__module__.startswith("cleverly"): 
        try: wrap(c)
        except TypeError: pass
import cleverly.longitudinal as LG,pkgutil
for mi in pkgutil.iter_modules(LG.__path__):
    try: mm=importlib.import_module("cleverly.longitudinal."+mi.name)
    except Exception: continue
    for n,c in list(vars(mm).items()):
        if inspect.isclass(c) and c.__module__==mm.__name__ and "Regimen" in n and not n.startswith("_"):
            try: wrap(c)
            except TypeError: pass
from tests.studies.evidence.registry import registered
recs=registered()
print("AT IMPORT",{k:sorted({x.split(":")[0] for x in v}) for k,v in seen.items()} if sys.argv[1].startswith("I") else "",flush=True)
if sys.argv[1].startswith("I"): sys.exit()
for i in map(int,sys.argv[1].split(",")):
    r=recs[i]; seen.clear(); note=""
    signal.signal(signal.SIGALRM,lambda *a:(_ for _ in ()).throw(TimeoutError())); signal.alarm(12)
    try:
        m=r.runner(); before={k:set(v) for k,v in seen.items()}
        s=next(iter(r.scenarios)); m.draw_and_fit(replicates=1,n=r.n_of(s),n_jobs=1); note="ran"
    except BaseException as e: note=type(e).__name__+" "+str(e)[:50]
    signal.alarm(0); print(i,r.slug,note,seen or "",flush=True)
