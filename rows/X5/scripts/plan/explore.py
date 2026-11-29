import sys, itertools, numpy as np, pop
from lawS import static_eff, static_sd, ipsi_sd, blocks, deltas
v, strong = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ""
L = pop.law_S(v); nu0 = L.truth
th = pop.static_fit(L, nu0, blocks); eff = static_eff(th); sd = static_sd(L, nu0, th)
est0 = pop.ipsi_fit(L, nu0, deltas); ie0 = pop.ipsi_effects(est0, deltas); isd = ipsi_sd(L, nu0, est0)
names = "gqhrb" if L.hasZ else "ghb"
cells = [(k,) for k in names + "p"] + list(itertools.combinations(names + "p", 2))
print(f"law {v}, strong={strong!r}: bias/SD  static ide iie ite | ipsi de ie te (d=0.5) de ie te (d=2)")
for c in cells:
    nu = pop.wrong_nuisances(L, set(c), strong); pw_ = "p" in c
    e = static_eff(pop.static_fit(L, nu, blocks, pwrong=pw_))
    est = pop.ipsi_fit(L, nu, deltas, pwrong=pw_); ie = pop.ipsi_effects(est, deltas)
    print(f"  {'+'.join(c):5s} | " + " ".join(f"{(e[k]-eff[k])/sd[k]:+6.2f}" for k in eff) + " | " +
          " ".join(f"{(ie[k]-ie0[k])/isd[k]:+6.2f}" for k in ie0) + f"  it {est['_iter']} sc {est['_score']:.0e}")
