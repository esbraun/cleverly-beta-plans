"""Independent X151 point coverage replay. See briefs/R-primary-main.md before execution."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
from importlib.metadata import version
import json
import os
import platform
import subprocess
from tempfile import NamedTemporaryFile
import cleverly
from cleverly._inference_status import supplies_inference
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
             tail10=2400,tail15=4000,rare=35000,rare20=1500,scale=1500,
             scaleno=1500,known=1000)
STAGES = {"main":1,"confirm":2}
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
    targets = dict(ate=p@(q[1]-q[0]),ey0=p@q[0],ey1=p@q[1])
    if "att" in names(cell):
        g = (expit(logit(1-int(cell[-2:])/1000)-3*ndtr(x))
             if cell.startswith("tail") else np.ones(m))
        targets["att"] = (p*g)@(q[1]-q[0])/(p@g)
    return {k:float(targets[k]) for k in names(cell)}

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


PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
CHUNK = 50
WORKERS = 7
THREADS = ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS",
           "BLIS_NUM_THREADS","NUMEXPR_NUM_THREADS","POLARS_MAX_THREADS")
# One near-line decision per primary comparison. rare20 repeats mix30 for context.
PRIMARY = {
    "giant90":(), "giant70":(), "equal":(("ate","supported"),),
    "mix6att":(("att","pooled"),),
    **{c:tuple((k,"supported") for k in TRIO) for c in ("mix6","mix6no","mix30")},
    "ct40":(("ey0","supported"),), "ct100":(("ey0","supported"),),
    "att6":(("att","boundary"),("att","supported"),("att","pooled")),
    **{c:(("att","supported"),) for c in ("att15","tail10","tail15")},
    "rare20":(),
    **{c:(("ate","supported"),("ey1","supported")) for c in ("rare","scale","scaleno")},
    "known":(("ate","pooled"),("ey1","pooled")),
}

def require(ok,msg):
    if not ok:
        raise ValueError(msg)

def canonical(x):
    return json.dumps(x,sort_keys=True,allow_nan=False,separators=(",",":")).encode()

def revision(root,*parts):
    return subprocess.check_output(["git","-C",str(root),*parts],text=True).strip()

def provenance(plans):
    script = Path(__file__).resolve()
    brief = script.parents[2]/"briefs"/"R-primary-main.md"
    src = Path(cleverly.__file__).resolve()
    repo = src.parents[2]
    require(src == repo/"src"/"cleverly"/"__init__.py","expected pinned source import")
    require(revision(repo,"rev-parse","HEAD")==PIN,"wrong source commit")
    require(not revision(repo,"status","--porcelain"),"dirty library checkout")
    require(revision(script.parent,"rev-parse","HEAD")==plans,"wrong plans commit")
    for path in [script,brief]:
        blob = revision(path.parent,"rev-parse","HEAD:./"+path.name)
        require(blob==revision(path.parent,"hash-object","--no-filters",path.name),
                f"uncommitted or altered {path.name}")
    threads = {k:os.environ[k] for k in THREADS}
    require(set(threads.values())=={"1"},"native thread settings")
    environment = {k:os.environ[k] for k in ("PYTHONUTF8","PYTHONDONTWRITEBYTECODE","MPLBACKEND")}
    require(environment==dict(PYTHONUTF8="1",PYTHONDONTWRITEBYTECODE="1",MPLBACKEND="Agg"),
            "unexpected Python or plotting settings")
    require(platform.python_version_tuple()[:2]==("3","13"),"expected Python 3.13")
    return dict(schema=1,environment=environment,library=PIN,plans=plans,script=sha256(script.read_bytes()).hexdigest(),
                brief=sha256(brief.read_bytes()).hexdigest(),workers=WORKERS,threads=threads,
                python=platform.python_version(),arch=platform.machine(),
                packages={k:version(k) for k in ("cleverly","numpy","scipy","pandas",
                          "scikit-learn","joblib","threadpoolctl")})

def blank(rep,key):
    return dict(rep=rep,key=key,state="error",label="",reason="",support_row="",
                fit_status="",status="",supplies_inference=None,psi=None,se=None,lo=None,
                hi=None,count=None,effective=None,details="",warnings=[])

def number(x):
    v = float(x)
    require(math.isfinite(v),f"nonfinite {x!r}")
    return v

def problem(err):
    return f"{type(err).__name__}: {err}"[:1000]

def record(rep,key,result):
    r = blank(rep,key)
    try:
        e = result[key]
        r.update(label=str(e.support.label),reason=str(e.support.reason),
                 support_row=str(e.support.row or ""),status=str(e.inference),
                 supplies_inference=bool(e.supplies_inference))
        r["fit_status"] = str(result.inference_status)
        r["psi"] = number(e.psi)
        if e.effective_clusters is not None:
            r["effective"] = number(e.effective_clusters)
        require(abs(number(e.alpha)-.05)<1e-12,"unexpected alpha")
        require(r["label"] in ("supported","experimental"),"unexpected support label")
        require(supplies_inference(r["status"])==r["supplies_inference"],"inference mismatch")
        if not r["supplies_inference"]:
            reasons = []
            for attr in ("ci","std_error"):
                try:
                    val = getattr(e,attr)
                except CapabilityError as err:
                    reasons.append(attr+" "+problem(err))
                else:
                    raise ValueError(f"withheld status returned {attr}={val!r}")
            r.update(state="withheld",details=" | ".join(reasons))
        else:
            r["lo"],r["hi"] = map(number,e.ci)
            r["se"] = number(e.std_error)
            require(r["se"]>=0 and r["lo"]<=r["hi"],"invalid SE or reversed endpoints")
            if e.leverage is not None:
                r["count"] = number(e.leverage.label_count)
            if key=="att":
                require(r["count"] is not None and 1-1e-9<=r["count"]<=2000.000001,
                        "ATT label count absent or outside [1,n]")
                require(r["label"]!="supported" or r["count"]>=24,
                        "supported ATT label below floor")
            r["state"] = "issued"
    except Exception as err:
        r.update(state="invalid",details=problem(err))
    return r

def replicate(cell,rep,stage):
    with warnings.catch_warnings(record=True) as alerts:
        warnings.simplefilter("always")
        try:
            result = fit(cell,rep,stage)
        except Exception as err:
            rows = [dict(blank(rep,k),details=problem(err)) for k in names(cell)]
        else:
            rows = [record(rep,k,result) for k in names(cell)]
        messages = sorted({f"{w.category.__name__}: {w.message}"[:1000] for w in alerts})
        for row in rows:
            row["warnings"] = messages
        return rows

def validate(row):
    require(row.keys()==blank(0,"").keys(),"wrong row schema")
    state = row["state"]
    require(type(row["rep"]) is int and type(row["key"]) is str,"bad rep/key types")
    for key in ("state","reason","label","fit_status","status","support_row","details"):
        require(type(row[key]) is str,key+" must be text")
    require(type(row["warnings"]) is list and all(type(x) is str for x in row["warnings"]),
            "bad warning record")
    for key in ("psi","lo","hi","se","count","effective"):
        x = row[key]
        require(x is None or (type(x) is float and math.isfinite(x)),key+" invalid")
    supplies = row["supplies_inference"]
    require(supplies is None or type(supplies) is bool,"bad supplies flag")
    require(state in {"issued","withheld","invalid","error"},"unknown state")
    require(bool(row["details"])==(state!="issued"),"missing or conflicting details")
    if state=="error":
        require(row==dict(blank(row["rep"],row["key"]),details=row["details"],
                          warnings=row["warnings"]),"unexpected fit failure payload")
    if state in ("error","invalid"):
        return
    require(row["label"] in ("supported","experimental") and row["fit_status"]
            and row["status"] and row["psi"] is not None,"missing status/psi")
    require(supplies is supplies_inference(row["status"]) and supplies==(state=="issued"),
            "status and interval disagree")
    if state=="issued":
        require(row["se"]>=0 and row["lo"]<=row["hi"],"invalid interval")
        if row["key"]=="att":
            require(1-1e-9<=row["count"]<=2000.000001 and
                    (row["label"]!="supported" or row["count"]>=24),"invalid ATT count")
    else:
        require(all(row[k] is None for k in ("lo","hi","se","count")),"withheld payload")

def read(path,meta):
    require(path.is_file() and not path.is_symlink(),f"missing or unsafe checkpoint {path.name}")
    with gzip.open(path,"rb") as f:
        raw = f.read()
    doc = json.loads(raw)
    require(canonical(doc)==raw and set(doc)=={"meta","rows"},"noncanonical chunk")
    require(canonical(doc["meta"])==canonical(meta),"checkpoint provenance mismatch")
    rows = doc["rows"]
    expected = [(i,k) for i in range(meta["start"],meta["stop"]) for k in names(meta["cell"])]
    require([(r["rep"],r["key"]) for r in rows]==expected,"incorrect rep/key set or order")
    for row in rows:
        validate(row)
    return rows

def unit(task):
    path,meta = task
    if path.exists():
        read(path,meta)
        print("verified",path.name,flush=True)
        return
    start = time.monotonic()
    rows = []
    for i in range(meta["start"],meta["stop"]):
        rows.extend(replicate(meta["cell"],i,meta["stage"]))
    payload = canonical(dict(meta=meta,rows=rows))
    with NamedTemporaryFile(dir=path.parent,prefix=f".pending-{meta['chunk']:05d}-",delete=False) as f:
        tmp = Path(f.name)
        f.write(gzip.compress(payload,compresslevel=5,mtime=0))
        f.flush()
        os.fsync(f.fileno())
    # Preserve the unpublished bytes on a validation, link or integrity failure.
    read(tmp,meta)
    os.link(tmp,path)  # atomic publication without replacing any existing path
    read(path,meta)
    tmp.unlink()
    print("completed",path.name,"seconds",round(time.monotonic()-start,3),
          "sha256",sha256(path.read_bytes()).hexdigest(),flush=True)

def rates(h,m):
    if not m:
        return dict(hits=h,n=m,estimate=None,mcse=None,lower=None,upper=None)
    p = h/m
    return dict(hits=h,n=m,estimate=p,mcse=math.sqrt(p*(1-p)/m),
                lower=0. if not h else float(beta.ppf(.005,h,m-h+1)),
                upper=1. if h==m else float(beta.ppf(.995,h+1,m-h)))

def describe(cell,key,group,rows,attempts,stage):
    issued = [r for r in rows if r["state"]=="issued"]
    n = len(issued)
    t = truth(cell,128)[key]
    hits = sum(r["lo"]<=t<=r["hi"] for r in issued)
    mutant = sum(.75*r["psi"]+.25*r["lo"]<=t<=.75*r["psi"]+.25*r["hi"] for r in issued)
    base,control = rates(hits,n),rates(mutant,n)
    primary = (key,group) in PRIMARY[cell]
    summary = dict(cell=cell,stage=stage,key=key,group=group,primary=primary,truth=t,
                   attempts=attempts,selected=len(rows),warned=sum(bool(r["warnings"]) for r in rows),
                   states={s:sum(r["state"]==s for r in rows) for s in
                           ("error","invalid","withheld","issued")},
                   statuses=dict(Counter((r["fit_status"]+"/"+r["status"]) for r in rows)),
                   issuance=rates(n,attempts),yield_all=rates(hits,attempts),
                   coverage=base,shortened=control,decision="descriptive")
    if n:
        psi = np.array([r["psi"] for r in issued])
        se = np.array([r["se"] for r in issued])
        sd = float(psi.std(ddof=1)) if n>1 else None
        summary.update(mean_error=float(psi.mean()-t),
                       bias_mcse=sd/math.sqrt(n) if sd is not None else None,
                       rms_se_over_sd=float(np.sqrt(np.mean(se**2))/sd) if sd else None)
    if primary:
        summary["decision"] = "insufficient"
        if n>=500:
            # Exact integer comparison for the minimum control drop.
            passes = control["upper"]<.95 and 20*(hits-mutant)>=n
            near = .948<=base["upper"]<=.952 and base["estimate"]<.95
            summary.update(alarm=base["upper"]<.95,control_pass=passes,
                           near_line=near,request_4R=stage=="main" and near)
            if not passes:
                summary["decision"] = "inconclusive_control"
            elif stage=="main" and near:
                summary["decision"] = "pending_4R"
            elif base["upper"]<.948:
                summary["decision"] = "clear_alarm"
            elif stage=="confirm":
                summary["decision"] = "no_clear_confirmation"
            else:
                summary["decision"] = "no_alarm"
    return summary

def summarize(tasks):
    _,first = tasks[0]
    cell,stage,R = first["cell"],first["stage"],first["R"]
    data = {k:[] for k in names(cell)}
    for path,meta in tasks:
        for r in read(path,meta):
            data[r["key"]].append(r)
    for key,rows in data.items():
        require([r["rep"] for r in rows]==list(range(R)),"incomplete summary")
        invalid = sum(r["state"] in ("invalid","error") for r in rows)
        print(canonical(dict(cell=cell,stage=stage,key=key,attempts=R,review_errors=invalid,
            top_warning_reasons=Counter(w for r in rows for w in r["warnings"]).most_common(3),
            top_exceptions=Counter(r["details"] for r in rows if r["details"]).most_common(3)
            )).decode(),flush=True)
        if key=="ate" and cell in ("giant90","giant70","equal"):
            # Count the contractual response itself, including the independent positive control.
            matched = sum((r["state"]=="issued" if cell=="equal" else
                (r["state"]=="withheld" and r["status"]=="no_cluster_variance_plugin"
                 and r["supplies_inference"] is False)) for r in rows)
            print(canonical(dict(cell=cell,stage=stage,key=key,
                  expected_status_rate=rates(matched,R),unexpected=R-matched,
                  supported_issued=sum(r["label"]=="supported" and r["state"]=="issued"
                                       for r in rows))).decode(),flush=True)
        groups = {"pooled":rows}
        for label in ("experimental","supported",""):
            groups[label or "unclassified"] = [r for r in rows if r["label"]==label]
        if key=="att":
            for group,a,b in [("boundary",24,32),("floor_to_2x",24,48),("2x_to_4x",48,96)]:
                groups[group] = [r for r in groups["supported"] if r["state"]=="issued"
                                 and a<=r["count"]<b]
        for group,subset in groups.items():
            summary = describe(cell,key,group,subset,R,stage)
            summary["requires_error_review"] = bool(invalid)
            print(canonical(summary).decode(),flush=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage",choices=STAGES)
    parser.add_argument("output",type=Path)
    parser.add_argument("cell",choices=list(CELLS))
    parser.add_argument("--plans",required=True,help="full frozen plans SHA, same on resume")
    parser.add_argument("--start",type=int,default=0,help="first chunk, inclusive")
    parser.add_argument("--stop",type=int,help="last chunk, exclusive")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--summary",action="store_true")
    mode.add_argument("--verify",action="store_true",help="check assigned range without fitting")
    args = parser.parse_args()
    cell,stage = args.cell,args.stage
    require(set(PRIMARY)==set(CELLS),"primary map")
    require(stage=="main" or PRIMARY[cell],"no primary comparison to confirm")
    r = CELLS[cell]*(4 if stage=="confirm" else 1)
    size = r//CHUNK
    require(size*CHUNK==r,"partial chunk")
    end = size if args.stop is None else args.stop
    require(0<=args.start<end<=size,"chunk range")
    if args.summary:
        require(args.start==0 and end==size,"no interim summaries")
    stamp = provenance(args.plans)
    for key in names(cell):
        require(abs(truth(cell,128)[key]-truth(cell,96)[key])<1e-9,"quadrature discrepancy")
    pending = sorted(str(p) for p in args.output.rglob(".pending-*"))
    require(not pending,f"unresolved pending checkpoint(s), reconcile on worker first: {pending}")
    root = args.output/stage/cell
    if not (args.summary or args.verify):
        root.mkdir(parents=True,exist_ok=True)
    require(root.is_dir() and not root.is_symlink(),"missing or unsafe cell directory")
    allowed = {f"{i:05d}.json.gz" for i in range(size)}
    require(all(p.name in allowed and p.is_file() and not p.is_symlink() for p in root.iterdir()),
            "unexpected file in checkpoint directory")
    tasks = []
    for i in range(args.start,end):
        path = root/f"{i:05d}.json.gz"
        meta = dict(stamp,stage=stage,cell=cell,R=r,start=i*CHUNK,stop=(i+1)*CHUNK,
                    seed_prefix=[20261219,151,STAGES[stage],list(CELLS).index(cell)],
                    keys=list(names(cell)),chunk=i)
        tasks.append((path,meta))
    print(canonical(dict(stamp=stamp,cell=cell,stage=stage,start=args.start,stop=end,
                         truth=truth(cell,128))).decode(),flush=True)
    if args.summary:
        summarize(tasks)
    else:
        # Validate all existing members of the requested range before fitting any missing member.
        todo = []
        for task in tasks:
            if task[0].exists():
                read(*task)
                print("verified",task[0].name,flush=True)
            else:
                todo.append(task)
        require(not args.verify or not todo,"missing chunk in verify range")
        if todo:
            with ProcessPoolExecutor(WORKERS) as pool:
                list(pool.map(unit,todo))
        for task in tasks:
            read(*task)
        print("verified range",stage,cell,args.start,end,flush=True)

if __name__=="__main__":
    main()
