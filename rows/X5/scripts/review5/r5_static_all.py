"""Static consistent family of plan 5.3 with and without the collapse rule (family5_static.py's
reading otherwise unchanged).  Usage (from this folder): r5_static_all.py"""
import os, sys, math, io, contextlib
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plan"))
sys.path.insert(0, os.getcwd())
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import family5_static as fs
se = 1 / math.sqrt(fs.Rp)
for label, keep in (("collapse rule (own/eff >= 0.5)", lambda oe: oe >= 0.5), ("every row declared", lambda oe: True)):
    decl = [v[0] for v in fs.rows.values() if keep(v[1])]
    for R in (2000,):
        sh = math.ceil(0.003 * R) * 3.5 / R
        p = np.prod([fs.pred(b, R, sh) if abs(b) > 3 * se else fs.pequ(abs(b) + sh, R) for b in decl])
        print(f"{label}: {len(decl)} rows, family P at R={R} {p:.4f}")
