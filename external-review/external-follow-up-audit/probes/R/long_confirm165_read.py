"""Independent, one-look tail confirmation readout. No fit or transport imports."""
from collections import Counter
import gzip
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

import numpy as np

ROOT = Path("runs/R-long-confirm165")
JOB = "rmain-x165-confirm-a"
LOGS = ROOT/"logs"/JOB
BASE, N, WIDTH, STEP = 35_700_000, 16_000, 50, 80
TARGETS = ("blip[A1:1:intercept]", "blip[A2:1:A1]")
OLD = Path("runs/R-long-x165")
PRIOR = {
    "probes/R/long_sampling_read165.py": "538ee09c5f51217151d661ee8cf16297b696b04c",
    "runs/R-long-x165/read165.jsonl": "9ea7d235f6eb830459466c6943e0215527245e59",
    "runs/R-long-x165/read165.status": "573541ac9702dd3969c9bc859d2b91ec1f7e6e56",
    "runs/R-long-x165/main/tail/00008.json.gz": "252b0a793c267af8af3ad79e7c3e36c69535cb6f",
    "runs/R-long-x165/main/tail/00027.json.gz": "35104469f242733c785d90ded6e0994b64a2e71d",
}
NEW = ("briefs/R-long-confirm165.md", "probes/R/long_confirm165_worker.py",
       "probes/R/long_confirm165_main.py", "probes/R/long_confirm165_read.py")


def blob(name):
    path = Path(name)
    if not path.is_file() or path.is_symlink():
        raise ValueError("unsafe input "+name)
    return subprocess.check_output(["git","hash-object","--no-filters",name],
                                   text=True,timeout=10).strip()


# Load the exact previously reviewed arithmetic, never its first-look entry point.
if any(blob(name)!=expected for name,expected in PRIOR.items()):
    raise ValueError("first look or reader changed")
sys.path.insert(0,str(Path(__file__).resolve().parent))
import long_sampling_read165 as first
from long_sampling_read165 import (B, LIBRARY, PILOT, THREADS, TRUTH, canonical, contents,
                                   cutoff, emit, interval, masks, pairs, rate, require,
                                   scaled, screen, weights)
require(Path(first.__file__).resolve()==Path("probes/R/long_sampling_read165.py").resolve(),
        "reader import")


def first_look():
    records = [json.loads(line,object_pairs_hook=pairs)
               for line in contents(OLD/"read165.jsonl").splitlines()]
    end = records[-1]
    require(contents(OLD/"read165.status").strip()==b"0" and records[0]["worker"]==first.WORKER
            and end["event"]=="complete" and end["attempts"]==10200
            and end["confirmation_review"]==[dict(cell="tail",targets=list(TARGETS),
                attempts=N,data_seed=BASE,fit_seed=BASE+1000000,bootstrap_seed=BASE+2000000)]
            and end["first_look_signals"]=={"tail":[TARGETS[1]]}
            and end["control_failures_by_distinct_mask"]=={}, "first-look request")
    inv, = [r for r in records if r["event"]=="inventory" and r["cell"]=="tail"]
    reason, = inv["details"]
    require(inv["returned"]==3998 and inv["refusals"]=={"DataError":2}
            and reason["seeds"]==[30700406,30701372], "first-look refusal IDs")
    for seed in reason["seeds"]:
        i = seed-30700000
        path = OLD/"main"/"tail"/f"{i//50:05d}.json.gz"
        doc = json.loads(gzip.decompress(contents(path)),object_pairs_hook=pairs)
        r = doc["rows"][i%50]
        require(r["seed"]==seed and r["fit_seed"]==seed+1000000 and r["case"]=="tail"
                and r["k"]==r["counts"][2]==6 and r["information"]>=5
                and r["refusal"]=="DataError" and "estimates" not in r
                and r["message"]==reason["message"] and "all fall in fold 4" in r["message"]
                and "node 2 (A2) no row with A1 != 0 takes the level(s) 0" in r["message"],
                "first-look refusal identity")
    selected = [r for r in records if r["event"]=="performance" and r["cell"]=="tail"
                and r["primary_decision"] and r["primary_decision"]["near"]]
    require([r["target"] for r in selected]==list(TARGETS),"first-look targets")
    prior = {}
    for r,k in zip(selected,(3748,3743),strict=True):
        d = r["primary_decision"]
        require(r["primary_subset"]=="supported_issued" and r["controls_pass"]
                and (r["coverage"]["k"],r["coverage"]["n"])==(k,3998)
                and all(d[key]==val for key,val in screen(3998,k).items())
                and d["review_hold"] and d["request_reviewed_4R"], "first-look screen")
        prior[r["target"]] = dict(coverage=r["coverage"],primary_decision=d)
    emit("first_look",source="ed043ba98f4079fa1f14bca3a21772c5c33ab1c6",
         n=4000,refusals=reason,diagnosis="training split lacks A1=1,A2=0",
         targets=prior,pooled=False)
    return prior


