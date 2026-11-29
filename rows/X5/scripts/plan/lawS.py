import sys, itertools, numpy as np, pop
from scipy.stats import norm
n = 2000
blocks = [(1, 1), (1, 0), (0, 0)]; deltas = [0.5, 2.0]
def static_eff(t): return {"ide": t[1] - t[2], "iie": t[0] - t[1], "ite": t[0] - t[2]}
def static_sd(L, nu, th):
    D = pop.static_eif(L, nu, blocks, th)
    comb = {"ide": (1, 2), "iie": (0, 1), "ite": (0, 2)}
    out = {f"ey[{blocks[k]}]": pop.sd_of(L, *D[k], n) for k in range(3)}
    for e, (i, j) in comb.items():
        out[e] = pop.sd_of(L, D[i][0] - D[j][0], D[i][1] - D[j][1], n)
    return out
def ipsi_sd(L, nu, est, deltas=deltas):
    D = pop.ipsi_eif(L, nu, deltas, est)
    out = {k: pop.sd_of(L, *D[k], n) for k in D}
    for d in deltas:
        a, b1, b2 = D["theta10"], D[f"theta1d[{d}]"], D[f"theta2d[{d}]"]
        for e, (x, y) in {"de": (b2, a), "ie": (b1, b2), "te": (b1, a)}.items():
            out[f"{e}[{d}]"] = pop.sd_of(L, x[0] - y[0], x[1] - y[1], n)
    return out
mode = sys.argv[1] if __name__ == "__main__" else ""
if mode == "truth":
    for v, cy in (("S", False), ("Sv", False), ("S0", False), ("S", True), ("null_iie", False), ("null_ide", False)):
        L = pop.law_S(v, contY=cy); nu = L.truth
        th = pop.static_fit(L, nu, blocks); eff = static_eff(th); sd = static_sd(L, nu, th)
        est = pop.ipsi_fit(L, nu, deltas); ie = pop.ipsi_effects(est, deltas); isd = ipsi_sd(L, nu, est)
        tag = v + ("-contY" if cy else "")
        print(f"== {tag}  static blocks " + " ".join(f"{x:.5f}" for x in th))
        for e in eff: print(f"   {e:4s} psi {eff[e]:+.5f}  SD(n=2000) {sd[e]:.5f}  psi/SD {eff[e]/sd[e]:+.2f}  power {norm.cdf(abs(eff[e])/sd[e]-1.96)+norm.cdf(-abs(eff[e])/sd[e]-1.96):.3f}")
        print("   block SDs " + " ".join(f"{sd[k]:.5f}" for k in sd if k.startswith('ey')))
        print(f"   ipsi theta10 {est['theta10']:.5f} " + " ".join(f"{k} {est[k]:.5f}" for k in est if k.startswith('theta') and k != 'theta10'))
        for e in ie: print(f"   {e:8s} psi {ie[e]:+.5f}  SD {isd[e]:.5f}  psi/SD {ie[e]/isd[e]:+.2f}  power {norm.cdf(abs(ie[e])/isd[e]-1.96)+norm.cdf(-abs(ie[e])/isd[e]-1.96):.3f}")
        if v == "S0":  # Kennedy identity: theta1d = sum_a g_delta(a) E[Y|a,W]
            ey = pop.cm(L, L.by, "wa")
            for d in deltas:
                gd = d * L.Gtrue / (d * L.Gtrue + 1 - L.Gtrue)
                print(f"   Kennedy IPSI mean d={d}: {np.sum(L.pw*(gd*ey[:,1]+(1-gd)*ey[:,0])):.10f} vs theta1d {est[f'theta1d[{d}]']:.10f}")
            ate = np.sum(L.pw * (ey[:, 1] - ey[:, 0])) if False else None
if mode == "robust":
    v = sys.argv[2]
    L = pop.law_S(v); nu0 = L.truth
    th = pop.static_fit(L, nu0, blocks); eff = static_eff(th); sd = static_sd(L, nu0, th)
    est0 = pop.ipsi_fit(L, nu0, deltas); ie0 = pop.ipsi_effects(est0, deltas); isd = ipsi_sd(L, nu0, est0)
    names = "gqhrb" if L.hasZ else "ghb"
    cells = [(k,) for k in names + "p"] + list(itertools.combinations(names + "p", 2))
    print(f"law {v}: TMLE limit bias / EIF SD at n=2000 (static: ide iie ite | ipsi: de ie te at d=0.5 then d=2)")
    for c in cells:
        nu = pop.wrong_nuisances(L, set(c)); pw_ = "p" in c
        e = static_eff(pop.static_fit(L, nu, blocks, pwrong=pw_))
        s = " ".join(f"{(e[k]-eff[k])/sd[k]:+6.2f}" for k in eff)
        est = pop.ipsi_fit(L, nu, deltas, pwrong=pw_); ie = pop.ipsi_effects(est, deltas)
        si = " ".join(f"{(ie[k]-ie0[k])/isd[k]:+6.2f}" for k in ie0)
        print(f"  {'+'.join(c):5s} | {s} | {si}   (it {est['_iter']}, score {est['_score']:.0e})")
    if L.hasZ:
        nu = pop.wrong_nuisances(L, {"q"})
        e = static_eff(pop.static_fit(L, nu, blocks, ustyle="lemma1"))
        print("  q wrong, Lemma-1 u | " + " ".join(f"{(e[k]-eff[k])/sd[k]:+6.2f}" for k in eff), " raw", {k: round(e[k]-eff[k], 5) for k in e})
    for wr in ({"b"},):
        nu = pop.wrong_nuisances(L, wr)
        e = static_eff(pop.static_fit(L, nu, blocks, target=False))
        print("  b wrong, untargeted plug-in static | " + " ".join(f"{(e[k]-eff[k])/sd[k]:+6.2f}" for k in eff))
        est = pop.ipsi_fit(L, nu, deltas, target=False); ie = pop.ipsi_effects(est, deltas)
        print("  b wrong, untargeted plug-in ipsi   | " + " ".join(f"{(ie[k]-ie0[k])/isd[k]:+6.2f}" for k in ie0))
