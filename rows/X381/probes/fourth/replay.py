"""Every registered property draw of the log-ratio groups, refitted by the tree on the path, with the
study's own rows.  argv: out part parts [cap for each difference-scale group]"""
import sys,pickle,time,warnings;warnings.simplefilter("ignore")
from cleverly import effect_curves as ec
from tests.studies import score_assessment as sa, score_assessment_properties as pr
out,part,parts,cap=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
limit=int(sys.argv[5]) if len(sys.argv)>5 else 10**9
span=[];shipped=ec.score_assessment
def spy(*a,**k):
    r=shipped(*a,**k);span.append(dict(r.span));return r
ec.score_assessment=spy
R={};t=time.time()
for g in sa.GROUPS:
    m=min(limit,g.replicates if g.scale=="log_ratio" else min(cap,g.replicates));t0=time.time()
    for i in range(part,m,parts):
        span.clear()
        try: R[g.label,i]=(pr._replicate(g.label,i,pr._draw(g.label,i))[0],span[-1])
        except Exception as x: R[g.label,i]=(type(x).__name__+": "+str(x)[:120],None)
    print(g.label,g.scale,g.replicates,m,round(time.time()-t0,1),flush=True)
    pickle.dump(R,open(f"{out}.{part}","wb"))

