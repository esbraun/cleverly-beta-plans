"""One isolated E-plus stage-one recount from immutable records. No draws or fits."""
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
import subprocess
import sys

from numpy.random import SeedSequence
from scipy.stats import beta

PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
WORKER = "74da2b23e4106fdc51ba1029af5fbc971ad36504"
COLLECTION = "9914ec933a821458e6a1f9fc715d9ba5f71205ad"
READER = "8f0efd8ff62fecd46ba6a0b7d8d8078b1b314672"
ORDERED = "9a8db4862ddf0da1e9fd251b64977c8451f20e372c7f9286d22d0f273dad8855"
BASE = Path("runs/E-plus-main")
LOG = BASE / "logs/rmain-e-plus-a"
OBJECTS = {
    BASE / "main": "e88903f48f633f25141b2c6b1494d8915b9fc84b",
    BASE / "logs": "88644be5be7854aa0afeb676bafe05911c82a838",
    BASE / "read.jsonl": "f1a8efc9a7d60b734b5f8a1b1b00f3c07f5ced54",
    BASE / "read.stderr": "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391",
    BASE / "read.status": "573541ac9702dd3969c9bc859d2b91ec1f7e6e56",
    BASE / "read.time": "ecaf64665e1d69e2964e9749635938d10a6a8fed",
    Path("runs/wave-rmain-e-plus-a.txt"): "cf1549b866da2e8826dfc7f3df969bb6969c4571",
    Path("runs/wave-e-plus-read.txt"): "6b2388be97ccd03ba12a5ca44eee4b730ab01cf8",
}
# Block, patient count, number of covariates. Order fixes the digest.
DESIGN = {"w25": (0,500,25), "w125": (0,500,125), "w250": (0,500,250),
          "strong": (0,500,250), "larger": (1,1000,250),
          "sites13": (2,546,1), "flat": (2,546,1), "sites26": (3,1092,1)}
PAIRS = [("w125","w25"), ("w250","w25"), ("w250","w125"),
         ("strong","w250"), ("sites13","flat")]
SIZE = (140, 70) + (30,)*5 + (31,)*6


def require(ok, where):
    if not ok:
        raise ValueError(str(where))


def packed(obj):
    return json.dumps(obj, allow_nan=False, separators=(",", ":"), sort_keys=True).encode()


def emit(event, **values):
    print(packed(dict(event=event, **values)).decode(), flush=True)


def git(*args):
    return subprocess.check_output(["git", *args], text=True, timeout=30).strip()


def contents(path):
    require(path.is_file() and not path.is_symlink(), path)
    return path.read_bytes()


def lines(path):
    data = contents(path).splitlines()
    records = [json.loads(line) for line in data]
    require(all(packed(r) == s for r,s in zip(records, data, strict=True)), path)
    return records


def authenticate():
    rev = git("rev-parse", "HEAD")
    require(sys.argv[1:] == [rev] and sys.flags.isolated and __debug__, "invocation")
    for path, oid in OBJECTS.items():
        require(git("rev-parse", "HEAD:./"+str(path)) == oid, path)
        if path not in (BASE/"logs", BASE/"main"):
            require(git("hash-object", "--no-filters", str(path)) == oid, path)
    require(not BASE.is_symlink() and not any(p.is_symlink() or p.name.startswith(".pending-")
            for p in BASE.rglob("*")), "unsafe or incomplete intake")
    active = {"recount.jsonl", "recount.stderr", "recount.time"}
    require({p.name for p in BASE.iterdir()} - active ==
            {"logs","main","read.jsonl","read.time","read.status","read.stderr"}
            and all(p.is_file() for p in BASE.iterdir() if p.name in active)
            and list((BASE/"logs").iterdir()) == [LOG]
            and {p.name for p in (BASE/"main").iterdir()} == set(DESIGN), "intake inventory")
    require(contents(BASE/"read.status").strip()==b"0" and not contents(BASE/"read.stderr"),
            "first reader status")
    records = lines(BASE/"read.jsonl")
    head = records[0]
    stamp = head["stamp"]
    require(len(records)==251 and head == dict(event="manifest", stamp=stamp, attempts=40000,
            chunks=800, commands=24, deposit=COLLECTION, ordered_digest=ORDERED)
            and stamp["plans"]==WORKER and stamp["library"]==PIN
            and stamp["pilot"]=="fecf373d55ba5f71f7bef21ad6962b082fc4e462", "first manifest")
    for name, blob in stamp["blobs"].items():
        actual = ("d929ff59d7c735de11d9c23df2369695682045fd" if name=="briefs/short.sh"
                  else git("hash-object","--no-filters",name))
        require(actual==blob, name)
    env = contents(Path("runs/wave-e-plus-recount.txt")).decode().splitlines()
    require(env[0].split()==[PIN,rev] and platform.machine()=="x86_64"
            and platform.python_version()==stamp["python"]
            and all(version(k)==v and k+" "+v in env for k,v in stamp["packages"].items())
            and all(os.environ[k]==v=="1" for k,v in stamp["threads"].items()), "runtime")
    expected = {cell+"-"+suffix+"."+ext for cell in DESIGN
                for suffix in ("0","0-verify","summary")
                for ext in ("status","stderr","jsonl" if suffix=="summary" else "log")}
    require({p.name for p in LOG.iterdir() if p.name!="inflight"}==expected
            and (not (LOG/"inflight").exists() or (LOG/"inflight").is_dir()), "command logs")
    return rev, stamp, records


