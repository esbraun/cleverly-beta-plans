"""E first-stage intake and decisions. No estimation or data-generation imports."""
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import sys

import numpy as np
from scipy.stats import beta, binom

sys.path.insert(0,str(Path(__file__).resolve().parent))
from plus_common import (JOB, OUT, ROOT, CELLS, N, WIDTH, STEP, check, environment, expected,
                         finite, inventory, meta, proof, validate, site_fields)
sys.path.insert(0,str(ROOT/"probes/R"))
from long_sampling_transport import canonical, log, read

LOGS = OUT/"logs"/JOB
PAIRS = (("w125","w25"),("w250","w25"),("w250","w125"),("strong","w250"),("sites13","flat"))


def records(prefix,kind,stamp,cell):
    path = LOGS/prefix
    check(path.with_suffix(".status").read_bytes().strip()==b"0"
          and not path.with_suffix(".stderr").read_bytes(),"command failure",prefix)
    lines = path.with_suffix(".jsonl" if kind=="summary" else ".log").read_bytes().splitlines()
    doc = [json.loads(s) for s in lines]
    check(all(canonical(v)==s for v,s in zip(doc,lines,strict=True)),"noncanonical log")
    check(doc[0]==dict(event="start",stamp=stamp,cell=cell,first=0,end=STEP)
          and doc[-1]==dict(event="complete",cell=cell,first=0,end=STEP),"command stamps",prefix)
    payload = doc[1:-1]
    if kind=="summary":
        return payload
    check(sorted(r["chunk"] for r in payload)==list(range(STEP))
          and all(r["event"]==kind and r["attempts"]==WIDTH for r in payload),"log IDs",prefix)
    return {r["chunk"]:r["sha256"] for r in payload}


def collect(deposit,worker):
    check(re.fullmatch("[0-9a-f]{40}",worker) and worker!=deposit,"original reviewed revision")
    stamp = proof(deposit,"e-plus-read")
    stamp["plans"] = worker
    first = json.loads((LOGS/"w25-0.log").read_bytes().splitlines()[0])
    shell = first["stamp"]["blobs"]["briefs/short.sh"]
    check(re.fullmatch("[0-9a-f]{40}",shell),"dispatcher provenance")
    stamp["blobs"]["briefs/short.sh"] = shell
    environment(JOB,worker,stamp["python"],stamp["packages"])
    expected_logs = {f"{c}-{prefix}.{ext}" for c in CELLS
                     for prefix in ("0","0-verify","summary")
                     for ext in ("status","stderr","jsonl" if prefix=="summary" else "log")}
    # The active wrapper has redirected stdout/stderr and may have opened GNU time's file.
    # It creates read.status only after this process exits.
    active = {"read.jsonl","read.stderr","read.time"}
    inflight = LOGS/"inflight"
    check(not OUT.is_symlink() and not list(OUT.rglob(".pending-*"))
          and not any(p.is_symlink() for p in OUT.rglob("*"))
          and {p.name for p in OUT.iterdir()}-active=={"main","logs"}
          and all(p.is_file() for p in OUT.iterdir() if p.name in active)
          and (not inflight.exists() or inflight.is_dir())
          and {p.name for p in (OUT/"main").iterdir()}==set(CELLS)
          and {p.name for p in (OUT/"logs").iterdir()}=={JOB}
          and {p.name for p in LOGS.iterdir() if p.name!="inflight"}==expected_logs,
          "unresolved transport")
    rows,ledgers = {},[]
    for cell in CELLS:
        folder = OUT/"main"/cell
        check({p.name for p in folder.iterdir()}=={f"{j:05d}.json.gz" for j in range(STEP)},
              "chunk inventory",cell)
        a = records(f"{cell}-0","published",stamp,cell)
        b = records(f"{cell}-0-verify","verify",stamp,cell)
        data = []
        for j in range(STEP):
            path = folder/f"{j:05d}.json.gz"
            digest = sha256(path.read_bytes()).hexdigest()
            check(a[j]==b[j]==digest,"digest",cell,j)
            ledgers.append((cell,j,digest))
            data.extend(read(path,meta(stamp,cell,j),validate))
        check(records(cell+"-summary","summary",stamp,cell)==[dict(event="inventory",**inventory(data))],
              "worker inventory",cell)
        rows[cell] = data
    for left,right in PAIRS:
        for u,v in zip(rows[left],rows[right],strict=True):
            if u["issued"] and v["issued"]:
                check("pair_key" in u and "pair_key" in v,"missing joint keys",left,right,u["index"])
            if "pair_key" in u and "pair_key" in v:
                check(u["pair_key"]==v["pair_key"] and u["fit_seed"]==v["fit_seed"],
                      "pair mismatch",left,right,u["index"])
                if right=="flat":
                    check(u["site_types"]==v["matched_sites13_types"],"flat marker mismatch",u["index"])
    check(len({h for _,_,h in ledgers})==800 and sum(map(len,rows.values()))==40000,"census")
    log("manifest",stamp=stamp,deposit=deposit,chunks=800,attempts=40000,commands=24,
        ordered_digest=sha256(canonical(ledgers)).hexdigest())
    return rows


