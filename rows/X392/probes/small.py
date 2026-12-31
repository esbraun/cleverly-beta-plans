from trial import *
import trial as t, reproduce as r
import time,sys
from pathlib import Path

def laws():
    rng=np.random.default_rng(381)
    for _ in range(150):
        v=np.sort(rng.normal(size=6))
        p=rng.uniform(.15,.85,6)
        truth=rng.uniform(.03,.9,(6,2))
        offset=np.repeat(rng.uniform(.05,.9,(1,2)),6,0)
        yield v,p,truth,offset

def draw(j,n,random):
    if not random:
        r.s,r.wrong=s,wrong
        t.g=.5
        return scope(5000+j,n)
    v,p,y,r.wrong=bank[j]
    r.s=v
    rng=np.random.default_rng([392,j,n])
    i=rng.integers(6,size=n)
    a=rng.binomial(1,p[i])
    t.g=np.where(a,p[i],1-p[i])
    return pd.DataFrame(dict(S=v[i],A=a,Y=rng.binomial(1,y[i,a]),p0=1-p[i],p1=p[i]))

bank=list(laws())
if __name__=="__main__":
    warnings.simplefilter("ignore")
    install()
    t.mode=sys.argv[1]
    out=Path(__file__).with_name(t.mode+".txt")
    for random in (False,True):
        for n in (40,120,600):
            for proj in (False,True):
                key=f"{random} {n} {proj} "
                if out.exists() and key in out.read_text().splitlines().__str__(): continue
                start=time.process_time()
                c=Counter()
                worst=(1.,)
                for j in range(150):
                    d=draw(j,n,random)
                    history.clear()
                    try:
                        b=slope(fit(d,True,proj,Fixed()),proj)
                        c[b.inference]+=1
                        if b.supplies_inference: c["interval"]+=1
                    except Exception as err: c[type(err).__name__]+=1
                    if history:
                        m,k,neg=history[-1]
                        c["read"]+=1
                        c["neg"]+=int(neg>0)
                        c["nonPD"]+=int(m<=0)
                        c["blend"]+=int(k<1)
                        worst=min(worst,(float(m),j,float(k)))
                line=key+str(dict(c))+" min "+str(worst)+" CPU %.2f"%(time.process_time()-start)
                print(line,flush=True)
                with out.open("a",newline="\n") as f: print(line,file=f)
