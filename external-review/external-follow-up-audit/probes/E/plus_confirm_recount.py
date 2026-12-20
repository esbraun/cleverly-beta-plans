"""Verify the frozen w25 confirmation only. No estimator, reader, draw or fitting code."""
from collections import Counter
import gzip
from hashlib import sha256
from importlib.metadata import version
import json
import math
import os
from pathlib import Path
import platform
import re
import sys

from numpy.random import SeedSequence

# Reuse only the independent reviewer's record and descriptive-statistic helpers.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from plus_recount import (compare, contents, describe, emit, git, lines, packed,
                          proportion, require, stats)

PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
WORKER = "63bf4ca9a36d96fdfa7215e124c1bda21713a096"
COLLECTION = "a468f449a2253aea5d0f750d0a8e079e1c9f2c02"
READOUT = "6195273b47a79dc804e653b40616af6db17a69e5"
DISPATCH = "0c32753a213bffd8e8c048834c5e6ca5a0e4d033"
ORDERED = "62cd5c8f91a16636ec3670e2cf562bafdd03a59cf8697d8a1204efadfd399443"
BASE = Path("runs/E-plus-confirm")
LOG = BASE / "logs/rmain-e-plus-confirm-a"
DATA = BASE / "main/w25"
TRIGGER = Path("runs/E-plus-main/recount.jsonl")
OBJECTS = {
    BASE/"main": "804332a6db5b9c81e3113c7223fd9430739cf6db",
    BASE/"logs": "2e4d3e792af87f19bf7cbbd005b16ebab4385c57",
    BASE/"read.jsonl": "2a0e3bdee8c1e96a6bf748e32e6b87a2ad93fb24",
    BASE/"read.time": "d29cbbf24c66c28c6510398536c520fc7017836f",
    BASE/"read.status": "573541ac9702dd3969c9bc859d2b91ec1f7e6e56",
    BASE/"read.stderr": "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391",
    Path("runs/wave-rmain-e-plus-confirm-a.txt"): "26b3c00a903754c4ddb82f44118d83f0d5389d16",
    Path("runs/wave-e-plus-confirm-read.txt"): "714c43590067be94ad62a104dee090146e09df15",
    Path("probes/E/plus_recount.py"): "0cb26a045ca4d71949a1092f78f09ce5182c84d3",
    TRIGGER: "00b13611eb6e8f036aebc092ba6fde296bade3f5",
}
CELL, STAGE, N, FLOOR, T = "w25", 2, 20000, 16000, .25
WINDOWS = (0, 100, 200, 300)


def authenticate():
    rev = git("rev-parse", "HEAD")
    require(sys.flags.isolated and __debug__ and sys.argv[1:]==[rev], "invocation")
    for path, oid in OBJECTS.items():
        require(git("rev-parse","HEAD:./"+str(path))==oid, path)
        if path not in (BASE/"main",BASE/"logs"):
            require(path.is_file() and not path.is_symlink()
                    and git("hash-object","--no-filters",str(path))==oid, path)
    require(contents(BASE/"read.status")==b"0\n" and not contents(BASE/"read.stderr"),
            "original reader status")
    prior = lines(TRIGGER)
    d = prior[1]["decision"]
    require(prior[-1]["agreement"] is True and prior[-1]["confirm_review"]==[CELL]
            and prior[1]["cell"]==CELL and (d["hits"],d["m"])==(4704,5000)
            and d["coverage"]=="confirm" and .0001<=d["p"]<=.01, "stage one trigger")
    doc = lines(BASE/"read.jsonl")
    stamp = doc[0]["stamp"]
    require(len(doc)==16 and doc[0]==dict(event="manifest",cell=CELL,stage=STAGE,attempts=N,
            chunks=400,commands=9,deposit=COLLECTION,ordered_digest=ORDERED,stamp=stamp)
            and stamp["plans"]==WORKER and stamp["library"]==PIN
            and stamp["pilot"]=="fecf373d55ba5f71f7bef21ad6962b082fc4e462", "manifest")
    for name,oid in stamp["blobs"].items():
        actual = DISPATCH if name=="briefs/short.sh" else git("hash-object","--no-filters",name)
        require(actual==oid, name)
    env = contents(Path("runs/wave-e-plus-confirm-recount.txt")).decode().splitlines()
    require(env[0].split()==[PIN,rev] and platform.machine()=="x86_64"
            and platform.python_version()==stamp["python"]
            and all(version(k)==v and k+" "+v in env for k,v in stamp["packages"].items())
            and all(os.environ[k]==v=="1" for k,v in stamp["threads"].items()), "runtime")
    return rev,stamp,doc