def log_records(stamp,masses,suffix,start,end):
    path = LOGS/("tail-"+suffix)
    require(contents(path.with_suffix(".status")).strip()==b"0" and
            not contents(path.with_suffix(".stderr")), "command failed or stderr",str(path))
    name = path.with_suffix(".jsonl" if suffix=="summary" else ".log")
    records = [json.loads(line,object_pairs_hook=pairs) for line in contents(name).splitlines()]
    t = records[0]["truth"]
    require(records[0]==dict(event="start",cell="tail",stamp=stamp,first=start,end=end,truth=t)
            and records[-1]==dict(event="complete",cell="tail",first=start,end=end),
            "command stamp or range",str(path))
    p,tail,six = masses
    require(t["kind"]=="truth" and set(t["x165"])==set(TRUTH)
            and all(abs(t["x165"][k]-v)<1e-13 for k,v in TRUTH.items())
            and abs(t["rare"]-p)<1e-14 and abs(t["rare_check"]-p)<1e-14
            and abs(t["prob_eligible_upper"]-tail)<1e-12 and abs(t["conditional_k6"]-six)<1e-11,
            "truth disagreement",str(path))
    return records[1:-1]


def collect(masses,worker,short_blob):
    blobs = {**first.STAMP["blobs"], **PRIOR, **{name:blob(name) for name in NEW},
             "briefs/short.sh":short_blob}
    stamp = dict(first.STAMP,plans=worker,blobs=blobs)
    env = contents(Path("runs/wave-"+JOB+".txt")).decode().splitlines()
    require(env[0]==LIBRARY+" "+worker and "3.13.18 library src cleverly __init__.py" in env
            and all(k+" "+v in env for k,v in {**THREADS,**stamp["packages"]}.items())
            and all(os.environ.get(k)==v for k,v in THREADS.items()), "environment")
    require(not any(ROOT.rglob(".pending-*")) and not ROOT.is_symlink()
            and not any(p.is_symlink() for p in ROOT.rglob("*")), "pending or symlink")
    require({p.name for p in (ROOT/"main").iterdir()}=={"tail"} and
            {p.name for p in (ROOT/"logs").iterdir()}=={JOB}, "stage tree")
    folder = ROOT/"main"/"tail"
    count = N//WIDTH
    require({p.name for p in folder.iterdir()}=={f"{j:05d}.json.gz" for j in range(count)},
            "chunk manifest")
    expected = {"tail-summary."+ext for ext in ("status","stderr","jsonl")}
    ledgers = {"published":{},"verify":{}}
    for start in range(0,count,STEP):
        end = start+STEP
        for suffix,event in ((str(start),"published"),(f"{start}-verify","verify")):
            expected.update("tail-"+suffix+"."+ext for ext in ("status","stderr","log"))
            records = log_records(stamp,masses,suffix,start,end)
            require(all(r["event"]==event and r["attempts"]==WIDTH for r in records)
                    and sorted(r["chunk"] for r in records)==list(range(start,end)),
                    "command manifest",suffix)
            ledgers[event].update({r["chunk"]:r["sha256"] for r in records})
    require({p.name for p in LOGS.iterdir() if p.name!="inflight"}==expected,
            "missing or extraneous command logs")
    reports = log_records(stamp,masses,"summary",0,count)
    rows,digests = [],[]
    for j in range(count):
        packet = contents(folder/f"{j:05d}.json.gz")
        digest = sha256(packet).hexdigest()
        require(ledgers["published"][j]==digest==ledgers["verify"][j],"chunk hash",j)
        digests.append(("tail",j,digest))
        raw = gzip.decompress(packet)
        doc = json.loads(raw,object_pairs_hook=pairs)
        meta = dict(stamp,cell="tail",base=BASE,R=N,chunk=j,start=j*WIDTH,stop=(j+1)*WIDTH)
        require(canonical(doc)==raw and set(doc)=={"meta","rows"} and doc["meta"]==meta
                and len(doc["rows"])==WIDTH,"canonical chunk/metadata",j)
        for r in doc["rows"]:
            seed = BASE+len(rows)
            require((r["row"],r["kind"],r["case"],r["n"],r["seed"],r["fit_seed"])==
                    ("X165","attempt","tail",2000,seed,seed+1000000),"attempt identity",seed)
            rows.append(r)
    require(len(digests)==320 and len(rows)==N,"global manifest")
    emit("manifest",worker=worker,short_blob=short_blob,pilot=PILOT,library=LIBRARY,
         chunks=320,attempts=N,ordered_digest=sha256(canonical(digests)).hexdigest(),commands=9)
    return rows,reports


