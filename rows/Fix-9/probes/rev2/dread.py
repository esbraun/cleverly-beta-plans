"""Readings of cached learned bin probabilities (cache/*.npz).  argv: glob"""
import glob, json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, recon
TR = json.load(open("/tmp/claude-0/fix9-plan/truth2.json"))
READ = {
    "step": lambda p, e, v, o: recon.step(p, e, v),
    "v4": lambda p, e, v, o: recon.v4(p, e, v, o),
    "v4central": lambda p, e, v, o: recon.v4(p, e, v, o, limiter="central"),
    "v4_allocc": lambda p, e, v, o: recon.v4(p, e, v, np.ones_like(o)),
    "lfp": lambda p, e, v, o: recon.lfp(p, e, v),
    "slfp_in": lambda p, e, v, o: recon.slfp(p, e, v, o, "inner"),
    "slfp_out": lambda p, e, v, o: recon.slfp(p, e, v, o, "outer"),
    "cslfp_out": lambda p, e, v, o: recon.slfp(p, e, v, o, "outer", True),
    "cslfp_in": lambda p, e, v, o: recon.slfp(p, e, v, o, "inner", True),
    "cpoly": lambda p, e, v, o: recon.cpoly(p, e, v, o, True),
    "cpoly_mm": lambda p, e, v, o: recon.cpoly(p, e, v, o, True, limiter="minmod"),
    "cpoly_norenorm": lambda p, e, v, o: recon.cpoly(p, e, v, o, False),
}
import os
if os.environ.get("KEEP"):
    READ = {k: READ[k] for k in os.environ["KEEP"].split(",")}
for f in sorted(glob.glob(sys.argv[1])):
    z = np.load(f); p, e, a, w1, w2 = z["p"], z["e"], z["a"], z["w1"], z["w2"]
    _, law, n, d, g = f.rsplit("/", 1)[1][:-4].split("_")
    bound = TR[law][1]; rt = laws.r0(law, a, w1, w2)
    occ = np.histogram(a, e)[0] > 0
    top = a >= np.quantile(a, 0.95)
    row = dict(lr=_, law=law, n=int(n), draw=int(d), grid=g)
    for k, fn in READ.items():
        rn = laws.ratio_from(law, lambda v: fn(p, e, v, occ), a)
        se = (rn - rt) ** 2
        row[k] = round(float(np.sqrt(se.mean()) / bound), 4)
        row[k + "_top5"] = round(float(se[top].sum() / se.sum()), 3)
    print(json.dumps(row), flush=True)
