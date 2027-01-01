import sys,json
from pathlib import Path
from time import process_time
from check import *
from sklearn.tree import DecisionTreeRegressor
from scipy.stats import binom

sizes=[2800]*3+[4000]*4
def one(j,i,smoke):
    g=np.random.default_rng([387170012 if smoke else 387170013,j,i,1,7])
    if j>=5:
        e=hard(g.integers(2),g.binomial(2376,.0175),g.binomial(24,.0175))
        truth=54/2424
    else:
        thin=j>=3
        truth=.3921 if thin else .4
        f=data(g) if thin else data(g,2000,.02,.4,.4)
        while thin and not flat(f,.02): f=data(g)
        if j in (0,3):
            e=point(f).single().estimates["ey_regime[rule]"]
        else:
            tree=DecisionTreeRegressor(max_depth=1,min_samples_leaf=.2,random_state=387170011)
            e=fit(f,k=5 if j in (2,4) else 1,learner=tree if j==2 else None).estimates["ey_regimen[rule]"]
    old=e._before_level or e
    if j>=3 and not e._level_hits: raise ValueError("missing hit")
    if smoke and e._level_hits:
        s=assess(e)
        if s: e=s[1]
    if not e.supplies_inference or not old.supplies_inference: raise ValueError("withheld")
    a=old if j==6 else e
    assert np.isfinite([a.psi,a.std_error,*a.ci]).all() and a.std_error>0
    assert j<3 or e.std_error>old.std_error
    return [j,i,a.psi,a.std_error,int(a.ci[0]<=truth<=a.ci[1]),float(np.ptp(a.ci)),int(old.ci[0]<=truth<=old.ci[1])]

def design():
    for n in (2400,2800,4000):
        s=(2*n)**-.5
        z=norm.isf(.005)
        se=norm.cdf(np.log(1.07)/s-z)-norm.cdf(np.log(.93)/s+z)
        lo=binom.isf(.005,n,.92)+1
        hi=binom.ppf(.005,n,.98)-1
        print(n,lo,hi,se,binom.sf(lo-1,n,.95)-binom.sf(hi,n,.95),
              binom.sf(lo-1,n,.95),binom.cdf(binom.ppf(.005,n,.92)-1,n,.63))

def merge(path):
    for j,n in enumerate(sizes):
        a=np.array([json.loads((path/f"{j}-{i}.json").read_text()) for i in range(n)])
        assert (a[:,0]==j).all() and np.array_equal(a[:,1],np.arange(n))
        k=a[:,4].sum()
        ok=binom.cdf(k,n,.92)<.005 if j==6 else binom.sf(k-1,n,.92)<.005
        if j<3:
            g=np.random.default_rng([387170013,j,1,2,7])
            b=[a[g.integers(n,size=(100,n))] for _ in range(100)]
            l,h=np.quantile(np.concatenate([v[:,:,3].mean(1)/v[:,:,2].std(1,ddof=1) for v in b]),[.005,.995])
            print(l,h)
            ok=ok and l>=.93 and h<=1.07 and binom.cdf(k,n,.98)<.005
        print(j,k,a[:,5:].mean(0),ok)
        if not ok: print("RED",j)

if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="size": design()
    elif mode=="time":
        for j in range(7):
            start=process_time()
            for i in range(8): one(j,i,True)
            print(j,(process_time()-start)/8,flush=True)
    elif mode=="merge": merge(Path(sys.argv[2]))
    elif mode=="run":
        path=Path(sys.argv[2])
        shard=int(sys.argv[3])
        assert 1<=shard<=8
        for j,n in enumerate(sizes):
            for i in range(shard-1,n,8):
                dest=path/f"{j}-{i}.json"
                if not dest.exists():
                    tmp=dest.with_suffix(".tmp")
                    tmp.write_text(json.dumps(one(j,i,False))+"\n")
                    tmp.replace(dest)
