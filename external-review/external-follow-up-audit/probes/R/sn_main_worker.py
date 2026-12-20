"""One fresh private assignment. No recovery or second look."""
import os
import sys
from sn_main_common import JOB, OUT, ROOT, SETS, STEP, WIDTH, check


def main(args):
    root,elapsed,job,rev,limit,step,*specs = args
    check(job==JOB and (limit,step)==("6600",str(STEP)) and specs==["dense","tail"],
          "only the reviewed two-cell assignment")
    check("R_RESTORE" not in os.environ and "R_RESTORE_SHA256" not in os.environ,"no restore")
    sys.path.insert(0,str(ROOT/"briefs"))
    import R_worker as sup
    sup.OUT = OUT
    sup.DRIVER = "probes/R/sn_main.py"
    sup.SIZES = {cell:n//WIDTH for cell,(n,*_) in SETS.items()}
    sup.CAP = dict(fit=1200,verify=120,summary=300,restore=120)
    os.environ.update(SN_MAIN_ROOT=root,SN_MAIN_REV=rev)
    return sup.main(args)


if __name__=="__main__":
    sys.exit(main(sys.argv[1:]))
