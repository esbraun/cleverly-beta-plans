import sys,json,math
from collections import Counter,defaultdict
import numpy as np
from scipy.stats import binom
from confirm import grid,S,M,L
from cleverly.utils.quantiles import beta_quantile

lines=(20,30,40)
def gate(n,m):
    """Few unmarked misses (16 and a tenth of n, 80 at most), or a lower coverage limit of .87."""
    return m<=min(80,16+n//10) or (m<n and beta_quantile(.05,n-m,m+1)>=.87)

def silent(x,k):
    return (x.get("hit") is not None and x["eff"]>=k and
            all(c=="few_clusters" and w!="design degrees of freedom" for c,w,_,_ in x["codes"]))

def controls():
    for n,m in ((200,36),(500,66),(640,80),(999,112),(1000,112),(2000,234)):
        assert gate(n,m) and not gate(n,m+1)
    x=dict(hit=0,eff=20,codes=[("few_clusters","arm",20,40)])
    assert silent(x,20) and not silent(x,30)
    assert not silent(dict(x,eff=19.9999),20)
    assert not silent(dict(x,codes=[("few_clusters","design degrees of freedom",14,15)]),20)
    assert not silent(dict(x,codes=[("poor_overlap","arm",9,12)]),20)
    assert not silent(dict(x,hit=None),20)
    assert not gate(200,80) and not gate(1000,150) and not gate(999,150)

def sizing():
    n=np.arange(1,2001)
    b=binom.ppf(.05,n,.13).astype(int)-1
    assert np.all((b<0)|(binom.cdf(b,n,.13)<=.05)) and np.all(binom.cdf(b+1,n,.13)>.05)
    b=np.minimum(n,np.maximum(b,np.minimum(80,16+n//10)))
    assert all(gate(int(u),int(v)) and not gate(int(u),int(v)+1) for u,v in zip(n,b) if v<u)
    for p in (.95,.94,.93,.92,.9,.85):
        a=binom.sf(b,n,1-p).max()
        print(p,"worst failure chance of one target",a,"pass at 1000 and 2000",binom.cdf(112,1000,1-p),binom.cdf(234,2000,1-p),"joint pass of 804, one line",max(0,1-804*a))
        if p==.95:
            lower=1-804*3*a
            print("joint lower",lower)
            assert lower>=.95

def merge(smoke):
    n=3 if smoke else 1000
    seen=set()
    pool=defaultdict(Counter)
    for row in sys.stdin:
        (a,f,z,j,l),i,xs=json.loads(row)
        cell=(a,f,z,j,l)
        assert cell in grid and 0<=i<n and (cell,i) not in seen
        seen.add((cell,i))
        d=L.DESIGNS[a].name
        names=({e.name for e in S.estimands(d) if not e.composed} if l=="plain"
               else {e.name for e in M.estimands(d)})
        assert len(xs)==len(names) and {x["name"] for x in xs}==names
        for x in xs:
            t=pool[a,f,j,l,x["name"]]
            t["requests"]+=1
            if "lost" in x:
                t["lost"]+=1
                continue
            if x["hit"] is None:
                t["withheld"]+=1
                continue
            assert math.isfinite(x["eff"]) and x["eff"]>0
            t["shown"]+=1
            t["hits"]+=x["hit"]
            for k in lines:
                if silent(x,k):
                    t[k]+=1
                    t[-k]+=1-x["hit"]
    assert len(seen)==120*n and len(pool)==804
    failed=Counter()
    kinds={k:Counter() for k in lines}
    for key,t in sorted(pool.items()):
        assert t["requests"]==2*n
        for k in lines:
            u,m=t[k],t[-k]
            ok=None if smoke or not u else bool(gate(u,m))
            if key[2]>=k: kinds[k]["not judged" if not u else "sparse" if u<200 else "judged"]+=1
            if ok is False: failed[k]+=1
            print(json.dumps([key,k,t["lost"],t["withheld"],t["shown"],t["hits"],u,m,ok]))
    if not smoke:
        for k in lines: print(json.dumps(["targets",k,kinds[k]["not judged"],kinds[k]["sparse"],kinds[k]["judged"]]))
        print(json.dumps(["failures",[failed[k] for k in lines],
                          next((k for k in lines if not failed[k]),"STOP")]))

if __name__=="__main__":
    assert __debug__ and sys.flags.optimize==0
    controls()
    mode,=sys.argv[1:]
    if mode=="size": sizing()
    else:
        assert mode in ("smoke","merge")
        merge(mode=="smoke")
