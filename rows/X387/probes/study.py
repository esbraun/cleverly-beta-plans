"""X387 conditional design. Only size and time before declaration."""
import sys,json
from time import process_time
from pathlib import Path
from scipy.stats import binom
from limit import *

N=[32,2000,2000,4000,2000,2000,2000,1000,1000]
def draw(j,i,smoke):
    g=np.random.default_rng([38762012 if smoke else 38762013,j,i,1,9])
    if j in (4,7):
        while not (row:=two(g)): pass
        return *row,.415
    if j in (6,8):
        e=hard(g.integers(2),g.binomial(2376,.0175),g.binomial(24,.0175))
        r=e._before_level._record
        n=r.population.nodes[0]
        # First retention is one and the rule starts at one.
        return e,(n.taken==1)/n.bounded[:,1],54/2424
    q=.5 if j in (0,3) else .02
    kw={}
    while True:
        f=data(g,400,q,.4 if j==0 else .03,.2) if j in (0,3) else data(g)
        t={0:.3,3:.115}.get(j,.3921)
        if j==5:
            f["H"]=1.
            f.loc[:5,["W","A","H"]]=[.999,1,30.]
            f.loc[:5,"Y"]=g.integers(2)
            kw=dict(weights="H")
            t=(994*t+90)/1174
        if j==0:
            if all(f.Y[(f.A==a)&((f.W>.5)==a)].nunique()==2 for a in (0,1)): break
        elif flat(f,q): break
    if j==1 or (j==0 and i%2):
        if j==0:
            f.W=.98+(f.W-.5)*.03
        e=point(f).single().estimates["ey_regime[rule]"]
    else:
        e=fit(f,q,5 if j==2 else 1,**kw).estimates["ey_regimen[rule]"]
    return e,1.,t

def one(j,i,smoke):
    e,r,t=draw(j,i,smoke)
    if not j:
        assert not e._level_hits and e.supplies_inference
        return [j,i,e.inference,e.support.label,np.r_[e.psi,e.variance,e.std_error,
                e.ci,e.pvalue,e.influence_curve].astype("<f8").tobytes().hex()]
    assert len(e._level_hits)==1
    a,_,omit,new,m,p,b,d=trial(e,r)
    if not smoke:
        assert e.supplies_inference
        np.testing.assert_allclose([e.psi,e.std_error,*e.ci],[a.psi,new.std_error,*new.ci],
                                   rtol=1e-10,atol=1e-13)
        new=e
    def read(x):
        l,h=x.ci
        assert 0<=l<=h<=1 and np.isfinite(x.std_error)
        return [int(l<=t<=h),h-l]
    assert new.ci[0]<=a.ci[0]<=a.ci[1]<=new.ci[1]
    return [j,i,*read(new),*read(a),*read(omit),m,p,b,d,t,a.psi,a.std_error,new.std_error]

def size():
    fail=0.
    for j,n in enumerate(N[1:7],1):
        k=int(binom.isf(.005,n,.92))+1
        loss=binom.cdf(k-1,n,.95)
        if j==3: loss+=np.exp(-2*n*.06**2/2.5**2)
        print(j,k,1-loss)
        fail+=loss
    miss=binom.cdf(7,N[7],.04)
    hi=int(binom.ppf(.005,N[8],.92))-1
    red=binom.sf(hi,N[8],.63)
    print("controls",1-miss,hi,1-red,"joint",1-fail-miss-red)
    assert 1-fail-miss-red>=.90

def merge(o):
    bad=[]
    for j,n in enumerate(N):
        a=[json.loads((o/f"{j}-{i}.json").read_text()) for i in range(n)]
        assert [x[:2] for x in a]==[[j,i] for i in range(n)]
        if j==0:
            assert a==json.loads((o/"parent.json").read_text())
            continue
        x=np.array(a)
        k=x[:,2].sum()
        if j==7:
            w=x[:,2]-x[:,6]
            ok=(w>=0).all() and w.sum()>=8
        elif j==8: ok=binom.cdf(x[:,4].sum(),n,.92)<.005
        else: ok=binom.sf(k-1,n,.92)<.005
        if j==3: ok=ok and x[:,3].mean()<=2.5*x[:,5].mean()
        print(j,x[:,2:8].mean(0),ok)
        if not ok: bad.append(j)
    if bad: raise SystemExit(f"RED {bad}")

if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="size": size()
    elif mode=="time":
        for j in range(len(N)):
            start=process_time()
            rows=[one(j,i,True) for i in range(12)]
            print(j,(process_time()-start)/12,flush=True)
    elif mode=="parent":
        print(json.dumps([one(0,i,False) for i in range(N[0])]))
    elif mode=="merge": merge(Path(sys.argv[2]))
    elif mode=="run":
        o=Path(sys.argv[2])
        s=int(sys.argv[3])
        assert 1<=s<=8
        for j,n in enumerate(N):
            for i in range(s-1,n,8):
                dest=o/f"{j}-{i}.json"
                if not dest.exists():
                    tmp=dest.with_suffix(".tmp")
                    tmp.write_text(json.dumps(one(j,i,False))+"\n")
                    tmp.replace(dest)
