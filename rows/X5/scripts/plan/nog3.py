"""Rev 3: g_targeting_necessity at g1 (kappa = 1, inside the bound), damped loop.  Effect-level
bias with and without the g tilt, and the block-level (theta) one-step and TMLE bias, all in
efficient-SD units at n = 2000."""
import numpy as np, pop
from pop import ex, lg
from lawS import ipsi_sd
deltas = [0.5, 2.0]
for v in ("S", "S0"):
    L = pop.law_S(v); nu0 = L.truth
    est0 = pop.ipsi_fit(L, nu0, deltas); ie0 = pop.ipsi_effects(est0, deltas); isd = ipsi_sd(L, nu0, est0, deltas)
    W1w, W2w = L.Ww[0], L.Ww[1]
    nu = {a: b.copy() for a, b in nu0.items()}; nu["G"] = ex(lg(nu0["G"]) - 1.0 * 2 * W1w * W2w)
    for tg in (True, False):
        est = pop.ipsi_fit(L, nu, deltas, tilt_g=tg); ie = pop.ipsi_effects(est, deltas)
        print(v, "g1", "g tilt" if tg else "no g tilt", " ".join(f"{x}:{(ie[x]-ie0[x])/isd[x]:+.3f}" for x in ie0),
              f"passes {est['_iter']} sc {est['_score']:.0e}", flush=True)
        if tg:
            blk = {x: (est[x] - est0[x]) / isd[x] for x in est0 if x.startswith("theta")}
            print(v, "g1 TMLE block bias/SD", {x: round(b, 3) for x, b in blk.items()})
    zero = {x: 0.0 for x in est0 if x.startswith("theta")}
    D = pop.ipsi_eif(L, nu, deltas, zero)
    os_ = {x: pop.onestep_bias(L, nu, *D[x]) - est0[x] for x in zero}
    print(v, "g1 one-step block bias/SD", {x: round(os_[x] / isd[x], 3) for x in os_}, flush=True)
