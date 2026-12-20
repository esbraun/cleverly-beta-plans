"""Independent no-fit first reader. Only this law's pilot and reconciled deposit."""
from collections import Counter, defaultdict
from hashlib import sha256
import gzip
import json
import math
from pathlib import Path
import re
import sys

import numpy as np
from scipy.stats import binom, binomtest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from sn_main_common import JOB, LIBRARY, OUT, SETS, STEP, WIDTH, check, proof
# Pure statistical and serialization helpers only. Never call that reader's entry point.
from long_sampling_read165 import (B, canonical, controls, describe, emit, masks,
                                   pairs, rate, scaled, screen, weights)

TRUTH = {"blip[A1:1:intercept]":2.,"blip[A2:1:A1]":.7,"blip[A2:1:intercept]":.5,
         "ate_regimen[a vs n]":3.2}
PRIMARY = tuple(TRUTH)[:2]
LOGS = OUT/"logs"/JOB
P = .0005141505829491666


def mass():
    # Independent recurrence on the unconditional binomial masses.
    pi = np.zeros(2001)
    pi[0] = (1-P)**2000
    for k in range(2000):
        pi[k+1] = pi[k]*(2000-k)*P/((k+1)*(1-P))
    total = float(pi[6:].sum())
    prob = pi[6:]/total
    loss = math.fsum(prob[k-6]*5*(math.comb(400,k)/math.comb(2000,k)) for k in range(6,401))
    check(abs(total-.0006824922756304)<1e-14 and abs(prob[0]-.8563893690865)<1e-12
          and abs(loss-.00027379913415115)<1e-14,"independent selection")
    for w,u,v in ((0,-1.,3.),(1,.25,-.5)):
        y = lambda a,b: w+(w+a+u)+a+(.5+.7*a)*b+v
        effects = [y(1,0)-y(0,0),y(1,1)-y(0,1)-y(1,0)+y(0,0),y(0,1)-y(0,0),y(1,1)-y(0,0)]
        check(np.allclose(effects,list(TRUTH.values()),atol=1e-13,rtol=0),"truth")
    return total,prob,loss


def records(prefix,kind,stamp,cell,lo,hi):
    path = LOGS/prefix
    check(path.with_suffix(".status").read_bytes().strip()==b"0"
          and not path.with_suffix(".stderr").read_bytes(),"command failure",prefix)
    lines = path.with_suffix(".jsonl" if kind=="summary" else ".log").read_bytes().splitlines()
    values = [json.loads(s,object_pairs_hook=pairs) for s in lines]
    first = values[0]
    check(first==dict(event="start",stamp=stamp,cell=cell,first=lo,end=hi,truth=first["truth"])
          and values[-1]==dict(event="complete",cell=cell,first=lo,end=hi),"command stamps",prefix)
    law = first["truth"]
    check(law["event"]=="law" and law["truth"]==list(TRUTH.values())
          and abs(law["rare"]-(P if cell=="tail" else .25))<1e-15,"law",prefix)
    payload = values[1:-1]
    if kind=="summary":
        return payload
    check(sorted(r["chunk"] for r in payload)==list(range(lo,hi))
          and all(r["event"]==kind and r["attempts"]==WIDTH for r in payload),"log IDs",prefix)
    return {r["chunk"]:r["sha256"] for r in payload}


