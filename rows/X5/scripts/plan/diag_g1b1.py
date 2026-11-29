"""Diagnose the slow IPSI loop on law S g1+b1: which tilt leaves its score unsolved."""
import time, numpy as np, pop, sys
sys.argv = ["final3.py", "S", "g1+b1"]
import final3 as f
nu, pk, us = f.build("g1+b1")
pop.TILT_SCORES.clear(); t = time.time()
est = pop.ipsi_fit(f.L, nu, f.deltas, max_iter=3)
print("per tilt (g, u, q, b) by pass:", np.array(pop.TILT_SCORES).reshape(-1, 4), f"{time.time()-t:.1f}s")
