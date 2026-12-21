import warnings, time, sys
warnings.simplefilter("ignore")
from tests.studies import few_cluster_floor_ltmle as xl
from tests.studies.clustered_crossfit_ltmle import NODES, ID
import cleverly._support as S
if sys.argv[1]=="cache":
    orig=S.classify_key; cache={}
    def ck(key, learners, conditions=(), *, rows=None):
        k=(key, tuple(sorted((r, c) for r,c in learners.items())), tuple(conditions), rows is None)
        try:
            if k in cache: return cache[k]
        except TypeError: return orig(key, learners, conditions, rows=rows)
        cache[k]=v=orig(key, learners, conditions, rows=rows); return v
    S.classify_key=ck
    import cleverly
    for m in list(sys.modules.values()):
        if m and getattr(m,'__name__','').startswith('cleverly') and getattr(m,'classify_key',None) is orig: m.classify_key=ck
for J in (10,39):
  draws=[xl.draw("equal40", J, r)[0] for r in range(22)]
  for tag,kw in (("x",{}),("i",{"n_folds":1})):
    for d in draws[:2]: xl.subject(J,**kw).fit(d, outcome="Y", id=ID, **NODES)
    t=time.process_time()
    for d in draws[2:]: xl.subject(J,**kw).fit(d, outcome="Y", id=ID, **NODES)
    print(sys.argv[1], J, tag, round((time.process_time()-t)/20,4), flush=True)
