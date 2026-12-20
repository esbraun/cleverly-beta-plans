"""Single first-stage E assignment using the shared safety and upload supervisor."""
import os
import sys
from plus_common import JOB, OUT, ROOT, CELLS, STEP, N, WIDTH, check


def main(args):
    root,elapsed,job,rev,limit,step,*specs = args
    check(job==JOB and (limit,step)==("6600",str(STEP)) and specs==list(CELLS),
          "only the reviewed eight-cell assignment")
    check("R_RESTORE" not in os.environ and "R_RESTORE_SHA256" not in os.environ,"no restore")
    sys.path.insert(0,str(ROOT/"briefs"))
    import R_worker as sup
    sup.OUT = OUT
    sup.DRIVER = "probes/E/plus_main.py"
    sup.SIZES = {cell:N//WIDTH for cell in CELLS}
    sup.CAP = dict(fit=900,verify=120,summary=180,restore=120)
    os.environ.update(E_PLUS_ROOT=root,E_PLUS_REV=rev)
    return sup.main(args)


if __name__=="__main__":
    sys.exit(main(sys.argv[1:]))