def rate(k,m):
    k,m = int(k),int(m)
    check(0<=k<=m,"invalid count")
    if not m:
        return dict(k=0,m=0,q=None,mcse=None,cp99=None)
    q = k/m
    return dict(k=k,m=m,q=q,mcse=math.sqrt(q*(1-q)/m),
                cp99=[float(beta.ppf(.005,k,m-k+1)) if k else 0.,
                      float(beta.ppf(.995,k+1,m-k)) if k<m else 1.])


def moment(xs):
    x = np.asarray(xs,dtype=float)
    n = len(x)
    sd = float(x.std(ddof=1)) if n>1 else None
    return dict(n=n,mean=float(x.mean()) if n else None,sd=sd,
                mcse=sd/math.sqrt(n) if sd is not None else None)


def hit(r,truth):
    return int(r["lo"]<=truth<=r["hi"])


def supported(r):
    return r["issued"] and r["label"]=="supported" and r["row"]==expected(r["cell"])


def describe(rows,t):
    m = len(rows)
    bias = moment([r["psi"]-t for r in rows])
    ratio = math.sqrt(math.fsum(r["se"]**2 for r in rows)/m)/bias["sd"] if bias["sd"] else None
    return dict(coverage=rate(sum(hit(r,t) for r in rows),m),bias=bias,
                rms_se_to_sd=ratio,width=moment([r["hi"]-r["lo"] for r in rows]))


def evaluate(rows,t,offset,holds):
    m = len(rows)
    if m<4000:
        return dict(m=m,holds=holds,coverage="insufficient",bias="insufficient",near=False)
    errors = np.asarray([r["psi"]-t for r in rows])
    k = sum(hit(r,t) for r in rows)
    narrow = sum(int(r["psi"]+.25*(r["lo"]-r["psi"])<=t<=r["psi"]+.25*(r["hi"]-r["psi"]))
                 for r in rows)
    p = float(binom.cdf(k,m,.95))
    changed = float(binom.cdf(narrow,m,.95))
    near = .0001<=p<=.01
    width_ok = changed<.0001 and 20*(k-narrow)>=m
    bias = moment(errors)
    shifts = [moment(errors-errors.mean()+sign*offset) for sign in (-1,1)]
    for s,sign in zip(shifts,(-1,1),strict=True):
        check(abs(s["mean"]-sign*offset)<1e-12 and abs(s["sd"]-bias["sd"])<1e-12,"bias control")
    bias_ok = shifts[0]["mean"] < -3.5*shifts[0]["mcse"] and shifts[1]["mean"] > 3.5*shifts[1]["mcse"]
    def decision(signal,control):
        if signal:
            return "alarm"
        return "inconclusive" if holds or not control else "no alarm"
    return dict(m=m,hits=k,p=p,near=near,holds=holds,
                coverage="confirm" if near else decision(p<.001,width_ok),
                shortened=rate(narrow,m),shortened_p=changed,decline=(k-narrow)/m,
                saturated=20*k<m,width_ok=width_ok,
                bias=decision(abs(bias["mean"])>3.5*bias["mcse"],bias_ok),
                error=bias,planted=shifts,bias_ok=bias_ok)