def check_layout():
    active = {"recount.jsonl","recount.stderr","recount.time"}
    require(not BASE.is_symlink() and not any(p.is_symlink() or p.name.startswith(".pending-")
            for p in BASE.rglob("*"))
            and {p.name for p in BASE.iterdir()}-active==
            {"main","logs","read.status","read.stderr","read.time","read.jsonl"}
            and all(p.is_file() for p in BASE.iterdir() if p.name in active)
            and list((BASE/"main").iterdir())==[DATA] and list((BASE/"logs").iterdir())==[LOG]
            and sorted(p.name for p in DATA.iterdir())==[f"{j:05d}.json.gz" for j in range(400)],
            "unexpected intake")
    stems = [f"w25-{j}{tag}" for j in WINDOWS for tag in ("","-verify")]+["w25-summary"]
    expected = {s+"."+ext for s in stems for ext in
                ("status","stderr","jsonl" if s=="w25-summary" else "log")}
    require({p.name for p in LOG.iterdir() if p.name!="inflight"}==expected
            and (not (LOG/"inflight").exists() or (LOG/"inflight").is_dir()), "command inventory")


def command(stem, start, stop, stamp):
    path = LOG/stem
    require(contents(path.with_suffix(".status"))==b"0\n" and
            not contents(path.with_suffix(".stderr")), stem)
    summary = stem=="w25-summary"
    first,*payload,last = lines(path.with_suffix(".jsonl" if summary else ".log"))
    ids = dict(cell=CELL,stage=STAGE,first=start,end=stop)
    require(first==dict(event="start",stamp=stamp,**ids) and last==dict(event="complete",**ids),
            stem)
    if summary:
        return payload
    kind = "verify" if stem.endswith("-verify") else "published"
    require(sorted(r["chunk"] for r in payload)==list(range(start,stop)) and
            all(r["event"]==kind and r["attempts"]==50 and
                (kind=="verify" or r["seconds"]>0) for r in payload), stem)
    return {r["chunk"]:r["sha256"] for r in payload}


def validate(r, i):
    seed = [20261219,505,2,0,i]
    fit_id = int(SeedSequence(seed+[1]).generate_state(1)[0])
    require((r["event"],r["cell"],r["index"],r["seed"],r["data_seed"],r["fit_seed"],
             r["n"],r["p"])==("attempt","w25",i,seed,seed+[0],fit_id,500,25)
            and type(r["index"]) is int and re.fullmatch("[0-9a-f]{64}",r["pair_key"]), ("id",i))
    # The frozen readout claims all 20,000 issued, supported and unwarned.
    # Any contradiction stops the entire verification. No rows can be dropped.
    require(r["failure"] is None and r["warnings"]==[] and r["issued"] is True
            and r["supplies_inference"] is True and 0<r["se"] and r["lo"]<=r["psi"]<=r["hi"]
            and all(type(r[k]) in (float,int) and math.isfinite(r[k]) for k in
                    ("psi","se","lo","hi","df","arm_count","factor","correction",
                     "training_rmse","training_q_rmse","seconds","rss_kib")), ("return",i))
    require((r["label"],r["row"],r["inference"])==
            ("supported","T01.continuous","influence_curve")
            and r["limits"]==[] and r["reason"].startswith("Row T01.continuous covers this configuration.")
            and "rate condition" in r["reason"] and "result.assess()" in r["reason"], ("label",i))
    count = min(r["treated"],500-r["treated"])
    require(type(r["treated"]) is int and count>=160 and r["arm_count"]>=160
            and abs(count-r["arm_count"])<1e-7 and abs(count-r["factor"])<1e-7
            and r["reference_df"] is None and r["capped"]==0
            and min(r["training_rmse"],r["training_q_rmse"])>=0
            and min(r["seconds"],r["rss_kib"],r["df"],r["correction"])>0
            and type(r["initial_nonzero"]) is bool
            and all(r[k] is True for k in ("converged","curve_ok","control_ok","score_ok")),
            ("diagnostics",i))


