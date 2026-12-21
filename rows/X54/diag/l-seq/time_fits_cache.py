import warnings, time, sys
warnings.simplefilter("ignore")
from tests.studies import few_cluster_floor_ltmle as xl
from tests.studies.clustered_crossfit_ltmle import NODES, ID
import cleverly._support as S
stats={"hit":0,"miss":0,"err":0}
if sys.argv[1]=="cache":
    orig=S.classify_key; cache={}
    def ck(key, learners, conditions=(), *, rows=None):
        try: k=(hash(key), repr(key), tuple(sorted((r, repr(c)) for r,c in learners.items())), repr(tuple(conditions)), None if rows is None else id(rows))
        except Exception: stats["err"]+=1; return orig(key, learners, conditions, rows=rows)
        if k in cache: stats["hit"]+=1; return cache[k]
        stats["miss"]+=1; cache[k]=v=orig(key, learners, conditions, rows=rows); return v
    S.classify_key=ck
for J in (10,39):
  draws=[xl.draw("equal40", J, r)[0] for r in range(32)]
  for tag,kw in (("x",{}),("i",{"n_folds":1})):
    for d in draws[:2]: xl.subject(J,**kw).fit(d, outcome="Y", id=ID, **NODES)
    t=time.process_time()
    for d in draws[2:]: xl.subject(J,**kw).fit(d, outcome="Y", id=ID, **NODES)
    print(sys.argv[1], J, tag, round((time.process_time()-t)/30,4), stats, flush=True)