def command(cell, suffix, stamp):
    prefix = LOG / (cell+"-"+suffix)
    require(contents(prefix.with_suffix(".status")).strip()==b"0"
            and not contents(prefix.with_suffix(".stderr")), prefix)
    start, *body, end = lines(prefix.with_suffix(".jsonl" if suffix=="summary" else ".log"))
    require(start==dict(event="start", stamp=stamp, cell=cell, first=0, end=100)
            and end==dict(event="complete", cell=cell, first=0, end=100), prefix)
    if suffix=="summary":
        return body
    kind = "published" if suffix=="0" else "verify"
    require(sorted(r["chunk"] for r in body)==list(range(100))
            and all(r["event"]==kind and r["attempts"]==50 for r in body), prefix)
    return {r["chunk"]:r["sha256"] for r in body}


def intake(stamp):
    cells, hashes = {}, []
    for cell in DESIGN:
        folder = BASE/"main"/cell
        require(sorted(p.name for p in folder.iterdir())==
                [f"{j:05d}.json.gz" for j in range(100)], cell)
        digests = command(cell,"0",stamp)
        require(digests==command(cell,"0-verify",stamp), cell)
        rows = []
        for j in range(100):
            path = folder/f"{j:05d}.json.gz"
            raw = contents(path)
            h = sha256(raw).hexdigest()
            require(h==digests[j], path)
            hashes.append([cell,j,h])
            payload = gzip.decompress(raw)
            chunk = json.loads(payload)
            meta = dict(stage=1, stamp=stamp, cell=cell, chunk=j, start=50*j, stop=50*(j+1))
            require(set(chunk)=={"meta","rows"} and packed(chunk)==payload and
                    packed(chunk["meta"])==packed(meta) and len(chunk["rows"])==50, path)
            for r in chunk["rows"]:
                check_row(cell, len(rows), r)
                rows.append(r)
        require(command(cell,"summary",stamp)==[dict(event="inventory", attempts=5000,
                labels=Counter(r["label"] for r in rows), warned=sum(bool(r["warnings"]) for r in rows),
                issued=5000, failures=0, performance="deferred")], (cell,"inventory"))
        cells[cell] = rows
    require(len({x[2] for x in hashes})==800 and sha256(packed(hashes)).hexdigest()==ORDERED,
            "ordered ledger")
    for a,b in PAIRS:
        for u,v in zip(cells[a],cells[b],strict=True):
            require(all(u[k]==v[k] for k in ("seed","fit_seed","pair_key","treated"))
                    and (b!="flat" or u["site_types"]==v["matched_sites13_types"]),
                    (a,b,u["index"]))
    return cells


def site_keys(cell):
    if cell=="flat":
        return "matched_sites13_types", "matched_sites13_responsive", "matched draws from sites13"
    return "site_types", "responsive", "site response types"


