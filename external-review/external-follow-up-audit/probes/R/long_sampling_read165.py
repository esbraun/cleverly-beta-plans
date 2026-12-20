"""Independent X165-only main inventory and readout. No estimator or runner imports."""
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import sys

import numpy as np
from scipy.stats import beta, binom, binomtest

ROOT = Path("runs/R-long-x165")
LOGS = ROOT/"logs/rmain-x165-a"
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
    "briefs/R-long-sampling-x165.md":"4a92bbc46d632c67b3c3ae03a97de8354dbbe8b7",
    "briefs/R_worker.py":"30cf0c159ebbf14bbe2dd87016a85906d493ea00",
    "briefs/short.sh":"935ec31d4274a4f0b1b403f1858eba32b2a756ac",
    "probes/R/long_sampling.py":"bfb42743442f0d096e0ca3a26e24571dd2324cf3",
    "probes/R/long_sampling_main.py":"30f731b1609f6683ad0bea6370a22559ad84b422",
    "probes/R/long_sampling_transport.py":"0bbe7bff1501d0a41062692991abb1345b19de09",
    "probes/R/long_sampling_worker.py":"ebc66853b593c8a4e04ab70758009ce3e0c11d38",
    "runs/R-long-sampling/check.jsonl":"21f85ad76e2a8e7a5fb510f8dacdac7417afae7c",
    "runs/R-long-sampling/pilot.jsonl":"c0ec20fc216317597d6fce2f46b13d9150579557",
})
SETS = dict(weak=(500,200),tail=(30700000,4000),milder=(30800000,4000),dense=(30900000,2000))
TRUTH = {"blip[A1:1:intercept]":2., "blip[A2:1:A1]":.7,
         "blip[A2:1:intercept]":.5, "ate_regimen[a vs n]":3.2}
B = 10_000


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


def law():
    # Independent normal integral with separate paneling and binomial survival.
    v,q = np.polynomial.legendre.leggauss(32)
    w = np.concatenate([v/2 + j + .5 for j in range(-11,11)])
    a = np.tile(q/2,22)*np.exp(-w*w/2)/math.sqrt(2*math.pi)
    p = float((a/(1+np.exp(-w))) @ (1/(1+np.exp(6.4+.5*(w[:,None]+w[None,:]+1)))) @ a)
    tail = float(binom.sf(5,2000,p))
    six = float(binom.pmf(6,2000,p)/tail)
    require(abs(p-.0005141505829491666)<1e-14 and abs(tail-.0006824922756304417)<1e-12
            and abs(six-.8563893690865031)<1e-11, "law check")
    for w,u,v in ((0,0,0),(-1,2,-.7),(2,-.5,1)):
        f = lambda x,y: w+(w+x+u)+x+(.5+.7*x)*y+v
        truth = (f(1,0)-f(0,0),f(1,1)-f(1,0)-f(0,1)+f(0,0),f(0,1)-f(0,0),f(1,1)-f(0,0))
        require(all(abs(t-z)<1e-13 for t,z in zip(TRUTH.values(),truth)), "potential outcomes")
    return p,tail,six


def log_records(cell, suffix, masses):
    path = LOGS/(cell+"-"+suffix)
    require(contents(path.with_suffix(".status")).strip()==b"0" and
            not contents(path.with_suffix(".stderr")), "command failure or stderr", str(path))
    name = path.with_suffix(".jsonl" if suffix=="summary" else ".log")
    rows = [json.loads(line,object_pairs_hook=pairs) for line in contents(name).splitlines()]
    end = SETS[cell][1]//50
    require(rows[-1]==dict(event="complete",cell=cell,first=0,end=end),"completion",str(path))
    start = rows[0]
    truth = start["truth"]
    require(start==dict(event="start",cell=cell,stamp=STAMP,first=0,end=end,truth=truth),
            "worker stamp",str(path))
    p,tail,six = masses
    require(truth["kind"]=="truth" and set(truth["x165"])==set(TRUTH)
            and all(abs(truth["x165"][k]-t)<1e-13 for k,t in TRUTH.items())
            and abs(truth["rare"]-p)<1e-14 and abs(truth["rare_check"]-p)<1e-14
            and abs(truth["prob_eligible_upper"]-tail)<1e-12
            and abs(truth["conditional_k6"]-six)<1e-11,"worker truth",str(path))
    return rows[1:-1]


