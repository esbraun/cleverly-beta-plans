"""The IPSI g1+b1 population cell under a chosen pop.tilt line-search rule (POP_TILT=engine for the
shipped _newton_logistic rule): the largest score of each tilt per pass, and the b tilt's
Newton steps.  Usage: [POP_TILT=engine] diag_g1b1_engine.py <passes>"""
import sys, numpy as np, pop
P = int(sys.argv[1]); sys.argv = ["final3.py", "S", "g1+b1"]
import final3 as f
nu, pk, us = f.build("g1+b1")
pop.TILT_SCORES.clear(); pop.TILT_NEWTON.clear()
est = pop.ipsi_fit(f.L, nu, f.deltas, max_iter=P)
S = np.array(pop.TILT_SCORES).reshape(-1, 4); Nw = np.array(pop.TILT_NEWTON).reshape(-1, 4)
for p in list(range(min(5, len(S)))) + list(range(9, len(S), 10)):
    print(f"pass {p}: g {S[p,0]:.1e} u {S[p,1]:.1e} q {S[p,2]:.1e} b {S[p,3]:.1e} (b Newton {Nw[p,3]})")
print("passes run", len(S), "mode", pop.TILT_MODE)
