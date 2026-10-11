import itertools, importlib.util, io, contextlib, sys
import numpy as np
spec = importlib.util.spec_from_file_location("p", "../_x19_law_probe.py")
with contextlib.redirect_stdout(io.StringIO()):
    p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
psi, *_r = p.analyse(1.0)
prob = _r[4]
# H_t cells and P(A_t=1|H_t)
def marg(keys_len):
    out = {}
    for c, m in prob.items():
        k = c[:keys_len]
        out[k] = out.get(k, 0) + m
    return out
# node1 H=(w), A at idx1; node2 H=(w,a1,l2), A idx3; node3 H=(w,a1,l2,a2,l3), A idx5
for node, hl in ((1,1),(2,3),(3,5)):
    H = marg(hl); HA = marg(hl+1)
    print("node", node, "cells", len(H), "min H mass %.4f" % min(H.values()), "min (H,a) mass %.5f" % min(HA.values()))
    for ntr in (250, 400, 1000, 1600, 6400):
        # P(cell H has zero training rows) ; P(one arm missing) ; expected held-out mass in rows whose (H,A) cell was unseen in training
        p_empty_any = 1 - np.prod([1 - (1 - m) ** ntr for m in H.values()])
        exp_mass_unseen_HA = sum(m * (1 - m) ** ntr for m in HA.values())
        p_any_HA_unseen = 1 - np.prod([1 - (1 - m) ** ntr for m in HA.values()])
        print(f"   ntrain={ntr}: P(any H cell empty)={p_empty_any:.3f}  P(any (H,a) cell unseen)={p_any_HA_unseen:.3f}  heldout mass in unseen (H,a)={exp_mass_unseen_HA:.2e}")