def check_row(cell, i, r):
    block,n,p = DESIGN[cell]
    key = cell,i
    seed = [20261219,505,1,block,i]
    require((r["event"],r["cell"],r["index"],r["n"],r["p"],r["seed"],r["fit_seed"])==
            ("attempt",cell,i,n,p,seed,int(SeedSequence(seed+[1]).generate_state(1)[0]))
            and re.fullmatch("[0-9a-f]{64}",r["pair_key"]) and 0<r["treated"]<n, key)
    # This frozen deposit reports all attempts finite, issued, valid and diagnostic-complete.
    # Any counterexample halts verification. Never remove one from a denominator.
    require(r["failure"] is None and r["supplies_inference"] is True and r["issued"] is True
            and all(math.isfinite(r[k]) for k in ("lo","psi","hi","se","df","factor",
                "arm_count","correction","seconds","rss_kib"))
            and r["lo"]<=r["psi"]<=r["hi"]
            and min(r[k] for k in ("se","df","factor","arm_count","correction","seconds","rss_kib"))>0
            and 0<=r["capped"]<=n and type(r["initial_nonzero"]) is bool
            and all(r[k] is True for k in ("converged","curve_ok","score_ok","control_ok"))
            and all(set(w)=={"category","message"} and w["message"] for w in r["warnings"]), key)
    site = block>=2
    eligible = r["arm_count"]>=160
    if site:
        sizes = SIZE*(2 if block==3 else 1)
        J = len(sizes)
        types,count,source = site_keys(cell)
        markers = r[types]
        risk = .06 if cell=="flat" else .6*sum(m*s for m,s in zip(markers,sizes,strict=True))/n
        kish = n*n/sum(s*s for s in sizes)
        infl = math.sqrt((J-1)/J * math.fsum(s/(n-s) for s in sizes))
        ratio = J*max(sizes)/n
        require(len(markers)==J==r["groups"] and set(markers)<={0,1}
                and sum(markers)==r[count] and r["site_marker_source"]==source
                and (cell!="flat" or ("site_types" not in r and "responsive" not in r))
                and abs(r["latent"]-risk)<1e-12 and abs(r["kish"]-kish)<1e-8
                and abs(r["imbalance"]-ratio)<1e-10 and abs(r["inflation"]-infl)<1e-10
                and 0<r["effective"]<=kish+1e-8 and math.isfinite(r["reference_df"])
                and r["reference_df"]>0, key)
        eligible &= (J>=10 and round(ratio,2)<=3.34 and infl<=1.07
                     and 9<=math.floor(r["effective"]+.5)<40)
    else:
        require(abs(min(r["treated"],n-r["treated"])-r["arm_count"])<1e-7
                and r["reference_df"] is None
                and min(r["training_rmse"],r["training_q_rmse"])>=0, key)
    row = "T11.in_sample" if site else "T01.continuous"
    if eligible:
        require((r["label"],r["row"],r["inference"])==("supported",row,"influence_curve")
                and r["reason"].startswith("Row "+row+" covers this configuration.")
                and "rate condition" in r["reason"] and "result.assess()" in r["reason"], key)
        if site:
            require(all(term in " ".join(r["limits"]) for term in
                        ("2 to 18 rows","3.34","no fewer than 10","rerun is pending")), key)
        else:
            require(r["limits"]==[], key)
    else:
        require(site and 3<=r["effective"]<8.5 and r["arm_count"]>=160
                and (r["label"],r["row"],r["inference"])==("experimental",None,"few_cluster_plugin")
                and r["reason"].startswith("No registered study covers this configuration.")
                and "Student t reference" in r["reason"] and "F28" in r["reason"]
                and r["limits"]==[], key)

def compare(a, b, key):
    if isinstance(a,dict):
        require(isinstance(b,dict) and a.keys()==b.keys(), key)
        for k,v in a.items():
            compare(v,b[k],key+"/"+k)
    elif isinstance(a,(list,tuple)):
        require(isinstance(b,list) and len(a)==len(b), key)
        for j,(x,y) in enumerate(zip(a,b,strict=True)):
            compare(x,y,key+"/"+str(j))
    elif type(a) is float:
        tol = 0.0 if key.endswith(("/p","/shortened_p")) else 1e-11
        require(math.isclose(a,b,rel_tol=1e-10,abs_tol=tol), (key,a,b))
    else:
        require(type(a) is type(b) and a==b, (key,a,b))


