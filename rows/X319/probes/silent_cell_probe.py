"""min count of the minority outcome over the cells of each constant_cells call, and whether it withholds."""
import sys,importlib,time,numpy as np,collections,warnings,math
warnings.simplefilter("ignore")
from cleverly.inference import _projection_leverage as L
from cleverly.longitudinal import msm as M, blip as B
from tests.studies.evidence import replication
mod,phase,R,budget=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4])
st=[]; o=L.constant_cells
def cc(design,weights,observed,values):
    out=o(design,weights,observed,values)
    rows=np.flatnonzero((weights>0).any(1)); f=L.distinct_rows(design,(weights>0).astype(float),rows,limit=design.shape[2])
    low=math.inf
    if f is not None:
        first,p=f
        for a in range(len(first)):
            for c in range(design.shape[1]):
                if weights[rows[first[a]],c]>0:
                    v=values[rows][(p==a)&observed[rows,c],c]
                    if v.size==0: low=0; continue
                    u,n=np.unique(v,return_counts=True)
                    low=min(low,v.size-n.max())
    st.append((low,bool(out),f is None)); return out
M.constant_cells=cc; B.constant_cells=cc
tab=collections.defaultdict(list); spent=collections.Counter()
class Done(Exception): pass
def probe(keys,fit_one,*,label,cell_of,replicate_of,draw=None,**_):
    vals,done=[],[]
    for k in sorted((k for k in keys if replicate_of(k)<R),key=replicate_of):
        c=str(cell_of(k))
        if spent[c]>budget or (len(tab[c])>=1 and not any(tab[c])): continue
        st.clear(); t=time.process_time()
        try: v=fit_one(k,None if draw is None else draw(k))
        except Exception as e: v=None
        spent[c]+=time.process_time()-t; tab[c].append(list(st))
        if v is not None: vals.append(v); done.append(k)
    return replication.Outcomes(keys=done,fitted=vals)
replication.fit_replicates=probe
m=importlib.import_module(mod)
try:
    m.draw_and_fit(replicates=R,n=m.PRIMARY_N,n_jobs=1) if phase=="primary" else m.generate_property_rows(n_jobs=1)
except BaseException as e: print("after",type(e).__name__,str(e)[:100])
for c,x in tab.items():
    f=[y for z in x for y in z]
    if f: print(mod.split(".")[-1],phase,c[:60],"fits",len(x),"min minority",min(y[0] for y in f),"withheld",sum(y[1] for y in f),"pooled",sum(y[2] for y in f))