def prepare(rows,tail):
    cell = "tail"
    # Identical masks share arithmetic only. Keep distinct reporting roles.
    jobs = []
    for target,truth in TRUTH.items():
        estimates,groups = masks(rows,target)
        n = len(rows)
        tallies = {name:int(mask.sum()) for name,mask in groups.items()}
        scale = {g:scaled(tallies[g],n,tail)
                 for g in ("plugin","issued","supported_issued","experimental_issued")}
        emit("flow",cell=cell,target=target,attempted=n,crashes=0,
             refused=rate(n-tallies["plugin"],n),returned=rate(tallies["plugin"],n),
             frequency={g:rate(m,n) for g,m in tallies.items()},population=scale,
             triggered=target in TARGETS)
        if target not in TARGETS:
            continue
        data = np.array([[e["psi"],*e["plugin"]] if e else [truth,0.,truth,truth] for e in estimates])
        psi,se,lo,hi = data.T
        shared = {}
        for g,mask in groups.items():
            shared.setdefault(mask.tobytes(),[]).append(g)
        for names in shared.values():
            mask = groups[names[0]]
            m = tallies[names[0]]
            primary = "supported_issued" in names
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


def bootstrap(jobs):
    base,n = BASE,N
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
        decision.update(final_look=True,review_hold=held,clearance_size_met=m>=1600)
        if held:
            status = "hold"
        elif decision["signal"]:
            status = "fresh signal for review"
        elif not passed or m<1600:
            status = "inconclusive"
        else:
            status = "no fresh signal"
        decision["status"] = status
    emit("performance",**info,**metric,bootstrap=stats,control_h=h,controls=control,
         controls_pass=passed,reassurance_inconclusive=not passed or held or m<1600,
         primary_decision=decision)
    return decision,passed


def main():
    require(len(sys.argv)==3 and all(re.fullmatch("[a-f0-9]{40}",a) for a in sys.argv[1:]),
            "expected coordinator's confirmation worker SHA and worker short.sh blob")
    first.controls()
    require(screen(N,cutoff(N))["signal"] and not screen(N,cutoff(N)+1)["signal"],
            "confirmation boundary")
    masses = first.law()
    rows,reports = collect(masses,*sys.argv[1:])
    # No fresh performance calculation before complete reconciliation and sampler checks.
    sample_ok = first.sample_gate(rows,reports[0],masses[2])
    review = first.inventory("tail",rows,reports,sample_ok)
    floor_ok = "below floor" not in review
    split = [r["seed"] for r in rows if r.get("refusal")=="DataError"
             and "the training rows of fold " in r["message"]
             and "cannot identify the blip at node 2 (A2)" in r["message"]
             and "node 2 (A2) no row with A1 != 0 takes the level(s) 0" in r["message"]]
    emit("gates",structural_truth=TRUTH,p=masses[0],tail_mass=masses[1],sampler=sample_ok,
         floor_implication=floor_ok,review=review,possible_training_split_refusals=split,
         tail_products_enabled=sample_ok and floor_ok)
    if not sample_ok or not floor_ok:
        emit("hold",reason="Sampler or floor implication failed. No performance readout.")
        raise SystemExit(2)
    prior = first_look()
    # Refusals and reporting flags remain visible, including on a provisional numerical signal.
    jobs = prepare(rows,masses[1])
    emit("bootstrap_plan",cell="tail",whole_attempts=N,replicates=B,
         seed=BASE+2000000,distinct_target_masks=len(jobs))
    sums = bootstrap(jobs)
    fresh,failed = {},Counter()
    for j,(info,metric,_) in enumerate(jobs):
        target = info["target"]
        require(target in TARGETS,"untriggered target")
        decision,passed = describe(info,metric,sums[:,j,:],bool(review))
        if not passed:
            failed[target]+=1
        if decision:
            require(target not in fresh,"duplicate primary")
            fresh[target] = dict(coverage=metric["coverage"],primary_decision=decision,
                                 controls_pass=passed)
    emit("complete",attempts=N,cell="tail",reviews=review,control_failures_by_target=failed,
         first_look=prior,fresh=fresh,insufficient_primary=sorted(set(TARGETS)-set(fresh)),
         fresh_signals=[t for t,d in fresh.items() if d["primary_decision"]["signal"]],
         pooled=False,additional_look=False)


if __name__=="__main__":
    main()
