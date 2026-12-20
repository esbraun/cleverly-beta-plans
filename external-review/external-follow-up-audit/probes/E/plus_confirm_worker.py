"""One w25-only assignment. No restore, partial specifications or stand-alone summaries."""
import os
import sys

from plus_confirm_common import CELL, CHUNKS, JOB, OUT, ROOT, STEP, check


def main(args):
    root,elapsed,job,rev,limit,step,*specs = args
    check((job,limit,step,specs)==(JOB,"6600",str(STEP),[CELL]),"confirmation assignment")
    check("R_RESTORE" not in os.environ and "R_RESTORE_SHA256" not in os.environ,"no restore")
    sys.path.insert(0,str(ROOT/"briefs"))
    import R_worker as sup
    sup.OUT = OUT
    sup.DRIVER = "probes/E/plus_confirm.py"
    sup.SIZES = {CELL:CHUNKS}
    sup.CAP = dict(fit=900,verify=120,summary=180,restore=120)
    os.environ.update(E_CONFIRM_ROOT=root,E_CONFIRM_REV=rev)
    return sup.main(args)


if __name__=="__main__":
    sys.exit(main(sys.argv[1:]))