def collect(deposit,worker):
    check(re.fullmatch("[0-9a-f]{40}",worker) and worker!=deposit,"supply the reviewed worker REV")
    stamp = proof(deposit,"long-sn-read")
    stamp["plans"] = worker
    # The dispatcher may have gained unrelated routes after release. All twelve
    # worker commands and all chunks must agree on the original dispatcher blob.
    first = json.loads((LOGS/"dense-0.log").read_bytes().splitlines()[0],object_pairs_hook=pairs)
    shell = first["stamp"]["blobs"]["briefs/short.sh"]
    check(re.fullmatch("[0-9a-f]{40}",shell),"dispatcher provenance")
    stamp["blobs"]["briefs/short.sh"] = shell
    env = Path(f"runs/wave-{JOB}.txt").read_text().splitlines()
    check(env[0]==LIBRARY+" "+worker and stamp["python"]+" library src cleverly __init__.py" in env
          and all(k+" "+v in env for k,v in {**stamp["threads"],**stamp["packages"]}.items()),
          "worker environment")
    check(not (LOGS/"supervisor.status").exists() and not list(OUT.rglob(".pending-*"))
          and not any(p.is_symlink() for p in OUT.rglob("*"))
          and {p.name for p in (OUT/"main").iterdir()}==set(SETS),"unresolved transport")
    rows,summaries,ledgers = {},{},[]
    for cell,(n,base,fit,_) in SETS.items():
        size = n//WIDTH
        folder = OUT/"main"/cell
        check({p.name for p in folder.iterdir()}=={f"{j:05d}.json.gz" for j in range(size)},
              "chunk inventory",cell)
        rows[cell] = data = []
        for lo in range(0,size,STEP):
            hi = min(size,lo+STEP)
            a = records(f"{cell}-{lo}","published",stamp,cell,lo,hi)
            b = records(f"{cell}-{lo}-verify","verify",stamp,cell,lo,hi)
            for j in range(lo,hi):
                packet = (folder/f"{j:05d}.json.gz").read_bytes()
                digest = sha256(packet).hexdigest()
                check(a[j]==b[j]==digest,"chunk digest",cell,j)
                ledgers.append((cell,j,digest))
                raw = gzip.decompress(packet)
                doc = json.loads(raw,object_pairs_hook=pairs)
                meta = dict(stamp=stamp,cell=cell,chunk=j,start=j*WIDTH,stop=(j+1)*WIDTH)
                check(canonical(doc)==raw and set(doc)=={"meta","rows"} and doc["meta"]==meta
                      and len(doc["rows"])==WIDTH,"noncanonical payload",cell,j)
                for row in doc["rows"]:
                    i = len(data)
                    check((row["event"],row["cell"],row["seed"],row["fit_seed"])==
                          ("attempt",cell,base+i,fit+i),"identity",cell,j,i)
                    data.append(row)
        check(len(data)==n,"missing draw",cell)
        summaries[cell] = records(cell+"-summary","summary",stamp,cell,0,size)
    check(len(ledgers)==360 and sum(map(len,rows.values()))==18000,"census")
    emit("manifest",stamp=stamp,deposit=deposit,chunks=360,attempts=18000,commands=12,
         ordered_digest=sha256(canonical(ledgers)).hexdigest())
    return rows,summaries


def replay(r,prob):
    # Recover the discrete histories and all training counts without fitting or drawing Y.
    rng = np.random.default_rng(r["seed"])
    rare = r["cell"]=="tail"
    g = 1-2*P if rare else .5
    table = []
    for w in (0,1):
        for a in (0,1):
            for b in (0,1):
                p1 = .25+.5*w
                p2 = g if a else .5
                table.append(.5*(p1 if a else 1-p1)*(p2 if b else 1-p2))
    def sample(ix,m):
        mass = np.array(table)[ix]
        cdf = np.cumsum(mass/mass.sum())
        return np.asarray(ix)[np.searchsorted(cdf/cdf[-1],rng.random(m),side="right")]
    if rare:
        k = 6+int(np.searchsorted(np.cumsum(prob),rng.random(),side="right"))
        pool = np.r_[sample([2,6],k),sample([0,1,3,4,5,7],2000-k)]
        ix = np.empty(2000,dtype=int)
        ix[rng.permutation(2000)] = pool
    else:
        ix = sample(list(range(8)),2000)
    count = np.bincount(ix%4,minlength=4)
    held = np.random.RandomState(r["fit_seed"]).permutation(2000).reshape(5,400)
    train = [(count-np.bincount(ix[block]%4,minlength=4)).tolist() for block in held]
    check(r["k"]==count[2] and r["rare_W1"]==int((ix==6).sum()) and r["counts"]==count.tolist()
          and train==r["training"],"history/fold mismatch",r["seed"])
    c = count.tolist()
    parts = (c[0:2],c[2:4],[sum(c[:2]),sum(c[2:])])
    info = min(1/(1/u+1/v) if min(u,v)>0 else 0. for u,v in parts)
    absent = [j for j,t in enumerate(train) if min(t)==0]
    expected = "missing" if min(c)==0 else "floor" if info<5 else "split" if absent else "return"
    check(abs(info-r["info"])<1e-10 and expected==r["expected"] and
          (not rare or c[2]>=6),"information",r["seed"])
    return expected,absent


def sampler(rows,logs,prob,loss):
    n = len(rows)
    tests = (("six",sum(r["k"]==6 for r in rows),n,float(prob[0]),n),
             ("clump",sum(any(t[2]==0 for t in r["training"]) for r in rows),n,loss,n),
             ("rare_W1",sum(r["rare_W1"] for r in rows),sum(r["k"] for r in rows),.75,0))
    failed = []
    for (name,k,m,p,bad),log in zip(tests,logs,strict=True):
        actual = float(binomtest(k,m,p).pvalue)
        mutation = float(binomtest(bad,m,p).pvalue)
        pmf = binom.pmf(np.arange(m+1),m,p)
        ordered = float(pmf[pmf<=pmf[k]*(1+1e-7)].sum())
        check(abs(actual-ordered)<1e-8 and log["event"]=="sampler"
              and (log["name"],log["k"],log["n"])==(name,k,m)
              and abs(log["actual"]-actual)<1e-8 and abs(log["p"]-p)<1e-12
              and abs(log["mutation"]-mutation)<1e-9,"sampler reconciliation",name)
        ok = actual>.001 and mutation<=.001
        emit("sampler",name=name,observed=rate(k,m),expected=p,actual=actual,mutation=mutation,passed=ok)
        if not ok:
            failed.append(name)
    return failed


