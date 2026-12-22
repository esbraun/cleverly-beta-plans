"""X310 pilot: each adaptive cell's bias, measured without a refit.

For the curve ``D_0`` at the law's exact nuisances, ``P_n D_0 - psi`` has mean zero and needs only
the regenerated frame. So the mean of ``(psi_hat - psi) - (P_n D_0 - psi)`` over the pilot's
stored estimates is an unbiased, low-noise reading of the estimator's whole bias: the second-order
remainder, the targeting leftover, bounds and the estimated Gram matrix. Split 0 of each K, 99%
draw-level bootstrap, in units of the mean SE. The curves are coded apart from the estimators.

    PYTHONPATH=src:. python x310_bias.py CKPT_DIR   # holds shard-*/records/<cell>/*.json
"""

import glob
import json
import sys

import numpy as np
import x310_pilot as p
from tests.studies import blip_projection as bp
from tests.studies import blip_projection_laws as laws


def nz(x):
    return np.nan_to_num(np.asarray(x, float))


def cols(f, *c):
    return [nz(f[k]) for k in c]


def D_point(f, g, q1, q0):
    a, y = nz(f["A"]), nz(f["Y"])
    return q1 - q0 + a / g * (y - q1) - (1 - a) / (1 - g) * (y - q0)


def D_static(f, d, g1, c1, g2, c2, q1, q2, bound=None):
    a1, a2, y = cols(f, "A1", "A2", "Y")
    C1 = nz(f["C1"]) == 1
    C2 = nz(f["C2"]) == 1
    G1 = (g1 if d else 1 - g1) * c1
    G2 = G1 * (g2 if d else 1 - g2) * c2
    if bound:
        G1, G2 = (np.clip(x, *bound) for x in (G1, G2))
    f1 = (a1 == d) & C1
    f2 = f1 & (a2 == d) & C2
    return q1 + np.where(f1, (q2 - q1) / G1, 0) + np.where(f2, (y - q2) / G2, 0)


def D_ipsi(f, delta, g1, c1, g2, c2, m1, m2):
    """Kennedy: cancelled tilt weights, mechanism term."""
    a1, a2, y = cols(f, "A1", "A2", "Y")
    C1 = nz(f["C1"]) == 1
    C2 = nz(f["C2"]) == 1
    D = lambda g: delta * g + 1 - g
    r = lambda a, g: (delta * a + 1 - a) / D(g)
    bar = lambda g, m: (delta * g * m[:, 1] + (1 - g) * m[:, 0]) / D(g)
    pick = lambda a, m: np.where(a == 1, m[:, 1], m[:, 0])
    W1 = np.where(C1, r(a1, g1) / c1, 0)
    W2 = np.where(C2 & C1, W1 * r(a2, g2) / c2, 0)
    v1, v2 = bar(g1, m1), bar(g2, m2)
    mech = lambda a, g, m: delta * (m[:, 1] - m[:, 0]) * (a - g) / D(g) ** 2
    return (
        v1
        + mech(a1, g1, m1)
        + W1 * (v2 - pick(a1, m1))
        + W1 * mech(a2, g2, m2)
        + np.where(W2 > 0, W2 * (y - pick(a2, m2)), 0)
    )


def long_exact(f):
    w1, w2, a1, l2, a2 = cols(f, "W1", "W2", "A1", "L2", "A2")
    return (
        w1,
        w2,
        a1,
        l2,
        a2,
        p.long_g1(w1, w2),
        p.long_c1(w1, a1),
        p.long_g2(w2, a1, l2),
        p.long_c2(l2),
    )


law = laws.LAW_N
G = bp._law_n_grams()
B = law.projections()


