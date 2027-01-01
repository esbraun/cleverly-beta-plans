"""Port under declared guard before run. Only design and smoke on BASE."""
import sys,time,warnings,csv
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch
from scipy.stats import binom
from cleverly.utils.quantiles import beta_quantile
from cleverly.inference import _hidden as H
from amend import ordinary,logistic
from base import data,fit,np,pd

R,K=4000,3724
laws=["ordinary","few","ref_p2","shared","mixed","jk","extrap"]
cells=laws+laws[1:]+['extrap','cost']


def design():
    assert beta_quantile(.005,K,R-K+1)>=.92>beta_quantile(.005,K-1,R-K+2)
    p=binom.sf(K-1,R,.95)
    c=binom.cdf(K-1,R,.90)
    m=binom.cdf(K-1,R,.92)
    family=1-14*(1-p)-12*(1-c)-(1-m)
    print(p,c,m,family)
    assert family>=.95


def one(j,i,smoke):
    name=cells[j]
    off=7<=j<=12
    seed=[42881917 if smoke else 42881923,j+1,i,981,61]
    kind=name if name in ("shared","mixed","jk") else "ids"
    law=name if name in ("ordinary","ref_p2") else "few"
    opts={}
    if name=="cost":
        d,b,o=ordinary("200_5_1",seed)
        t=dict(par=o-b,paf=1-b/o)
    elif name=="extrap":
        rng=np.random.default_rng(seed)
        w,a=rng.binomial(1,.5,(2,2000))
        r=rng.binomial(1,np.where(a*w,.002,.9))
        y=rng.binomial(1,np.array([[.01,.30],[.05,.01]])[a,w])
        d=pd.DataFrame(dict(A=a,W=w,R=r,Y=np.where(r,y,np.nan),Z=np.arange(2000)//4))
        t=dict(par=-.0625,paf=1-.155/.0925)
        opts=dict(cross_fit=True,n_folds=5)
    else:
        d,t=data(law,i,kind,seed)
    f=d[(d.W==1)&(d.A==int(law!="ref_p2"))&(d.R==1)]
    ctx=nullcontext()
    if off and hasattr(H,"_cluster_bound"):
        ctx=patch.object(H,"_cluster_bound",return_value=0.)
    if j==13 and hasattr(H,"_empty_squared"):
        ctx=patch.object(H,"_empty_squared",return_value=0.)
    with warnings.catch_warnings(record=True) as ws,ctx as mock:
        warnings.simplefilter("always")
        keys=["par","paf"]
        result=logistic(d,keys) if j==14 else fit(d,keys,kind,opts,id="Z")
        if off and not smoke:
            assert mock.called
        for k in ("par","paf"):
            x=result[k]
            l,h=x.ci
            assert np.isfinite([x.psi,x.std_error,l,h]).all() and l<=h
            if off:
                assert not x._added
            reasons="|".join(sorted(str(c) for c in getattr(x,"cautions",())))
            if not hasattr(x,"cautions"):
                reasons="unavailable"
            cost=np.sqrt(1+x._added/x.variance) if j==14 else 1.
            yield [j,i,k,x.psi,x.std_error,l,h,t[k],int(l<=t[k]<=h),f.Z.nunique() if j!=14 else -1,
                   f.Y.nunique() if j!=14 else -1,x._added,reasons,"|".join(sorted({w.category.__name__ for w in ws})),cost,int(j==13 and mock is not None and mock.called)]


def run(o,s):
    assert 1<=s<=8 and hasattr(H,"_cluster_bound") and hasattr(H,"_empty_squared")
    for j in range(len(cells)):
        for b in range(s-1,R//100,8):
            p=o/f"{j}-{b}.csv"
            if p.exists():
                continue
            tmp=p.with_suffix(".tmp")
            with tmp.open("w") as f:
                for i in range(b*100,b*100+100):
                    csv.writer(f).writerows(one(j,i,False))
            tmp.replace(p)
            print(j,b,flush=True)


def merge(o):
    files=list(o.glob("*/*.csv"))
    assert len(files)==600
    d=pd.concat([pd.read_csv(p,header=None) for p in files])
    assert not d.duplicated([0,1,2]).any()
    assert set(d[0])==set(range(15)) and set(d[2])=={"par","paf"}
    assert d[1].between(0,R-1).all()
    d["width"]=d[6]-d[5]
    print(d.groupby([0,2])["width"].agg(["mean","median","max"]))
    print(d.groupby([0,2,10])[8].agg(["size","mean"]))
    print(d[d[12].isna()].groupby([0,2])[8].agg(["size","mean"]))
    g=d.groupby([0,2])[8].agg(["size","sum"])
    print(g)
    assert len(g)==30 and (g["size"]==R).all()
    assert all((n>=K)==(j<7) for (j,k),n in g["sum"].items() if j<13)
    assert d.loc[d[0]==13,15].sum()>0
    assert g.loc[(13,"paf"),"sum"]<K
    for k,v in d[d[0]==14].groupby(2):
        print(k,(v[14]>1+1e-9).mean(),v[14].quantile([.5,.95]))


if __name__=="__main__":
    design()
    mode=sys.argv[1]
    if mode=="smoke":
        start=time.process_time()
        for j in range(15):
            for i in range(4):
                assert len(list(one(j,i,True)))==2
        print("CPU",time.process_time()-start)
    elif mode=="run":
        run(Path(sys.argv[2]),int(sys.argv[3]))
    elif mode=="merge":
        merge(Path(sys.argv[2]))
    else:
        assert mode=="design"