def audit(cell,rows,summary,prob):
    reasons,states,errors = Counter(),Counter(),defaultdict(list)
    failures = defaultdict(list)
    expected,refused,warnings = Counter(),Counter(),Counter()
    issued = 0
    for r in rows:
        seed = r["seed"]
        why,absent = replay(r,prob)
        expected[why]+=1
        check(r["seconds"]>0 and r["rss_kib"]>0 and set(r["warnings"])==set(r["messages"])
              and all(type(v) is int and v>0 and r["messages"][k].strip()
                      for k,v in r["warnings"].items()),"record",seed)
        warnings.update(r["warnings"])
        check(("refusal" in r)!=("estimates" in r),"result type",seed)
        if "refusal" in r:
            msg = r["message"]
            refused[r["refusal"]]+=1
            errors[(why,r["refusal"],msg)].append(seed)
            if not (r["refusal"]=="DataError" and "node 2 (A2)" in msg and not r["warnings"]
                    and ((why=="split" and any(f"training rows of fold {j} " in msg for j in absent)
                          and "no row with A1 != 0 takes the level(s) 0" in msg)
                         or (why=="missing" and "not identified" in msg)
                         or (why=="floor" and "too weakly identified" in msg))):
                failures["unexplained refusal"].append(seed)
            continue
        issued+=1
        if why!="return" or r["k"]<6 or not r["folds_match"]:
            failures["floor or split"].append(seed)
        wire = r.get("wiring",{})
        ratio = r["fitted_ratios"]
        if not (len(ratio)==3 and all(np.isfinite(x) and x>=0 for x in ratio)
                and "wiring_error" not in r and wire and wire["point_error"]<1e-7
                and wire["curve_error"]<1e-5 and wire["probability_error"]<1e-8
                and wire["ratio_error"]<1e-8 and wire["omitted_block_difference"]>1e-4
                and np.allclose(wire["ratios"],ratio,rtol=0,atol=1e-8)):
            failures["wiring"].append(seed)
        if r["warnings"]!=({"PositivityWarning":1} if min(ratio)<.01 else {}):
            failures["warning"].append(seed)
        check(set(r["estimates"])==set(TRUTH),"target census",seed)
        for name,e in r["estimates"].items():
            states[(name,e["label"],e["status"],e["issued"])]+=1
            reasons[(e["row"],e["reason"])]+=1
            se,lo,hi = e["plugin"]
            if not (e["label"]==e["frame_support"]=="supported" and e["row"]=="G42.two_nodes"
                    and e["row"] in e["reason"] and e["status"]=="influence_curve"
                    and e["issued"] is True and e["scale"]=="skew_t" and e["df"] is not None
                    and e["df"]>=5 and e["public"]==e["plugin"] and e["frame"]==[e["psi"],se,lo,hi]
                    and se>0 and lo<hi and lo<=e["psi"]<=hi):
                failures[name+" public status or limits"].append(seed)
    n = len(rows)
    check(summary==dict(event="inventory",attempts=n,expected=expected,refusal=refused,
                        returned=issued,below_six=sum(r["k"]<6 for r in rows),
                        warned=sum(bool(r["warnings"]) for r in rows),performance="deferred"),
          "summary disagreement",cell)
    emit("inventory",cell=cell,n=n,crashed=0,refusals=[dict(expected=k[0],error=k[1],message=k[2],
         seeds=v,frequency=rate(len(v),n)) for k,v in errors.items()],
         counts=Counter(r["k"] for r in rows),returned=rate(issued,n),refused=rate(n-issued,n),
         warning_events=warnings,warned=rate(summary["warned"],n),
         reasons=[[*k,v] for k,v in reasons.items()],states=[[*k,v] for k,v in states.items()],
         failures=failures)
    return list(failures)


