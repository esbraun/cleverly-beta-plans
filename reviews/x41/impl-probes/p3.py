import sys
sys.path.insert(0, "/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/x41")
from probe_common import *
# continuous outcome with heavy tails and a Gaussian GLM: does clip bind? FD check
rng = np.random.default_rng(1)
frame = draw3(300, 7)
cont = frame.copy()
obs = cont["Y"].notna()
cont.loc[obs, "Y"] = cont.loc[obs, "Y"] * 2 + 3 * cont.loc[obs, "L2"] ** 3 + rng.normal(size=obs.sum())
G = GLM(family="gaussian", tol=1e-14)
qb = (float(cont["Y"].min()) + 3, float(cont["Y"].max()) - 3)  # deliberately narrow so clip binds? (refused if outcome outside)
for q in (None,):
    base, out = fd_check("gcomp", regimens3("static"), cont, COLS3, rows=5, outcome=G, q_bounds=q)
    print("gauss gcomp q", q, "worst %.2e" % max(o[-1] for o in out))
    for o in out:
        if o[-1] > 1e-4: print("  ", o)
    f = base.fits["bc"]
    for s in f.steps:
        v = s.initial[s.at_risk]
        print(" node", s.time, "pred min/max", v.min(), v.max())
