"""Pinned inputs and structural checks. No estimator imports or calls."""
from collections import Counter
from importlib.metadata import version
import json
import math
import os
from pathlib import Path
import platform
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
OUT = Path("runs/E-plus-main")
JOB = "rmain-e-plus-a"
LIBRARY = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
PILOT = "fecf373d55ba5f71f7bef21ad6962b082fc4e462"
N, WIDTH, STEP = 5000, 50, 100
# seed block, n, p
CELLS = {"w25":(0,500,25), "w125":(0,500,125), "w250":(0,500,250),
         "strong":(0,500,250), "larger":(1,1000,250), "sites13":(2,546,1),
         "flat":(2,546,1), "sites26":(3,1092,1)}
THREADS = dict.fromkeys(("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS",
                         "BLIS_NUM_THREADS","NUMEXPR_NUM_THREADS","POLARS_MAX_THREADS"),"1")
PREVIOUS = {
    "E-stress-plus.md":"39f139e580e760c48f9e62cd4e5323626484ba04",
    "briefs/E-stress-plus-pilot.md":"0da1958b434b4b4cdda29a955b678f0dfc9b13f5",
    "probes/E/plus_pilot.py":"b27d5319cbf46bf12b2ba0a09965fbacd26d8f91",
    "briefs/R_worker.py":"30cf0c159ebbf14bbe2dd87016a85906d493ea00",
    "probes/R/long_sampling_transport.py":"0bbe7bff1501d0a41062692991abb1345b19de09",
    "runs/E-plus-pilot/pilot.jsonl":"1d661f47fde4c92dbf279090fb7211eb5136bd00",
    "runs/E-plus-pilot/pilot.status":"573541ac9702dd3969c9bc859d2b91ec1f7e6e56",
    "runs/E-plus-pilot/pilot.stderr":"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391",
    "runs/E-plus-pilot/pilot.time":"05cd0a8ed8039bcd7626005498d0480c7706256e",
    "runs/wave-e-plus-pilot.txt":"529a1c7d8aee2d661a9df05bdb9a89c93f3c5baa",
}
SOURCES = (*PREVIOUS,"briefs/short.sh","briefs/E-stress-plus-main.md",
           "E-stress-plus-pilot-results.md","probes/E/plus_worker.py",
           "probes/E/plus_common.py","probes/E/plus_main.py","probes/E/plus_read.py")


def check(ok,*why):
    if not ok:
        raise ValueError(str(why))


def git(root,*args):
    return subprocess.check_output(["git","-C",str(root),*args],text=True,timeout=12).strip()


def expected(cell):
    return "T01.continuous" if CELLS[cell][0]<2 else "T11.in_sample"


def site_fields(cell):
    if cell=="flat":
        return "matched_sites13_types","matched_sites13_responsive","matched draws from sites13"
    return "site_types","responsive","site response types"


def fit_seed(seed):
    import numpy as np
    return int(np.random.SeedSequence(seed+[1]).generate_state(1)[0])


