"""Two close or redundant scores: supported / experimental / failed by rank rule.  argv: out.json [more] [rules]

"old|1e-10" is today's fallback and cut, "new" the fallback from the widest rank.  "more" takes 200 other draws, of 18 pairs.
"rules" also runs the trial with today's fallback and with other cuts."""
import sys,numpy as np,warnings,json
from concurrent.futures import ProcessPoolExecutor as P
from cleverly import effect_curves as ec,_pooled_targeting as pt
from tests.unit.test_score_silent_cells import frame,pattern,assess
warnings.simplefilter("ignore")
def hold(d,scale,**kw):
    calls=[];fn=ec.score_assessment
    ec.score_assessment=lambda *a,**k:calls.append((a,k))
    try: assess(d,scale,**kw)
    finally: ec.score_assessment=fn
    (f,D,_),k=calls[0]
    return lambda s,z:fn(f,D,dict(S=s,Z=z),**k)
BASE=not hasattr(ec,"_Axis"); MORE="more" in sys.argv
RULES="rules" in sys.argv
VAR=[("old",1e-10)] if BASE else [("old",1e-10),("old",1e-9),("new",1e-10),("new",1e-9),("new",1e-8)] if RULES else [("new",1e-10)]
def designs(d,rng):
    w=d.W.to_numpy();n=w.size;s=.15+.25*w;e=rng.normal(size=n)
    for k in range(1,9): yield f"shift 1e-{k}",s,s+10.**-k
    for k in (4,5,6): yield f"shift 3e-{k}",s,s+3*10.**-k
    for a in (2.,.5,-1.,1+1e-6): yield f"affine {a}",s,a*s+.1
    for k in (3,5,7,9,10,11): yield f"noise 1e-{k}",s,s+10.**-k*e
    b=(w>0)*1.
    yield "binary",b,1-b
    yield "binary .3",b,.3*b+.1
    t=np.digitize(w,[-.3,.3])*1.
    yield "three",t,t**2
    yield "three affine",t,.5*t-.2
    for k in (4,6,8): yield f"binary+noise 1e-{k}",b,b+10.**-k*e
def one(a):
    i,n,cf,scale=a
    d=frame(pattern(n,0.,1.),seed=i);s=.15+.25*d.W.to_numpy()
    run=hold(d.assign(S=s),scale,cross_fit=cf,n_folds=3) if cf else hold(d.assign(S=s),scale)
    out={}
    for name,s,z in designs(d,np.random.default_rng(1000+i)):
        if MORE and not name.startswith(("shift","binary","three")): continue
        for fall,cut in VAR:
            ec.FALL=fall; pt.TARGETING_SPAN_RTOL=cut
            try: a=run(s,z); r=(a.compared.status if a.compared is not None else a.status, a.span["rank"],a.span["out_of_span"],[(e.psi,e.plugin_std_error) for _,_,e in a.rows()])
            except (ec.DataError,np.linalg.LinAlgError) as x: r=("failed",0,0,None)
            st=[a.status,a.compared.status] if r[0]!="failed" else ["failed"]
            out[f"{name}|{fall}|{cut:g}"]=("failed" if "failed" in st else "supported" if set(st)=={"supported"} else "experimental",)+r[1:]
    return a_key((i,n,cf,scale)),out
def a_key(a): return "%d|%d|%s|%s"%a
if __name__=="__main__":
    jobs=[(i,240,True,"log_ratio") for i in range(30,230)] if MORE else [(i,240,True,"log_ratio") for i in range(30)]+[(i,1000,False,"log_ratio") for i in range(20)]
    with P(4) as p: R=dict(p.map(one,jobs))
    json.dump(R,open(sys.argv[1],"w"))
    names=[]; 
    for r in R.values():
        for k in r:
            if k not in names:names.append(k)
    ds=list(dict.fromkeys(k.split("|")[0] for k in names)); vs=list(dict.fromkeys(k.split("|",1)[1] for k in names))
    for n in ("240",) if MORE else ("240","1000"):
        print("n",n,vs)
        for q in ds:
            row=[]
            for v in vs:
                c=[r[f"{q}|{v}"] for k,r in R.items() if k.split("|")[1]==n]
                row.append("/".join(str(sum(x[0]==s for x in c)) for s in ("supported","experimental","failed"))+" r"+"".join(str(int(x)) for x in sorted({x[1] for x in c})))
            print(f"{q:20s}",*[f"{x:16s}" for x in row])