def collect(stamp):
    check_layout()
    hashes,rows = [],[]
    for start in WINDOWS:
        stem = f"w25-{start}"
        published = command(stem,start,start+100,stamp)
        require(published==command(stem+"-verify",start,start+100,stamp), stem)
        for j in range(start,start+100):
            path = DATA/f"{j:05d}.json.gz"
            raw = contents(path)
            h = sha256(raw).hexdigest()
            require(h==published[j], path)
            hashes.append([CELL,j,h])
            plain = gzip.decompress(raw)
            chunk = json.loads(plain)
            meta = dict(stamp=stamp,cell=CELL,stage=STAGE,chunk=j,start=j*50,stop=(j+1)*50)
            require(set(chunk)=={"meta","rows"} and plain==packed(chunk)
                    and packed(chunk["meta"])==packed(meta) and len(chunk["rows"])==50, path)
            for row in chunk["rows"]:
                validate(row,len(rows))
                rows.append(row)
    require(len({h for _,_,h in hashes})==400 and sha256(packed(hashes)).hexdigest()==ORDERED,
            "ordered digest")
    require(len(rows)==N==len({r["pair_key"] for r in rows})
            and any(r["initial_nonzero"] for r in rows), "census or initial score")
    require(command("w25-summary",0,400,stamp)==[dict(event="inventory",attempts=N,
            labels=Counter(r["label"] for r in rows),warned=0,failures=0,issued=N,
            performance="deferred")], "terminal inventory")
    return rows


def tail(m, a, b, k=None):
    """CDF at k for probability a/b, or find the last CDF below .001.

    All masses have denominator b**m. Descend from m successes, retaining
    the two adjacent CDF numerators at the first crossing.
    """
    den = total = b**m
    mass = a**m
    for j in range(m,0,-1):
        above = total
        total -= mass
        if (k is None and 1000*total<den) or j-1==k:
            if k is None:
                require(1000*total<den<=1000*above, ("critical pair",m))
            return j-1,total,den,above
        mass,rem = divmod(mass*j*(b-a),(m-j+1)*a)
        require(rem==0, "binomial recurrence")
    raise ValueError("no threshold")


def design(m):
    k,size,den,above = tail(m,19,20)
    d = dict(m=m,cutoff=k,size=size/den)
    for key,a,b in (("power93",93,100),("power94",47,50),("power945",189,200)):
        _,num,denom,_ = tail(m,a,b,k)
        d[key] = num/denom
    return d,above/den


def decision(rows, cutoff):
    m = len(rows)
    require(m==N and m>=FLOOR,"insufficient primary denominator")
    k = sum(r["lo"]<=T<=r["hi"] for r in rows)
    short = sum((3*r["psi"]+r["lo"])/4<=T<=(3*r["psi"]+r["hi"])/4 for r in rows)
    require(0<=short<=k<m, "unexpected hit order")
    _,p,den,_ = tail(m,19,20,k)
    _,shrunken,_,_ = tail(m,19,20,short)
    alarm = 1000*p<den
    require(alarm==(k<=cutoff), "threshold disagreement")
    width_ok = 10000*shrunken<den and 20*(k-short)>=m
    errors = [r["psi"]-T for r in rows]
    center = stats(errors)
    shifts = []
    for signed in (-.05,.05):
        fit = stats(e-center["mean"]+signed for e in errors)
        require(abs(fit["mean"]-signed)<1e-12 and abs(fit["sd"]-center["sd"])<1e-12,
                "signed control")
        shifts.append(fit)
    bias_ok = shifts[0]["mean"] < -3.5*shifts[0]["mcse"] and shifts[1]["mean"] > 3.5*shifts[1]["mcse"]
    return dict(m=m,hits=k,p=p/den,coverage="alarm" if alarm else
                "no alarm" if width_ok else "inconclusive",holds={},
                shortened=proportion(short,m),shortened_p=shrunken/den,decline=(k-short)/m,
                saturated=20*k<m,width_ok=width_ok,planted=shifts,bias_ok=bias_ok,
                bias_decision="stage 1 only",further_look=False)


