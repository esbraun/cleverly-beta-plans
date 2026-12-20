"""X182-F5 p13 stage driver. All stages enforce the prospective evidence gate."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
import time

from bounds import emit, truth
from bounds_main import historical, history_comparison, read as read_history, tasks
from bounds_next import approved
from bounds_next_data import attempt, issues, report, validate_item
from bounds_next_worker import output
from bounds_plan import ARCHIVE, GROUPS, STEP, check, sizes, targets
from bounds_stats import decision
from primary_main import blank, canonical


def check_trigger(records,main,cell,groups):
    check(len(records)==7 and [r["event"] for r in records]==
          ["start","review"]+["comparison"]*4+["complete"] and
          all(r["stage"]=="main" and r["cell"]==cell for r in records),"invalid trigger transcript")
    check(records[0]["stamp"]==main and records[0]["groups"]==list(GROUPS) and
          records[1]["attempts"]==4000 and all(r["start"]==0 and r["end"]==80
          for r in (records[0],records[-1])),"wrong trigger source")
    flags = []
    for g,r in zip((*GROUPS,"experimental","unclassified"),records[2:-1],strict=True):
        m = r["coverage"]["n"]
        check(r["group"]==g and r["primary"]==(g in GROUPS) and type(m) is int
              and 0<=m<=4000 and m==r["issued"]["hits"] and r["issued"]["n"]==4000,
              "group or size mismatch")
        screening = decision("main",g in GROUPS,r["coverage"]["hits"],r["shortened"]["hits"],m)
        check(all(r[k]==v for k,v in screening.items()),"trigger screen mismatch")
        if screening["request_4R"]:
            flags.append(g)
    check(bool(flags) and tuple(flags)==groups,"missing, excess or absent trigger")


def release(plans,stage,cell,groups):
    proof = approved(plans,stage)
    if stage=="confirm":
        path = Path(os.environ["R_NEXT_SUMMARY"])
        check(path.is_absolute() and path.is_file() and not path.is_symlink() and
              not path.resolve().is_relative_to(Path.cwd().resolve()),"unsafe summary path")
        raw = path.read_bytes()
        digest = sha256(raw).hexdigest()
        check(digest==os.environ["R_NEXT_SUMMARY_SHA256"],"wrong summary digest")
        check_trigger([json.loads(line) for line in raw.splitlines()],proof,cell,groups)
        proof["trigger_sha256"] = digest
    return proof


def read(path,meta):
    if meta["stage"]=="history":
        return read_history(path,meta)
    check(path.is_file() and not path.is_symlink(),"checkpoint missing")
    raw = gzip.decompress(path.read_bytes())
    doc = json.loads(raw)
    check(canonical(doc)==raw and set(doc)=={"meta","items"} and canonical(doc["meta"])==canonical(meta),
          "wrong checkpoint identity")
    items = doc["items"]
    check(type(items) is list and len(items)==meta["stop"]-meta["start"],"incomplete chunk")
    for i,item in enumerate(items,meta["start"]):
        validate_item(item,meta["stage"],i)
    return items


def publish(path,meta,items):
    payload = canonical(dict(meta=meta,items=items))
    with NamedTemporaryFile(dir=path.parent,prefix=f".pending-{meta['chunk']:05d}-",delete=False) as f:
        tmp = Path(f.name)
        f.write(gzip.compress(payload,compresslevel=5,mtime=0))
        f.flush()
        os.fsync(f.fileno())
    read(tmp,meta)
    os.link(tmp,path)
    read(path,meta)
    tmp.unlink()
    return sha256(path.read_bytes()).hexdigest()


def unit(task):
    start = time.monotonic()
    path,meta = task
    stage,cell = meta["stage"],meta["cell"]
    problems = 0
    if stage=="history":
        digest,errors = historical(path,meta)
    else:
        items = [attempt(stage,cell,i) for i in range(meta["start"],meta["stop"])]
        digest = publish(path,meta,items)
        problems = sum(bool(issues(cell,x)) for x in items)
        errors = sum(bool(x["problem"]) or x["row"]["state"] in ("error","invalid") for x in items)
    return dict(chunk=meta["chunk"],sha256=digest,errors=errors,issues=problems,
                seconds=time.monotonic()-start)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode",choices=["main"])
    p.add_argument("output",type=Path)
    p.add_argument("cell")
    p.add_argument("--plans",required=True)
    p.add_argument("--start",type=int,default=0)
    p.add_argument("--stop",type=int)
    switch = p.add_mutually_exclusive_group()
    switch.add_argument("--verify",action="store_true")
    switch.add_argument("--summary",action="store_true")
    args = p.parse_args()
    stage,cell = os.environ["NEXT_STAGE"],args.cell
    groups = targets(stage,os.environ["NEXT_GROUPS"])
    size = sizes(stage)[cell]
    end = size if args.stop is None else args.stop
    check(args.output==output(stage) and not list(args.output.rglob(".pending-*")),"output/pending")
    check(not args.summary or (args.start==0 and size==end),"partial summary")
    check(args.verify or args.summary or end-args.start<=STEP,"range")
    proof = release(args.plans,stage,cell,groups)
    t = truth()
    batch = list(tasks(args.output/"main"/cell,proof,stage,cell,groups,args.start,end))

    def log(**values):
        emit(stage=stage,cell=cell,**values)

    log(event="start",stamp=proof,truth=t,start=args.start,end=end,groups=groups)
    if args.summary:
        items = [x for task in batch for x in read(*task)]
        if stage=="history":
            log(event="historical",**history_comparison(cell,items[0]))
        else:
            report(stage,cell,items,groups,t["ate"],log)
    else:
        missing = []
        for path,meta in batch:
            if path.exists():
                read(path,meta)
                log(event="verified",chunk=meta["chunk"],sha256=sha256(path.read_bytes()).hexdigest())
            else:
                missing.append((path,meta))
        check(not args.verify or not missing,"missing verification input")
        errors = 0
        if missing and stage=="history":
            check(len(missing)==1,"history is indivisible")
            result = unit(missing[0])
            log(event="published",**result)
            errors = result["errors"]
        elif missing:
            with ProcessPoolExecutor(max_workers=7) as pool:
                for job in as_completed([pool.submit(unit,t) for t in missing]):
                    result = job.result()
                    log(event="published",**result)
                    errors += result["errors"]
        check(not errors,"failures retained in completed chunks")
        for task in batch:
            read(*task)
    log(event="complete",start=args.start,end=end)


def test_driver(proof,rejects):
    with TemporaryDirectory() as temp:
        task = next(tasks(Path(temp),proof,"main","tight",GROUPS,0,1))
        path,meta = task
        seq = [dict(row=dict(blank(i,"ate"),details="synthetic"),problem="synthetic",counts=None,
                    outside=None,seed=18262000+i,fitseed=18362000+i) for i in range(50)]
        publish(path,meta,seq)
        check(read(*task)==seq,"fresh read")
        rejects(publish,path,meta,seq)
        rejects(publish,path.parent/"short",meta,seq[:-1])
        rejects(publish,path.parent/"duplicate",meta,seq[:-1]+seq[:1])
        rejects(read,path,dict(meta,stage="confirm"))
    r = dict(status=0,stdout=(ARCHIVE/"p13_0.3_correct.txt").read_text(),stderr="")
    check(history_comparison("tight",r)["old_numeric_match"],"historical parser")
    rejects(history_comparison,"tight",dict(r,status=1))
    from primary_main import rates
    rows = []
    def line(event,**kwargs):
        rows.append(dict(stage="main",cell="auto",event=event,**kwargs))
    line("start",groups=list(GROUPS),stamp=proof,start=0,end=80)
    line("review",attempts=4000)
    for g,m,h in (("pooled",4000,3760),("supported",499,460),("experimental",3501,3300),
                  ("unclassified",0,0)):
        line("comparison",group=g,primary=g in GROUPS,issued=rates(m,4000),
             **decision("main",g in GROUPS,h,h,m))
    line("complete",start=0,end=80)
    check_trigger(rows,proof,"auto",("pooled",))
    rejects(check_trigger,rows,proof,"auto",GROUPS)
    rejects(check_trigger,rows[:-1],proof,"auto",("pooled",))
    rows[2]["request_4R"] = False
    rejects(check_trigger,rows,proof,"auto",("pooled",))


if __name__=="__main__":
    main()
