"""static_sizes.py: static_laws.py of this folder, read with the error sizes of reach_sizes.py (same arguments and seeds)."""
import os, re, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "static_laws.py")).read()
src = src.replace("from reach_variants import reaches", "from reach_sizes import NAMES, reaches").replace('k = reaches(f)[n]', 'k = reaches(f, {n: [(next(q for q in f.fits.values() if q.regimen.label == "always"), 1.0)]})[n]')
src = src.replace('C=k["plan"], clip=k["clip"]', 'C=k["rev14"], clip=f._max_truncated(next(q for q in f.fits.values() if q.regimen.label == "always"))[0], **k')
src = src[:src.index('print(" ".join')] + 'print(" ".join(sys.argv[1:]), "n", len(T), "| all", cell(T.R > -1), "| ratio", cell(~low), *[f"| {v} {cell(~low | (T[v] < .65))} added {cell(low & (T[v] < .65))}" for v in NAMES], flush=True)\n'
exec(compile(src, "static_laws", "exec"))