def blip(f):
    w1, w2, a1, l2, a2, y = cols(f, "W1", "W2", "A1", "L2", "A2", "Y")
    C1 = nz(f["C1"]) == 1
    C2 = (nz(f["C2"]) == 1) & C1
    w = law.weight(w2)
    g1, c1, g2, c2 = (
        law.a1(w1, w2),
        law.c1(w1, w2, a1),
        law.a2(w1, w2, a1, l2),
        law.c2(w1, w2, l2, a2),
    )
    d = []
    for a in (1.0, 0.0):
        pl = law.l2(w1, w2, a)
        q1 = pl * law.y(w1, w2, a, 1, 0) + (1 - pl) * law.y(w1, w2, a, 0, 0)
        q2 = law.y(w1, w2, a, l2, 0)
        G1 = (g1 if a else 1 - g1) * c1
        d.append(
            q1
            + np.where((a1 == a) & C1, (q2 - q1) / G1, 0)
            + np.where((a1 == a) & C2 & (a2 == 0), (y - q2) / G1 / (1 - g2) / c2, 0)
        )
    phi = np.column_stack([np.ones_like(w1), w2])
    n1 = np.linalg.solve(G[1], (w * (d[0] - d[1] - phi @ B[1])) @ phi / len(w1))
    R = bp.stage_b_target(w1, w2, a1)
    F = bp._law_n_f(w1, w2, a1, l2)
    s = lambda a: np.where(
        C2 & (a2 == a), (y - law.y(w1, w2, a1, l2, a)) / (g2 if a else 1 - g2) / c2, 0
    )
    phi2 = np.column_stack([np.ones_like(w1), l2, a1])
    m = R + np.where(C1[:, None], (F - R) / c1[:, None], 0)
    m[:, :3] += np.where(C1, w * (s(1.0) - s(0.0)) / c1, 0)[:, None] * phi2
    m = m.mean(0)
    u = np.triu_indices(3)
    M = np.zeros((3, 3))
    M[u] = m[3:]
    M = M + M.T - np.diag(np.diag(M))
    n2 = np.linalg.solve(G[2], m[:3] - M @ B[2])
    return dict(zip(law.names(), [*n1, *n2]))


def oracle(est, f, truth):
    if est == "blip":
        return blip(f)
    if est == "tmle":
        dg = p._point_dgp("ad")
        w = f[[c for c in f.columns if c.startswith("W")]].to_numpy(float)
        return {
            "ate": D_point(
                f, dg.propensity(w), dg.outcome_mean(w, 1.0, None), dg.outcome_mean(w, 0.0, None)
            ).mean()
            - truth["ate"]
        }
    w1, w2, a1, l2, a2, g1, c1, g2, c2 = long_exact(f)
    if est == "ipsi":
        v = []
        for dl in (2.0, 1.0):
            pl = ("tilt", dl)
            m1 = np.column_stack([p.long_q1(w1, w2, np.full_like(w1, a), pl) for a in (0, 1)])
            m2 = np.column_stack([p._long_q2(w1, w2, l2, a1, float(a)) for a in (0, 1)])
            v.append(D_ipsi(f, dl, g1, c1, g2, c2, m1, m2).mean())
        n = p.IPSI_ESTIMANDS
    else:
        v = [
            D_static(
                f,
                d,
                g1,
                c1,
                g2,
                c2,
                p.long_q1(w1, w2, np.full_like(w1, d), d),
                p._long_q2(w1, w2, l2, float(d), float(d)),
            ).mean()
            for d in (1, 0)
        ]
        n = p.STATIC_ESTIMANDS
    return {n[0]: v[0] - truth[n[0]], n[1]: v[0] - v[1] - truth[n[1]]}


def main() -> None:
    rng = np.random.default_rng(1)
    print("| estimand | K | draws | bias / SE [99%] | SD of the remainder / SE |")
    print("| --- | --- | --- | --- | --- |")
    for est in p.ESTIMATORS:
        acc = {}
        for path in sorted(glob.glob(f"{sys.argv[1]}/shard-*/records/{est}_ad/*.json")):
            r = json.load(open(path))
            s = p.data_seed(f"{est}:ad", r["draw"])
            if est == "tmle":
                f, t = p.draw_point("ad", s)
            elif est == "blip":
                f, t = p.draw_blip("ad", s), p.blip_truths("ad")
            else:
                f, t = p.draw_long(s), p.long_truths(est)
            o = oracle(est, f, t)
            for fit in r["fits"]:
                if fit["split"] or fit["repeats"] > 1 or "rows" not in fit:
                    continue
                for x in fit["rows"]:
                    e = x["estimand"]
                    acc.setdefault((e, fit["K"]), []).append((x["psi"] - t[e] - o[e], x["se"]))
        for (e, k), v in sorted(acc.items(), key=lambda kv: (kv[0][0], -kv[0][1])):
            rem, se = np.array(v, dtype=float).T
            pick = rng.integers(len(rem), size=(4000, len(rem)))
            lo, hi = np.quantile(rem[pick].mean(1) / se[pick].mean(1), [0.005, 0.995])
            print(
                f"| {est}:ad {e} | {k} | {len(rem)} | {rem.mean() / se.mean():+.3f} "
                f"[{lo:+.3f}, {hi:+.3f}] | {rem.std(ddof=1) / se.mean():.2f} |"
            )


if __name__ == "__main__":
    main()
