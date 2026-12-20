"""Supervised p13 assignment. Use only after separate release and no-fit smoke."""
import os
from pathlib import Path
import re
import sys
import time

from bounds_plan import AUDIT, STEP, check, sizes, targets

sys.path.insert(0,str(AUDIT/"briefs"))
import R_worker as supervisor


def output(stage):
    return Path("runs")/("R-bounds-next-"+stage)


def configure(args):
    root,elapsed,job,sha,limit,step,*specs = args
    match = re.fullmatch(r"rmain-boundsnext-(history|main|confirm)-[a-z0-9][a-z0-9-]*",job)
    check(match and int(step)==STEP,"wrong job/window")
    stage = match[1]
    requested = ""
    if stage=="confirm":
        check(len(specs)==2 and specs[0].startswith("targets="),"one triggered cell")
        requested = specs.pop(0).split("=",1)[1]
    groups = targets(stage,requested)
    supervisor.SIZES = sizes(stage)
    supervisor.DRIVER = "probes/R/bounds_next_main.py"
    supervisor.OUT = output(stage)
    supervisor.CAP = dict(fit=76 if stage=="history" else 900,verify=120,restore=120,summary=300)
    check((supervisor.LIVE,supervisor.SEND,supervisor.POLL)==(40.,28.,.5),"watchdog change")
    cells,_ = supervisor.assignments(STEP,specs)
    os.environ.update(NEXT_STAGE=stage,NEXT_GROUPS=requested)
    return stage,groups,tuple(cells),[root,elapsed,job,sha,limit,step,*specs]


def smoke_adapter(plans):
    for stage in ("history","main","confirm"):
        specs = ["targets=pooled,supported","auto"] if stage=="confirm" else list(sizes(stage))
        args = [".","1","rmain-boundsnext-"+stage+"-a",plans,"6700","84",*specs]
        s,g,c,worker = configure(args)
        _,blocks = supervisor.assignments(STEP,worker[6:])
        check(s==stage and sum(b-a for op,_,a,b in blocks if op=="fit")==
              dict(history=3,main=400,confirm=320)[stage],"assignment total")
        check(supervisor.CAP["fit"]==(76 if s=="history" else 900),"fit cap")
        try:
            configure(args+["tight"])
        except (ValueError,supervisor.Hold):
            continue
        raise ValueError("accepted repeated or additional cell")


def start(args):
    before = time.monotonic()
    stage,groups,cells,params = configure(args)
    from bounds_next_main import release
    release(params[3],stage,cells[0],groups)
    params[1] = str(int(params[1])+int(time.monotonic()-before)+1)
    return supervisor.main(params)


if __name__=="__main__":
    sys.exit(start(sys.argv[1:]))
