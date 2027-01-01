"""The ratio screens through the public API, and the pair's difference on the same fits."""
import os,sys,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,os.environ["RATIOS"])
from multiprocessing import Pool
import numpy as np
import screens, cleverly.inference._hidden as H
from cleverly.exceptions import DataError
EX=[]
full=H._full_levels
def wrap(a,b,alpha,sl,cnt):
    g=full(a,b,alpha,sl,cnt); LAST.append((a,b,g)); return g
LAST=[]; H._full_levels=wrap
def score_gap(r):
    p=r.population; h=p.weights.copy(); ok=np.isfinite(p.outcome)
    for c,n in zip(r.chances,p.nodes):
        t=np.maximum(n.taken,0); i=np.arange(len(t))
        h=h*np.where(n.active&(n.taken>=0),c[i,t]/n.bounded[i,t],0)
    h=np.where(ok,h,0); return float(np.max(abs(h-r.final_score))/h.max())
def nested(g):
    """Full payment if a level inside a larger one pays only the larger of the two."""
    g=sorted(g,key=lambda t:-t[0].sum()); keep=[]
    for m,v in g:
        for k in keep:
            if not np.any(m&~k[0]): k[1]=max(k[1],v); break
        else: keep.append([m,v])
    return sum(v for _,v in keep)
def check(r,n,k="rr"):
    LAST.clear(); e=r.ratio(*n,kind=k); a,b=(r.estimates[x] for x in n)
    hits=int(bool(a._level_hits))+2*int(bool(b._level_hits))
    m="base" if not hits else ("paid" if e._added else "zero") if e.supplies_inference else "held"
    if hits:
        g=LAST[-1][2] if LAST else None
        EX.append((k,m,max(score_gap(x) for x in LAST[-1][:2]) if LAST and LAST[-1][0].final_score is not None else -1,
          len(g) if g else 0, sum(v for _,v in g) if g else 0, nested(g) if g else 0, e._added, e.variance))
    if k=="rr" and not any(x[0]=="d" for x in EX):
        d=r.contrast(lambda p:p[0]-p[1],list(n)); EX.append(("d",hits,int(d.supplies_inference),int(d.supplies_inference and d.ci[0]<=0<=d.ci[1]),d.psi,d.std_error if d.supplies_inference else np.nan,d._added,d.variance))
    return hits,m,e
screens.check=check
def one(a):
    EX.clear()
    try: row=[a[0],a[1],a[2],*screens.draw(*a)]
    except DataError as x:
        if "on every row the outcome regression is fitted on" not in str(x): raise
        row=[a[0],a[1],a[2],*[0,"no fit",0,0,0,"nan","nan"]*2]
    return row,[(a[0],a[1],a[2],*x) for x in EX]
if __name__=="__main__":
    lo,hi=map(int,sys.argv[1:3]); only=sys.argv[3:] or screens.routes; o=os.environ["OUT"]
    with Pool(4) as q:
        for route in only:
            for thin in (0,1):
                R=q.map(one,[(route,thin,j) for j in range(lo,hi)],chunksize=10)
                with open(f"{o}/ratio-{route}-{thin}-{lo}.csv","w") as f:
                    for r,_ in R: print(*r,sep=",",file=f)
                with open(f"{o}/extra-{route}-{thin}-{lo}.csv","w") as f:
                    for _,x in R:
                        for y in x: print(*y,sep=",",file=f)
                print(route,thin,flush=True)
