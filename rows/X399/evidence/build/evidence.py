"""Run the deterministic witnesses together. The optional BASE pass uses only smoke keys."""
from pathlib import Path
import sys,runpy,warnings
from contextlib import redirect_stdout
root=Path(__file__).parent
base=len(sys.argv)>1
def execute(name,out):
    with (root/(out+".txt")).open("w") as target,redirect_stdout(target):
        runpy.run_path(str(root/(name+".py")),run_name="__main__")
    print(out,"done",flush=True)
warnings.simplefilter("ignore")
execute("bytes","base" if base else "build")
execute("repro","before" if base else "after")
if base:
    execute("paired","paired")
else:
    for name in ("repeat","mutations","tipping"):
        execute(name,name)
