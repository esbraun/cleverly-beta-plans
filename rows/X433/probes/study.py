import csv,sys,time
from pathlib import Path
from unittest.mock import patch
import numpy as np
import pandas as pd
from scipy.stats import binom
from cleverly.inference import results
from cleverly.sensitivity.missingness import missingness_tilt
from cleverly.utils.quantiles import beta_quantile
from check import sample,fit

R=4800
names=("par","paf")
def design():
    m=np.arange(1,R+1)
    k=binom.isf(.005,m,.92)+1
    loss=0.
    for p in (.0005,.00012):
        prob=binom.pmf(m,R,(1-p)**2000)
        ok=binom.sf(k-1,m,.95)
        sub=prob@ok
        control=prob@binom.cdf(k-1,m,.92)
        loss+=4*((1-sub)+(1-ok[-1]))+1-control
        print(prob@m,sub,ok[-1],control)
    print(k[-1],1-loss)
    assert loss<.1

def one(j,i,smoke,timing=False):
    d,m,e,b,o=sample(j,i,433970124 if smoke else 433970123)
    original=results.attributable
    called=set()
    def omit(x,*args,**kw):
        if kw.get("iid") is not None:
            called.add(x.scale)
            kw["iid"]=None
        return original(x,*args,**kw)
    with patch.object(results,"attributable",omit if j in (4,5) else original):
        f=fit(j,d)
        if j in (4,5) and not timing:
            assert len(called)==2
        if j==2:
            frame=missingness_tilt(f,[-1.],estimands=list(names)).to_frame().set_index("estimand")
        for key,truth in zip(names,(o-b,1-b/o)):
            if j==2:
                x=frame.loc[key]
                psi,l,u=x.psi,x.ci_lower,x.ci_upper
            else:
                psi=f[key].psi
                l,u=f[key].ci
            assert np.isfinite([psi,l,u]).all() and l<u
            yield [j,i,key,m,e,psi,l,u,truth]

def run(o,s):
    assert 1<=s<=8
    for j in range(7):
        for b in range(s-1,48,8):
            p=o/f"{j}-{b}.csv"
            if p.exists():
                continue
            t=p.with_suffix(".tmp")
            with t.open("w") as f:
                csv.writer(f).writerows(x for i in range(100*b,100*b+100) for x in one(j,i,False))
            t.replace(p)
            print(p.name,flush=True)

def merge(o):
    files=list(o.glob("*/*.csv"))
    assert len(files)==336
    d=pd.concat(pd.read_csv(p,header=None) for p in files)
    d.columns="j i key m e psi l u truth".split()
    d=d.sort_values(["j","i","key"])
    assert list(zip(d.j,d.i,d.key))==[(j,i,k) for j in range(7) for i in range(R) for k in sorted(names)]
    assert np.isfinite(d.drop(columns="key")).all().all() and (d.l<d.u).all()
    d.to_parquet(o/"rows.parquet",index=False)
    out=[]
    for (j,k),x in d.groupby(["j","key"]):
        for tag,y in (("all",x),("empty",x[x.m==0]),("seen",x[x.m>0]),("mixed",x[(x.e>0)&(x.e<x.m)])):
            n=len(y)
            a=int(y.truth.between(y.l,y.u).sum())
            low=beta_quantile(.005,a,n-a+1) if a else 0.
            gate=(j<4 and tag in ("all","empty")) or (tag=="empty" and (j,k) in ((4,"paf"),(5,"par")))
            w=y.u-y.l
            out.append([j,k,tag,n,a,low,sum(y.u<y.truth),sum(y.l>y.truth),w.mean(),w.median(),
                        w.quantile(.95),gate,n>0 and ((low>=.92)==(j<4))])
    v=pd.DataFrame(out,columns="j key group n hits low below above mean median p95 gate ok".split())
    v.to_csv(o/"summary.csv",index=False)
    assert v.gate.sum()==18 and v[v.gate].ok.all()

if __name__=="__main__":
    design()
    mode=sys.argv[1]
    if mode in ("smoke","timing"):
        start=time.process_time()
        for j in range(7):
            assert len([x for i in range(6) for x in one(j,i,True,mode=="timing")])==12
            print(j,time.process_time()-start,flush=True)
    elif mode in ("run","merge"):
        from tests.canonical.declared_run import outside,thread_refusals
        from tests.diagnostics.rm18_shared import refusals
        why=refusals(False,("tests/studies/x433.py","tests/studies/x433.md"))+thread_refusals()
        if why:
            raise SystemExit(why)
        root=outside(Path(sys.argv[2]),"declared")
        if mode=="run":
            run(root,int(sys.argv[3]))
        else:
            merge(root)
