"""Only w25 qualified. Stage 2 has one independent 4R sample and one decision."""
from collections import Counter
import json
from pathlib import Path
import re

import plus_common as first
from plus_common import ROOT, WIDTH, STEP, check, git, finite, fit_seed, valid_interval

JOB = "rmain-e-plus-confirm-a"
READER = "e-plus-confirm-read"
OUT = Path("runs/E-plus-confirm")
CELL = "w25"
STAGE = 2
N, MINIMUM = 20000, 16000
CHUNKS = 400
STARTS = (0,100,200,300)
TRUTH = .25
TRIGGER = "runs/E-plus-main/read.jsonl"
PRIOR = {
    TRIGGER:"f1a8efc9a7d60b734b5f8a1b1b00f3c07f5ced54",
    "runs/E-plus-main/read.stderr":"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391",
    "runs/E-plus-main/read.status":"573541ac9702dd3969c9bc859d2b91ec1f7e6e56",
    "runs/wave-e-plus-read.txt":"6b2388be97ccd03ba12a5ca44eee4b730ab01cf8",
    "runs/wave-rmain-e-plus-a.txt":"cf1549b866da2e8826dfc7f3df969bb6969c4571",
}
FILES = (*PRIOR,"briefs/E-plus-confirm.md","probes/E/plus_confirm_worker.py",
         "probes/E/plus_confirm_common.py","probes/E/plus_confirm.py","probes/E/plus_confirm_read.py")


def proof(rev,job):
    from scipy.stats import binom
    check(job in (JOB,READER) and STEP==100 and WIDTH==50 and N==CHUNKS*WIDTH
          and first.CELLS[CELL]==(0,500,25),"confirmation scope")
    stamp = first.proof(rev,job)
    for f in FILES:
        check(Path(f).is_file() and not Path(f).is_symlink(),"source",f)
        blob = git(ROOT,"hash-object","--no-filters",f)
        check(blob==git(ROOT,"rev-parse","HEAD:./"+f)==PRIOR.get(f,blob),"changed source",f)
        stamp["blobs"][f] = blob
    lines = Path(TRIGGER).read_bytes().splitlines()
    manifest,end = json.loads(lines[0]),json.loads(lines[-1])
    original = manifest["stamp"]
    check(original["plans"]=="74da2b23e4106fdc51ba1029af5fbc971ad36504"
          and all(stamp[k]==original[k] for k in ("library","pilot","threads","python","packages"))
          and all(stamp["blobs"][f]==v for f,v in original["blobs"].items() if f!="briefs/short.sh"),
          "first-stage inputs")
    d = end["decisions"][CELL]
    check(manifest["deposit"]=="9914ec933a821458e6a1f9fc715d9ba5f71205ad"
          and end["event"]=="complete" and end["attempts"]==40000 and end["confirm_review"]==[CELL]
          and end["confirm_attempts_per_trigger"]==N and (d["hits"],d["m"])==(4704,5000)
          and d["coverage"]=="confirm" and .0001<=d["p"]<=.01
          and abs(binom.cdf(4704,5000,.95)-d["p"])<1e-12,"trigger")
    return stamp


def meta(stamp,j):
    check(0<=j<CHUNKS,"chunk")
    return dict(stamp=stamp,stage=STAGE,cell=CELL,chunk=j,start=j*WIDTH,stop=(j+1)*WIDTH)


def prefix(i):
    check(type(i) is int and 0<=i<N,"index")
    return [20261219,505,2,0,i]


def validate(header,rows):
    check(header==meta(header["stamp"],header["chunk"]) and len(rows)==WIDTH,"header/count")
    for i,r in enumerate(rows,header["start"]):
        seed = prefix(i)
        check((r["event"],r["cell"],r["index"],r["seed"],r["data_seed"],r["fit_seed"],r["n"],r["p"])==
              ("attempt",CELL,i,seed,seed+[0],fit_seed(seed),500,25)
              and type(r["index"]) is int and r["seconds"]>0 and r["rss_kib"]>0
              and type(r["issued"]) is bool and r["issued"]==valid_interval(r)
              and (r["supplies_inference"] is None or type(r["supplies_inference"]) is bool)
              and type(r["warnings"]) is list
              and all(set(w)=={"category","message"} and w["category"] and type(w["message"]) is str
                      for w in r["warnings"]),"record",i)
        failure = r["failure"]
        if failure is not None:
            check(set(failure)=={"phase","category","message"} and failure["category"]
                  and failure["phase"] in ("generate","fit","return","diagnostic")
                  and type(failure["message"]) is str,"exception",i)
        if failure is None or failure["phase"]!="generate" or r["issued"]:
            check(re.fullmatch("[0-9a-f]{64}",r["pair_key"]) and 0<=r["treated"]<=500,"design",i)
        if failure is None:
            check(r["label"] in ("supported","experimental") and r["inference"] and r["reason"]
                  and type(r["limits"]) is list and r["issued"] is r["supplies_inference"],
                  "disposition",i)
            if r["issued"]:
                check(all(r[k] is True for k in ("converged","control_ok","curve_ok","score_ok"))
                      and type(r["initial_nonzero"]) is bool and 0<=r["capped"]<=500
                      and all(finite(r[k]) and r[k]>0 for k in ("factor","arm_count","correction"))
                      and all(finite(r[k]) for k in ("training_rmse","training_q_rmse")),"diagnostics",i)


def inventory(rows):
    check(len(rows)==N and all(r["index"]==i for i,r in enumerate(rows)),"count/order")
    keys = [r["pair_key"] for r in rows if "pair_key" in r]
    check(len(keys)==len(set(keys)),"duplicate input fingerprint")
    return dict(attempts=N,issued=sum(r["issued"] for r in rows),
                labels=Counter(str(r["label"]) for r in rows),
                failures=sum(bool(r["failure"]) for r in rows),
                warned=sum(bool(r["warnings"]) for r in rows),performance="deferred")