def reconcile(rows,doc,designs):
    # Every row already passed the frozen all-issued flow checks. Rebuild
    # each group and warning stratum, preserving undefined rates for empty groups.
    checks = iter(doc[1:])
    def match(event, **fields):
        compare(dict(event=event,**fields),next(checks),event)

    primary = [r for r in rows if r["issued"] and r["label"]=="supported"
               and r["row"]=="T01.continuous"]
    verdict = decision(primary,designs[-1]["cutoff"])
    flow = Counter((r["issued"],r["label"],r["row"],r["inference"],bool(r["warnings"]),None)
                   for r in rows)
    match("flow",cell=CELL,stage=STAGE,truth=T,issues={},dispositions=list(flow.items()),
          failures={},finite_points=proportion(N,N),points_only=0,issued=proportion(N,N),
          invalid=0,withheld=0,warning_types={},warned=proportion(0,N),
          point_bias=stats(r["psi"]-T for r in rows),supported_issued=proportion(len(primary),N),
          support_given_issued=proportion(len(primary),N),yield_supported=proportion(verdict["hits"],N))
    metrics = ("arm_count","factor","df","reference_df","capped","correction",
               "training_rmse","training_q_rmse")
    groups = {"issued":[r for r in rows if r["issued"]],"primary":primary,
              "supported":[r for r in rows if r["label"]=="supported"],
              "experimental":[r for r in rows if r["label"]=="experimental"]}
    for name,part in groups.items():
        diagnostics = {k:stats(r[k] for r in part if r[k] is not None) for k in metrics}
        desc = describe(part,T)
        match("group",group=name,diagnostics=diagnostics,**desc)
        if name=="primary":
            primary_stats = dict(diagnostics=diagnostics,**desc)
        for flag in (False,True):
            match("warnings",group=name,warned=flag,
                  **describe([r for r in part if bool(r["warnings"])==flag],T))
    match("capping",diagnosed=len(primary),capped_rows=sum(r["capped"] for r in primary),
          total_rows=sum(r["n"] for r in primary),any_capped=proportion(0,len(primary)))
    match("complete",cell=CELL,stage=STAGE,attempts=N,decision=verdict,
          design=designs,confirmation_authorized=False)
    require(next(checks,None) is None, "extra record")
    emit("decision",stage=STAGE,cell=CELL,truth=T,primary=primary_stats,decision=verdict,
         support_forms=sorted({r["reason"] for r in primary}),limits=[],warnings=0,failures=0)


def main():
    rev,stamp,doc = authenticate()
    rows = collect(stamp)
    emit("inventory",library=PIN,worker=WORKER,collection=COLLECTION,readout=READOUT,
         plans=rev,stage=STAGE,cell=CELL,attempts=len(rows),commands=9,chunks=400,
         ordered_digest=ORDERED)
    designs,neighbors = zip(*(design(n) for n in (FLOOR,N)))
    emit("design",design=designs,cdf_one_above_cutoff=neighbors)
    reconcile(rows,doc,designs)
    emit("complete",agreement=True,reader_records=len(doc),attempts=N,
         confirmation_authorized=False,further_look=False,bias_decision="stage 1 only")


if __name__=="__main__":
    main()