def check_math():
    # Fixed synthetic rows. Neither an estimator call nor a simulation.
    def fake(i):
        x = .25+(.1 if i%2 else -.1)
        return dict(psi=x,lo=x-.2,hi=x+.2)
    good = [fake(i) for i in range(4000)]
    bad = [dict(r,lo=r["psi"]-.01,hi=r["psi"]+.01) for r in good]
    clear = evaluate(good,.25,.05,[])
    alarm = evaluate(bad,.25,.05,[])
    edge = evaluate(good[:3755]+bad[3755:],.25,.05,[])
    shifted = evaluate(good,.05,.03,[])
    check(clear["width_ok"] and clear["bias_ok"] and clear["coverage"]=="no alarm"
          and alarm["saturated"] and alarm["coverage"]=="alarm" and not alarm["width_ok"]
          and edge["near"] and edge["coverage"]=="confirm" and edge["p"]<.001
          and shifted["bias"]=="alarm" and shifted["bias_ok"]
          and evaluate(good[:-1],.25,.05,[])["coverage"]=="insufficient"
          and evaluate(good,.25,.05,["test"])["coverage"]=="inconclusive"
          and rate(0,0)["q"] is None,"decision controls")


def inspect(cell,rows):
    issues = Counter()
    if not any(r.get("initial_nonzero") for r in rows):
        issues["zero initial scores"] += 1
    for r in rows:
        if r["failure"]:
            issues["exception/"+r["failure"]["phase"]] += 1
        if any(w["category"]=="ConvergenceWarning" for w in r["warnings"]):
            issues["learner convergence"] += 1
        if not finite(r["psi"]):
            issues["nonfinite or missing point"] += 1
        if r["label"]=="supported" and (not supported(r) or r["inference"]!="influence_curve"):
            issues["supported output anomaly"] += 1
        if r["failure"] is not None or not r["issued"]:
            continue
        if not finite(r["df"]) or r["df"]<=0:
            issues["reference anomaly"] += 1
        labelable = r["arm_count"]>=160 and r.get("effective",9)>=8.5 and r.get("inflation",1)<=1.07
        if labelable!=(r["label"]=="supported"):
            issues["reconcile status and gates"] += 1
        if r["p"]>1:
            if abs(min(r["treated"],r["n"]-r["treated"])-r["arm_count"])>1e-7:
                issues["prior propensity count"] += 1
            if min(r["training_rmse"],r["training_q_rmse"])<0:
                issues["training diagnostic"] += 1
        else:
            sizes = [140,70]+[30]*5+[31]*6
            sizes *= 2 if cell=="sites26" else 1
            markers,count,_ = site_fields(cell)
            s = r[markers]
            value = .06 if cell=="flat" else .60*sum(n*b for n,b in zip(sizes,s,strict=True))/sum(sizes)
            if (r["groups"]!=len(sizes) or r[count]!=sum(s)
                    or abs(value-r["latent"])>1e-12 or not finite(r["reference_df"])
                    or abs(r["kish"]-sum(sizes)**2/sum(n*n for n in sizes))>1e-8
                    or abs(r["imbalance"]-10/3)>1e-10):
                issues["site diagnostic"] += 1
    return dict(issues)


