import sys
sys.path.insert(0, "/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/x41")
from probe_common import *
rng = np.random.default_rng(1)
frame = draw3(300, 7)
cont = frame.copy()
obs = cont["Y"].notna()
cont.loc[obs, "Y"] = cont.loc[obs, "L2"] + 0.1 * rng.normal(size=obs.sum())
# rows censored at C2 with A2 observed: give them extreme L2
cand = cont.index[(cont["C1"] == 1) & (cont["C2"] == 0)][:6]
cont.loc[cand, "L2"] = cont["L2"].max() + 2.0 + np.arange(6)
G = GLM(family="gaussian", tol=1e-14)
regs = {"bc": ("b", "c"), "cc": ("c", "c"), "bb": ("b","b")}
base = fit("gcomp", regs, cont, COLS3, outcome=G)
for lab, f in base.fits.items():
    s = [st for st in f.steps if st.time == 2][0]
    v = s.initial[s.at_risk]
    print(lab, "node2 pred range", v.min(), v.max(), "n at 0/1:", np.sum((v <= 0) | (v >= 1)))
base, out = fd_check("gcomp", regs, cont, COLS3, rows=8, outcome=G, seed=11)
print("worst %.2e" % max(o[-1] for o in out))
for o in out:
    if o[-1] > 1e-4: print("  ", o)
# rows that are clipped
