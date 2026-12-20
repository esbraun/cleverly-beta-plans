"""Read frozen X164 deposits only. No estimator, archive runner or local module imports."""
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
from hashlib import sha256
from itertools import product, combinations
import json
import math
import os
from pathlib import Path
import sys

import numpy as np
from scipy.stats import beta, binom

ROOT = Path("runs/R-long-x164")
LIBRARY = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
WORKER = "89e12e53d3abb79a8ae1d79d8271e8552b6fa438"
PILOT = "9a2998a7e749f1e996e971a58821367f5ae463e3"
THREADS = dict.fromkeys(("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS",
                         "BLIS_NUM_THREADS","NUMEXPR_NUM_THREADS","POLARS_MAX_THREADS"),"1")
STAMP = dict(library=LIBRARY, plans=WORKER, pilot=PILOT, threads=THREADS,
             python="3.13.18", packages={"cleverly":"0.2.11","numpy":"2.5.4",
             "scipy":"1.18.1","pandas":"3.1.1","scikit-learn":"1.9.1"}, blobs={
    "R-long-sampling.md":"eabc951264d3d6274734b3367594d47228dacbff",
    "briefs/R-long-sampling-pilot.md":"ecdbfc9e4c3257019e3ef34cf1b95ecc35faddc9",
    "briefs/R-long-sampling-x164.md":"e88a4273511706534d94a82589acb8e773079782",
    "briefs/R_worker.py":"30cf0c159ebbf14bbe2dd87016a85906d493ea00",
    "briefs/short.sh":"935ec31d4274a4f0b1b403f1858eba32b2a756ac",
    "probes/R/long_sampling.py":"bfb42743442f0d096e0ca3a26e24571dd2324cf3",
    "probes/R/long_sampling_panel.py":"1c5c3d90e7b15d9a8206f64154fddb35fa130860",
    "probes/R/long_sampling_panel_worker.py":"46f661a59273511b1923c50231489d8ec043c19f",
    "probes/R/long_sampling_transport.py":"0bbe7bff1501d0a41062692991abb1345b19de09",
    "probes/R/long_sampling_worker.py":"ebc66853b593c8a4e04ab70758009ce3e0c11d38",
    "runs/R-long-sampling/check.jsonl":"21f85ad76e2a8e7a5fb510f8dacdac7417afae7c",
    "runs/R-long-sampling/pilot.jsonl":"c0ec20fc216317597d6fce2f46b13d9150579557",
})
# n, seed base, draws, draws/chunk, chunks/worker, third arm
PLAN = dict(q05=(32000,220000,800,1,200,"small"), twin=(8000,30300000,3000,3,250,"explicit"))
ROUTES = tuple(product(("LTMLE","SDR"),(1,5)))
TRUTH = dict(always=.7534770399362374,never=.5611915527797886,contrast=.19228548715644878)
B = 10000
def require(ok, *what):
    if not ok:
        raise ValueError(str(what))


def emit(event, **fields):
    print(json.dumps(dict(event=event, **fields), allow_nan=False, sort_keys=True), flush=True)


def pairs(items):
    obj = dict(items)
    require(len(obj)==len(items), "duplicate JSON key")
    return obj


