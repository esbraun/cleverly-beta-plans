"""Use the audited X151 supervisor with disjoint X158 stages and outputs."""
import os
from pathlib import Path
import re
import sys

from dose_plan import STEP, check, counts, location, targets

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"briefs"))
import R_worker as supervisor


def configure(args):
    root,elapsed,job,sha,limit,step,*specs = args
    match = re.fullmatch(r"rmain-dose-(history|fresh|main|confirm)-[a-z0-9][a-z0-9-]*", job)
    check(match and int(step)==STEP, "wrong job or chunk window")
    stage = match[1]
    worker_specs = specs
    requested = ""
    if stage=="confirm":
        check(len(specs)==2 and specs[0].startswith("targets="), "one confirmation cell")
        requested = specs[0].split("=",1)[1]
        worker_specs = specs[1:]
    supervisor.DRIVER = "probes/R/dose_main.py"
    supervisor.SIZES = counts(stage)
    supervisor.OUT = location(stage)
    supervisor.CAP = dict(fit=900,verify=120,restore=120,summary=300)
    cells,_ = supervisor.assignments(STEP,worker_specs)
    for cell in cells:
        targets(stage,cell,requested)
    os.environ.update(R_DOSE_STAGE=stage,R_DOSE_TARGETS=requested)
    return [root,elapsed,job,sha,limit,step,*worker_specs]


if __name__=="__main__":
    try:
        params = configure(sys.argv[1:])
    except (ValueError, supervisor.Hold) as error:
        sys.exit("invalid dose assignment: "+str(error))
    sys.exit(supervisor.main(params))
