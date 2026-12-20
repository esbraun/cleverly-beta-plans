"""Bind the R supervisor to the released X182-F5 p13 assignment."""
import os
import re
import sys

from bounds_plan import AUDIT, STEP, check, output, sizes, targets

sys.path.insert(0,str(AUDIT/"briefs"))
import R_worker as supervisor


def configure(argv):
    root,elapsed,job,sha,limit,step,*specs = argv
    label = re.fullmatch(r"rmain-bounds-(history|main|confirm)-[a-z0-9][a-z0-9-]*",job)
    check(label and int(step)==STEP,"bad job name or window")
    stage = label[1]
    requested = ""
    if stage=="confirm":
        check(len(specs)==2 and specs[0].startswith("targets="),"confirm one cell")
        requested = specs.pop(0).split("=",1)[1]
    targets(stage,requested)
    supervisor.SIZES = sizes(stage)
    supervisor.OUT = output(stage)
    supervisor.CAP = dict(fit=900,verify=120,restore=120,summary=300)
    supervisor.DRIVER = "probes/R/bounds_main.py"
    supervisor.assignments(STEP,specs)
    os.environ.update(R_BOUNDS_STAGE=stage,R_BOUNDS_GROUPS=requested)
    return [root,elapsed,job,sha,limit,step,*specs]


if __name__=="__main__":
    try:
        params = configure(sys.argv[1:])
    except (ValueError, supervisor.Hold) as exc:
        sys.exit("invalid bounds assignment: "+str(exc))
    sys.exit(supervisor.main(params))