def canonical(data):
    return json.dumps(data,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def contents(path):
    require(path.is_file() and not path.is_symlink(), "missing/unsafe",str(path))
    return path.read_bytes()


def reference(a,lag):
    # Backward expectation at each incoming Y, independently of the forward worker.
    v,q = np.polynomial.legendre.leggauss(32)
    w = np.concatenate([v/2+j+.5 for j in range(-11,11)])
    weight = np.tile(q/2,22)*np.exp(-w*w/2)/math.sqrt(2*math.pi)
    future = [np.zeros_like(w),np.ones_like(w)]
    for t in range(5,0,-1):
        current = []
        for y in (0,1):
            pl = 1/(1+np.exp(.2-.3*w-.6*y+(.4*a if t>1 else 0)))
            z = .5-.8*a-lag*y-.3*w
            py = (1-pl)/(1+np.exp(z))+pl/(1+np.exp(z-.5))
            current.append((1-py)*future[0]+py*future[1])
        future = current
    return float(weight@future[0])


def commands(folder, cell, first, end, verify):
    prefix = folder/(f"{cell}-{first}"+("-verify" if verify else ""))
    require(contents(prefix.with_suffix(".status")).strip()==b"0" and
            not contents(prefix.with_suffix(".stderr")), "command failed or stderr",str(prefix))
    records = [json.loads(x,object_pairs_hook=pairs)
               for x in contents(prefix.with_suffix(".log")).splitlines()]
    opening, *events, closing = records
    truth = opening["truth"]
    require(opening==dict(event="start",stamp=STAMP,cell=cell,first=first,end=end,truth=truth)
            and closing==dict(event="complete",cell=cell,first=first,end=end),"stamp/window",str(prefix))
    require(truth["kind"]=="truth" and set(truth["x164"])==set(TRUTH)
            and all(abs(truth["x164"][k]-v)<1e-13 for k,v in TRUTH.items())
            and all(abs(t-TRUTH[k])<1e-11 for k,t in zip(("never","always"),truth["via_recursion"],strict=True))
            and abs(truth["no_lag"]-.4422038787169275)<1e-11,"worker truth",str(prefix))
    digest, inspections = {}, {}
    for e in events:
        j = e["chunk"]
        require(type(j) is int and first<=j<end,"unexpected chunk",str(prefix),j)
        if e["event"]=="inspection":
            require(verify and e["cell"]==cell and j not in inspections,"inspection",j)
            inspections[j] = e
        else:
            require(e["event"]==("verify" if verify else "published") and j not in digest
                    and e["attempts"]==12*PLAN[cell][3],"command digest",str(prefix),j)
            digest[j] = e["sha256"]
    require(set(digest)==set(range(first,end)) and
            (not verify or set(inspections)==set(digest)),"missing command records",str(prefix))
    return digest,inspections


def collect():
    require(all(os.environ.get(k)==v for k,v in THREADS.items()),"reader threads")
    require(not any(ROOT.rglob(".pending-*")) and not any(p.is_symlink() for p in ROOT.rglob("*"))
            and not any((ROOT/"logs").rglob("supervisor.status")),"unfinished or unsafe deposit")
    require({p.name for p in (ROOT/"main").iterdir()}==set(PLAN),"cell ledger")
    alljobs = {f"rmain-x164-{c}-{suffix}" for c in PLAN for suffix in "abcd"}
    require({p.name for p in (ROOT/"logs").iterdir()}==alljobs,"worker ledger")
    result = {}
    digests = []
    windows = 0
    for cell,(n,base,R,width,length,third) in PLAN.items():
        folder = ROOT/"main"/cell
        require({p.name for p in folder.iterdir()}=={f"{i:05d}.json.gz" for i in range(R//width)},
                "file manifest",cell)
        chunks = {}
        for block,suffix in enumerate("abcd"):
            job = f"rmain-x164-{cell}-{suffix}"
            logs = ROOT/"logs"/job
            env = contents(Path("runs")/f"wave-{job}.txt").decode().splitlines()
            require(env[0]==LIBRARY+" "+WORKER and env[3]=="8" and
                    "3.13.18 library src cleverly __init__.py" in env and
                    all(k+" "+v in env for k,v in {**THREADS,**STAMP["packages"]}.items()),"env",job)
            a,b = block*length,(block+1)*length
            expected_logs = set()
            for first in range(a,b,100):
                end = min(first+100,b)
                windows += 1
                published,_ = commands(logs,cell,first,end,False)
                verified,inspections = commands(logs,cell,first,end,True)
                require(published==verified,"hash ledger mismatch",job,first)
                for suffix2,ext in product(("","-verify"),("log","status","stderr")):
                    expected_logs.add(f"{cell}-{first}{suffix2}.{ext}")
                for j in range(first,end):
                    packed = contents(folder/f"{j:05d}.json.gz")
                    require(j not in chunks and sha256(packed).hexdigest()==published[j],"chunk digest",job,j)
                    raw = gzip.decompress(packed)
                    doc = json.loads(raw,object_pairs_hook=pairs)
                    meta = dict(STAMP,cell=cell,base=base,R=R,chunk=j,start=j*width,stop=(j+1)*width)
                    require(canonical(doc)==raw and set(doc)=={"meta","rows"} and doc["meta"]==meta,
                            "metadata",job,j)
                    identities = product(range(base+j*width,base+(j+1)*width),ROUTES,("auto","old",third))
                    for r,(seed,(method,folds),arm) in zip(doc["rows"],identities,strict=True):
                        require((r["kind"],r["row"],r["law"],r["n"],r["seed"],r["method"],r["folds"],r["arm"])
                                ==("attempt","X164","a1",n,seed,method,folds,arm),"attempt ID",job,j)
                    digests.append((job,j,published[j]))
                    chunks[j] = (doc["rows"],inspections[j])
            require({p.name for p in logs.iterdir() if p.name!="inflight"}==expected_logs,"extra/missing log",job)
            emit("worker",job=job,first=a,stop=b,frames=length*width,attempts=12*length*width)
        require(set(chunks)==set(range(R//width)),"global manifest",cell)
        result[cell] = chunks
    require(len(digests)==1800 and windows==20,"worker window count")
    emit("manifest",jobs=8,commands=40,chunks=1800,frames=3800,attempts=45600,worker=WORKER,
         library=LIBRARY,pilot=PILOT,ordered_digest=sha256(canonical(digests)).hexdigest())
    return result


def audit(cell,chunks):
    n,base,R,width,length,third = PLAN[cell]
    rates = dict(auto=min(.01,5/(math.sqrt(n)*math.log(n))),old=.01,small=1e-6)
    rates["explicit"] = rates["auto"]
    series = defaultdict(list)
    issues = defaultdict(list)
    total = Counter()
    followers = {}
    reasons = Counter()
    mutation = Counter()
    for j,(rows,report) in chunks.items():
        flags,triggers = Counter(),Counter()
        refs = {}
        for r in rows:
            seed,method,fold,arm = (r[k] for k in ("seed","method","folds","arm"))
            ident = (seed,method,fold,arm)
            series[method,fold,arm].append(r)
            require(set(r["followers"])=={"never","always"} and
                    followers.setdefault(seed,r["followers"])==r["followers"],"followers",ident)
            require(set(r["warnings"])==set(r["messages"]) and
                    all(v>0 and r["messages"][k] for k,v in r["warnings"].items()) and
                    r["seconds"]>0 and r["rss_kib"]>0,"warnings/resources",ident)
            if "refusal" in r:
                require("estimates" not in r and r["refusal"] and r["message"],"invalid refusal",ident)
                flags["review refusal"]+=1
                issues["refusal"].append((*ident,r["refusal"],r["message"]))
                continue
            require(set(r["estimates"])==set(TRUTH) and set(r["clipping"])=={"never","always"}
                    and r["resolved"][1]==1 and abs(r["resolved"][0]-rates[arm])<1e-15,"bounds",ident)
            clips = r["clipping"]
            for c in clips.values():
                require(0<=c["max_share"]<=1 and 0<c["min_raw"]<=1 and 0<c["min_bounded"]<=1,
                        "prefix fields",ident)
                if abs(c["min_bounded"]-max(c["min_raw"],rates[arm]))>1e-14:
                    issues["prefix bound"].append(ident)
            if arm=="small" and any(c["max_share"]>0 for c in clips.values()):
                flags["small bound clips"]+=1
                issues["small clipping"].append(ident)
            blocked = {}
            for name in TRUTH:
                e = r["estimates"][name]
                se,lo,hi = e["plugin"]
                require(se>0 and lo<hi and math.isfinite(e["psi"]) and e["variance_rel_sd"]>=0
                        and type(e["issued"]) is bool and e["status"] and e["reason"]
                        and e["label"] in ("supported","experimental"),"invalid return",ident,name)
                reasons[(method,fold,e["label"],e["row"],e["reason"])]+=1
                if e["label"]!="experimental":
                    flags["review label"]+=1
                    issues["unexpected label"].append((*ident,name))
                if not lo<=e["psi"]<=hi or e["scale"]!=("mover" if name=="contrast" else "range_logit"):
                    issues["center or scale"].append((*ident,name))
                levels = ("always","never") if name=="contrast" else (name,)
                t1 = max(clips[k]["max_share"] for k in levels)>.05
                t2 = (arm=="auto" and e["variance_rel_sd"]>.125 and
                      min(clips[k]["min_bounded"] for k in levels)<.01)
                inherited = name=="contrast" and any(blocked.values())
                why = "T1" if t1 else "T2" if t2 else "inherited" if inherited else "clear"
                blocked[name] = why!="clear"
                triggers[why]+=1
                expected = "truncated_cumulative_plugin" if blocked[name] else "influence_curve"
                if e["issued"]==blocked[name] or expected!=e["status"]:
                    flags["review status"]+=1
                    issues["status"].append((*ident,name,why,e["status"]))
                if not e["issued"]:
                    mutation["diagnostic as issued"]+=1
                    if "PositivityWarning" not in r["warnings"]:
                        flags["missing warning"]+=1
                        issues["missing warning"].append((*ident,name))
                pair = seed,method,fold,name
                if arm=="auto":
                    refs[pair] = (r["resolved"],e,why)
                elif arm=="explicit":
                    if pair not in refs:
                        flags["unpaired twin"]+=1
                        continue
                    bounds,old,trigger = refs[pair]
                    if (bounds,old["psi"],old["plugin"])!=(r["resolved"],e["psi"],e["plugin"]):
                        flags["identity mismatch"]+=1
                        issues["numeric twin"].append((*ident,name))
                    if old["issued"]!=e["issued"]:
                        triggers["twin changes issuance"]+=1
                        mutation[trigger+" issuance change"]+=1
                        if not e["issued"] or trigger not in ("T2","inherited"):
                            flags["unexpected twin change"]+=1
                            issues["twin issuance"].append((*ident,name,trigger))
                e["trigger"] = why
        require(report==dict(event="inspection",cell=cell,chunk=j,flags=flags,triggers=triggers),
                "inspection disagreement",cell,j)
        total.update(triggers)
    require(len(followers)==R and len(series)==12 and
            all([r["seed"] for r in seq]==list(range(base,base+R)) for seq in series.values()),
            "paired order",cell)
    if not mutation["diagnostic as issued"]:
        issues["no withheld witness"].append(cell)
    if cell=="twin" and not mutation["T2 issuance change"]:
        issues["no T2 witness"].append(cell)
    history = {}
    for name in ("always","never"):
        group = [s[name] for s in followers.values()]
        require(all(0<g["n"]<=n and g["max_weight"]>=1 and 0<=g["below01"]<=1 for g in group),
                "follower diagnostics",cell,name)
        history[name] = {k:[min(v),float(np.median(v)),max(v)]
                         for k in ("n","max_weight","below01") for v in [[g[k] for g in group]]}
    emit("inventory",cell=cell,reasons=[[*k,v] for k,v in reasons.items()],triggers=total,
         controls=mutation,holds={k:len(v) for k,v in issues.items()},followers_min_median_max=history)
    for why,ids in issues.items():
        emit("review",cell=cell,reason=why,count=len(ids),examples=ids[:20])
    return series, list(issues)


def rate(k,n):
    k,n = int(k),int(n)
    require(0<=k<=n,"rate bounds")
    if n==0:
        return dict(k=0,n=0)
    q = k/n
    return dict(k=k,n=n,q=q,mcse=math.sqrt(q*(1-q)/n),
                cp95=[float(beta.ppf(.025,k,n-k+1)) if k else 0.,
                      float(beta.ppf(.975,k+1,n-k)) if k<n else 1.])


@lru_cache(maxsize=None)
def cutoff(m):
    require(m>=500,"coverage minimum")
    h = int(binom.ppf(.0002,m,.95))
    if binom.cdf(h,m,.95)>.0002:
        h -= 1
    require(binom.cdf(h,m,.95)<=.0002<binom.cdf(h+1,m,.95),"cutoff")
    return h


def screen(m,hits):
    h = cutoff(m)
    return dict(h=h,signal=hits<=h,near=400*(hits-h)**2<=19*m)


def masks(rows, target):
    estimates = [r.get("estimates",{}).get(target) for r in rows]
    returned = np.array([e is not None for e in estimates])
    issued = np.array([bool(e and e["issued"]) for e in estimates])
    supported = np.array([bool(e and e["label"]=="supported") for e in estimates])
    warned = np.array([bool(r["warnings"]) for r in rows])
    groups = {"plugin":returned,"issued":issued,"supported_issued":issued&supported,
              "experimental_issued":issued&~supported,"withheld_plugin":returned&~issued}
    for name,mask in list(groups.items()):
        groups[name+"/any_warning"] = mask&warned
        groups[name+"/quiet"] = mask&~warned
        for label in sorted({"PositivityWarning"}.union(*(r["warnings"] for r in rows))):
            present = np.array([label in r["warnings"] for r in rows])
            groups[name+"/with_"+label] = mask&present
            groups[name+"/without_"+label] = mask&~present
    return estimates,groups


def weights(rng,n,size):
    draws = rng.integers(0,n,size=(size,n))
    draws += (np.arange(size)*n)[:,None]
    return np.bincount(draws.ravel(),minlength=size*n).reshape(size,n).astype(float)


def interval(value,draws):
    good = np.isfinite(draws)
    out = dict(value=float(value),undefined=int((~good).sum()))
    if good.all():
        out.update(mcse=float(draws.std(ddof=1)),percentile99=np.quantile(draws,[.005,.995]).tolist())
    return out


def controls():
    require([cutoff(m) for m in (500,1600,3200)]==[455,1486,2994],"reference cutoffs")
    for m in (500,1600,3200,4000):
        h = cutoff(m)
        require(screen(m,h)["near"] and screen(m,h+1)["near"] and screen(m,h)["signal"]
                and not screen(m,h+1)["signal"] and not screen(m,m)["near"],"decision edges")
    # An excluded attempt must not leak into the masked sums when drawn twice.
    rng = np.random.default_rng(812165)
    ix = rng.integers(0,5,size=(7,5))
    w = weights(np.random.default_rng(812165),5,7)
    matrix = np.array([[1,2,4,3],[0,0,0,0],[1,-1,1,5],[0,0,0,0],[1,-1,1,2]])
    require(np.array_equal(w@matrix,matrix[ix].sum(axis=1)) and (w@matrix)[:,0].min()<5,
            "resampling counts")
    require(rate(0,500)["cp95"][0]==0 and rate(500,500)["cp95"][1]==1,"exact limits")


def resampling(cell):
    _,base,R,*_ = PLAN[cell]
    rng = np.random.default_rng(base+2_000_000)
    w = np.empty((B,R))
    for i in range(0,B,100):
        w[i:i+100] = weights(rng,R,100)
    require(np.all(w.sum(axis=1)==R),"resample count",cell)
    emit("bootstrap",cell=cell,draws=B,frames=R,seed=base+2_000_000)
    return w


def flow(route,arm,rows):
    target = route["target"]
    estimates,groups = masks(rows,target)
    n = len(rows)
    states,labels,triggers,warnings = Counter(),Counter(),Counter(),defaultdict(Counter)
    refused = Counter()
    for e,r in zip(estimates,rows):
        if e is None:
            state = "refused"
            refused[r["refusal"],r["message"]]+=1
        else:
            state = e["label"]+("/issued" if e["issued"] else "/withheld")
            triggers[e["trigger"]]+=1
            labels[e["status"]]+=1
        states[state]+=1
        warnings[state].update(r["warnings"])
    emit("flow",**route,arm=arm,attempts=n,crashes=0,states=states,statuses=labels,
         triggers=triggers,warning_events=warnings,refusal_details=[[*k,v] for k,v in refused.items()],
         refused=rate(states.get("refused",0),n),returned=rate(n-states.get("refused",0),n),
         frequencies={k:rate(mask.sum(),n) for k,mask in groups.items()})
    if route["cell"]=="q05" and route["method"]=="LTMLE" and route["folds"]==5:
        emit("fidelity",**route,arm=arm,attempts=400,counts={k:int(v[:400].sum()) for k,v in groups.items()})
    data = np.array([[e["psi"],*e["plugin"]] if e else [TRUTH[target],0,0,0] for e in estimates])
    return data,groups


def diff(x,y):
    d = x.astype(float)-y
    return dict(change=float(d.mean()),mcse=float(d.std(ddof=1)/math.sqrt(len(d))))


def issuance(route,groups):
    # Explicit minus auto on every frame. Also distinguish losses through refusals.
    a,b = groups["auto"],groups["explicit"]
    x,y = b["issued"],a["issued"]
    both = a["plugin"]&b["plugin"]
    n = len(x)
    common = int(both.sum())
    emit("twin_issuance",**route,all_attempts=n,explicit_minus_auto=diff(x,y),
         both_issued=rate((x&y).sum(),n),neither_issued=rate((~x&~y).sum(),n),
         explicit_only=rate((x&~y).sum(),n),auto_only=rate((y&~x).sum(),n),
         both_returned=rate(common,n),
         paired_returned_change=diff(x[both],y[both]) if common>=2 else None)


def summary_vectors(data,mask,t,sums):
    psi,se,lo,hi = data[mask].T
    x = psi-t
    m = len(x)
    std = float(x.std(ddof=1))
    require(std>0 and math.isfinite(std),"zero empirical spread")
    hits = (lo<=t)&(t<=hi)
    shortened = ((lo+psi)/2<=t)&(t<=(hi+psi)/2)
    count,total,squares,reported = sums.T
    with np.errstate(divide="ignore",invalid="ignore"):
        var = (squares-total**2/count)/(count-1)
        valid = (count>=2)&(var>0)
        sd = np.r_[std,np.where(valid,np.sqrt(var),np.nan)]
        bias = np.r_[x.mean(),np.where(valid,x.mean()+total/count,np.nan)]
        mean_se = np.r_[se.mean(),np.where(valid,reported/count,np.nan)]
        correction = np.r_[(m-1)/m,(count-1)/count]
        shifted = bias+std/2
        ratio,z = mean_se/sd,bias/sd
        rmse = np.sqrt(sd**2*correction+bias**2)
        shift_rms = np.sqrt(sd**2*correction+shifted**2)
        vectors = dict(ratio=ratio,standardized_bias=z,rmse=rmse,
                       half_ratio=ratio/2,shifted_z=shifted/sd,shifted_rmse=shift_rms,
                       half_ratio_change=-ratio/2,shifted_z_change=shifted/sd-z,
                       shifted_rmse_change=shift_rms-rmse)
    stats = {k:interval(v[0],v[1:]) for k,v in vectors.items()}
    defined = all(not x["undefined"] for x in stats.values())
    h = cutoff(m)
    mutated = int(shortened.sum())
    checks = dict(defined=defined,half_coverage_hits_le_h=mutated<=h,
                  half_se_upper_lt_093=defined and stats["half_ratio"]["percentile99"][1]<.93,
                  shifted_z_outside=abs(stats["shifted_z"]["value"])>.1,
                  shifted_limits_outside=defined and (
                    stats["shifted_z"]["percentile99"][0]>.1 or stats["shifted_z"]["percentile99"][1]<-.1),
                  shifted_rmse_greater=bool(shift_rms[0]>rmse[0]))
    metrics = dict(coverage=rate(hits.sum(),m),sd=std,bias=float(x.mean()),
                   bias_mcse=std/math.sqrt(m),mean_se=float(se.mean()),
                   half_coverage=rate(mutated,m),half_minus_original=diff(shortened,hits),
                   bootstrap=stats,control_h=h,controls=checks,controls_pass=all(checks.values()))
    return hits,vectors,metrics


def historical(metrics):
    def band(limits,lo,hi):
        if limits is None:
            return "undefined"
        if limits[0]>=lo and limits[1]<=hi:
            return "inside"
        if limits[1]<lo or limits[0]>hi:
            return "outside"
        return "unresolved"
    b = metrics["bootstrap"]
    return dict(coverage_ge_0935=band(metrics["coverage"]["cp95"],.935,1.),
                ratio_093_107=band(b["ratio"].get("percentile99"),.93,1.07),
                signed_bias_pm_010=band(b["standardized_bias"].get("percentile99"),-.1,.1))


def paired(route,lhs,rhs,names,m,left,right):
    h1,v1,out1 = left
    h2,v2,out2 = right
    cov = diff(h1,h2)
    def delta(x):
        return interval(x[0],x[1:])
    scores = {name:delta(v1[name]-v2[name]) for name in ("ratio","standardized_bias","rmse")}
    checks = {}
    if lhs=="auto":
        mutation = delta(2*v1["rmse"]-v2["rmse"])
        scores["double_auto_rmse_minus_comparator"] = mutation
        checks["double_auto_deterioration"] = (not mutation["undefined"] and
                                               mutation["value"]>2*mutation["mcse"])
    if route["cell"]=="twin" and (lhs,rhs)==("auto","old"):
        s = scores["rmse"]
        checks["coverage_decline_gt_2mcse"] = cov["change"]< -2*cov["mcse"]
        checks["rmse_increase_gt_2mcse"] = None if s["undefined"] else s["value"]>2*s["mcse"]
    if ((lhs,rhs)==("old","small") and route["target"]=="never" and "plugin" in names):
        s = scores["ratio"]
        checks["old_ratio_deficit_gt_2mcse"] = not s["undefined"] and s["value"]< -2*s["mcse"]
    emit("paired",**route,first=lhs,second=rhs,common=names,m=m,
         first_coverage=out1["coverage"],second_coverage=out2["coverage"],
         first_minus_second=cov,paired_bootstrap=scores,checks=checks,
         component_controls=out1["controls_pass"] and out2["controls_pass"])
    return checks


def compare(route,series,w,issues):
    cell,method,fold,target = (route[k] for k in ("cell","method","folds","target"))
    arms = ("auto","old",PLAN[cell][-1])
    t = TRUTH[target]
    data,maps = {},{}
    jobs = defaultdict(list)
    for arm in arms:
        data[arm],maps[arm] = flow(route,arm,series[method,fold,arm])
        for g,mask in maps[arm].items():
            jobs[(arm,mask.tobytes())].append(g)
    if cell=="twin":
        issuance(route,maps)
    pairs_to_run = defaultdict(list)
    for a,b in combinations(arms,2):
        for g in ("plugin","issued","experimental_issued","supported_issued"):
            mask = (maps[a][g]&maps[b][g]).tobytes()
            pairs_to_run[a,b,mask].append(g)
            for x,y in ((a,b),(b,a)):
                jobs[x,mask].append("common_with_"+y+"/"+g)
    eligible,design = [],[]
    for (arm,raw),names in jobs.items():
        mask = np.frombuffer(raw,dtype=bool)
        m = int(mask.sum())
        if m<500:
            emit("insufficient",**route,arm=arm,subsets=names,m=m,missing=500-m)
            continue
        psi,se,_,_ = data[arm].T
        centered = np.where(mask,psi-t-(psi[mask]-t).mean(),0.)
        design.append(np.column_stack((mask,centered,centered**2,mask*se)))
        eligible.append((arm,raw))
    results = {}
    failures = []
    review = []
    if design:
        sums = (w@np.concatenate(design,axis=1)).reshape(B,len(design),4)
        for i,(arm,raw) in enumerate(eligible):
            mask = np.frombuffer(raw,dtype=bool)
            m = int(mask.sum())
            names = jobs[arm,raw]
            result = summary_vectors(data[arm],mask,t,sums[:,i,:])
            results[arm,raw] = result
            metrics = result[-1]
            original = (historical(metrics) if cell=="q05" and target!="always"
                        and any(g in names for g in ("plugin","issued")) else None)
            decision = None
            if cell=="twin" and target!="always" and "supported_issued" in names:
                decision = screen(m,metrics["coverage"]["k"])
                decision.update(hold_for_label_review=True,arm=arm,**route)
                review.append(decision)
            if not metrics["controls_pass"]:
                failures.append([arm,names])
            emit("performance",**route,arm=arm,subsets=names,m=m,**metrics,
                 descriptive_repair=original,supported_screen_only=decision,
                 inconclusive_for_clearance=bool(issues or m<1600 or not metrics["controls_pass"]
                                                or "supported_issued" not in names))
    bound = None
    for (a,b,raw),names in pairs_to_run.items():
        m = int(np.frombuffer(raw,dtype=bool).sum())
        if m<500:
            emit("insufficient_pair",**route,first=a,second=b,common=names,m=m,missing=500-m)
            continue
        checks = paired(route,a,b,names,m,results[a,raw],results[b,raw])
        if checks.get("double_auto_deterioration") is False:
            failures.append([a,b,"double_auto",names])
        if "old_ratio_deficit_gt_2mcse" in checks:
            bound = checks["old_ratio_deficit_gt_2mcse"]
    return review,failures,bound


def self_check():
    controls()
    for name,a in (("always",1),("never",0)):
        require(abs(reference(a,.9)-TRUTH[name])<1e-11,"independent truth",name)
    require(abs(TRUTH["always"]-TRUTH["never"]-TRUTH["contrast"])<1e-13 and
            abs(reference(0,0)-.4422038787169275)<1e-11 and
            abs(reference(0,0)-TRUTH["never"])>.01,"contrast/deleted-lag check")
    # Deterministic equal-weight copies only. This tests sign and denominator bookkeeping.
    x = np.tile([-1.,1.],250)
    data = np.column_stack((x,np.ones(500),x-1.5,x+1.5))
    good,vectors,metrics = summary_vectors(data,np.ones(500,bool),0.,
                                           np.tile([500.,0.,500.,500.],(4,1)))
    require(good.all() and metrics["half_coverage"]["k"]==0 and metrics["controls_pass"]
            and np.allclose(vectors["rmse"],1.) and
            abs(vectors["ratio"][0]-math.sqrt(499/500))<1e-13,"mutation arithmetic")


def main():
    require(len(sys.argv)==1,"no arguments")
    self_check()
    chunks = collect()
    checked = {cell:audit(cell,packets) for cell,packets in chunks.items()}
    screens,failures,bound_checks = [],[],[]
    for cell,(series,issues) in checked.items():
        w = resampling(cell)
        for method,fold in ROUTES:
            for name in TRUTH:
                route = dict(cell=cell,method=method,folds=fold,target=name)
                review,failed,bound = compare(route,series,w,issues)
                screens.extend(review)
                if failed:
                    failures.append(dict(route,mask_count=len(failed),examples=failed[:5]))
                if cell=="q05" and name=="never":
                    def clipped(arm):
                        return sum(r["clipping"]["never"]["max_share"]>0
                                   for r in series[method,fold,arm] if "clipping" in r)
                    active,small = clipped("old"),clipped("small")
                    bound_checks.append(dict(route,old_clipped=active,small_clipped=small,
                                             old_ratio_deficit_gt_2mcse=bound,
                                             necessary_checks_met=bool(bound and active and
                                                                      not small and not issues)))
        del w
    near = [s for s in screens if s["near"]]
    emit("complete",attempts=45600,frames=3800,inventory_holds={c:v[1] for c,v in checked.items()},
         control_reviews=failures,bound_checks=bound_checks,supported_screens=screens,
         near_for_review=near,reviewed_4R_if_required=(
             dict(R=12000,data_and_fit_seed=35300000,bootstrap_seed=37300000) if near else None),
         primary_verdict="none: experimental diagnostic assignment",confirmation_authorized=False)


if __name__=="__main__":
    main()
