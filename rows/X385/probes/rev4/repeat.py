"""Run from workspace root. Same draws and estimators, record exact flags too."""
from pathlib import Path
from contextlib import redirect_stdout
from time import process_time
from support import projection, checks

here = Path(__file__).parent
report = here.parents[1]/"evidence-review/close"
check = here.parent/"close-check"
base = (check/"blocks.py").read_text(encoding="utf8")
capture = '''global m, parts
    m=fits[0]
    parts=projection(data,m)'''
base = base.replace("global m\n    m=fits[0]", capture)
base = base.replace("z=yy[rows & (a==b)]","z=yy[rows & (a==b) & np.isfinite(yy)]")
base = base.replace("for b in read))","for b in read), any(test(q.ravel()) for q in checks(parts,j)))")
prefix, loop = base.split("for case,draws")
loop = loop.replace("('levels',40)", "('levels',40),('copy',1)").replace("zeros(11", "zeros(14")
loop = loop.replace("not flat and F[3],hit", "not flat and F[3],hit,flat and flags(0)[4],not flat and F[4]")
hazard = (report/"hazard.py").read_text().split("est=LTMLE\n")[-1]
hazard = hazard.replace("zeros(6", "zeros(10").replace("counts[:5]", "counts[:7]").replace(
    "counts[5]+=hit","counts[7]+=hit\n        counts[8]+=flat and flags(0)[4]\n        counts[9]+=(not flat) and flags(1)[4]")
tolerance = (check/"tolerance_blocks.py").read_text().split("case='';")[1]
start = process_time()
with (here/"repeat.out").open("w",newline="\n",encoding="utf8") as out, redirect_stdout(out):
    exec(prefix)
    print("case N flat shown-flat hits-flat loading rev3 deletion blocks exact blocks-base varying-deletion varying-blocks hits exact-base varying-exact")
    exec("for case,draws"+loop)
    print("hazard flat shown-flat hits-flat rev3 deletion blocks exact hits exact-base varying-exact")
    est=LTMLE
    exec(hazard)
    print("tolerance flags in order loading rev3 deletion blocks exact")
    exec(tolerance.lstrip())
    print("CPU seconds",round(process_time()-start,2))
