"""Verify the stage-two ledger, then make one coverage decision. No generator or estimator imports."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

import numpy as np
from scipy.stats import binom

sys.path.insert(0,str(Path(__file__).resolve().parent))
from plus_confirm_common import (CELL, CHUNKS, JOB, OUT, READER, STAGE, STARTS, STEP, TRUTH,
                                 WIDTH, N, MINIMUM, check, finite, inventory, meta, proof, validate)
from plus_common import environment
from plus_read import describe, hit, inspect, moment, rate, supported
from long_sampling_transport import canonical, log, read

LOGS = OUT/"logs"/JOB
FOLDER = OUT/"main"/CELL


def commands(prefix,stamp,kind,start,end):
    base = LOGS/prefix
    check(base.with_suffix(".status").read_bytes()==b"0\n"
          and not base.with_suffix(".stderr").read_bytes(),"command failure",prefix)
    lines = base.with_suffix(".jsonl" if kind=="summary" else ".log").read_bytes().splitlines()
    doc = [json.loads(s) for s in lines]
    check(all(canonical(r)==s for r,s in zip(doc,lines,strict=True)),"noncanonical log",prefix)
    ids = dict(stage=STAGE,cell=CELL,first=start,end=end)
    check(doc[0]==dict(event="start",stamp=stamp,**ids) and doc[-1]==dict(event="complete",**ids),
          "command stamps",prefix)
    payload = doc[1:-1]
    if kind=="summary":
        return payload
    check(sorted(r["chunk"] for r in payload)==list(range(start,end))
          and all(type(r["chunk"]) is int and r["event"]==kind and r["attempts"]==WIDTH
                  and (kind!="published" or r["seconds"]>0) for r in payload),"log IDs",prefix)
    return {r["chunk"]:r["sha256"] for r in payload}


def tree():
    names = [f"{CELL}-{j}{tag}" for j in STARTS for tag in ("","-verify")]+[CELL+"-summary"]
    expected = {f"{name}.{ext}" for name in names for ext in
                ("status","stderr","jsonl" if name.endswith("-summary") else "log")}
    active = {"read.jsonl","read.stderr","read.time"}
    inflight = LOGS/"inflight"
    check(not OUT.is_symlink() and not any(p.is_symlink() or p.name.startswith(".pending-")
          for p in OUT.rglob("*")) and {p.name for p in OUT.iterdir()}-active=={"main","logs"}
          and all(p.is_file() for p in OUT.iterdir() if p.name in active)
          and list((OUT/"main").iterdir())==[FOLDER] and list((OUT/"logs").iterdir())==[LOGS]
          and {p.name for p in LOGS.iterdir() if p!=inflight}==expected
          and all((LOGS/p).is_file() for p in expected)
          and {p.name for p in FOLDER.iterdir()}=={f"{j:05d}.json.gz" for j in range(CHUNKS)},
          "unexpected files or incomplete tree")
    if inflight.exists():
        # Snapshot pairing and contents are also reconciled against private packets by the coordinator.
        for path in inflight.iterdir():
            match = re.fullmatch(r"r-(w25-(?:(?:0|100|200|300)(?:-verify)?|summary))-[0-9]+-live-"+JOB,
                                 path.name)
            check(match and path.is_dir(),"unexpected inflight",path)
            name = match[1]
            out = ".jsonl" if name.endswith("-summary") else ".log"
            check({p.name for p in path.iterdir()}=={name+out,name+".stderr"}
                  and all(p.is_file() and (LOGS/p.name).read_bytes().startswith(p.read_bytes())
                          for p in path.iterdir()),"inflight contents",path)


def collect(deposit,worker):
    check(re.fullmatch("[0-9a-f]{40}",worker) and worker!=deposit,"worker REV")
    stamp = proof(deposit,READER)
    tree()
    stamp["plans"] = worker
    original = json.loads((LOGS/"w25-0.log").read_bytes().splitlines()[0])
    shell = original["stamp"]["blobs"]["briefs/short.sh"]
    check(re.fullmatch("[0-9a-f]{40}",shell),"worker dispatcher")
    stamp["blobs"]["briefs/short.sh"] = shell
    environment(JOB,worker,stamp["python"],stamp["packages"])
    ledger,rows = [],[]
    for start in STARTS:
        name = f"{CELL}-{start}"
        end = start+STEP
        pub = commands(name,stamp,"published",start,end)
        verified = commands(name+"-verify",stamp,"verify",start,end)
        for j in range(start,end):
            path = FOLDER/f"{j:05d}.json.gz"
            checksum = sha256(path.read_bytes()).hexdigest()
            check(pub[j]==verified[j]==checksum,"digest",j)
            ledger.append((CELL,j,checksum))
            rows.extend(read(path,meta(stamp,j),validate))
    check(len({h for _,_,h in ledger})==CHUNKS and len(rows)==N
          and commands(CELL+"-summary",stamp,"summary",0,CHUNKS)==[dict(event="inventory",**inventory(rows))],
          "confirmation ledger")
    log("manifest",stamp=stamp,deposit=deposit,stage=STAGE,cell=CELL,chunks=CHUNKS,attempts=N,
        commands=9,ordered_digest=sha256(canonical(ledger)).hexdigest())
    return rows


def design(m):
    cutoff = int(binom.ppf(.001,m,.95))-1
    size = float(binom.cdf(cutoff,m,.95))
    check(size<.001<=binom.cdf(cutoff+1,m,.95),"binomial cutoff",m)
    return dict(m=m,cutoff=cutoff,size=size,power93=float(binom.cdf(cutoff,m,.93)),
                power94=float(binom.cdf(cutoff,m,.94)),power945=float(binom.cdf(cutoff,m,.945)))


def decide(rows,holds):
    m = len(rows)
    k = sum(hit(r,TRUTH) for r in rows)
    narrow = sum(int(r["psi"]+.25*(r["lo"]-r["psi"])<=TRUTH<=r["psi"]+.25*(r["hi"]-r["psi"]))
                 for r in rows)
    check(0<=narrow<=k<=m<=N,"coverage order")
    p = float(binom.cdf(k,m,.95)) if m else None
    changed = float(binom.cdf(narrow,m,.95)) if m else None
    width_ok = bool(m and changed<.0001 and 20*(k-narrow)>=m)
    shifts = []
    if m>=2:
        e = np.asarray([r["psi"]-TRUTH for r in rows],dtype=float)
        for sign in (-1,1):
            s = moment(e-e.mean()+sign*.05)
            check(abs(s["mean"]-sign*.05)<1e-12 and abs(s["sd"]-float(e.std(ddof=1)))<1e-12,
                  "centering control")
            shifts.append(s)
    bias_ok = bool(shifts and shifts[0]["mean"] < -3.5*shifts[0]["mcse"]
                   and shifts[1]["mean"] > 3.5*shifts[1]["mcse"])
    verdict = "insufficient"
    if m>=MINIMUM:
        check((k<=design(m)["cutoff"])==(p<.001),"tail/decision disagreement")
        if p<.001:
            verdict = "alarm"
        else:
            verdict = "inconclusive" if holds or not width_ok else "no alarm"
    return dict(m=m,hits=k,p=p,coverage=verdict,holds=holds,shortened=rate(narrow,m),
                shortened_p=changed,decline=(k-narrow)/m if m else None,
                saturated=bool(m and 20*k<m),width_ok=width_ok,planted=shifts,bias_ok=bias_ok,
                bias_decision="stage 1 only",further_look=False)


def check_math():
    m = MINIMUM
    cutoff = design(m)["cutoff"]
    check(design(N)["power94"]>design(m)["power94"]>.98,"confirmation power")
    good = [dict(psi=TRUTH+x,lo=TRUTH+x-.2,hi=TRUTH+x+.2) for x in (-.1,.1)]
    bad = [dict(r,lo=r["psi"]-.01,hi=r["psi"]+.01) for r in good]
    def example(k,holds=None):
        return decide([good[i%2] if i<k else bad[i%2] for i in range(m)],holds or {})
    alarm,clear = example(cutoff),example(cutoff+1)
    saturated = example(0,{"hold":1})
    check(.0001<=alarm["p"]<.001<=clear["p"]<=.01 and alarm["coverage"]=="alarm"
          and clear["coverage"]=="no alarm" and clear["width_ok"] and clear["bias_ok"]
          and saturated["saturated"] and not saturated["width_ok"] and saturated["coverage"]=="alarm"
          and example(m,{"hold":1})["coverage"]=="inconclusive"
          and decide([dict(psi=.25,lo=.20,hi=.30)]*m,{})["coverage"]=="inconclusive"
          and decide((good*m)[:m-1],{})["coverage"]=="insufficient"
          and decide([],{})["p"] is None,"confirmation controls")


def report(rows):
    issues = inspect(CELL,rows)
    wrong_row = sum(r["issued"] and r["row"]!="T01.continuous" for r in rows)
    if wrong_row:
        issues["unexpected support row"] = wrong_row
    primary = [r for r in rows if supported(r)]
    issued = [r for r in rows if r["issued"]]
    point = [r for r in rows if finite(r["psi"])]
    flow = Counter()
    for r in rows:
        flow[(r["issued"],r["label"],r["row"],r["inference"],bool(r["warnings"]),
              r["failure"]["phase"] if r["failure"] else None)] += 1
    log("flow",cell=CELL,stage=STAGE,truth=TRUTH,issues=issues,dispositions=list(flow.items()),
        finite_points=rate(len(point),N),points_only=sum(not r["issued"] for r in point),
        failures=Counter(r["failure"]["phase"] for r in rows if r["failure"]),
        warning_types=Counter(w["category"] for r in rows for w in r["warnings"]),
        withheld=sum(r["supplies_inference"] is False for r in rows),
        invalid=sum(r["supplies_inference"] is True and not r["issued"] for r in rows),
        point_bias=moment([r["psi"]-TRUTH for r in point]),warned=rate(sum(bool(r["warnings"]) for r in rows),N),
        issued=rate(len(issued),N),supported_issued=rate(len(primary),N),
        support_given_issued=rate(len(primary),len(issued)),
        yield_supported=rate(sum(hit(r,TRUTH) for r in primary),N))
    groups = {"issued":issued,"primary":primary,"supported":[r for r in issued if r["label"]=="supported"],
              "experimental":[r for r in issued if r["label"]=="experimental"]}
    for key,group in groups.items():
        metrics = ("df","reference_df","factor","arm_count","correction","capped",
                   "training_rmse","training_q_rmse")
        diagnostics = {k:moment([r[k] for r in group if finite(r.get(k))]) for k in metrics}
        log("group",group=key,diagnostics=diagnostics,**describe(group,TRUTH))
        for flag in (False,True):
            log("warnings",group=key,warned=flag,
                **describe([r for r in group if bool(r["warnings"])==flag],TRUTH))
    complete = [r for r in primary if "capped" in r]
    log("capping",diagnosed=len(complete),capped_rows=sum(r["capped"] for r in complete),
        total_rows=sum(r["n"] for r in complete),
        any_capped=rate(sum(r["capped"]>0 for r in complete),len(complete)))
    return decide(primary,issues)


def main():
    check(sys.flags.isolated and len(sys.argv)==3,"isolated reader DEPOSIT REV")
    check_math()
    rows = collect(*sys.argv[1:])
    decision = report(rows)
    log("complete",cell=CELL,stage=STAGE,attempts=N,decision=decision,
        design=[design(MINIMUM),design(N)],confirmation_authorized=False)


if __name__=="__main__":
    main()
