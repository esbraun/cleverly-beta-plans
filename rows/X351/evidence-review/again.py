"""The plan's own evidence with all three fixes. python again.py after|hard. hard: information metric and Newton only."""
import sys,runpy,re
import prototype as P,fix
fix.FIX.update({"tol","form","rank"})
which=sys.argv[1];sys.argv=[which,"info"]
if which=="hard":
    import hard
    from multiprocessing import Pool;import numpy as np
    ks=("binary","rare","overlap","weights","onerow","smallres");R={}
    with Pool(2) as pl:
        for k,m,x,o in pl.imap_unordered(hard.one,[(k,x,m) for k in ks for m in("newton","info") for x in range(40)],4): R[k,m,x]=o
    for k in ks:
        me=[R[k,"info",x] for x in range(40)];nw=[R[k,"newton",x] for x in range(40)]
        print(k,"converged",sum(a[1] for o in me for a in o),"of 80 | recoding moves",max(abs(o[0][0]-o[1][0]).max() for o in me),"| gap to Newton",max((abs(o[0][0]-q[0][0]).max() for o,q in zip(me,nw) if q[0][1])),"| steps max",max(a[2] for o in me for a in o))
else: runpy.run_module("after",run_name="__main__")