def proportion(k,m):
    if not m:
        return dict(k=0,m=0,q=None,mcse=None,cp99=None)
    low = float(beta.ppf(.005,k,m+1-k)) if k else 0.
    high = 1.-float(beta.ppf(.005,m-k,k+1)) if k<m else 1.
    return dict(k=k,m=m,q=k/m,mcse=math.sqrt(k*(m-k)/m**3),cp99=[low,high])


def stats(values):
    xs = list(values)
    n = len(xs)
    avg = math.fsum(xs)/n if n else None
    sd = math.sqrt(math.fsum((x-avg)**2 for x in xs)/(n-1)) if n>1 else None
    return dict(n=n,mean=avg,sd=sd,mcse=sd/math.sqrt(n) if n>1 else None)


def lower_tail(k,m):
    # Sum C(m,j) * 19**j exactly for j=0..k, common denominator 20**m.
    weight = total = 1
    for j in range(1,k+1):
        weight, rest = divmod(weight*19*(m-j+1),j)
        require(rest==0,"integer recurrence")
        total += weight
    return total


def hit(r,t):
    return int(r["lo"]<=t<=r["hi"])


def describe(rs,t):
    m = len(rs)
    bias = stats(r["psi"]-t for r in rs)
    ratio = math.sqrt(math.fsum(r["se"]**2 for r in rs)/m)/bias["sd"] if bias["sd"] else None
    return dict(coverage=proportion(sum(hit(r,t) for r in rs),m),bias=bias,
                width=stats(r["hi"]-r["lo"] for r in rs),rms_se_to_sd=ratio)


def decide(rs,t,shift,holds):
    m = len(rs)
    require(m>=4000, "insufficient primary count")
    k = sum(hit(r,t) for r in rs)
    short = sum((3*r["psi"]+r["lo"])/4<=t<=(3*r["psi"]+r["hi"])/4 for r in rs)
    den = 20**m
    orig, narrow = lower_tail(k,m), lower_tail(short,m)
    near = 10000*orig>=den and 100*orig<=den
    width_ok = 10000*narrow<den and (k-short)*20>=m
    errs = [r["psi"]-t for r in rs]
    base = stats(errs)
    plants = [stats(e-base["mean"]+d for e in errs) for d in (-shift,shift)]
    neg,pos = plants
    bias_ok = neg["mean"] < -3.5*neg["mcse"] and pos["mean"] > 3.5*pos["mcse"]
    cov = "alarm" if 1000*orig<den else "inconclusive" if holds or not width_ok else "no alarm"
    bias = ("alarm" if abs(base["mean"])>3.5*base["mcse"] else
            "inconclusive" if holds or not bias_ok else "no alarm")
    return dict(m=m,hits=k,p=orig/den,near=near,holds=holds,
                coverage="confirm" if near else cov,shortened=proportion(short,m),
                shortened_p=narrow/den,decline=(k-short)/m,saturated=k*20<m,width_ok=width_ok,
                bias=bias,error=base,planted=plants,bias_ok=bias_ok)