def collect(masses):
    env = contents(Path("runs/wave-rmain-x165-a.txt")).decode().splitlines()
    require(env[0]==LIBRARY+" "+WORKER and "3.13.18 library src cleverly __init__.py" in env
            and all(k+" "+v in env for k,v in {**THREADS,**STAMP["packages"]}.items())
            and all(os.environ.get(k)==v for k,v in THREADS.items()), "environment")
    require(not any(ROOT.rglob(".pending-*")) and not (LOGS/"supervisor.status").exists()
            and not any(p.is_symlink() for p in ROOT.rglob("*")), "pending, symlink or failed worker")
    require({p.name for p in (ROOT/"main").iterdir()}==set(SETS), "cell tree")
    outputs, summaries = {}, {}
    digests = []
    for cell,(base,n) in SETS.items():
        folder = ROOT/"main"/cell
        ids = range(n//50)
        require({p.name for p in folder.iterdir()}=={f"{i:05d}.json.gz" for i in ids},
                "chunk manifest",cell)
        ledgers = []
        for suffix,event in (("0","published"),("0-verify","verify")):
            ledger = log_records(cell,suffix,masses)
            require(all(r["event"]==event and r["attempts"]==50 for r in ledger) and
                    sorted(r["chunk"] for r in ledger)==list(ids),"log manifest",cell,event)
            ledgers.append({r["chunk"]:r["sha256"] for r in ledger})
        summaries[cell] = log_records(cell,"summary",masses)
        rows = []
        for j in ids:
            packet = contents(folder/f"{j:05d}.json.gz")
            digest = sha256(packet).hexdigest()
            require(ledgers[0][j]==digest==ledgers[1][j],"chunk hash",cell,j)
            digests.append((cell,j,digest))
            raw = gzip.decompress(packet)
            doc = json.loads(raw,object_pairs_hook=pairs)
            meta = dict(STAMP,cell=cell,base=base,R=n,chunk=j,start=50*j,stop=50*j+50)
            require(canonical(doc)==raw and set(doc)=={"meta","rows"} and doc["meta"]==meta
                    and len(doc["rows"])==50,"canonical chunk/metadata",cell,j)
            for r in doc["rows"]:
                i = len(rows)
                s = base+i
                require((r["row"],r["kind"],r["case"],r["n"],r["seed"],r["fit_seed"])==
                        ("X165","attempt",cell,2000,s,i if cell=="weak" else s+1000000),
                        "attempt identity",cell,i)
                rows.append(r)
        outputs[cell] = rows
    require(len(digests)==204 and sum(map(len,outputs.values()))==10200,"global manifest")
    emit("manifest",worker=WORKER,pilot=PILOT,library=LIBRARY,chunks=204,attempts=10200,
         ordered_digest=sha256(canonical(digests)).hexdigest(),commands=12)
    return outputs,summaries


def rate(k,n):
    k,n = int(k),int(n)
    require(0<=k<=n,"rate bounds")
    if n==0:
        return dict(k=0,n=0)
    q = k/n
    return dict(k=k,n=n,q=q,mcse=math.sqrt(q*(1-q)/n),
                cp95=[float(beta.ppf(.025,k,n-k+1)) if k else 0.,
                      float(beta.ppf(.975,k+1,n-k)) if k<n else 1.])


def scaled(k,n,multiplier):
    r = rate(k,n)
    return dict(conditional=r,mass=multiplier,unconditional_q=multiplier*r["q"],
                unconditional_mcse=multiplier*r["mcse"],
                unconditional_cp95=[v*multiplier for v in r["cp95"]])


def sample_gate(rows,reported,six):
    counts = Counter(r["k"] for r in rows)
    n = len(rows)
    below = sum(v for k,v in counts.items() if k<6)
    # Independent probability ordering for the exact two-sided test.
    def test(k):
        mass = binom.pmf(np.arange(n+1),n,six)
        return min(1.,float(mass[mass<=mass[k]*(1+1e-7)].sum()))
    actual, stuck = test(counts[6]),test(n)
    require(abs(actual-binomtest(counts[6],n,six).pvalue)<1e-9 and
            reported["event"]=="sampler" and reported["cell"]=="tail" and
            reported["total"]==n and reported["six"]==counts[6] and reported["below_six"]==below
            and abs(reported["expected"]-six)<1e-11 and abs(reported["exact_p"]-actual)<1e-8
            and abs(reported["stuck_p"]-stuck)<1e-8,"sampler disagreement")
    ok = actual>.001 and stuck<=.001 and below==0
    emit("sampler",expected=six,six=rate(counts[6],n),below_six=below,
         exact_p=actual,stuck_p=stuck,passed=ok)
    return ok


def inventory(cell,rows,reports,sample_ok):
    n = len(rows)
    states = {k:Counter() for k in TRUTH}
    refusals,flags,warnings = Counter(),Counter(),Counter()
    details = defaultdict(list)
    reasons = Counter()
    by_issue = {k:defaultdict(Counter) for k in TRUTH}
    review = defaultdict(list)
    k_hist = Counter()
    for r in rows:
        seed = r["seed"]
        c = r["counts"]
        require(len(c)==4 and all(type(x) is int and x>=0 for x in c) and sum(c)==2000
                and r["k"]==c[2],"cell counts",cell,seed)
        k_hist[r["k"]]+=1
        pairs = (c[:2],c[2:],[sum(c[:2]),sum(c[2:])])
        info = min(a*b/(a+b) if a+b else 0 for a,b in pairs)
        require(abs(r["information"]-info)<1e-12 and r["seconds"]>0 and r["rss_kib"]>0,
                "independent cell information or resources",cell,seed)
        require(set(r["messages"])==set(r["warnings"]) and
                all(type(v) is int and v>0 and r["messages"][k].strip()
                    for k,v in r["warnings"].items()),"warning records",cell,seed)
        warnings.update(r["warnings"])
        if "refusal" in r:
            msg = r["message"]
            require(r["refusal"] and msg and "estimates" not in r,"ambiguous refusal",cell,seed)
            if (info<5 and r["refusal"]=="DataError" and "node 2 (A2)" in msg and "A1" in msg
                    and ("not identified" if not r["k"] else "too weakly identified") in msg):
                tag = "missing" if not r["k"] else "floor"
            else:
                tag = r["refusal"]
                flags["review refusal"]+=1
                review["unclassified refusal"].append(seed)
            refusals[tag]+=1
            details[(r["refusal"],msg)].append(seed)
            for name in TRUTH:
                by_issue[name]["refused"].update(r["warnings"].keys())
            continue
        if info<5 or r["k"]<6:
            flags["below floor accepted"]+=1
            review["below floor"].append(seed)
        require(set(r["estimates"])==set(TRUTH),"target set",cell,seed)
        for name,e in r["estimates"].items():
            se,lo,hi = e["plugin"]
            require(se>0 and lo<hi and math.isfinite(e["psi"]) and e["variance_rel_sd"]>=0
                    and type(e["issued"]) is bool and e["status"] and e["reason"]
                    and e["label"] in {"experimental","supported"},"invalid return",cell,seed,name)
            status = e["label"]+"/"+e["status"]+("/issued" if e["issued"] else "/withheld")
            states[name][status]+=1
            reasons[(status,e["row"],e["reason"])]+=1
            by_issue[name][status].update(r["warnings"].keys())
            if not (e["label"]=="supported" and e["row"]=="G42.two_nodes" and
                    e["status"]=="influence_curve" and e["issued"]):
                flags["review reporting"]+=1
                review[name+" reporting"].append(seed)
            if e["scale"]!="skew_t" or not lo<=e["psi"]<=hi or (
                    e["label"]=="supported" and (not e["row"] or e["row"] not in e["reason"])):
                review[name+" scale/center/reason"].append(seed)
    holds = ["tail sampler"] if cell=="tail" and not sample_ok else []
    require(len(reports)==1+(cell=="tail") and reports[-1]==dict(event="inventory",cell=cell,
            total=n,refusals=refusals,states=states,warning_events=warnings,flags=flags,holds=holds,
            review_required=bool(holds or flags),performance="deferred until global reconciliation"),
            "worker inventory mismatch",cell)
    emit("inventory",cell=cell,n=n,crashed=0,returned=n-sum(refusals.values()),refusals=refusals,
         details=[dict(error=k[0],message=k[1],seeds=v) for k,v in details.items()],
         states=states,reasons=[[*k,v] for k,v in reasons.items()],warning_events=warnings,
         warning_attempts_by_state=by_issue,review=review,holds=holds,minority_counts=k_hist)
    return list(review)+holds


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


def prepare(cell,rows,tail,valid_tail):
    # Identical masks share arithmetic only. Keep distinct reporting roles.
    jobs = []
    for target,truth in TRUTH.items():
        estimates,groups = masks(rows,target)
        n = len(rows)
        tallies = {name:int(mask.sum()) for name,mask in groups.items()}
        scale = {}
        if cell=="tail" and valid_tail:
            for g in ("plugin","issued","supported_issued","experimental_issued"):
                scale[g] = scaled(tallies[g],n,tail)
        emit("flow",cell=cell,target=target,attempted=n,crashes=0,
             refused=rate(n-tallies["plugin"],n),returned=rate(tallies["plugin"],n),
             frequency={g:rate(m,n) for g,m in tallies.items()},population=scale,
             historical_only=cell=="weak")
        if cell=="weak":
            continue
        data = np.array([[e["psi"],*e["plugin"]] if e else [truth,0.,truth,truth] for e in estimates])
        psi,se,lo,hi = data.T
        shared = {}
        for g,mask in groups.items():
            shared.setdefault(mask.tobytes(),[]).append(g)
        for names in shared.values():
            mask = groups[names[0]]
            m = tallies[names[0]]
            primary = cell in ("tail","milder") and "supported_issued" in names
            info = dict(cell=cell,target=target,subsets=names,m=m,missing=max(0,500-m),
                        primary_subset="supported_issued" if primary else None)
            if m<500:
                emit("insufficient",**info)
                continue
            x = (psi-truth)[mask]
            s = float(x.std(ddof=1))
            require(math.isfinite(s) and s>0,"degenerate sample SD",cell,target,names)
            hit = (lo[mask]<=truth)&(truth<=hi[mask])
            shrunken = ((lo[mask]+psi[mask])/2<=truth)&(truth<=(hi[mask]+psi[mask])/2)
            hit_diff = shrunken.astype(float)-hit
            metrics = dict(coverage=rate(hit.sum(),m),half_width_coverage=rate(shrunken.sum(),m),
                           paired_coverage_change=float(hit_diff.mean()),
                           paired_coverage_mcse=float(hit_diff.std(ddof=1)/math.sqrt(m)),
                           sd=s,bias=float(x.mean()),bias_mcse=s/math.sqrt(m),
                           mean_se=float(se[mask].mean()))
            # Four sufficient sums for the selection mask, recomputed after resampling.
            centered = np.where(mask,psi-truth-x.mean(),0.)
            design = np.column_stack((mask,centered,centered**2,mask*se))
            jobs.append((info,metrics,design))
    return jobs


def weights(rng,n,size):
    draws = rng.integers(0,n,size=(size,n))
    draws += (np.arange(size)*n)[:,None]
    return np.bincount(draws.ravel(),minlength=size*n).reshape(size,n).astype(float)


def bootstrap(cell,jobs):
    base,n = SETS[cell]
    rng = np.random.default_rng(base+2_000_000)
    if not jobs:
        return None
    matrix = np.concatenate([job[2] for job in jobs],axis=1)
    require(matrix.shape==(n,4*len(jobs)),"bootstrap design")
    result = np.empty((B,len(jobs),4))
    for start in range(0,B,100):
        w = weights(rng,n,100)
        require(np.all(w.sum(axis=1)==n),"whole-attempt resampling")
        result[start:start+100] = (w@matrix).reshape(100,len(jobs),4)
    return result


def interval(value,draws):
    good = np.isfinite(draws)
    out = dict(value=float(value),undefined=int((~good).sum()))
    if good.all():
        out.update(mcse=float(draws.std(ddof=1)),percentile99=np.quantile(draws,[.005,.995]).tolist())
    return out


def describe(info,metric,sums,held):
    m = info["m"]
    original_sd = metric["sd"]
    original_bias = metric["bias"]
    # Point plus all bootstrap realizations. The common shift is frozen on the observed subset.
    count,total,second,reported = sums.T
    with np.errstate(divide="ignore",invalid="ignore"):
        sample_var = (second-total**2/count)/(count-1)
        ok = (count>=2)&(sample_var>0)
        sd = np.r_[original_sd,np.where(ok,np.sqrt(sample_var),np.nan)]
        bias = np.r_[original_bias,np.where(ok,original_bias+total/count,np.nan)]
        mean_se = np.r_[metric["mean_se"],np.where(ok,reported/count,np.nan)]
        correction = np.r_[(m-1)/m,(count-1)/count]
        shift = original_sd/2
        ratio,z = mean_se/sd,bias/sd
        rms = np.sqrt(correction*sd**2+bias**2)
        z_bad = (bias+shift)/sd
        rms_bad = np.sqrt(correction*sd**2+(bias+shift)**2)
    vectors = dict(se_ratio=ratio,standardized_bias=z,rmse=rms,half_se_ratio=ratio/2,
                   shifted_standardized_bias=z_bad,shifted_rmse=rms_bad,
                   paired_se_ratio_change=-ratio/2,paired_std_bias_change=z_bad-z,
                   paired_rmse_change=rms_bad-rms)
    stats = {name:interval(v[0],v[1:]) for name,v in vectors.items()}
    shortened = metric["half_width_coverage"]["k"]
    h = cutoff(m)
    defined = not any(r["undefined"] for r in stats.values())
    control = dict(defined=defined,half_width_hits_le_h=shortened<=h,
                   half_ratio_upper_lt_093=defined and stats["half_se_ratio"]["percentile99"][1]<.93,
                   shifted_bias_outside=bool(abs(z_bad[0])>.1),
                   shifted_interval_outside=defined and (
                       stats["shifted_standardized_bias"]["percentile99"][0]>.1 or
                       stats["shifted_standardized_bias"]["percentile99"][1]<-.1),
                   shifted_rmse_greater=bool(rms_bad[0]>rms[0]))
    passed = all(control.values())
    decision = None
    if info["primary_subset"]:
        decision = screen(m,metric["coverage"]["k"])
        decision.update(request_reviewed_4R=decision["near"],review_hold=held,
                        clearance_size_met=m>=1600)
        if held:
            status = "hold"
        elif decision["near"]:
            status = "confirmation required"
        elif decision["signal"]:
            status = "signal for review"
        elif not passed or m<1600:
            status = "inconclusive"
        else:
            status = "no alarm"
        decision["status"] = status
    emit("performance",**info,**metric,bootstrap=stats,control_h=h,controls=control,
         controls_pass=passed,reassurance_inconclusive=not passed or held or m<1600,
         primary_decision=decision)
    return decision,passed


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


def main():
    require(len(sys.argv)==1,"no arguments")
    controls()
    masses = law()
    cells,logs = collect(masses)
    # No eligibility selection or performance calculation before this gate.
    sample_ok = sample_gate(cells["tail"],logs["tail"][0],masses[2])
    reviews = {c:inventory(c,rows,logs[c],sample_ok) for c,rows in cells.items()}
    floor_ok = all("below floor" not in flags for flags in reviews.values())
    valid_tail = sample_ok and floor_ok
    emit("gates",structural_truth=TRUTH,p=masses[0],tail_mass=masses[1],sampler=sample_ok,
         floor_implication=floor_ok,reviews=reviews,tail_products_enabled=valid_tail)
    if not valid_tail:
        emit("hold",reason="Sampler or floor implication failed. No performance readout.")
        raise SystemExit(2)
    near = defaultdict(list)
    alarms = defaultdict(list)
    missing = defaultdict(list)
    control_failures = Counter()
    for cell,rows in cells.items():
        jobs = prepare(cell,rows,masses[1],valid_tail)
        if cell=="weak":
            continue
        emit("bootstrap_plan",cell=cell,whole_attempts=len(rows),replicates=B,
             seed=SETS[cell][0]+2_000_000,distinct_target_masks=len(jobs))
        sums = bootstrap(cell,jobs)
        screened = set()
        for j,(info,metric,_) in enumerate(jobs):
            decision,passed = describe(info,metric,sums[:,j,:],bool(reviews[cell]))
            if not passed:
                control_failures[cell]+=1
            if decision:
                target = info["target"]
                require(target not in screened,"duplicate primary")
                screened.add(target)
                if decision["near"]:
                    near[cell].append(target)
                if decision["signal"]:
                    alarms[cell].append(target)
        if cell in ("tail","milder"):
            missing[cell] = sorted(set(TRUTH)-screened)
    emit("complete",attempts=10200,cell_reviews=reviews,first_look_signals=alarms,
         insufficient_primary=missing,control_failures_by_distinct_mask=control_failures,
         confirmation_review=[dict(cell=c,targets=names,attempts=4*SETS[c][1],
                             data_seed=SETS[c][0]+5000000,fit_seed=SETS[c][0]+6000000,
                             bootstrap_seed=SETS[c][0]+7000000) for c,names in near.items()],
         confirmation_authorized=False)


if __name__=="__main__":
    main()
