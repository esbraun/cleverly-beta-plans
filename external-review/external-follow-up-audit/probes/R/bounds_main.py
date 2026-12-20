"""Supervised history, main and confirm commands for X182-F5 p13."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory
import time

from bounds import ROOT, attempt, emit, stamp, truth
from bounds_plan import (ARCHIVE,AUDIT,BASE,CELLS,ORIGINAL,R,STEP,WIDTH,
                         check,output,sizes,targets)
from bounds_stats import controls, flags, summarize
from primary_main import blank, canonical, revision, validate


def environment(plans):
    proof = stamp(plans)
    for rel in ("briefs/R-bounds-worker.md","R-bounds.md"):
        path = AUDIT/rel
        blob = revision(path.parent,"hash-object","--no-filters",path.name)
        check(blob==revision(path.parent,"rev-parse","HEAD:./"+path.name),"changed "+rel)
        proof["blobs"][path.name] = blob
    folder = AUDIT/"runs/R-bounds"
    check((folder/"pilot.status").read_text().strip()=="0","pilot status")
    events = [json.loads(s) for s in (folder/"pilot.jsonl").read_text().splitlines()]
    check(len(events)==33 and events[0]["event"]=="start" and events[1]["passed"] is True and
          events[-1]==dict(event="end",attempts=30,nonissues=0),"pilot incomplete")
    ref = events[0]["stamp"]
    for field in ("library","threads","arch","python","packages","environment","script","brief","protocol"):
        check(proof[field]==ref[field],"pilot mismatch "+field)
    for name,blob in ref["blobs"].items():
        if name!="short.sh":  # additional production routes may be installed after the pilot
            check(proof["blobs"][name]==blob,"pilot source changed "+name)
    expected = [(c,i) for c in CELLS for i in range(R["pilot"])]
    for e,(c,i) in zip(events[2:-1],expected,strict=True):
        seed = BASE["pilot"]+i
        check((e["event"],e["cell"],e["seed"],e["fitseed"],e["row"]["rep"],e["row"]["state"])==
              ("pilot",c,seed,seed+100000,i,"issued"),"pilot sequence")
        validate(e["row"])
    return proof


def tasks(folder,proof,stage,cell,groups,start,end):
    total = sizes(stage)[cell]
    check(0<=start<end<=total,"bad range")
    check(folder.is_dir() and not folder.is_symlink(),"unsafe cell directory")
    allowed = {f"{i:05d}.json.gz" for i in range(total)}
    check(all(p.name in allowed and p.is_file() and not p.is_symlink() for p in folder.iterdir()),
          "unexpected checkpoint file")
    width = WIDTH[stage]
    for i in range(start,end):
        seed = BASE.get(stage,1000)+i*width
        first = 0 if stage=="history" else seed+100000
        meta = dict(proof,stage=stage,cell=cell,args=list(CELLS[cell]),chunk=i,
                    R=R[stage],start=i*width,stop=(i+1)*width,primary=list(groups),
                    first_seed=seed,first_random_state=first,n=2000)
        yield folder/f"{i:05d}.json.gz",meta


def read(path, meta):
    check(path.is_file() and not path.is_symlink(),"missing/unsafe checkpoint")
    raw = gzip.decompress(path.read_bytes())
    doc = json.loads(raw)
    check(canonical(doc)==raw and set(doc)=={"meta","rows"} and
          canonical(doc["meta"])==canonical(meta),"checkpoint identity")
    rows = doc["rows"]
    check(type(rows) is list,"checkpoint payload")
    if meta["stage"]=="history":
        check(len(rows)==1 and set(rows[0])=={"status","stdout","stderr"} and
              type(rows[0]["status"]) is int and
              all(type(rows[0][k]) is str for k in ("stdout","stderr")),"history payload")
    else:
        check([r["rep"] for r in rows]==list(range(meta["start"],meta["stop"])),"draw order")
        for r in rows:
            validate(r)
            check(r["key"]=="ate","wrong target")
    return rows


def publish(path,meta,rows):
    data = canonical(dict(meta=meta,rows=rows))
    with NamedTemporaryFile(dir=path.parent,prefix=f".pending-{meta['chunk']:05d}-",delete=False) as f:
        tmp = Path(f.name)
        f.write(gzip.compress(data,compresslevel=5,mtime=0))
        f.flush()
        os.fsync(f.fileno())
    read(tmp,meta)
    os.link(tmp,path)
    read(path,meta)
    tmp.unlink()
    return sha256(path.read_bytes()).hexdigest()


def historical(path,meta):
    # Preserve partial output even if the supervisor interrupts the archived command.
    with NamedTemporaryFile(dir=path.parent,prefix=".pending-stdout-",delete=False) as out, \
         NamedTemporaryFile(dir=path.parent,prefix=".pending-stderr-",delete=False) as err:
        status = subprocess.run([sys.executable,str(ORIGINAL),*meta["args"]],
            cwd=ROOT,env=dict(os.environ,PYTHONPATH="."),stdin=subprocess.DEVNULL,
            stdout=out,stderr=err,check=False).returncode
    paths = [Path(out.name),Path(err.name)]
    stdout,stderr = [p.read_text() for p in paths]
    digest = publish(path,meta,[dict(status=status,stdout=stdout,stderr=stderr)])
    for p in paths:
        p.unlink()
    return digest,int(status!=0 or bool(stderr) or not stdout.strip())


def unit(task):
    path,meta = task
    start = time.monotonic()
    stage,cell = meta["stage"],meta["cell"]
    if stage=="history":
        digest,errors = historical(path,meta)
    else:
        rows = [attempt(stage,cell,i) for i in range(meta["start"],meta["stop"])]
        digest = publish(path,meta,rows)
        errors = sum(r["state"] in ("error","invalid") for r in rows)
    return dict(chunk=meta["chunk"],sha256=digest,errors=errors,seconds=time.monotonic()-start)


def history_comparison(cell,r):
    lo,q = CELLS[cell]
    old = (ARCHIVE/f"p13_{lo}_{q}.txt").read_text().strip()
    actual = r["stdout"].strip()
    numbers,sep,labels = actual.partition(" labels=")
    check(r["status"]==0 and not r["stderr"] and sep and labels and "\n" not in actual and
          numbers.startswith("g_bounds=") and "coverage=" in numbers,"review archived command output")
    return dict(archived=old,observed=actual,old_numeric_match=numbers==old.partition(" labels=")[0],
                expected_label="supported unless another limit applies" if lo=="auto" else "experimental")


def run():
    p = argparse.ArgumentParser()
    p.add_argument("mode",choices=["main"])
    p.add_argument("output",type=Path)
    p.add_argument("cell")
    p.add_argument("--plans",required=True)
    p.add_argument("--start",default=0,type=int)
    p.add_argument("--stop",type=int)
    switch = p.add_mutually_exclusive_group()
    switch.add_argument("--verify",action="store_true")
    switch.add_argument("--summary",action="store_true")
    args = p.parse_args()
    stage,cell = os.environ["R_BOUNDS_STAGE"],args.cell
    groups = targets(stage,os.environ["R_BOUNDS_GROUPS"])
    check(args.output==output(stage) and not list(args.output.rglob(".pending-*")),"root/pending")
    size = sizes(stage)[cell]
    end = size if args.stop is None else args.stop
    check(not args.summary or (args.start==0 and size==end),"partial summary")
    check(args.verify or args.summary or end-args.start<=STEP,"fit range too large")
    proof = environment(args.plans)
    t = truth()
    batch = list(tasks(args.output/"main"/cell,proof,stage,cell,groups,args.start,end))

    def log(**values):
        emit(stage=stage,cell=cell,**values)

    log(event="start",stamp=proof,truth=t,start=args.start,end=end,groups=groups)
    if args.summary:
        rows = [r for path,meta in batch for r in read(path,meta)]
        if stage=="history":
            log(event="historical",**history_comparison(cell,rows[0]))
        else:
            summarize(stage,cell,rows,groups,t["ate"],log)
    else:
        missing = []
        for path,meta in batch:
            if path.exists():
                read(path,meta)
                log(event="verified",chunk=meta["chunk"],sha256=sha256(path.read_bytes()).hexdigest())
            else:
                missing.append((path,meta))
        check(not args.verify or not missing,"incomplete verification input")
        if missing:
            errors = 0
            if stage=="history":
                result = unit(missing[0])
                log(event="published",**result)
                errors = result["errors"]
            else:
                with ProcessPoolExecutor(max_workers=7) as pool:
                    for job in as_completed([pool.submit(unit,task) for task in missing]):
                        result = job.result()
                        log(event="published",**result)
                        errors += result["errors"]
            check(not errors,"errors preserved in completed checkpoints")
        for path,meta in batch:
            read(path,meta)
    log(event="complete",start=args.start,end=end)


def smoke(plans):
    import bounds_worker as worker

    def rejects(fn,*args):
        try:
            fn(*args)
        except (ValueError, FileExistsError, worker.supervisor.Hold):
            return
        raise ValueError("accepted invalid input")

    proof = environment(plans)
    controls()
    emit(event="environment",stamp=proof,truth=truth(),fits=0)
    for stage in ("history","main","confirm"):
        spec = ["targets=pooled,supported","mild"] if stage=="confirm" else list(sizes(stage))
        token = [str(ROOT),"1","rmain-bounds-"+stage+"-a",plans,"6700",str(STEP),*spec]
        args = worker.configure(token)
        _,plan = worker.supervisor.assignments(STEP,args[6:])
        check(sum(b-a for op,_,a,b in plan if op=="fit")==dict(history=3,main=400,confirm=320)[stage],
              "assignment")
        rejects(worker.configure,token+["tight"])
        emit(event="assignment",stage=stage,commands=len(plan),fits=0)
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        path,meta = next(tasks(folder,proof,"main","tight",targets("main",""),0,1))
        rows = [dict(blank(i,"ate"),details="synthetic") for i in range(50)]
        publish(path,meta,rows)
        check(read(path,meta)==rows,"verified read")
        rejects(read,path,dict(meta,stage="confirm"))
        rejects(publish,path,meta,rows)
        rejects(publish,folder/"short",meta,rows[:-1])
        rejects(publish,folder/"duplicate",meta,rows[:49]+[rows[0]])
    with TemporaryDirectory() as temp:
        path,meta = next(tasks(Path(temp),proof,"history","tight",(),0,1))
        r = dict(status=0,stdout=(ARCHIVE/"p13_0.3_correct.txt").read_text(),stderr="")
        publish(path,meta,[r])
        check(history_comparison("tight",read(path,meta)[0])["old_numeric_match"],"history parser")
        rejects(history_comparison,"tight",dict(r,status=1))
    emit(event="complete",fits=0,passed=True)


if __name__=="__main__":
    if sys.argv[1:2]==["smoke"]:
        check(len(sys.argv)==3,"one plans SHA")
        smoke(sys.argv[2])
    else:
        run()
