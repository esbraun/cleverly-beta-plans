"""X158 historical replays. Use only through the released supervisor."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import gzip
from hashlib import sha256
from importlib.metadata import version
import json
import math
import multiprocessing
import os
from pathlib import Path
import platform
import subprocess
from tempfile import NamedTemporaryFile
import time
import warnings

import cleverly
from cleverly.exceptions import DataError
import dose
from dose_check import LOW, HIGH, pairs
from dose_plan import (CURVE, MSM, STEP, THREADS, TOTAL, check, counts, location,
                       seeds, targets, width)
import dose_stats

AUDIT = Path(__file__).resolve().parents[2]
ROOT = Path(cleverly.__file__).resolve().parents[2]


def raw(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",",":")).encode()


def emit(**values):
    # The parent alone emits progress. Each checkpoint marker is one write.
    line = raw(values) + b"\n"
    check(os.write(1,line)==len(line),"short log write")


def revision(folder,*args):
    return subprocess.check_output(["git","-C",str(folder),*args],text=True,timeout=15).strip()


def provenance(plans):
    check(__debug__, "assertions required")
    check(Path(cleverly.__file__).resolve()==ROOT/"src/cleverly/__init__.py","source")
    check(revision(ROOT,"rev-parse","HEAD")==dose.PIN and
          not revision(ROOT,"status","--porcelain"),"library version or modifications")
    check(revision(AUDIT,"rev-parse","HEAD")==plans,"wrong plans SHA")
    files = ["probes/R/dose"+suffix+".py" for suffix in
             ("","_main","_plan","_stats","_check","_worker")]
    files += ["briefs/R_worker.py","briefs/R-dose-worker.md","briefs/R-dose-main.md",
              "briefs/short.sh","runs/wave-dose-pilot.txt"]
    paths = [AUDIT/f for f in files] + [dose.ARCHIVE/f for f in ("probes/common.py","studies/a1/law.py")]
    for path in paths:
        check(revision(path.parent,"rev-parse","HEAD:./"+path.name)==
              revision(path.parent,"hash-object","--no-filters",path.name),"changed "+path.name)
    threads = {k:os.environ[k] for k in THREADS}
    check(set(threads.values())=={"1"} and os.environ.get("PYTHONUTF8")=="1" and
          os.environ.get("PYTHONDONTWRITEBYTECODE")=="1" and os.environ.get("MPLBACKEND")=="Agg",
          "runtime variables")
    ref = (AUDIT/"runs/wave-dose-pilot.txt").read_text().splitlines()
    packages = {k:version(k) for k in ("cleverly","numpy","scipy","pandas","scikit-learn",
                                      "joblib","threadpoolctl","pyarrow")}
    check(platform.python_version()==ref[7].split()[0] and platform.machine()=="x86_64" and
          all(k+" "+packages[k] in ref for k in ("cleverly","numpy","pandas","scipy","scikit-learn")),
          "pilot environment mismatch")
    return dict(schema=1,plans=plans,library=dose.PIN,threads=threads,workers=7,
                python=platform.python_version(),packages=packages,arch=platform.machine())


def checked_truth(cell):
    name = CURVE.get(cell,cell)
    lo, hi = dose.truth(name,80), dose.truth(name,160)
    def flat(x):
        for k in sorted(x):
            for value in x[k]:
                yield from (value if isinstance(value,list) else [value])
    check(max(abs(a-b) for a,b in zip(flat(lo),flat(hi),strict=True))<1e-10,"truth convergence")
    if cell in MSM:
        check(abs(hi["integral"][1]+.09769712365700535)<1e-10,"MSM integral")
    else:
        check([(h,d) for h,d,_ in hi["smooth"]]==pairs(name),"pair truth order")
    return hi


def run_attempt(stage,cell,index):
    seed,fitseed = seeds(stage,cell,index)
    rec = dict(i=index,seed=seed,fitseed=fitseed)
    baseline = dose.estimate
    def observed(r):
        check(abs(r.alpha-.05)<1e-12,"unexpected alpha")
        sample = baseline(r)
        if cell in MSM:
            sample["reason"] = r.support.reason
        return sample
    dose.estimate = observed
    try:
        with warnings.catch_warnings(record=True) as seen:
            warnings.simplefilter("always")
            try:
                data = (dose.msm(cell,seed,fitseed) if cell in MSM else
                        dose.curve(CURVE[cell],seed))
                raw(data)
            except Exception as exc:
                rec.update(state="refused" if isinstance(exc,DataError) else "error",
                           details=(type(exc).__name__+": "+str(exc))[:600])
            else:
                rec.update(state="fit",**data)
            rec["warnings"] = sorted({f"{v.category.__name__}: {v.message}"[:400] for v in seen})
    finally:
        dose.estimate = baseline
    return rec


def numeric(x):
    return type(x) in (float,int) and math.isfinite(x)


def validate(row,stage,cell,index):
    seed,fitseed = seeds(stage,cell,index)
    check((row["i"],row["seed"],row["fitseed"])==(index,seed,fitseed) and
          all(type(row[k]) is int for k in ("i","seed","fitseed")),"wrong seed/index")
    check(type(row["warnings"]) is list and all(type(x) is str for x in row["warnings"]),
          "wrong warnings")
    common = {"i","seed","fitseed","state","warnings"}
    if row["state"] in ("refused","error"):
        check(set(row)==common|{"details"} and type(row["details"]) is str and row["details"],
              "bad failure")
        return
    curve = cell in CURVE
    diag = {"density_error","wrong_density_in_band","qdiff"} if curve else set()
    check(row["state"]=="fit" and set(row)==common|diag|{"rows"} and
          all(numeric(row[k]) and row[k]>=0 for k in diag),"attempt schema")
    entries = row["rows"]
    check(type(entries) is list and len(entries)==(len(pairs(CURVE[cell])) if curve else 2),
          "incomplete estimates")
    if curve:
        check([(x["h"],x["d"]) for x in entries]==pairs(CURVE[cell]),"pair ordering")
        check(row["wrong_density_in_band"]<=1 and row["qdiff"]<=1e-10,"oracle")
    fields = {"psi","se"}
    if curve:
        fields.update(("h","d","window","window_check","kish","capped","os","os_se",
                       "noR","flip","retarget","no_density","kish_error"))
    for x in entries:
        check(set(x)==fields|{"ci","label","reason","inference","issued"}|(
              {"below"} if curve else set()),"point schema")
        check(all(numeric(x[k]) for k in fields) and x["se"]>0 and len(x["ci"])==2 and
              all(numeric(v) for v in x["ci"]) and x["ci"][0]<=x["psi"]<=x["ci"][1] and
              x["ci"][0]<x["ci"][1],"bad interval")
        check(type(x["issued"]) is bool and x["label"] in ("supported","experimental")
              and all(type(x[k]) is str and x[k] for k in ("reason","inference")),"status")
        if curve:
            check(type(x["below"]) is bool and x["os_se"]>0 and x["kish"]>0 and
                  type(x["window"]) is int and x["window"]==x["window_check"] and
                  0<x["window"]<=(4000 if cell=="a4" else 2000) and
                  0<=x["retarget"]<=1e-10 and 0<=x["kish_error"]<=1e-9 and
                  0<=x["capped"]<=x["window"],"invalid diagnostics")


def anomalies(row,cell):
    if row["state"]!="fit":
        return [row["state"]]
    found = []
    low = 0
    for x in row["rows"]:
        if cell in MSM:
            expected = ("experimental","influence_curve",True)
        else:
            below = x["kish"]<60 or x["window"]<60
            low += below
            if x["below"]!=below or x["reason"]!=(LOW if below else HIGH):
                found.append("floor/reason")
            expected = (("experimental","low_dose_support_plugin",True) if below else
                        ("supported","influence_curve",True))
        if (x["label"],x["inference"],x["issued"])!=expected:
            found.append("label/issuance")
    if cell in CURVE and max(x["no_density"] for x in row["rows"])<=1e-10:
        found.append("inverse density control")
    warning = ([f"DataWarning: {low} pair(s) have a node Kish effective size, or a window row count, "
               "below 60; their intervals are labelled low_dose_support_plugin"] if low else [])
    if row["warnings"]!=warning:
        found.append("warning")
    return sorted(set(found))


def read(path,meta):
    check(path.is_file() and not path.is_symlink(),"unsafe/missing checkpoint")
    payload = gzip.decompress(path.read_bytes())
    doc = json.loads(payload)
    check(raw(doc)==payload and set(doc)=={"meta","attempts"} and raw(doc["meta"])==raw(meta),
          "checkpoint identity")
    check(type(doc["attempts"]) is list and len(doc["attempts"])==meta["stop"]-meta["start"],
          "checkpoint count")
    for index,r in enumerate(doc["attempts"],meta["start"]):
        validate(r,meta["stage"],meta["cell"],index)
    return doc["attempts"]


def publish(path,meta,records):
    data = raw(dict(meta=meta,attempts=records))
    with NamedTemporaryFile(dir=path.parent,prefix=f".pending-{meta['chunk']:05d}-",delete=False) as f:
        tmp = Path(f.name)
        f.write(gzip.compress(data,compresslevel=5,mtime=0))
        f.flush()
        os.fsync(f.fileno())
    read(tmp,meta)
    os.link(tmp,path)
    tmp.unlink()
    return sha256(path.read_bytes()).hexdigest()


def unit(task):
    path,meta = task
    start = time.monotonic()
    records = [run_attempt(meta["stage"],meta["cell"],i) for i in range(meta["start"],meta["stop"])]
    digest = publish(path,meta,records)
    return dict(chunk=meta["chunk"],sha256=digest,seconds=time.monotonic()-start,
                problems=sum(bool(anomalies(r,meta["cell"])) for r in records),
                errors=sum(r["state"]=="error" for r in records))


def tasks_for(stage,cell,stamp,selected,begin,end):
    folder = location(stage)/"main"/cell
    count = counts(stage)[cell]
    check(0<=begin<end<=count,"bad range")
    check(folder.is_dir() and not folder.is_symlink(),"cell directory")
    allowed = {f"{i:05d}.json.gz" for i in range(count)}
    check(all(p.name in allowed and p.is_file() and not p.is_symlink() for p in folder.iterdir()),
          "unrecognized file in cell")
    for i in range(begin,end):
        meta = dict(stamp,stage=stage,cell=cell,chunk=i,start=i*width(cell),stop=(i+1)*width(cell),
                    R=TOTAL[stage][cell],primary=list(selected))
        yield folder/f"{i:05d}.json.gz",meta


def all_records(tasks):
    return [r for path,meta in tasks for r in read(path,meta)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode",choices=["main"])
    parser.add_argument("output",type=Path)
    parser.add_argument("cell")
    parser.add_argument("--plans",required=True)
    parser.add_argument("--start",type=int,default=0)
    parser.add_argument("--stop",type=int)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--verify",action="store_true")
    modes.add_argument("--summary",action="store_true")
    args = parser.parse_args()
    stage,cell = os.environ["R_DOSE_STAGE"],args.cell
    selected = targets(stage,cell,os.environ["R_DOSE_TARGETS"])
    size = counts(stage)[cell]
    end = size if args.stop is None else args.stop
    check(args.output==location(stage) and not list(args.output.rglob(".pending-*")),"output/pending")
    check(not args.summary or (args.start==0 and end==size),"interim summary")
    check(args.verify or args.summary or end-args.start<=STEP,"oversized fit window")
    stamp = provenance(args.plans)
    dose.sources(ROOT)
    truth = checked_truth(cell)
    tasks = list(tasks_for(stage,cell,stamp,selected,args.start,end))
    def log(**values):
        emit(stage=stage,cell=cell,**values)
    log(event="start",stamp=stamp,start=args.start,end=end,truth=truth,targets=selected)
    if args.summary:
        records = all_records(tasks)
        signals = {str(r["i"]):anomalies(r,cell) for r in records if anomalies(r,cell)}
        log(event="review",n=len(signals),first=list(signals.items())[:20])
        dose_stats.summarize(stage,cell,records,selected,truth,log,anomaly_count=len(signals))
        # Compare original and edited grids only on a complete stage.
        if (stage,cell) in (("history","fine"),("fresh","uneven")):
            for other in (("fine",) if stage=="history" else ("fine","uneven")):
                matched = {}
                for key in ("coarse",other):
                    matched[key] = all_records(list(tasks_for(stage,key,stamp,(),0,counts(stage)[key])))
                dose_stats.compare(other,matched,log)
    else:
        missing = []
        for path,meta in tasks:
            if path.exists():
                read(path,meta)
                log(event="verified",chunk=meta["chunk"],sha256=sha256(path.read_bytes()).hexdigest())
            else:
                missing.append((path,meta))
        check(not args.verify or not missing,"missing verification input")
        if missing:
            errors = 0
            with ProcessPoolExecutor(7,mp_context=multiprocessing.get_context("spawn"),
                                     initializer=dose.sources,initargs=(ROOT,)) as pool:
                for future in as_completed([pool.submit(unit,t) for t in missing]):
                    result = future.result()
                    log(event="published",**result)
                    errors += result["errors"]
            check(not errors,"unexpected errors preserved in published chunks")
        for task in tasks:
            read(*task)
    log(event="complete",start=args.start,end=end)


if __name__=="__main__":
    main()