def pilot():
    from scipy.stats import binom
    rows = [json.loads(s) for s in Path("runs/E-plus-pilot/pilot.jsonl").read_bytes().splitlines()]
    check(len(rows)==75 and rows[0]["revision"]==PILOT and rows[0]["pin"]==LIBRARY
          and rows[0]["stage"]==0 and rows[-1]==dict(event="complete",attempts=71,peak_kib=282060),
          "pilot incomplete")
    for row,(m,h) in zip(rows[1:3],[(4000,3755),(5000,4700)],strict=True):
        check(row["event"]=="design" and (row["m"],row["cutoff"])==(m,h)
              and binom.cdf(h,m,.95)<.001<=binom.cdf(h+1,m,.95)
              and abs(binom.cdf(h,m,.93)-row["power93"])<1e-12 and row["power93"]>.98,
              "design power")
    fixtures = ["arm159","arm160","inside","ratio","below","absent","largeonly"]
    for j,r in enumerate(rows[3:-1]):
        cell = tuple(CELLS)[j//8] if j<64 else fixtures[j-64]
        i = j%8 if j<64 else 0
        block = CELLS[cell][0] if j<64 else 4 if j<66 else 5
        seed = [20261219,505,0,block,i]
        status = {"arm159":"sparse_arm_plugin","below":"few_cluster_plugin"}.get(cell,"influence_curve")
        label = "experimental" if cell in ("arm159","below","ratio") else "supported"
        check((r["event"],r["cell"],r["index"],r["seed"],r["data_seed"],r["fit_seed"])==
              ("attempt",cell,i,seed,seed+[0],fit_seed(seed)) and r["failure"] is None
              and not r["warnings"] and r["label"]==label and r["inference"]==status
              and all(r[k] is True for k in ("initial_nonzero","issued","converged",
                      "control_ok","score_ok","curve_ok","supplies_inference"))
              and (j>=64 or r["row"]==expected(cell)), "pilot record",j)


def environment(job,rev,py,packages):
    lines = Path(f"runs/wave-{job}.txt").read_text().splitlines()
    check(lines[0]==LIBRARY+" "+rev and py+" library src cleverly __init__.py" in lines
          and all(k+" "+v in lines for k,v in {**packages,**THREADS}.items()),"environment",job)


def proof(rev,job):
    check(__debug__ and Path.cwd().resolve()==ROOT and git(ROOT,"rev-parse","HEAD")==rev,"plans")
    blobs = {}
    for f in SOURCES:
        check(Path(f).is_file() and not Path(f).is_symlink(),"source",f)
        key = git(ROOT,"hash-object","--no-filters",f)
        check(key==git(ROOT,"rev-parse","HEAD:./"+f)==PREVIOUS.get(f,key),"source changed",f)
        blobs[f] = key
    check(platform.machine()=="x86_64" and all(os.environ[k]==v for k,v in THREADS.items()),"runtime")
    packages = {k:version(k) for k in ("cleverly","numpy","scipy","pandas","scikit-learn")}
    py = platform.python_version()
    environment("e-plus-pilot",PILOT,py,packages)
    environment(job,rev,py,packages)
    pilot()
    return dict(plans=rev,library=LIBRARY,pilot=PILOT,python=py,packages=packages,
                threads=THREADS,blobs=blobs)


def meta(stamp,cell,j):
    return dict(stamp=stamp,stage=1,cell=cell,chunk=j,start=j*WIDTH,stop=(j+1)*WIDTH)


def finite(x):
    return type(x) in (float,int) and math.isfinite(x)


def valid_interval(r):
    return (r["supplies_inference"] is True and all(finite(r[k]) for k in ("psi","se","lo","hi"))
            and r["lo"]<=r["psi"]<=r["hi"] and r["se"]>0)


def validate(header,rows):
    cell = header["cell"]
    block,n,p = CELLS[cell]
    check(header["stage"]==1 and len(rows)==WIDTH,"stage/length")
    for i,r in enumerate(rows,header["start"]):
        seed = [20261219,505,1,block,i]
        check((r["event"],r["cell"],r["index"],r["seed"],r["fit_seed"],r["n"],r["p"])==
              ("attempt",cell,i,seed,fit_seed(seed),n,p) and r["seconds"]>0 and r["rss_kib"]>0
              and type(r["issued"]) is bool and r["issued"]==valid_interval(r)
              and all(set(w)=={"category","message"} for w in r["warnings"]),
              "record shape",cell,i)
        if r["failure"] is not None:
            check(set(r["failure"])=={"phase","category","message"},"incomplete failure")
        if r["failure"] is None:
            check(r["label"] in ("experimental","supported") and r["inference"]
                  and r["reason"] and isinstance(r["limits"],list) and type(r["supplies_inference"]) is bool
                  and (r["issued"] or not r["supplies_inference"]),"missing disposition",cell,i)
        if r["failure"] is None and r["issued"]:
            check(all(r[k] is True for k in ("converged","score_ok","curve_ok","control_ok"))
                  and type(r["initial_nonzero"]) is bool and 0<=r["capped"]<=n
                  and min(r["factor"],r["arm_count"],r["correction"])>0,"diagnostics",cell,i)
        if block>=2 and (r["failure"] is None or r["issued"] or "pair_key" in r):
            types,count,source = site_fields(cell)
            check(r["site_marker_source"]==source and len(r[types])==(13 if block==2 else 26)
                  and set(r[types])<={0,1} and r[count]==sum(r[types])
                  and (cell!="flat" or (r["latent"]==.06 and "site_types" not in r
                                        and "responsive" not in r)),"site types",cell,i)
        if r["issued"] or "pair_key" in r or r["failure"] is None or r["failure"]["phase"]!="generate":
            check(re.fullmatch("[0-9a-f]{64}",r.get("pair_key","")),"pair key",cell,i)


def inventory(rows):
    check(len(rows)==N,"count")
    return dict(attempts=N,issued=sum(r["issued"] for r in rows),
                labels=Counter(str(r["label"]) for r in rows),
                failures=sum(bool(r["failure"]) for r in rows),
                warned=sum(bool(r["warnings"]) for r in rows),performance="deferred")
