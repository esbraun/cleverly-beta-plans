"""Run the first K property keys, spread over cells, of sibling learned-rule runners; count withheld-interval stops. argv: slug K"""
import sys,inspect,warnings,time,collections
from tests.studies.evidence import replication as rep
from tests.studies.evidence.registry import registered
class Done(BaseException): pass
slug,K=sys.argv[1],int(sys.argv[2]); T=time.time()
def one(keys,fit_one,**kw):
    by=collections.defaultdict(list)
    for k in keys: by[kw["cell_of"](k)].append(k)
    n=collections.Counter(); bad=[]
    d=kw.get("draw")
    for i in range(K):
        for c,ks in by.items():
            if i>=len(ks) or time.time()-T>100: continue
            n[c]+=1
            try: fit_one(ks[i],d(ks[i]) if d else None)
            except RuntimeError as e: bad.append((c,i,str(e)[:60]))
    print(slug,"draws",sum(n.values()),dict(n),"stops",len(bad),bad[:4]); raise Done
rep.fit_replicates=one; warnings.simplefilter("ignore")
m={s.slug:s for s in registered()}[slug].properties()
try: m.generate_property_rows(n_jobs=1)
except Done: pass
