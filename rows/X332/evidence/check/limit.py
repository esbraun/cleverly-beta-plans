"""Finding 1, 2: the limit of the learned-rule fit with one effect coefficient (a constant rule per fold).
python limit.py DRAWS. Fold v's effect estimate is Z_v + delta in fold-SE units; arm 0's error has variance 1/2 and covariance -1/2 with Z_v (g = 1/2).
d_v = 1{sum_{j != v}(Z_j + delta) > 0}, d_uv the same without u and v, T_vu = (d_v - d_uv)(Z_v + delta)."""
import sys, numpy as np
from scipy.stats import norm
N = int(float(sys.argv[1])); z = 1.959964; B = 20000
def run(V, dl, rng):
    a = {}
    def add(k, x): a.setdefault(k, []).append(np.mean(x))
    for _ in range(N // B):
        M0 = rng.normal(size=(B, V)) * np.sqrt(.5); M1 = rng.normal(size=(B, V)) * np.sqrt(.5); Z = M1 - M0; S = Z.sum(1)
        d = (S[:, None] - Z + (V - 1) * dl > 0) * 1.
        duv = (S[:, None, None] - Z[:, :, None] - Z[:, None, :] + (V - 2) * dl > 0) * 1.   # v, u
        off = 1 - np.eye(V); D = (d[:, :, None] - duv) * off
        T = D * (Z + dl)[:, :, None]; L = D * Z[:, :, None]
        F = d * Z; K = d.sum(1)
        raw = np.sum(T * T.transpose(0, 2, 1), (1, 2)); sq = np.sum(T * T, (1, 2)); ab = np.sum(np.abs(T * T.transpose(0, 2, 1)), (1, 2))
        need = F.sum(1)**2 - np.sum(F * F, 1)
        add("pair_true", need / (V * (V - 1))); add("pair_raw", raw / (V * (V - 1))); add("pair_centred", np.sum(L * L.transpose(0, 2, 1), (1, 2)) / (V * (V - 1)))
        for nm, e, v in (("value", (M0 + d * Z).sum(1), np.full(B, V / 2)), ("none", F.sum(1), K), ("all", ((d - 1) * Z).sum(1), V - K)):
            nz = v > 0; cov = lambda w: np.where(nz, np.abs(e) <= z * np.sqrt(w) + 1e-12, True)
            w = v + np.maximum(raw, 0) * nz
            add(nm + "_se0", ~nz); add(nm + "_today", cov(v)); add(nm + "_plan", cov(w)); add(nm + "_square", cov(v + sq * nz)); add(nm + "_bothmax", cov(v + np.maximum(raw, sq / 2) * nz))
            add(nm + "_e2", e**2); add(nm + "_e", e); add(nm + "_v", v)
            for t, q in (("today", v), ("plan", w), ("square", v + sq * nz)): add(f"{nm}_se_{t}", np.sqrt(q)); add(f"{nm}_ms_{t}", q)
            add(nm + "_C", raw); add(nm + "_covfix", cov(np.full(B, 0.) + v + a["pair_true"][-1] * V * (V - 1))); add(nm + "_covtot", cov(np.full(B, np.mean(v) + a["pair_true"][-1] * V * (V - 1))))
    return {k: np.mean(x) for k, x in a.items()}
if __name__ == "__main__":
    print("V delta | pair true raw ratio | target: se0 today plan square exactcov truetotal | se-ratio(mean SE/sd) today plan square | rms plan | len plan/today, square/today")
    for V in (3, 5, 10, 20):
        for dl in (0, .2, .35, .5, .75, 1, 1.25, 1.5, 2):
            if V == 20 and dl > .8: continue
            n0 = N; r = run(V, dl, np.random.default_rng([1, V, int(dl * 100)]))
            for nm in ("value", "none", "all"):
                sd = np.sqrt(r[nm + "_e2"] - r[nm + "_e"]**2); g = lambda k: r[nm + "_" + k]
                print(f"{V:2} {dl:4} | {r['pair_true']:.4f} {r['pair_raw']:.4f} {r['pair_raw']/r['pair_true']:.2f} | {nm:5} {g('se0'):.3f} {g('today'):.4f} {g('plan'):.4f} {g('square'):.4f} {g('covfix'):.4f} {g('covtot'):.4f} | {g('se_today')/sd:.3f} {g('se_plan')/sd:.3f} {g('se_square')/sd:.3f} | {np.sqrt(g('ms_plan'))/sd:.3f} | {g('se_plan')/g('se_today'):.3f} {g('se_square')/g('se_today'):.3f}", flush=True)
