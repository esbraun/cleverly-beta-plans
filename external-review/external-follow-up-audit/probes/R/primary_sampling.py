"""Independent X151 point coverage replay. See briefs/R-primary-sampling.md before execution."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import math
from pathlib import Path
import time
import warnings
import numpy as np
import pandas as pd
from scipy.special import expit, logit, ndtr, roots_hermitenorm
from scipy.stats import beta
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.estimators import TMLE
from cleverly.exceptions import CapabilityError

# Name, R. The index is part of the seed. Never reorder.
CELLS = dict(giant90=600,giant70=600,equal=1000,mix6att=1200,mix6=1500,
             mix6no=1500,mix30=1500,ct40=2000,ct100=1500,att6=10000,att15=1800,
             tail10=2400,tail15=1800,rare=35000,rare20=1500,scale=1500,
             scaleno=1500,known=1000)
STAGES = {"pilot":0,"main":1,"confirm":2}
TRIO = ("ate","ey1","ey0")
ATT = ("mix6att","att6","att15","tail10","tail15")
def names(cell):
    return ("ate",) if cell.startswith("giant") else TRIO+(("att",) if cell in ATT else ())

@lru_cache(None)
def truth(cell,m):
    # Integrate over W0 and the remaining independent linear normal combination.
    x,p = roots_hermitenorm(m)
    p = p/p.sum()
    q = []
    for a in [0,1]:
        v = .25 + .16*a + (.25+.64 if cell.startswith("ct") else 0.)
        q.append(expit((.7*a-.4) + .8*x[:,None] + math.sqrt(v)*x[None,:])@p)
    g = expit(logit(1-int(cell[-2:])/1000)-3*ndtr(x)) if cell.startswith("tail") else np.ones(m)
    return dict(ate=p@(q[1]-q[0]),ey0=p@q[0],ey1=p@q[1],att=(p*g)@(q[1]-q[0])/(p@g))

def draw(cell,rng):
    n = 8000 if cell in ("scale","scaleno","known") else 2000
    j = int(cell[2:]) if cell.startswith("ct") else n//20
    c = np.repeat(np.arange(j),n//j)
    w = rng.normal(size=(n,6))
    f = pd.DataFrame(w,columns=[f"w{i}" for i in range(6)])
    off = 0.
    if cell.startswith("giant") or cell=="equal":
        if cell.startswith("giant"):
            c = np.maximum(0,np.arange(n)+1-int(cell[-2:])*n//100)
        g = np.clip(expit(.6*w[:,0]-.5*w[:,2]+.3*w[:,4]),.08,.92)
        a = rng.binomial(1,g)
    elif cell.startswith("ct"):
        v = rng.normal(size=j)
        a = rng.binomial(1,expit(.8*v))[c]
        off = (.5*v+rng.normal(scale=.8,size=j))[c]
        f["v"] = v[c]
    elif cell.startswith("tail"):
        g = expit(logit(1-int(cell[-2:])/1000)-3*ndtr(w[:,0]))
        a = rng.binomial(1,g)
    else:
        k = 6 if cell.startswith("mix6") or cell=="att6" else 15 if cell=="att15" else 3*j//10
        v = np.isin(c,rng.permutation(j)[:k])
        f["v"] = v.astype(float)
        lo = .0065 if n==8000 else .01 if cell=="rare" else .02
        g = np.where(v,.9,lo)
        a = rng.binomial(1,g)
    cov = tuple(f)
    f["A"] = a
    f["Y"] = rng.binomial(1,expit(-.4+.7*a+.8*w[:,0]-.5*w[:,1]+.4*a*w[:,3]+off)).astype(float)
    f["cl"] = c
    if cell=="known":
        f["g1"], f["g0"] = g, 1-g
    return f,cov

def fit(cell,rep,stage):
    data, learner = np.random.SeedSequence([20261219,151,STAGES[stage],list(CELLS).index(cell),rep]).spawn(2)
    f,cov = draw(cell,np.random.default_rng(data))
    kw = dict(outcome_learner=make_pipeline(PolynomialFeatures(2,interaction_only=True,
        include_bias=False), LogisticRegression(max_iter=2000)),treatment_learner=LogisticRegression(
            max_iter=2000),random_state=int(learner.generate_state(1)[0])%(2**31-1))
    if cell.startswith("giant"):
        return CausalStudy(f,design=PointTreatment(outcome="Y",treatment="A",adjustment=cov,
            cluster="cl")).identify(ATE(reference=0)).estimate(**kw)
    extra = {} if cell in ("mix6no","att6","att15","tail10","tail15","scaleno","known") else {"id":"cl"}
    if cell=="known":
        extra["treatment_probabilities"] = {1:"g1",0:"g0"}
    return TMLE(estimands=names(cell),**kw).fit(f,outcome="Y",treatment="A",
                                              covariates=cov,**extra).single()

def unit(task):
    path,cell,start,end,stage = task
    if path.exists():
        return
    t = time.monotonic()
    rows = []
    for rep in range(start,end):
        with warnings.catch_warnings(record=True) as alerts:
            warnings.simplefilter("always")
            try:
                result = fit(cell,rep,stage)
            except Exception as err:
                rows.append(dict(rep=rep,key="error",label=type(err).__name__,msg=str(err)[:150]))
                continue
            for key in names(cell):
                item = result[key]
                try:
                    ci = item.ci
                    se = item.std_error
                except CapabilityError:
                    ci = se = None
                lo,hi = ci if ci is not None else (None,None)
                rows.append(dict(rep=rep,key=key,label=str(item.support.label),psi=item.psi,se=se,
                    lo=lo,hi=hi,count=getattr(getattr(item,"leverage",None),"label_count",None),
                    warn="|".join(sorted({w.category.__name__ for w in alerts}))))
    tmp = path.with_suffix(".partial")
    pd.DataFrame(rows).to_csv(tmp,compression="gzip",index=False)
    tmp.replace(path)
    print(path.name,round(time.monotonic()-t,2),"seconds",flush=True)

def summarize(tasks):
    for cell in dict.fromkeys(t[1] for t in tasks):
        chunks = [t for t in tasks if t[1]==cell]
        if not all(t[0].exists() for t in chunks):
            print(cell,"incomplete")
            continue
        f = pd.concat([pd.read_csv(t[0]) for t in chunks],ignore_index=True)
        assert f.rep.nunique()==sum(t[3]-t[2] for t in chunks)
        err = f.loc[f.key=="error"]
        if len(err):
            print(cell,"errors",len(err),err.head(2).to_dict("records"))
        for key in names(cell):
            x = f[f.key==key]
            if not len(x):
                continue
            assert len(x)==f.rep.nunique()-len(err)
            print(cell,key,"labels",x.label.value_counts().to_dict(),"warnings",x.warn.notna().sum(),
                  "missing intervals",x.lo.isna().sum(),"supported missing",
                  (x.lo.isna() & x.label.eq("supported")).sum())
            x = x.dropna(subset=["lo","hi","se"])
            sup = x[x.label=="supported"]
            groups = dict(issued=x,supported=sup)
            t = truth(cell,128)[key]
            print("unconditional hits/attempts (nonissues count zero, not coverage)",
                  int(((x.lo<=t)&(t<=x.hi)).sum()),f.rep.nunique(),"issued",len(x),"supported",len(sup))
            if key=="att":
                groups["floor_to_2x"] = sup[(sup["count"]>=24)&(sup["count"]<48)]
                groups["2x_to_4x"] = sup[(sup["count"]>=48)&(sup["count"]<96)]
                groups["boundary"] = sup[(sup["count"]>=24)&(sup["count"]<32)]
            for group,d in groups.items():
                n = len(d)
                if not n:
                    continue
                t = truth(cell,128)[key]
                hit = int(((d.lo<=t)&(d.hi>=t)).sum())
                cv = hit/n
                mutant = ((d.psi-.25*(d.psi-d.lo)<=t)&(t<=d.psi+.25*(d.hi-d.psi))).mean()
                print(cell,key,group,n,hit,"coverage mcse CP99 upper mutant bias biasSE rmsSE/sd",
                    cv,math.sqrt(cv*(1-cv)/n),1 if hit==n else beta.ppf(.995,hit+1,n-hit),mutant,
                    d.psi.mean()-t,d.psi.std()/math.sqrt(n),np.sqrt((d.se**2).mean())/d.psi.std())

if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("stage",choices=STAGES)
    p.add_argument("output",type=Path)
    p.add_argument("--jobs",type=int,default=1)
    p.add_argument("--cells",nargs="+",choices=list(CELLS))
    p.add_argument("--summary",action="store_true")
    args = p.parse_args()
    if args.stage=="confirm" and not args.cells:
        p.error("specify the preregistered near-line cells")
    root = args.output/args.stage
    root.mkdir(parents=True,exist_ok=True)
    tasks = []
    for cell in args.cells or CELLS:
        print(cell,truth(cell,128),flush=True)
        for key in names(cell):
            assert abs(truth(cell,128)[key]-truth(cell,96)[key])<1e-9
        r = 3 if args.stage=="pilot" else CELLS[cell]*(4 if args.stage=="confirm" else 1)
        tasks += [(root/f"{cell}-{i:06d}.csv.gz",cell,i,min(i+100,r),args.stage) for i in range(0,r,100)]
    if args.summary:
        summarize(tasks)
    else:
        with ProcessPoolExecutor(args.jobs) as pool:
            list(pool.map(unit,tasks))