def recount(cell,rows,records):
    site = DESIGN[cell][0]>=2
    t = .06 if site else .25
    def match(event,**data):
        compare(dict(event=event,cell=cell,**data),next(records),cell+"/"+event)

    primary = [r for r in rows if r["label"]=="supported"]
    other = [r for r in rows if r["label"]=="experimental"]
    warns = Counter(w["category"] for r in rows for w in r["warnings"])
    holds = {}
    affected = [r for r in rows if r["warnings"]]
    nconv = sum(any(w["category"]=="ConvergenceWarning" for w in r["warnings"]) for r in rows)
    if nconv:
        holds["learner convergence"] = nconv
    if not any(r["initial_nonzero"] for r in rows):
        holds["zero initial scores"] = 1
    flows = Counter(("issued",r["label"],r["row"],r["inference"],bool(r["warnings"])) for r in rows)
    match("flow",truth=t,issues=holds,dispositions=list(flows.items()),failures={},
          finite_points=proportion(5000,5000),points_only=0,issued=proportion(5000,5000),
          invalid=0,withheld=0,warning_types=warns,warned=proportion(len(affected),5000),
          point_bias=stats(r["psi"]-t for r in rows),
          supported_issued=proportion(len(primary),5000),support_given_issued=proportion(len(primary),5000),
          yield_supported=proportion(sum(hit(r,t) for r in primary),5000))

    field,count,source = site_keys(cell)
    diag = ["arm_count","factor","correction","df","reference_df","capped"]
    diag += ["effective","inflation","latent",count] if site else ["training_q_rmse","training_rmse"]
    marker = dict(site_marker_source=source) if site else {}
    for name,part in (("issued",rows),("primary",primary),("supported",primary),("experimental",other)):
        metrics = {k:stats(r[k] for r in part if r[k] is not None) for k in diag}
        desc = describe(part,t)
        match("group",group=name,diagnostics=metrics,**marker,**desc)
        if name=="primary":
            main_metrics = metrics
            main_desc = desc
            match("capping",diagnosed=len(part),capped_rows=sum(r["capped"] for r in part),
                  total_rows=sum(r["n"] for r in part),
                  any_capped=proportion(sum(r["capped"]>0 for r in part),len(part)))
        for flag in (False,True):
            match("warnings",group=name,warned=flag,
                  **describe([r for r in part if bool(r["warnings"])==flag],t))
        if site:
            for pattern in ("none","any"):
                match("sites",group=name,pattern=pattern,**marker,
                      **describe([r for r in part if bool(r[count])==(pattern=="any")],t))
            for j in sorted({r[count] for r in part}):
                match("sites",group=name,**{count:j},**marker,
                      **describe([r for r in part if r[count]==j],t))
            for s in sorted({tuple(r[field][::13]) for r in part}):
                match("largest",group=name,pattern=s,**marker,
                      **describe([r for r in part if tuple(r[field][::13])==s],t))

    result = decide(primary,t,.03 if site else .05,holds)
    unique = {packed([r["reason"],r["limits"]]) for r in rows}
    emit("decision",cell=cell,truth=t,attempts=len(rows),support_forms=[json.loads(x) for x in sorted(unique)],
         experimental=[dict(index=r["index"],K=r["effective"],hit=hit(r,t)) for r in other],
         warnings=[dict(index=r["index"],hit=hit(r,t),label=r["label"],messages=r["warnings"])
                   for r in affected],primary=main_desc,diagnostics=main_metrics,
         quiet=describe([r for r in primary if not r["warnings"]],t),
         no_markers=describe([r for r in primary if not r[count]],t) if site else None,
         **marker,decision=result)
    return result


def main():
    rev,stamp,doc = authenticate()
    cells = intake(stamp)
    emit("inventory",plans=rev,worker=WORKER,collection=COLLECTION,reader=READER,library=PIN,
         chunks=800,attempts=40000,ordered_digest=ORDERED,commands=24)
    records = iter(doc[1:])
    decisions = {cell:recount(cell,rows,records) for cell,rows in cells.items()}
    for a,b in PAIRS:
        t = .06 if a=="sites13" else .25
        availability = Counter()
        changes,errors = [],[]
        for x,y in zip(cells[a],cells[b],strict=True):
            code = "".join("1" if r["label"]=="supported" else "0" for r in (x,y))
            availability[code] += 1
            if code=="11":
                changes.append(hit(x,t)-hit(y,t))
                errors.append(x["psi"]-y["psi"])
        pair = dict(first=a,second=b,availability=availability,coverage=stats(changes),bias=stats(errors))
        compare(dict(event="paired",**pair),next(records),a+"/"+b)
        emit("paired",**pair)
    near = [cell for cell,res in decisions.items() if res["near"]]
    compare(dict(event="complete",attempts=40000,confirm_review=near,
                 confirm_attempts_per_trigger=20000,confirmation_authorized=False,
                 decisions=decisions),next(records),"complete")
    require(next(records,None) is None,"extra reader record")
    emit("complete",agreement=True,reader_records=len(doc),attempts=40000,confirm_review=near,
         confirmation_authorized=False)


if __name__=="__main__":
    main()
