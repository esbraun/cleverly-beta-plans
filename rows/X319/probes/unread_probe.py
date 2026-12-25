"""Largest squared loading of any reported combination on an unread direction, per cell."""
import sys,importlib,time,collections,warnings,numpy as np
warnings.simplefilter("ignore")
from cleverly.inference import _projection_leverage as L
from tests.studies.evidence import replication
mod,phase,R,budget=sys.argv[1],sys.argv[2],2,float(sys.argv[3])
C=next(c for c in vars(L).values() if isinstance(c,type) and hasattr(c,"unestimable_shares"))
seen=[]; o=C.unestimable_shares
def us(self,a):
    a2=np.atleast_2d(np.asarray(a,float)); top=0.
    for p,w in self.unread:
        r=np.einsum("mp,pq,mq->m",a2,p,a2); t=np.einsum("mp,pq,mq->m",a2,w,a2)
        top=max(top,float(np.max(r/np.where(t>0,t,1))))
    seen.append((len(self.unread),top)); return o(self,a)
C.unestimable_shares=us
tab=collections.defaultdict(list); spent=collections.Counter(); err=collections.Counter()
def probe(keys,fit_one,*,label,cell_of,replicate_of,draw=None,**_):
    vals,done=[],[]
    for k in sorted((k for k in keys if replicate_of(k)<R),key=replicate_of):
        c=str(cell_of(k))
        if spent[c]>budget: continue
        seen.clear(); t=time.process_time(); v=None
        try: v=fit_one(k,None if draw is None else draw(k))
        except Exception as e: err[type(e).__name__]+=1
        spent[c]+=time.process_time()-t; tab[c]+=[*seen]
        if v is not None: vals.append(v); done.append(k)
    return replication.Outcomes(keys=done,fitted=vals)
replication.fit_replicates=probe
m=importlib.import_module("tests.studies."+mod); end=""
try:
    m.draw_and_fit(replicates=R,n=m.PRIMARY_N,n_jobs=1) if phase=="primary" else m.generate_property_rows(n_jobs=1)
except BaseException as e: end=type(e).__name__+" "+str(e)[:60]
hit={c:max(x[1] for x in v) for c,v in tab.items() if any(x[0] for x in v)}
print(mod,phase,"cells",len(tab),"read",sum(bool(v) for v in tab.values()),"calls",sum(map(len,tab.values())),"unread",hit,dict(err),end,flush=True)