def jobs_for(cell,rows,total):
    n = len(rows)
    jobs = []
    for name,truth in TRUTH.items():
        estimates,groups = masks(rows,name)
        for key in ("plugin","issued","supported_issued","experimental_issued","withheld_plugin"):
            groups[key+"/K6"] = groups[key] & np.array([r["k"]==6 for r in rows])
            groups[key+"/Kgt6"] = groups[key] & np.array([r["k"]>6 for r in rows])
        flow = {key:rate(mask.sum(),n) for key,mask in groups.items()}
        population = ({key:scaled(groups[key].sum(),n,total) for key in
                       ("issued","supported_issued","experimental_issued")} if cell=="tail" else {})
        emit("flow",cell=cell,target=name,attempted=n,frequency=flow,population=population)
        values = np.array([[e["psi"],*e["public"]] if e else [truth,0.,truth,truth] for e in estimates])
        psi,se,lo,hi = values.T
        same = defaultdict(list)
        for key,mask in groups.items():
            same[mask.tobytes()].append(key)
        for names in same.values():
            mask = groups[names[0]]
            m = int(mask.sum())
            primary = cell=="tail" and name in PRIMARY and "supported_issued" in names
            info = dict(cell=cell,target=name,subsets=names,m=m,missing=max(0,500-m),
                        primary_subset="supported_issued" if primary else None)
            if m<500:
                emit("insufficient",**info)
                continue
            x = (psi-truth)[mask]
            sd = float(x.std(ddof=1))
            check(sd>0 and math.isfinite(sd),"spread",name)
            hit = (lo[mask]<=truth)&(truth<=hi[mask])
            short = ((lo[mask]+psi[mask])/2<=truth)&(truth<=(hi[mask]+psi[mask])/2)
            delta = short.astype(float)-hit
            # Second coverage tally directly from the stored frame.
            count = sum(e["frame"][2]<=truth<=e["frame"][3] for e,keep in zip(estimates,mask) if keep)
            check(count==hit.sum() and np.all(delta<=0),"coverage cross-check")
            metric = dict(coverage=rate(count,m),half_width_coverage=rate(short.sum(),m),
                          paired_coverage_change=float(delta.mean()),
                          paired_coverage_mcse=float(delta.std(ddof=1)/math.sqrt(m)),
                          sd=sd,bias=float(x.mean()),bias_mcse=sd/math.sqrt(m),
                          mean_se=float(se[mask].mean()))
            centered = np.where(mask,psi-truth-x.mean(),0.)
            jobs.append((info,metric,np.column_stack([mask,centered,centered**2,mask*se])))
    return jobs


def bootstrap(cell,jobs):
    n,_,_,seed = SETS[cell]
    check(B==10000,"bootstrap count")
    emit("bootstrap",cell=cell,n=n,seed=seed,resamples=B,target_masks=len(jobs))
    if not jobs:
        return []
    matrix = np.concatenate([j[2] for j in jobs],axis=1)
    rng = np.random.default_rng(seed)
    out = np.empty((B,len(jobs),4))
    for start in range(0,B,50):
        count = weights(rng,n,50)
        check(np.all(count.sum(axis=1)==n),"resample size")
        out[start:start+50] = (count @ matrix).reshape(50,len(jobs),4)
    return out


def main():
    check(len(sys.argv)==3,"deposit REV and worker REV required")
    controls()
    for m in (500,1600,15995,16000):
        h = screen(m,0)["h"]
        d = math.isqrt(19*m//400)
        check(screen(m,h-d)["near"] and screen(m,h+d)["near"] and not screen(m,h+d+1)["near"]
              and not screen(m,h-d-1)["near"] and screen(m,h-d-1)["signal"]
              and binom.sf(m-h-1,m,.05)<=.0002<binom.sf(m-h-2,m,.05),"decision control")
    total,prob,loss = mass()
    cells,logs = collect(*sys.argv[1:])
    check(len(logs["tail"])==4 and len(logs["dense"])==1,"inventory log shape")
    holds = {cell:audit(cell,rows,logs[cell][-1],prob) for cell,rows in cells.items()}
    holds["sampler"] = sampler(cells["tail"],logs["tail"][:-1],prob,loss)
    emit("gates",truth=TRUTH,tail=total,clump=loss,holds=holds)
    if any(holds.values()):
        emit("hold",reason="Review failed census, reporting or sampler checks. No performance.")
        return 2
    results = {}
    failed = []
    for cell,rows in cells.items():
        jobs = jobs_for(cell,rows,total)
        reps = bootstrap(cell,jobs)
        for index,(info,metric,_) in enumerate(jobs):
            decision,ok = describe(info,metric,reps[:,index,:],False)
            if not ok:
                failed.append(info)
            if decision:
                name = info["target"]
                check(name in PRIMARY and cell=="tail" and name not in results,"primary identity")
                results[name] = decision
    near = [key for key,d in results.items() if d["near"]]
    direct = [key for key,d in results.items() if d["signal"] and not d["near"]]
    emit("complete",attempts=18000,controls_failed=failed,decisions=results,
         insufficient=[k for k in PRIMARY if k not in results],direct=direct,
         confirmation_review=(dict(targets=near,attempts=64000,data=78165000,fit=79165000,
                                   bootstrap=80165000) if near else None),confirmation_authorized=False)
    return 0


if __name__=="__main__":
    sys.exit(main())
