from pathlib import Path
import sys
import scipy.special as sp
p=Path("plans/rows/X413/evidence/rev2/rule2.py")
src=p.read_text().split("if __name__")[0].replace("norm.cdf","sp.ndtr")
exec(src)
a=int(sys.argv[1])
with open(f"scratch/grid{a}.txt","w",newline="\n") as f:
 for m in MS[a::2]:
    print(m,*[solve((m,q)) for q in QS],file=f,flush=True)