def report(cell,rows):
    wide = CELLS[cell][0]<2
    t = .25 if wide else .06
    issues = inspect(cell,rows)
    point = [r for r in rows if finite(r["psi"])]
    issued = [r for r in rows if r["issued"]]
    primary = [r for r in rows if supported(r)]
    warned = sum(bool(r["warnings"]) for r in rows)
    flow = Counter()
    for r in rows:
        disposition = ("issued" if r["issued"] else "failure/"+r["failure"]["phase"]
                       if r["failure"] else "withheld")
        flow[(disposition,r["label"],r["row"],r["inference"],bool(r["warnings"]))] += 1
    log("flow",cell=cell,truth=t,issues=issues,dispositions=list(flow.items()),
        finite_points=rate(len(point),N),points_only=sum(not r["issued"] for r in point),
        failures=Counter(r["failure"]["phase"] for r in rows if r["failure"]),
        warning_types=Counter(w["category"] for r in rows for w in r["warnings"]),
        withheld=sum(r["supplies_inference"] is False for r in rows),
        invalid=sum(r["supplies_inference"] is True and not r["issued"] for r in rows),
        point_bias=moment([r["psi"]-t for r in point]),warned=rate(warned,N),
        issued=rate(len(issued),N),supported_issued=rate(len(primary),N),
        support_given_issued=rate(len(primary),len(issued)),
        yield_supported=rate(sum(hit(r,t) for r in primary),N))
    groups = {"issued":issued,"primary":primary,
              "supported":[r for r in issued if r["label"]=="supported"],
              "experimental":[r for r in issued if r["label"]=="experimental"]}
    markers,number,source = site_fields(cell)
    marker_info = {} if wide else {"site_marker_source":source}
    for key,group in groups.items():
        metrics = ("df","reference_df","factor","arm_count","correction","capped")
        metrics += ("training_rmse","training_q_rmse") if wide else ("effective","inflation","latent",number)
        diagnostics = {k:moment([r[k] for r in group if finite(r.get(k))]) for k in metrics}
        log("group",cell=cell,group=key,diagnostics=diagnostics,**marker_info,**describe(group,t))
        if key=="primary":
            complete = [r for r in group if "capped" in r]
            log("capping",cell=cell,diagnosed=len(complete),
                capped_rows=sum(r["capped"] for r in complete),
                total_rows=sum(r["n"] for r in complete),
                any_capped=rate(sum(r["capped"]>0 for r in complete),len(complete)))
        for flag in (False,True):
            log("warnings",cell=cell,group=key,warned=flag,
                **describe([r for r in group if bool(r["warnings"])==flag],t))
        if not wide:
            for label,part in (("none",[r for r in group if not r[number]]),
                               ("any",[r for r in group if r[number]])):
                log("sites",cell=cell,group=key,pattern=label,**marker_info,**describe(part,t))
            for count in sorted({r[number] for r in group}):
                log("sites",cell=cell,group=key,**marker_info,**{number:count},
                    **describe([r for r in group if r[number]==count],t))
            for pattern in sorted({tuple(r[markers][::13]) for r in group}):
                log("largest",cell=cell,group=key,pattern=pattern,**marker_info,
                    **describe([r for r in group if tuple(r[markers][::13])==pattern],t))
    return evaluate(primary,t,.05 if wide else .03,issues)


def main():
    check(len(sys.argv)==3,"deposit REV and worker REV")
    check_math()
    rows = collect(*sys.argv[1:])
    decisions = {cell:report(cell,data) for cell,data in rows.items()}
    for a,b in PAIRS:
        t = .25 if CELLS[a][0]<2 else .06
        counts = Counter()
        diffs,hits = [],[]
        for x,y in zip(rows[a],rows[b],strict=True):
            u,v = supported(x),supported(y)
            counts[f"{int(u)}{int(v)}"] += 1
            if u and v:
                diffs.append(x["psi"]-y["psi"])
                hits.append(hit(x,t)-hit(y,t))
        log("paired",first=a,second=b,availability=counts,bias=moment(diffs),coverage=moment(hits))
    near = [c for c,d in decisions.items() if d["near"]]
    log("complete",attempts=40000,decisions=decisions,confirm_review=near,
        confirm_attempts_per_trigger=20000,confirmation_authorized=False)


if __name__=="__main__":
    main()
