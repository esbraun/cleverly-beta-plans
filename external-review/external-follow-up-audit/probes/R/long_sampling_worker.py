"""Bind R_worker to exactly the reviewed X165 assignment."""
import os
from pathlib import Path
import sys

from long_sampling_transport import AUDIT, check

OUT = Path("runs/R-long-x165")
# R, draws per chunk, first data seed
CELLS = {"weak": (200,50,500), "tail": (4000,50,30700000),
         "milder": (4000,50,30800000), "dense": (2000,50,30900000)}
STEP = 80


def bind(args, out, cells, step, driver, allowed):
    sys.path.insert(0,str(AUDIT/"briefs"))
    import R_worker as supervisor
    root, elapsed, job, sha, limit, window, *specs = args
    check(job in allowed and specs==allowed[job] and int(window)==step and limit=="6600",
          "assignment is not released")
    check(not any(name in os.environ for name in ("R_RESTORE","R_RESTORE_SHA256")),
          "no restore under first-run assignment")
    check(os.environ.get("R_DEST","").startswith("gs://"), "private worker backup required")
    supervisor.SIZES = {k:r//w for k,(r,w,_) in cells.items()}
    supervisor.OUT = out
    supervisor.DRIVER = driver
    supervisor.CAP = dict(fit=1500,verify=120,restore=120,summary=300)
    os.environ.update(LONG_ROOT=root,LONG_STAGE=str(out))
    return supervisor.main(args)


if __name__=="__main__":
    sys.exit(bind(sys.argv[1:],OUT,CELLS,STEP,"probes/R/long_sampling_main.py",
                  {"rmain-x165-a":list(CELLS)}))
